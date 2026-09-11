"""Exact two-extra-step SAT after an explicit analytic step-domain bound."""

from __future__ import annotations

import argparse
from itertools import combinations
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


def family_graph(pairs, fixed_step=5):
    n = len(pairs)
    return [[(u + s) % n for s in range(1, fixed_step + 1)] + [(u + s) % n for s in pair]
            for u, pair in enumerate(pairs)]


def reachable_deficit(pairs, fixed_step, bound, maximum):
    n = len(pairs)
    target = maximum * bound - n
    reached = {}
    for root in range(n):
        previous = {0}
        reached[root, 0] = previous
        for k in range(bound):
            current = set()
            for t in previous:
                tail = (root + maximum * k - t) % n
                for s in list(range(1, fixed_step + 1)) + list(pairs[tail]):
                    following = t + maximum - s
                    if following <= target:
                        current.add(following)
            reached[root, k + 1] = current
            previous = current
    return reached


class TwoEncoding:
    def __init__(self, n=77, fixed_step=5, bound=11, maximum=None, *, nonbaseline=False, fixed_pairs=None):
        if maximum is None:
            if (n, fixed_step, bound) not in ((77, 5, 11), (78, 5, 11)):
                raise ValueError("generic instance requires explicit maximum")
            maximum = 8 if n == 77 else 9
        if not (1 <= fixed_step < maximum < n and maximum >= fixed_step + 2 and
                maximum <= 2 * fixed_step and 2 <= bound < n and n <= bound * maximum < 2 * n):
            raise ValueError("parameters do not satisfy the proved one-wrap/splitting regime")
        self.n, self.fixed_step, self.bound, self.maximum = n, fixed_step, bound, maximum
        self.degree = fixed_step + 2
        self.target = bound * maximum - n
        self.steps = tuple(range(fixed_step + 1, maximum + 1))
        self.nonbaseline, self.fixed_pairs = nonbaseline, fixed_pairs
        if fixed_pairs is not None and (len(fixed_pairs) != n or any(
                len(pair) != 2 or len(set(pair)) != 2 or
                any(type(s) is not int or s not in self.steps for s in pair) for pair in fixed_pairs)):
            raise ValueError("invalid fixed extra-step pairs")
        self.variables = 0
        self.choices = {}
        for u in range(n):
            for s in self.steps:
                self.variables += 1
                self.choices[u, s] = self.variables
        self.reach = {}
        for root in range(n):
            for k in range(1, bound):
                for t in range(min(self.target, (maximum - 1) * k) + 1):
                    self.variables += 1
                    self.reach[root, k, t] = self.variables

    def state(self, root, k, t):
        if k == 0:
            return t == 0
        if k == self.bound:
            return t != self.target
        return self.reach.get((root, k, t), False)

    def clauses(self):
        for u in range(self.n):
            bits = [self.choices[u, s] for s in self.steps]
            # At least two: no len(bits)-1 simultaneous zero bits.
            yield from combinations(bits, len(bits) - 1)
            # At most two: no three simultaneous one bits.
            for triple in combinations(bits, 3):
                yield tuple(-x for x in triple)
        if self.nonbaseline:
            yield tuple(x for (u, s), x in self.choices.items() if s > self.fixed_step + 2)
        if self.fixed_pairs is not None:
            for u, pair in enumerate(self.fixed_pairs):
                for s in pair:
                    yield (self.choices[u, s],)
        for root in range(self.n):
            for k in range(self.bound):
                for t in range(min(self.target, (self.maximum - 1) * k) + 1):
                    previous = self.state(root, k, t)
                    tail = (root + self.maximum * k - t) % self.n
                    for step in range(1, self.maximum + 1):
                        following = t + self.maximum - step
                        if following > self.target:
                            continue
                        current = self.state(root, k + 1, following)
                        condition = True if step <= self.fixed_step else self.choices[tail, step]
                        clause = simplify((neg(previous), neg(condition), current))
                        if clause is not None:
                            yield clause

    def metadata(self):
        return {"n": self.n, "degree": self.degree, "fixed_step_interval": [1, self.fixed_step],
                "extra_step_interval": [self.fixed_step + 1, self.maximum], "extra_steps_per_row": 2,
                "forbidden_cycle_bound": self.bound, "target_deficit": self.target,
                "variables": self.variables, "choice_variables": len(self.choices),
                "reach_variables": len(self.reach), "all_roots": True,
                "nonbaseline": self.nonbaseline, "fixed_pairs": self.fixed_pairs}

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
        pairs = [[s for s in self.steps if values[self.choices[u, s]]] for u in range(self.n)]
        if any(len(pair) != 2 for pair in pairs):
            raise ValueError("model violates exact-two row cardinality")
        if self.nonbaseline and all(pair == [self.fixed_step + 1, self.fixed_step + 2] for pair in pairs):
            raise ValueError("model violates nonbaseline requirement")
        if self.fixed_pairs is not None and any(set(a) != set(b) for a, b in zip(pairs, self.fixed_pairs)):
            raise ValueError("model violates fixed pairs")
        graph = family_graph(pairs, self.fixed_step)
        is_ch77 = (self.n, self.degree, self.bound) == (77, 7, 11)
        verified = verify_graph_data({"n": self.n, "r": self.degree, "adjacency": graph}, ch77=is_ch77)
        if (verified.get("algorithms_agree") is not True or
                verified.get("positive_degree_cycle_exists") is not True or
                type(verified.get("bfs_girth")) is not int or verified["bfs_girth"] <= self.bound or
                any(len(row) != self.degree or len(set(row)) != self.degree for row in graph) or
                (is_ch77 and verified.get("is_ch77_counterexample") is not True)):
            raise ValueError("independent verifier rejected the decoded graph")
        return pairs, graph, verified


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver, checker = shutil.which(args.solver), shutil.which(args.checker)
    if solver is None:
        raise ValueError("CaDiCaL unavailable")
    started = time.monotonic()
    encoding = TwoEncoding(args.n, nonbaseline=args.nonbaseline,
                           fixed_pairs=[[6, 7] for _ in range(args.n)] if args.control else None)
    result = {"status": "unknown", "scope": "fixed_steps_1_through_5_plus_two_distinct_bounded_extras_per_row",
              "encoding": encoding.metadata(), "unsat_independently_checked": False,
              "full_family_coverage_dependency": "analytic maximum-extra bound in two_extension_structure.md",
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("two_extension.py", "two_extension_structure.md", "sat_search.py", "sat_anchor.py", "verify.py")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "proof_wall_seconds": args.proof_seconds}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ch77-two-extension-") as temporary:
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
                pairs, graph, verified = encoding.decode(completed.stdout)
                indegree = [sum(v in row for row in graph) for v in range(args.n)]
                result.update({"status": "sat_independently_verified", "selected_pair": pairs,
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
                      {"selected_pair", "adjacency", "independent_verification", "indegree", "proof_check"}}, indent=2))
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
