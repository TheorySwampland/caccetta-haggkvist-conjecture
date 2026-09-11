"""Exact positive-integer weighted search on a shortest-cycle-anchored base.

The structural template contributes no unweighted outdegree constraints.
Weights and arc-weight conjunctions are exact; every accepted model must pass
the independently written expansion, thinning, padding, and graph verifier.
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from sat_anchor import AnchorEncoding, anchored_circulant, compress_file
from sat_search import neg, sha256, simplify, write_dimacs


class WeightedEncoding:
    def __init__(self, order, demand=7, budget=77, cycle_length=12, *,
                 topological=None, fixed_rows=None, fixed_weights=None):
        if not 3 <= cycle_length <= order or demand < 1 or budget < 1:
            raise ValueError("require 3<=cycle_length<=order and positive demand/budget")
        self.n, self.demand, self.budget, self.cycle_length = order, demand, budget, cycle_length
        self.cap = demand
        self.outside = range(cycle_length, order)
        self.topological = len(self.outside) < cycle_length if topological is None else topological
        if self.topological and len(self.outside) >= cycle_length:
            raise ValueError("outside topological symmetry requires fewer outside vertices than girth")
        self.fixed_rows = fixed_rows or {}
        self.fixed_weights = fixed_weights
        # Build only the already reviewed structural subsystem. Its degree-zero
        # counter is never emitted; remove all its unused variable IDs too.
        self.template = AnchorEncoding(order, 0, cycle_length)
        active = set(self.template.edges.values())
        for level in self.template.outside_reach.values():
            active.update(level.values())
        for level in self.template.prefix.values():
            active.update(level.values())
        self.remap = {old: new for new, old in enumerate(sorted(active), 1)}
        self.edges = {pair: self.remap[x] for pair, x in self.template.edges.items()}
        self.variables = len(active)
        self.structural_variable_count = self.variables
        self.weights = {(v, t): self.fresh() for v in range(order) for t in range(1, self.cap + 1)}
        self.conjunctions = {}
        for u, v in self.edges:
            for t in range(2, self.cap + 1):
                self.conjunctions[u, v, t] = self.fresh()
        self.counter = []
        self.units = []
        self.impossible = False
        for u in range(order):
            row = []
            for v in range(order):
                if u == v:
                    continue
                row.append(self.edges[u, v])
                row.extend(self.conjunctions[u, v, t] for t in range(2, self.cap + 1))
            self.at_least(row, demand)
        self.row_counter_variables = len(self.counter)
        # Sum(w)<=budget iff at least order*cap-budget of the optional unary
        # bits are false. Positivity fixes the first bit of every weight.
        optional_deficit = [-self.weights[v, t] for v in range(order) for t in range(2, self.cap + 1)]
        self.at_least(optional_deficit, order * self.cap - budget)
        self.budget_counter_variables = len(self.counter) - self.row_counter_variables
        for u, row in self.fixed_rows.items():
            if type(u) is not int or not 0 <= u < order or len(row) != len(set(row)):
                raise ValueError("invalid fixed row")
            if any(type(v) is not int or not 0 <= v < order or v == u for v in row):
                raise ValueError("invalid fixed arc")
        if fixed_weights is not None and (len(fixed_weights) != order or
                any(type(w) is not int or not 1 <= w <= self.cap for w in fixed_weights)):
            raise ValueError("invalid fixed positive integer weight")

    def fresh(self):
        self.variables += 1
        return self.variables

    def at_least(self, literals, required):
        if required <= 0:
            return
        if required > len(literals):
            self.impossible = True
            return
        previous = {0: True}
        for i, x in enumerate(literals, 1):
            current = {0: True}
            for j in range(1, min(i, required) + 1):
                z = self.fresh()
                self.counter.append((z, previous.get(j, False), previous.get(j - 1, False), x))
                current[j] = z
            previous = current
        self.units.append(previous[required])

    def clauses(self):
        for u in range(self.n):
            for v in range(u + 1, self.n):
                yield (-self.edges[u, v], -self.edges[v, u])
        for clause in self.template.structural_clauses():
            yield tuple(self.remap[abs(x)] if x > 0 else -self.remap[abs(x)] for x in clause)
        if self.topological:
            for u in self.outside:
                for v in self.outside:
                    if u > v:
                        yield (-self.edges[u, v],)
        for v in range(self.n):
            yield (self.weights[v, 1],)
            for t in range(2, self.cap + 1):
                yield (-self.weights[v, t], self.weights[v, t - 1])
        for (u, v, t), z in self.conjunctions.items():
            e, w = self.edges[u, v], self.weights[v, t]
            yield (-z, e)
            yield (-z, w)
            yield (z, -e, -w)
        for z, a, b, x in self.counter:
            for raw in ((neg(a), z), (neg(b), neg(x), z), (a, b, -z), (a, x, -z)):
                clause = simplify(raw)
                if clause is not None:
                    yield clause
        for x in self.units:
            yield (x,)
        if self.impossible:
            yield ()
        for u, row in sorted(self.fixed_rows.items()):
            targets = set(row)
            for v in range(self.n):
                if u != v:
                    x = self.edges[u, v]
                    yield (x if v in targets else -x,)
        if self.fixed_weights is not None:
            for (v, t), x in self.weights.items():
                yield (x if self.fixed_weights[v] >= t else -x,)

    def metadata(self):
        return {"base_order": self.n, "demand": self.demand, "total_weight_bound": self.budget,
                "weight_range": [1, self.cap], "cycle_length": self.cycle_length,
                "outside_vertex_count": len(self.outside), "outside_topological_order": self.topological,
                "variables": self.variables, "edge_variables": len(self.edges),
                "structural_auxiliary_variables": self.structural_variable_count - len(self.edges),
                "weight_variables": len(self.weights), "conjunction_variables": len(self.conjunctions),
                "row_counter_variables": self.row_counter_variables,
                "budget_counter_variables": self.budget_counter_variables,
                "unweighted_degree_constraints": False, "fixed_rows": sorted(self.fixed_rows),
                "fixed_weights": self.fixed_weights}

    def decode(self, output):
        model = {}
        for line in output.splitlines():
            if not line.startswith("v "):
                continue
            for x in map(int, line[2:].split()):
                if x == 0:
                    continue
                if abs(x) in model and model[abs(x)] != (x > 0):
                    raise ValueError("contradictory model literals")
                model[abs(x)] = x > 0
        if any(x not in model for x in [*self.edges.values(), *self.weights.values()]):
            raise ValueError("incomplete edge or weight assignment")
        weights = []
        for v in range(self.n):
            bits = [model[self.weights[v, t]] for t in range(1, self.cap + 1)]
            w = sum(bits)
            if not 1 <= w <= self.cap or bits != [True] * w + [False] * (self.cap - w):
                raise ValueError("invalid unary weight")
            weights.append(w)
        adjacency = [[v for v in range(self.n) if u != v and model[self.edges[u, v]]]
                     for u in range(self.n)]
        if any(set(adjacency[u]) != set(row) for u, row in self.fixed_rows.items()):
            raise ValueError("model violates a fixed adjacency row")
        if self.fixed_weights is not None and weights != list(self.fixed_weights):
            raise ValueError("model violates the fixed weights")
        if sum(weights) > self.budget or any(sum(weights[v] for v in row) < self.demand for row in adjacency):
            raise ValueError("model violates a weighted inequality")
        for u in range(self.cycle_length):
            if {v for v in adjacency[u] if v < self.cycle_length} != {(u + 1) % self.cycle_length}:
                raise ValueError("model violates the prescribed chordless cycle")
        if self.topological and any(u > v for u in self.outside for v in adjacency[u] if v in self.outside):
            raise ValueError("model violates exterior topological order")
        return adjacency, weights


def topological_relabel(graph, cycle_length):
    outside = range(cycle_length, len(graph))
    indegree = {v: 0 for v in outside}
    for u in outside:
        for v in graph[u]:
            if v in indegree:
                indegree[v] += 1
    ready = [v for v in outside if indegree[v] == 0]
    heapq.heapify(ready)
    ordered = []
    while ready:
        u = heapq.heappop(ready)
        ordered.append(u)
        for v in graph[u]:
            if v in indegree:
                indegree[v] -= 1
                if indegree[v] == 0:
                    heapq.heappush(ready, v)
    if len(ordered) != len(outside):
        raise ValueError("outside graph is not acyclic")
    new_to_old = list(range(cycle_length)) + ordered
    old_to_new = {old: new for new, old in enumerate(new_to_old)}
    return [[old_to_new[v] for v in graph[u]] for u in new_to_old], new_to_old


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver = shutil.which(args.solver)
    if solver is None:
        raise ValueError("CaDiCaL executable unavailable")
    fixed = {}
    original_labels = None
    topological = False if args.no_topological else None
    if args.control_circulant_degree is not None:
        graph, original_labels = anchored_circulant(args.order, args.control_circulant_degree, args.girth)
        if not args.no_topological and args.order - args.girth < args.girth:
            graph, permutation = topological_relabel(graph, args.girth)
            original_labels = [original_labels[v] for v in permutation]
        fixed = dict(enumerate(graph))
    started = time.monotonic()
    encoding = WeightedEncoding(args.order, args.demand, args.total, args.girth,
                                topological=topological, fixed_rows=fixed)
    counterexample_target = args.total <= args.demand * (args.girth - 1)
    result = {"status": "unknown", "n": args.order, "r": args.demand,
              "target_n": args.total, "girth": args.girth, "encoding": encoding.metadata(),
              "scope": "fixed_circulant_base" if fixed else "all_anchored_bases_of_fixed_order",
              "counterexample_target": counterexample_target,
              "anchor_coverage_dependency": "Shen applied after expansion and thinning to exact outdegree7" if
              args.demand == 7 and args.total <= 77 and args.girth == 12 and not fixed else None,
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("sat_weighted.py", "sat_anchor.py", "sat_search.py")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "conflicts": args.conflicts,
                        "proof_seconds": args.proof_seconds}, "unsat_independently_checked": False}
    if original_labels is not None:
        result["new_to_original_label"] = original_labels
    with tempfile.TemporaryDirectory(prefix="ch77-weighted-sat-") as temporary:
        cnf = Path(temporary) / "input.cnf"
        proof = Path(temporary) / "proof.drat"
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
            result["stop_reason"] = "external_wall_time_limit"
        else:
            result["solver_returncode"] = completed.returncode
            if completed.returncode == 10 and "s SATISFIABLE" in completed.stdout:
                adjacency, weights = encoding.decode(completed.stdout)
                result.update({"adjacency": adjacency, "weights": weights})
                from verify_weighted import verify_weighted_data
                verified = verify_weighted_data(result, pad=True)
                if (verified.get("valid_construction") is not True
                        or verified.get("meets_required_girth") is not True
                        or verified.get("satisfies_declared_model") is not True
                        or (counterexample_target and verified.get("is_target_counterexample") is not True)):
                    raise RuntimeError("independent weighted verifier did not confirm the required construction")
                result["independent_verification"] = verified
                result["verifier_sha256"] = sha256(Path(__file__).with_name("verify_weighted.py"))
                result["status"] = "sat_constructed_and_verified"
            elif completed.returncode == 20 and "s UNSATISFIABLE" in completed.stdout:
                result["status"] = "solver_reported_unsat"
                checker = shutil.which(args.checker)
                if checker:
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
                else:
                    result["proof_check"] = "checker_unavailable"
                output.parent.mkdir(parents=True, exist_ok=True)
                for source, kind, suffix in ((cnf, "cnf", ".cnf.gz"), (proof, "proof", ".drat.gz")):
                    target = output.with_suffix(suffix)
                    compress_file(source, target)
                    result[kind + "_file"] = target.name
                    result[kind + "_sha256"] = sha256(source)
            elif completed.returncode == 0:
                result["stop_reason"] = "solver_limit"
            else:
                raise RuntimeError(f"solver failed ({completed.returncode}): {completed.stderr[-1000:]}")
        result["solver_and_verification_seconds"] = round(time.monotonic() - solve_start, 6)
    result["elapsed_seconds"] = round(time.monotonic() - started, 6)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in
                      {"adjacency", "weights", "independent_verification", "new_to_original_label", "proof_check"}}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order", type=int, default=15)
    parser.add_argument("--demand", type=int, default=7)
    parser.add_argument("--total", type=int, default=77)
    parser.add_argument("--girth", type=int, default=12)
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--conflicts", type=int)
    parser.add_argument("--proof-seconds", type=float, default=30)
    parser.add_argument("--no-topological", action="store_true")
    parser.add_argument("--control-circulant-degree", type=int)
    parser.add_argument("--solver", default="cadical")
    parser.add_argument("--checker", default="drat-trim")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.seconds <= 0 or args.proof_seconds <= 0 or (args.conflicts is not None and args.conflicts < 0):
        parser.error("time limits must be positive and conflicts nonnegative")
    run(args)


if __name__ == "__main__":
    main()
