"""Exact bounded SAT for a fixed forward interval plus one outgoing choice."""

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


def family_graph(selected, fixed_step=6):
    n = len(selected)
    return [[(u + s) % n for s in range(1, fixed_step + 1)] + [(u + selected[u]) % n]
            for u in range(n)]


def lifted_reach(selected, fixed_step, bound, cap):
    """Actual lifted walks, including closed walks and their continuations."""
    n = len(selected)
    result = {}
    for root in range(n):
        previous = {0}
        result[root, 0] = previous
        for k in range(bound):
            current = set()
            for p in previous:
                tail = (root + p) % n
                for step in list(range(1, fixed_step + 1)) + [selected[tail]]:
                    if p + step <= cap:
                        current.add(p + step)
            result[root, k + 1] = current
            previous = current
    return result


class LiftedEncoding:
    def __init__(self, n=77, fixed_step=6, bound=11, *, nonbaseline=False, fixed_choices=None):
        if n < 3 or fixed_step < 1 or bound < 2 or fixed_step >= n - 1:
            raise ValueError("invalid graph or cycle parameter")
        self.n, self.fixed_step, self.bound = n, fixed_step, bound
        self.degree = fixed_step + 1
        # Larger steps return using at most bound-1 fixed arcs.
        self.maximum = n - fixed_step * (bound - 1) - 1
        if self.maximum < self.degree:
            raise ValueError("necessary forward-step domain is empty")
        self.steps = tuple(range(self.degree, self.maximum + 1))
        self.cap = self.maximum * bound // n * n
        self.terminals = tuple(range(n, self.cap + 1, n))
        self.nonbaseline, self.fixed_choices = nonbaseline, fixed_choices
        if fixed_choices is not None and (len(fixed_choices) != n or
                any(type(s) is not int or s not in self.steps for s in fixed_choices)):
            raise ValueError("invalid fixed choice vector")
        self.variables = 0
        self.choices = {}
        for u in range(n):
            for s in self.steps:
                self.variables += 1
                self.choices[u, s] = self.variables
        self.reach = {}
        for root in range(n):
            for k in range(1, bound):
                for p in range(k, min(self.cap, self.maximum * k) + 1):
                    if p not in self.terminals and p > self.fixed_step * k:
                        self.variables += 1
                        self.reach[root, k, p] = self.variables

    def state(self, root, k, p):
        if k == 0:
            return p == 0
        if p in self.terminals:
            return False
        if k <= p <= self.fixed_step * k:
            return True
        if k == self.bound:
            return True
        return self.reach.get((root, k, p), False)

    def clauses(self):
        for u in range(self.n):
            bits = [self.choices[u, s] for s in self.steps]
            yield tuple(bits)
            for a, b in combinations(bits, 2):
                yield (-a, -b)
        if self.nonbaseline:
            yield tuple(x for (u, s), x in self.choices.items() if s != self.degree)
        if self.fixed_choices is not None:
            for u, s in enumerate(self.fixed_choices):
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
                "choice_step_interval": [self.degree, self.maximum], "forbidden_cycle_bound": self.bound,
                "lift_cap": self.cap, "forbidden_lift": list(self.terminals),
                "variables": self.variables, "choice_variables": len(self.choices),
                "reach_variables": len(self.reach), "all_roots": True,
                "nonbaseline": self.nonbaseline, "fixed_choices": self.fixed_choices}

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
            raise ValueError("incomplete choice assignment")
        selected = []
        for u in range(self.n):
            row = [s for s in self.steps if values[self.choices[u, s]]]
            if len(row) != 1:
                raise ValueError("model violates one-hot choice")
            selected.append(row[0])
        if self.nonbaseline and all(s == self.degree for s in selected):
            raise ValueError("model violates nonbaseline requirement")
        if self.fixed_choices is not None and selected != self.fixed_choices:
            raise ValueError("model violates fixed choices")
        graph = family_graph(selected, self.fixed_step)
        is_ch77 = (self.n, self.degree, self.bound) == (77, 7, 11)
        verified = verify_graph_data({"n": self.n, "r": self.degree, "adjacency": graph}, ch77=is_ch77)
        if (verified.get("algorithms_agree") is not True or
                verified.get("positive_degree_cycle_exists") is not True or
                type(verified.get("bfs_girth")) is not int or verified["bfs_girth"] <= self.bound or
                any(len(row) != self.degree or len(set(row)) != self.degree for row in graph) or
                (is_ch77 and verified.get("is_ch77_counterexample") is not True)):
            raise ValueError("independent verifier rejected the decoded graph")
        return selected, graph, verified


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver, checker = shutil.which(args.solver), shutil.which(args.checker)
    if solver is None:
        raise ValueError("CaDiCaL unavailable")
    started = time.monotonic()
    encoding = LiftedEncoding(args.n, nonbaseline=args.nonbaseline,
                              fixed_choices=[7] * args.n if args.control else None)
    result = {"status": "unknown", "scope": "fixed_steps_1_through_6_plus_one_forward_choice_per_row",
              "encoding": encoding.metadata(), "unsat_independently_checked": False,
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("step_extension.py", "sat_search.py", "sat_anchor.py", "verify.py")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "proof_wall_seconds": args.proof_seconds}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ch77-step-extension-") as temporary:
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
                selected, graph, verified = encoding.decode(completed.stdout)
                indegree = [sum(v in row for row in graph) for v in range(args.n)]
                result.update({"status": "sat_independently_verified", "selected_step": selected,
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
                      {"selected_step", "adjacency", "independent_verification", "indegree", "proof_check"}}, indent=2))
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
