"""Weighted search with proved degree bounds and cycle-weight consequences.

Existing hash-bound encoders remain unchanged. Strong-connectivity consequences
are added only when proved for order17 CH77, forced by a spanning anchor, or
checked directly on a complete fixed control. No generic SC assumption is made.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from sat_anchor import compress_file
from sat_search import sha256, write_dimacs
from sat_weighted import WeightedEncoding, topological_relabel
from verify_weighted import verify_weighted_data


def strongly_connected(graph):
    if not graph:
        return False
    reverse = [[] for _ in graph]
    for u, row in enumerate(graph):
        for v in row:
            reverse[v].append(u)
    for adjacency in (graph, reverse):
        reached, pending = {0}, [0]
        while pending:
            for v in adjacency[pending.pop()]:
                if v not in reached:
                    reached.add(v)
                    pending.append(v)
        if len(reached) != len(graph):
            return False
    return True


def simple_cycles_of_length(graph, length):
    """Enumerate each directed cycle once, at its smallest label; for controls."""
    cycles = []
    for start in range(len(graph)):
        def extend(path):
            if len(path) == length:
                if start in graph[path[-1]]:
                    cycles.append(tuple(path))
                return
            for v in graph[path[-1]]:
                if v > start and v not in path:
                    extend(path + [v])
        extend([start])
    return cycles


def normalize_weighted_control(graph, weights, cycle_length):
    """Choose a maximum-sum cycle, rotate, and topologically label small X."""
    cycles = simple_cycles_of_length(graph, cycle_length)
    if not cycles:
        raise ValueError("control has no cycle of the requested length")
    cycle = min(cycles, key=lambda c: (-sum(weights[v] for v in c), c))
    largest = max(weights[v] for v in cycle)
    cycle = min(cycle[i:] + cycle[:i] for i in range(cycle_length) if weights[cycle[i]] == largest)
    original = list(cycle) + [v for v in range(len(graph)) if v not in cycle]
    new_label = {old: new for new, old in enumerate(original)}
    adjacency = [[new_label[v] for v in graph[u]] for u in original]
    normalized_weights = [weights[u] for u in original]
    if len(graph) - cycle_length < cycle_length:
        adjacency, permutation = topological_relabel(adjacency, cycle_length)
        normalized_weights = [normalized_weights[v] for v in permutation]
        original = [original[v] for v in permutation]
    return adjacency, normalized_weights, original


class RefinedWeightedEncoding(WeightedEncoding):
    def __init__(self, order, demand=7, budget=77, cycle_length=12, *,
                 degree_refinement=True, normalization=True, normalized_fixed_control=False,
                 topological=None, fixed_rows=None, fixed_weights=None):
        if normalization and (fixed_rows or fixed_weights is not None) and not normalized_fixed_control:
            raise ValueError("normalization with fixed labels requires an explicitly normalized control")
        super().__init__(order, demand, budget, cycle_length, topological=topological,
                         fixed_rows=fixed_rows, fixed_weights=fixed_weights)
        self.normalization = normalization
        self.normalized_fixed_control = normalized_fixed_control
        self.sc_reason = None
        if degree_refinement:
            if order == 17 and demand == 7 and budget <= 77 and cycle_length == 12:
                self.sc_reason = "all_smaller_positive_integer_weighted_CH77_sink_bases_excluded"
            elif order == cycle_length:
                self.sc_reason = "anchor_spans_base"
            elif len(self.fixed_rows) == order and strongly_connected([self.fixed_rows[u] for u in range(order)]):
                self.sc_reason = "complete_fixed_control_is_strongly_connected"
        self.maximum_outdegree = order - cycle_length + 1 if self.sc_reason else None
        before = len(self.counter)
        if self.sc_reason:
            for u in range(order):
                # At most m-k+1 present arcs out of m-1 possible targets.
                self.at_least([-self.edges[u, v] for v in range(order) if v != u], cycle_length - 2)
        self.degree_refinement_counter_variables = len(self.counter) - before

    def clauses(self):
        yield from super().clauses()
        if self.sc_reason:
            for u in range(self.n):
                yield tuple(self.edges[v, u] for v in range(self.n) if v != u)
        if self.normalization:
            k = self.cycle_length
            for j in range(1, k):
                for t in range(2, self.cap + 1):
                    yield (-self.weights[j, t], self.weights[0, t])
            for a in range(k):
                for x in self.outside:
                    for t in range(2, self.cap + 1):
                        yield (-self.edges[a, x], -self.edges[x, (a + 2) % k],
                               -self.weights[x, t], self.weights[(a + 1) % k, t])

    def metadata(self):
        result = super().metadata()
        result.update({"strong_connectivity_reason": self.sc_reason,
                       "positive_indegree_constraint": self.sc_reason is not None,
                       "maximum_base_outdegree": self.maximum_outdegree,
                       "degree_refinement_counter_variables": self.degree_refinement_counter_variables,
                       "unweighted_degree_constraints": self.sc_reason is not None,
                       "unweighted_exact_degree_constraints": False,
                       "cycle_weight_rotation": self.normalization,
                       "maximum_cycle_weight_bypass_consequences": self.normalization,
                       "normalized_fixed_control": self.normalized_fixed_control})
        return result

    def decode(self, output):
        graph, weights = super().decode(output)
        if self.sc_reason:
            if any(not any(u in row for row in graph) for u in range(self.n)):
                raise ValueError("model violates positive indegree")
            if any(len(row) > self.maximum_outdegree for row in graph):
                raise ValueError("model violates the proved base outdegree bound")
        if self.normalization:
            k = self.cycle_length
            if weights[0] < max(weights[:k]):
                raise ValueError("model violates cycle-weight rotation")
            for a in range(k):
                for x in self.outside:
                    if x in graph[a] and (a + 2) % k in graph[x] and weights[x] > weights[(a + 1) % k]:
                        raise ValueError("model violates a cycle-weight bypass consequence")
        return graph, weights


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver = shutil.which(args.solver)
    if solver is None:
        raise ValueError("CaDiCaL executable unavailable")
    started = time.monotonic()
    encoding = RefinedWeightedEncoding(args.order, args.demand, args.total, args.girth,
                                      degree_refinement=not args.no_degree_refinement,
                                      normalization=not args.no_normalization,
                                      topological=False if args.no_topological else None)
    target = args.total <= args.demand * (args.girth - 1)
    result = {"status": "unknown", "n": args.order, "r": args.demand,
              "target_n": args.total, "girth": args.girth, "encoding": encoding.metadata(),
              "scope": "all_anchored_bases_of_fixed_order_up_to_proved_normalizations",
              "counterexample_target": target,
              "coverage_dependency": ["Shen_after_expansion_and_thinning",
                                      "positive_weighted_sink_base_order_at_least17"] if
              (args.order, args.demand, args.girth) == (17, 7, 12) and args.total <= 77 else [],
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("sat_weighted_refined.py", "sat_weighted.py", "sat_anchor.py", "sat_search.py")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "conflicts": args.conflicts,
                        "proof_seconds": args.proof_seconds}, "unsat_independently_checked": False}
    with tempfile.TemporaryDirectory(prefix="ch77-weighted-refined-") as temporary:
        cnf, proof = Path(temporary) / "input.cnf", Path(temporary) / "proof.drat"
        result["clauses"] = write_dimacs(cnf, encoding, [])
        result["cnf_sha256"] = sha256(cnf)
        result["encoding_seconds"] = round(time.monotonic() - started, 6)
        command = [solver, "-q", "-t", str(math.ceil(args.seconds))]
        if args.conflicts is not None:
            command.extend(["-c", str(args.conflicts)])
        command.extend([str(cnf), str(proof)])
        print(json.dumps({"phase": "solver_started", "encoding": encoding.metadata(),
                          "clauses": result["clauses"], "solver_wall_seconds": args.seconds}), flush=True)
        solve_start = time.monotonic()
        try:
            completed = subprocess.run(command, capture_output=True, text=True, timeout=args.seconds + 2)
        except subprocess.TimeoutExpired:
            result["solver_seconds"] = round(time.monotonic() - solve_start, 6)
            result["stop_reason"] = "external_wall_time_limit"
        else:
            result["solver_seconds"] = round(time.monotonic() - solve_start, 6)
            result["solver_returncode"] = completed.returncode
            if completed.returncode == 10 and "s SATISFIABLE" in completed.stdout:
                graph, weights = encoding.decode(completed.stdout)
                result.update({"adjacency": graph, "weights": weights})
                verified = verify_weighted_data(result, pad=True)
                if (verified.get("valid_construction") is not True
                        or verified.get("satisfies_declared_model") is not True
                        or verified.get("meets_required_girth") is not True
                        or (target and verified.get("is_target_counterexample") is not True)):
                    raise RuntimeError("independent weighted verifier did not confirm the construction")
                result["independent_verification"] = verified
                result["verifier_sha256"] = sha256(Path(__file__).with_name("verify_weighted.py"))
                result["status"] = "sat_constructed_and_verified"
            elif completed.returncode == 20 and "s UNSATISFIABLE" in completed.stdout:
                result["status"] = "solver_reported_unsat"
                checker = shutil.which(args.checker)
                if checker:
                    check_start = time.monotonic()
                    try:
                        checked = subprocess.run([checker, str(cnf), str(proof)], capture_output=True,
                                                 text=True, timeout=args.proof_seconds)
                        result["proof_check"] = {"checker": checker, "returncode": checked.returncode,
                                                 "stdout_tail": checked.stdout[-3000:],
                                                 "stderr_tail": checked.stderr[-1000:]}
                        if checked.returncode == 0 and "s VERIFIED" in checked.stdout:
                            result["status"] = "unsat_proof_checked"
                            result["unsat_independently_checked"] = True
                    except subprocess.TimeoutExpired:
                        result["proof_check"] = "checker_time_limit"
                    result["checker_seconds"] = round(time.monotonic() - check_start, 6)
                else:
                    result["proof_check"] = "checker_unavailable"
                output.parent.mkdir(parents=True, exist_ok=True)
                for source, kind, suffix in ((cnf, "cnf", ".cnf.gz"), (proof, "proof", ".drat.gz")):
                    target_path = output.with_suffix(suffix)
                    compress_file(source, target_path)
                    result[kind + "_file"] = target_path.name
                    result[kind + "_sha256"] = sha256(source)
            elif completed.returncode == 0:
                result["stop_reason"] = "solver_limit"
            else:
                raise RuntimeError(f"solver failed ({completed.returncode}): {completed.stderr[-1000:]}")
    result["elapsed_seconds"] = round(time.monotonic() - started, 6)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in
                      {"adjacency", "weights", "independent_verification", "proof_check"}}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order", type=int, default=17)
    parser.add_argument("--demand", type=int, default=7)
    parser.add_argument("--total", type=int, default=77)
    parser.add_argument("--girth", type=int, default=12)
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--proof-seconds", type=float, default=120)
    parser.add_argument("--conflicts", type=int)
    parser.add_argument("--no-topological", action="store_true")
    parser.add_argument("--no-degree-refinement", action="store_true")
    parser.add_argument("--no-normalization", action="store_true")
    parser.add_argument("--solver", default="cadical")
    parser.add_argument("--checker", default="drat-trim")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.seconds <= 0 or args.proof_seconds <= 0 or (args.conflicts is not None and args.conflicts < 0):
        parser.error("time limits must be positive and conflicts nonnegative")
    run(args)


if __name__ == "__main__":
    main()
