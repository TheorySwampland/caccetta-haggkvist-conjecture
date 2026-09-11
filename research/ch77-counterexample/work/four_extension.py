"""Exact modular reachability for four extras beyond fixed cyclic steps1..3."""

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
from sat_search import neg, sha256, simplify, write_dimacs
from verify import verify_graph_data


def family_graph(extras, fixed_step=3):
    n = len(extras)
    return [sorted([(u + s) % n for s in range(1, fixed_step + 1)] + [(u + s) % n for s in row])
            for u, row in enumerate(extras)]


def modular_reach(graph, bound):
    reached = {}
    for root in range(len(graph)):
        previous = {root}
        reached[root, 0] = previous
        for k in range(1, bound + 1):
            current = {v for u in previous for v in graph[u]}
            reached[root, k] = current
            previous = current
    return reached


def control_data(n=78, kind="baseline"):
    if n not in (77, 78) or kind not in ("baseline", "p3"):
        raise ValueError("unknown control")
    permutation = list(range(n)) if kind == "baseline" else (
        [(2 * u) % n for u in range(n)] if n == 77 else
        [(4 * (u // 2) + u % 2) % n for u in range(n)])
    if sorted(permutation) != list(range(n)):
        raise ValueError("control map is not a permutation")
    graph = [[v for v in range(n) if 1 <= (permutation[v] - permutation[u]) % n <= 7]
             for u in range(n)]
    extras = []
    for u, row in enumerate(graph):
        steps = {(v - u) % n for v in row}
        if not {1, 2, 3} <= steps:
            raise ValueError("control does not contain the fixed three-step interval")
        extras.append(sorted(steps - {1, 2, 3}))
    return extras, graph, permutation


class ModularEncoding:
    def __init__(self, n=77, fixed_step=3, extra_count=4, bound=11, maximum=None, *,
                 nonregular=False, fixed_extras=None):
        if maximum is None:
            maximum = n - fixed_step * (bound - 1) - 1
        if not (n >= 3 and fixed_step >= 1 and bound >= 2 and extra_count >= 1 and
                fixed_step + extra_count <= maximum <= n - fixed_step * (bound - 1) - 1):
            raise ValueError("invalid graph or necessary step domain")
        self.n, self.fixed_step, self.extra_count = n, fixed_step, extra_count
        self.bound, self.maximum, self.degree = bound, maximum, fixed_step + extra_count
        self.steps = tuple(range(fixed_step + 1, maximum + 1))
        self.nonregular, self.fixed_extras = nonregular, fixed_extras
        if fixed_extras is not None and (len(fixed_extras) != n or any(
                len(row) != extra_count or len(set(row)) != extra_count or
                any(type(s) is not int or s not in self.steps for s in row) for row in fixed_extras)):
            raise ValueError("invalid fixed extras")
        self.variables = 0
        self.choices = {(u, s): self.fresh() for u in range(n) for s in self.steps}
        self.counter, self.units, self.counter_groups = [], [], []
        for u in range(n):
            self.count([self.choices[u, s] for s in self.steps], extra_count, exact=True)
        self.row_counter_count = len(self.counter)
        self.incoming_bits = [self.choices[(-s) % n, s] for s in self.steps]
        if nonregular:
            self.count(self.incoming_bits, extra_count + 1, exact=False)
        self.reach = {}
        for root in range(n):
            for k in range(2, bound):
                for v in range(n):
                    offset = (v - root) % n
                    if v != root and not k <= offset <= fixed_step * k:
                        self.reach[root, k, v] = self.fresh()

    def fresh(self):
        self.variables += 1
        return self.variables

    def count(self, bits, required, *, exact):
        if required > len(bits):
            self.units.append(False)
            return
        cap = required + int(exact)
        group = []
        previous = {0: True}
        for i, x in enumerate(bits, 1):
            current = {0: True}
            for j in range(1, min(i, cap) + 1):
                z = self.fresh()
                self.counter.append((z, previous.get(j, False), previous.get(j - 1, False), x))
                group.append((z, i, j))
                current[j] = z
            previous = current
        self.units.append(previous[required])
        if exact:
            self.units.append(neg(previous.get(required + 1, False)))
        self.counter_groups.append((bits, group))

    def state(self, root, k, v):
        if v == root:
            return False
        offset = (v - root) % self.n
        if k == 1:
            if 1 <= offset <= self.fixed_step:
                return True
            return self.choices.get((root, offset), False)
        if k <= offset <= self.fixed_step * k:
            return True
        if k == self.bound:
            return True
        return self.reach[root, k, v]

    def clauses(self):
        for z, a, b, x in self.counter:
            for raw in ((neg(a), z), (neg(b), -x, z), (a, b, -z), (a, x, -z)):
                clause = simplify(raw)
                if clause is not None:
                    yield clause
        for literal in self.units:
            clause = simplify((literal,))
            if clause is not None:
                yield clause
        if self.fixed_extras is not None:
            for u, row in enumerate(self.fixed_extras):
                for s in row:
                    yield (self.choices[u, s],)
        for root in range(self.n):
            for k in range(1, self.bound):
                for u in range(self.n):
                    previous = self.state(root, k, u)
                    if previous is False:
                        continue
                    for s in range(1, self.maximum + 1):
                        current = self.state(root, k + 1, (u + s) % self.n)
                        if current is True:
                            continue
                        condition = True if s <= self.fixed_step else self.choices[u, s]
                        clause = simplify((neg(previous), neg(condition), current))
                        if clause is not None:
                            yield clause

    def metadata(self):
        return {"n": self.n, "degree": self.degree, "fixed_step_interval": [1, self.fixed_step],
                "extra_step_interval": [self.fixed_step + 1, self.maximum], "extra_steps_per_row": self.extra_count,
                "forbidden_cycle_bound": self.bound, "method": "modular_exact_length_reachability",
                "variables": self.variables, "choice_variables": len(self.choices),
                "row_counter_variables": self.row_counter_count,
                "indegree_counter_variables": len(self.counter) - self.row_counter_count,
                "reach_variables": len(self.reach), "all_roots": True,
                "nonregular": self.nonregular, "indegree_witness_vertex": 0 if self.nonregular else None,
                "required_extra_indegree_at_zero": self.extra_count + 1 if self.nonregular else None,
                "fixed_extras": self.fixed_extras}

    def decode(self, output):
        values = {}
        for line in output.splitlines():
            if line.startswith("v "):
                for literal in map(int, line[2:].split()):
                    if literal:
                        if abs(literal) in values and values[abs(literal)] != (literal > 0):
                            raise ValueError("inconsistent SAT model")
                        values[abs(literal)] = literal > 0
        if any(x not in values for x in self.choices.values()):
            raise ValueError("incomplete extra-step assignment")
        extras = [[s for s in self.steps if values[self.choices[u, s]]] for u in range(self.n)]
        if any(len(row) != self.extra_count for row in extras):
            raise ValueError("model violates exact outgoing cardinality")
        if self.fixed_extras is not None and any(set(a) != set(b) for a, b in zip(extras, self.fixed_extras)):
            raise ValueError("model violates fixed extras")
        graph = family_graph(extras, self.fixed_step)
        indegree = [sum(v in row for row in graph) for v in range(self.n)]
        if self.nonregular and indegree[0] <= self.degree:
            raise ValueError("model violates the indegree witness at vertex zero")
        is_ch77 = (self.n, self.degree, self.bound) == (77, 7, 11)
        verified = verify_graph_data({"n": self.n, "r": self.degree, "adjacency": graph}, ch77=is_ch77)
        if (verified.get("algorithms_agree") is not True or
                verified.get("positive_degree_cycle_exists") is not True or
                type(verified.get("bfs_girth")) is not int or verified["bfs_girth"] <= self.bound or
                any(len(row) != self.degree or len(set(row)) != self.degree for row in graph) or
                (is_ch77 and verified.get("is_ch77_counterexample") is not True)):
            raise ValueError("independent verifier rejected the graph")
        return extras, graph, indegree, verified


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver, checker = shutil.which(args.solver), shutil.which(args.checker)
    if solver is None:
        raise ValueError("CaDiCaL unavailable")
    started = time.monotonic()
    fixed, expected, permutation = control_data(args.n, args.control) if args.control else (None, None, None)
    encoding = ModularEncoding(args.n, nonregular=args.nonregular, fixed_extras=fixed)
    result = {"status": "unknown", "scope": "fixed_control" if args.control else
              "all_fixed_steps_1_through_3_plus_four_extras_with_optional_rotated_indegree_witness",
              "control": args.control, "encoding": encoding.metadata(), "unsat_independently_checked": False,
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("four_extension.py", "sat_search.py", "sat_anchor.py", "verify.py")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "proof_wall_seconds": args.proof_seconds}}
    if permutation is not None:
        result["permutation_to_standard"] = permutation
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ch77-four-extension-") as temporary:
        cnf, proof = Path(temporary) / "input.cnf", Path(temporary) / "proof.drat"
        result["clauses"] = write_dimacs(cnf, encoding, [])
        result["cnf_sha256"] = sha256(cnf)
        result["encoding_seconds"] = round(time.monotonic() - started, 6)
        print(json.dumps({"phase": "solver_started", "n": args.n, "variables": encoding.variables,
                          "clauses": result["clauses"], "solver_wall_seconds": args.seconds}), flush=True)
        solve_started = time.monotonic()
        try:
            completed = subprocess.run([solver, "-q", "-t", str(math.ceil(args.seconds)), str(cnf), str(proof)],
                                       text=True, capture_output=True, timeout=args.seconds + 2)
        except subprocess.TimeoutExpired:
            result["stop_reason"] = "external_wall_time_limit"
            result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
        else:
            result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
            result["solver_returncode"] = completed.returncode
            if completed.returncode == 10 and "s SATISFIABLE" in completed.stdout:
                extras, graph, indegree, verified = encoding.decode(completed.stdout)
                if expected is not None and graph != expected:
                    raise ValueError("solver control graph differs from its independently reconstructed permutation")
                result.update({"status": "sat_independently_verified", "selected_extras": extras,
                               "adjacency": graph, "independent_verification": verified,
                               "indegree": indegree, "unequal_indegree": len(set(indegree)) > 1})
            elif completed.returncode == 20 and "s UNSATISFIABLE" in completed.stdout:
                result["status"] = "solver_reported_unsat"
                check_started = time.monotonic()
                if checker:
                    try:
                        checked = subprocess.run([checker, str(cnf), str(proof), "-t", str(math.ceil(args.proof_seconds))],
                                                 text=True, capture_output=True, timeout=args.proof_seconds + 2)
                        result["proof_check"] = {"checker": checker, "returncode": checked.returncode,
                                                 "stdout_tail": checked.stdout[-3000:], "stderr_tail": checked.stderr[-1000:]}
                        if checked.returncode == 0 and "s VERIFIED" in checked.stdout:
                            result["status"] = "unsat_proof_checked"
                            result["unsat_independently_checked"] = True
                    except subprocess.TimeoutExpired:
                        result["proof_check"] = "checker_time_limit"
                else:
                    result["proof_check"] = "checker_unavailable"
                result["checker_seconds"] = round(time.monotonic() - check_started, 6)
                for source, kind, suffix in ((cnf, "cnf", ".cnf.gz"), (proof, "proof", ".drat.gz")):
                    target = output.with_suffix(suffix)
                    compress_file(source, target)
                    result[kind + "_file"] = target.name
                    result[kind + "_sha256"] = sha256(source)
                    result[kind + "_archive_sha256"] = sha256(target)
            elif completed.returncode == 0:
                result["stop_reason"] = "solver_limit"
            else:
                raise RuntimeError(f"solver failed ({completed.returncode}): {completed.stderr[-1000:]}")
    result["elapsed_seconds"] = round(time.monotonic() - started, 6)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in
                      {"selected_extras", "adjacency", "independent_verification", "indegree",
                       "permutation_to_standard", "proof_check", "encoding"}}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, choices=(77, 78), default=77)
    parser.add_argument("--control", choices=("baseline", "p3"))
    parser.add_argument("--nonregular", action="store_true")
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--proof-seconds", type=float, default=120)
    parser.add_argument("--solver", default="cadical")
    parser.add_argument("--checker", default="/Users/Reiko/.local/bin/drat-trim")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.seconds <= 0 or args.proof_seconds <= 0:
        parser.error("time limits must be positive")
    run(args)


if __name__ == "__main__":
    main()
