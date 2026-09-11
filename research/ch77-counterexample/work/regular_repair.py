"""Bounded simultaneous row repair of a fixed circulant with unequal indegree."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from sat_anchor import AnchorEncoding, anchored_circulant, check_witness, compress_file
from sat_search import neg, parse_model, sha256, simplify, write_dimacs


class RegularRepairEncoding(AnchorEncoding):
    def __init__(self, n, degree, cycle_length, fixed_rows=None, *, require_nonregular=True):
        super().__init__(n, degree, cycle_length, fixed_rows)
        if degree < 1:
            raise ValueError("positive outdegree required")
        self.require_nonregular = require_nonregular
        self.nonregular_witness = []
        self.indegree_counter_count = 0
        if require_nonregular:
            for v in range(n):
                known = sum(v in row for row in self.fixed_rows.values())
                bits = [self.edges[u, v] for u in range(n) if u != v and u not in self.fixed_rows]
                required = degree + 1 - known
                before = len(self.counter)
                self.nonregular_witness.append(self.threshold(bits, required))
                self.indegree_counter_count += len(self.counter) - before

    def threshold(self, bits, required):
        """Exact threshold, sharing the base encoder's verified recurrence."""
        if required <= 0:
            return True
        if required > len(bits):
            return False
        previous = {0: True}
        for i, bit in enumerate(bits, 1):
            current = {0: True}
            for j in range(1, min(i, required) + 1):
                z = self.fresh()
                self.counter.append((z, previous.get(j, False), previous.get(j - 1, False), bit))
                current[j] = z
            previous = current
        return previous[required]

    def clauses(self):
        yield from super().clauses()
        if self.require_nonregular:
            clause = simplify(tuple(self.nonregular_witness))
            if clause is not None:
                yield clause

    def metadata(self):
        result = super().metadata()
        result.update({"method": "anchored_simultaneous_circulant_row_repair",
                       "require_nonconstant_indegree": self.require_nonregular,
                       "indegree_witness": "exists v: indegree(v)>=degree+1" if self.require_nonregular else None,
                       "indegree_counter_variables": self.indegree_counter_count})
        return result

    def check(self, graph):
        if any(set(graph[u]) != set(row) for u, row in self.fixed_rows.items()):
            raise ValueError("model violates a fixed outgoing row")
        verified = check_witness(graph, self)
        indegree = [sum(v in row for row in graph) for v in range(self.n)]
        if self.require_nonregular and max(indegree) <= self.degree:
            raise ValueError("model violates existential unequal-indegree requirement")
        if verified["bfs_girth"] != self.cycle_length:
            raise ValueError("girth differs from the prescribed cycle length")
        return verified, indegree


def repair_family(n=78, degree=7, cycle_length=12, free_rows=14, *, control=False):
    if not 0 <= free_rows <= n:
        raise ValueError("free row count outside 0..n")
    baseline, original_labels = anchored_circulant(n, degree, cycle_length)
    free_original = set() if control else set(range(n - free_rows, n))
    fixed = {u: row for u, row in enumerate(baseline) if original_labels[u] not in free_original}
    encoding = RegularRepairEncoding(n, degree, cycle_length, fixed, require_nonregular=not control)
    return encoding, baseline, original_labels, sorted(free_original)


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver, checker = shutil.which(args.solver), shutil.which(args.checker)
    if solver is None:
        raise ValueError("CaDiCaL executable unavailable")
    started = time.monotonic()
    encoding, baseline, labels, free = repair_family(args.n, args.degree, args.girth, args.free_rows,
                                                    control=args.control)
    result = {"status": "unknown", "scope": "fixed_baseline_control" if args.control else
              "fixed_original_rows_outside_final_block_and_prescribed_baseline_shortest_cycle",
              "encoding": encoding.metadata(), "new_to_original_label": labels,
              "free_original_rows": free, "preserved_cycle_original_labels": labels[:args.girth],
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("regular_repair.py", "sat_anchor.py", "sat_search.py", "verify.py")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "proof_wall_seconds": args.proof_seconds},
              "unsat_independently_checked": False}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ch77-regular-repair-") as temporary:
        cnf, proof = Path(temporary) / "input.cnf", Path(temporary) / "proof.drat"
        result["clauses"] = write_dimacs(cnf, encoding, [])
        result["cnf_sha256"] = sha256(cnf)
        result["encoding_seconds"] = round(time.monotonic() - started, 6)
        command = [solver, "-q", "-t", str(math.ceil(args.seconds)), str(cnf), str(proof)]
        print(json.dumps({"phase": "solver_started", "variables": encoding.variables,
                          "clauses": result["clauses"], "free_original_rows": free,
                          "solver_wall_seconds": args.seconds}), flush=True)
        solve_started = time.monotonic()
        try:
            completed = subprocess.run(command, text=True, capture_output=True, timeout=args.seconds + 2)
        except subprocess.TimeoutExpired:
            result["stop_reason"] = "external_wall_time_limit"
            result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
        else:
            result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
            result["solver_returncode"] = completed.returncode
            if completed.returncode == 10 and "s SATISFIABLE" in completed.stdout:
                graph = parse_model(completed.stdout, encoding)
                verified, indegree = encoding.check(graph)
                result.update({"status": "sat_independently_verified", "adjacency": graph,
                               "indegree": indegree, "independent_verification": verified,
                               "changed_original_rows": [labels[u] for u in range(args.n)
                                                         if set(graph[u]) != set(baseline[u])],
                               "is_nonregular": len(set(indegree)) > 1})
            elif completed.returncode == 20 and "s UNSATISFIABLE" in completed.stdout:
                result["status"] = "solver_reported_unsat"
                check_started = time.monotonic()
                if checker:
                    try:
                        checked = subprocess.run([checker, str(cnf), str(proof), "-t", str(math.ceil(args.proof_seconds))],
                                                 text=True, capture_output=True, timeout=args.proof_seconds + 2)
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
                      {"adjacency", "indegree", "independent_verification", "new_to_original_label", "proof_check"}}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=78)
    parser.add_argument("--degree", type=int, default=7)
    parser.add_argument("--girth", type=int, default=12)
    parser.add_argument("--free-rows", type=int, default=14)
    parser.add_argument("--control", action="store_true")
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
