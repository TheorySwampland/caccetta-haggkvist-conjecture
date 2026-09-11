"""Compact exact SAT for the nonempty 7-or-8 step family on 78 vertices."""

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


def family_graph(bits, degree=7):
    n = len(bits)
    if any(type(x) is not int or x not in (0, 1) for x in bits):
        raise ValueError("bits must be exact integers zero or one")
    return [[(u + s) % n for s in range(1, degree)] + [(u + degree + bits[u]) % n]
            for u in range(n)]


def reachable_deficit(bits, degree=7, bound=11):
    """Actual reachable states, independently of CNF auxiliary assignments."""
    n, maximum = len(bits), degree + 1
    target = maximum * bound - n
    result = {}
    for root in range(n):
        previous = {0}
        result[root, 0] = previous
        for k in range(bound):
            current = set()
            for deficit in previous:
                tail = (root + maximum * k - deficit) % n
                steps = list(range(1, degree)) + [degree + bits[tail]]
                for step in steps:
                    following = deficit + maximum - step
                    if following <= target:
                        current.add(following)
            result[root, k + 1] = current
            previous = current
    return result


class DeficitEncoding:
    def __init__(self, degree=7, bound=11, *, nonempty=True, rotate=True, fixed_bits=None):
        # This guard proves that only lengths bound-1 and bound can be short.
        # A bound-1 cycle contains a degree+1 arc, split as 2+(degree-1).
        if degree < 3 or bound < 2 or bound >= 2 * degree + 3:
            raise ValueError("require degree>=3 and 2<=bound<2*degree+3")
        self.degree, self.bound = degree, bound
        self.n = degree * bound + 1
        self.maximum = degree + 1
        self.target = self.maximum * bound - self.n
        self.nonempty, self.rotate = nonempty, rotate
        if rotate and not nonempty:
            raise ValueError("rotation normalization requires nonempty family")
        if fixed_bits is not None and (len(fixed_bits) != self.n or
                any(type(x) is not int or x not in (0, 1) for x in fixed_bits)):
            raise ValueError("invalid fixed choice bits")
        self.fixed_bits = fixed_bits
        self.choices = {u: u + 1 for u in range(self.n)}
        self.variables = self.n
        self.reach = {}
        for root in range(self.n):
            for k in range(1, bound):
                for t in range(min(self.target, degree * k) + 1):
                    self.variables += 1
                    self.reach[root, k, t] = self.variables

    def state(self, root, k, t):
        if k == 0:
            return t == 0
        if k == self.bound:
            return t != self.target
        return self.reach.get((root, k, t), False)

    def clauses(self):
        if self.nonempty:
            yield (self.choices[0],) if self.rotate else tuple(self.choices.values())
        if self.fixed_bits is not None:
            for u, bit in enumerate(self.fixed_bits):
                yield (self.choices[u] if bit else -self.choices[u],)
        for root in range(self.n):
            for k in range(self.bound):
                for t in range(min(self.target, self.degree * k) + 1):
                    previous = self.state(root, k, t)
                    tail = (root + self.maximum * k - t) % self.n
                    for step in range(1, self.maximum + 1):
                        following = t + self.maximum - step
                        if following > self.target:
                            continue
                        current = self.state(root, k + 1, following)
                        condition = (self.choices[tail] if step == self.maximum else
                                     -self.choices[tail] if step == self.degree else True)
                        clause = simplify((neg(previous), neg(condition), current))
                        if clause is not None:
                            yield clause

    def metadata(self):
        return {"n": self.n, "degree": self.degree, "forbidden_cycle_bound": self.bound,
                "maximum_step": self.maximum, "target_deficit": self.target,
                "variables": self.variables, "choice_variables": self.n,
                "reach_variables": len(self.reach), "all_roots": True,
                "nonempty": self.nonempty, "rotation_F0": self.rotate,
                "fixed_bits": self.fixed_bits}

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
        bits = [int(values[self.choices[u]]) for u in range(self.n)]
        if self.nonempty and not any(bits) or self.rotate and not bits[0]:
            raise ValueError("model violates nonempty/rotation constraint")
        if self.fixed_bits is not None and bits != self.fixed_bits:
            raise ValueError("model violates fixed bits")
        graph = family_graph(bits, self.degree)
        verified = verify_graph_data({"n": self.n, "r": self.degree, "adjacency": graph}, ch77=False)
        if (verified.get("algorithms_agree") is not True or
                verified.get("positive_degree_cycle_exists") is not True or
                type(verified.get("bfs_girth")) is not int or verified["bfs_girth"] <= self.bound or
                any(len(row) != self.degree or len(set(row)) != self.degree for row in graph)):
            raise ValueError("independent verifier rejected the decoded step family")
        return bits, graph, verified


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver, checker = shutil.which(args.solver), shutil.which(args.checker)
    if solver is None:
        raise ValueError("CaDiCaL unavailable")
    started = time.monotonic()
    encoding = DeficitEncoding()
    result = {"status": "unknown", "scope": "all_nonempty_binary_7_or_8_step_assignments_up_to_rotation",
              "encoding": encoding.metadata(), "unsat_independently_checked": False,
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("step_deficit.py", "sat_search.py", "sat_anchor.py", "verify.py")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "proof_wall_seconds": args.proof_seconds}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ch77-step-deficit-") as temporary:
        cnf, proof = Path(temporary) / "input.cnf", Path(temporary) / "proof.drat"
        result["clauses"] = write_dimacs(cnf, encoding, [])
        result["cnf_sha256"] = sha256(cnf)
        result["encoding_seconds"] = round(time.monotonic() - started, 6)
        print(json.dumps({"phase": "solver_started", "variables": encoding.variables,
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
                bits, graph, verified = encoding.decode(completed.stdout)
                result.update({"status": "sat_independently_verified", "choice_bits": bits,
                               "adjacency": graph, "independent_verification": verified})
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
                      {"choice_bits", "adjacency", "independent_verification", "proof_check"}}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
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
