"""Exact lifted-walk SAT for a fixed interval and three distinct extra arcs."""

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
from step_extension import LiftedEncoding
from verify import verify_graph_data


def family_graph(extras, fixed_step=4):
    n = len(extras)
    return [[(u + s) % n for s in range(1, fixed_step + 1)] + [(u + s) % n for s in row]
            for u, row in enumerate(extras)]


def lifted_reach(extras, fixed_step, bound, cap):
    reached = {}
    n = len(extras)
    for root in range(n):
        previous = {0}
        reached[root, 0] = previous
        for k in range(bound):
            current = set()
            for p in previous:
                tail = (root + p) % n
                for s in list(range(1, fixed_step + 1)) + list(extras[tail]):
                    if p + s <= cap:
                        current.add(p + s)
            reached[root, k + 1] = current
            previous = current
    return reached


class ThreeEncoding:
    def __init__(self, n=77, fixed_step=4, extra_count=3, bound=11, maximum=None, *,
                 nonbaseline=False, fixed_extras=None):
        if maximum is None:
            if (n, fixed_step, extra_count, bound) not in ((77, 4, 3, 11), (78, 4, 3, 11)):
                raise ValueError("generic instance requires an explicit maximum")
            maximum = 18 if n == 77 else 22
        if not (n >= 3 and fixed_step >= 1 and bound >= 2 and extra_count >= 1 and
                fixed_step + extra_count <= maximum <= n - fixed_step * (bound - 1) - 1):
            raise ValueError("invalid step domain or graph parameter")
        self.n, self.fixed_step, self.extra_count = n, fixed_step, extra_count
        self.bound, self.maximum, self.degree = bound, maximum, fixed_step + extra_count
        self.steps = tuple(range(fixed_step + 1, maximum + 1))
        self.cap = maximum * bound // n * n
        self.terminals = tuple(range(n, self.cap + 1, n))
        self.nonbaseline, self.fixed_extras = nonbaseline, fixed_extras
        if fixed_extras is not None and (len(fixed_extras) != n or any(
                len(row) != extra_count or len(set(row)) != extra_count or
                any(type(s) is not int or s not in self.steps for s in row) for row in fixed_extras)):
            raise ValueError("invalid fixed extras")
        self.variables = 0
        self.choices = {}
        for u in range(n):
            for s in self.steps:
                self.choices[u, s] = self.fresh()
        self.counter, self.units = [], []
        for u in range(n):
            previous = {0: True}
            for i, s in enumerate(self.steps, 1):
                current = {0: True}
                for j in range(1, min(i, extra_count + 1) + 1):
                    z = self.fresh()
                    self.counter.append((z, previous.get(j, False), previous.get(j - 1, False), self.choices[u, s]))
                    current[j] = z
                previous = current
            self.units.extend([previous[extra_count], neg(previous.get(extra_count + 1, False))])
        self.reach = {}
        for root in range(n):
            for k in range(1, bound):
                for p in range(k, min(self.cap, maximum * k) + 1):
                    if p not in self.terminals and p > fixed_step * k:
                        self.reach[root, k, p] = self.fresh()

    def fresh(self):
        self.variables += 1
        return self.variables

    # The same audited constant/terminal treatment applies for any wrap count.
    state = LiftedEncoding.state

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
        if self.nonbaseline:
            yield tuple(x for (u, s), x in self.choices.items() if s > self.degree)
        if self.fixed_extras is not None:
            for u, row in enumerate(self.fixed_extras):
                for s in row:
                    yield (self.choices[u, s],)
        for root in range(self.n):
            for k in range(self.bound):
                for p in range(k, min(self.cap, self.maximum * k) + 1):
                    previous = self.state(root, k, p)
                    if previous is False:
                        continue
                    tail = (root + p) % self.n
                    for step in range(1, self.maximum + 1):
                        if p + step > self.cap:
                            continue
                        current = self.state(root, k + 1, p + step)
                        condition = True if step <= self.fixed_step else self.choices[tail, step]
                        clause = simplify((neg(previous), neg(condition), current))
                        if clause is not None:
                            yield clause

    def metadata(self):
        return {"n": self.n, "degree": self.degree, "fixed_step_interval": [1, self.fixed_step],
                "extra_step_interval": [self.fixed_step + 1, self.maximum], "extra_steps_per_row": self.extra_count,
                "forbidden_cycle_bound": self.bound, "lift_cap": self.cap, "forbidden_lift": list(self.terminals),
                "variables": self.variables, "choice_variables": len(self.choices),
                "counter_variables": len(self.counter), "reach_variables": len(self.reach), "all_roots": True,
                "nonbaseline": self.nonbaseline, "fixed_extras": self.fixed_extras}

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
            raise ValueError("model violates exact row cardinality")
        baseline = list(range(self.fixed_step + 1, self.degree + 1))
        if self.nonbaseline and all(row == baseline for row in extras):
            raise ValueError("model violates nonbaseline requirement")
        if self.fixed_extras is not None and any(set(a) != set(b) for a, b in zip(extras, self.fixed_extras)):
            raise ValueError("model violates fixed extras")
        graph = family_graph(extras, self.fixed_step)
        is_ch77 = (self.n, self.degree, self.bound) == (77, 7, 11)
        verified = verify_graph_data({"n": self.n, "r": self.degree, "adjacency": graph}, ch77=is_ch77)
        if (verified.get("algorithms_agree") is not True or
                verified.get("positive_degree_cycle_exists") is not True or
                type(verified.get("bfs_girth")) is not int or verified["bfs_girth"] <= self.bound or
                any(len(row) != self.degree or len(set(row)) != self.degree for row in graph) or
                (is_ch77 and verified.get("is_ch77_counterexample") is not True)):
            raise ValueError("independent verifier rejected the graph")
        return extras, graph, verified


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver, checker = shutil.which(args.solver), shutil.which(args.checker)
    if solver is None:
        raise ValueError("CaDiCaL unavailable")
    started = time.monotonic()
    encoding = ThreeEncoding(args.n, nonbaseline=args.nonbaseline,
                             fixed_extras=[[5, 6, 7] for _ in range(args.n)] if args.control else None)
    result = {"status": "unknown", "scope": "fixed_steps_1_through_4_plus_three_distinct_bounded_extras_per_row",
              "encoding": encoding.metadata(), "unsat_independently_checked": False,
              "full_family_coverage_dependency": "analytic maximum-extra bound in three_extension_structure.md",
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("three_extension.py", "three_extension_structure.md", "step_extension.py",
                                 "sat_search.py", "sat_anchor.py", "verify.py")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "proof_wall_seconds": args.proof_seconds}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ch77-three-extension-") as temporary:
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
                extras, graph, verified = encoding.decode(completed.stdout)
                indegree = [sum(v in row for row in graph) for v in range(args.n)]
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
                      {"selected_extras", "adjacency", "independent_verification", "indegree", "proof_check"}}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, choices=(77, 78), default=77)
    parser.add_argument("--control", action="store_true")
    parser.add_argument("--nonbaseline", action="store_true")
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
