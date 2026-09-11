"""Modular four-extra search with reviewed incoming capacity obstructions."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from four_extension import ModularEncoding, control_data
from four_extension_structure import obstruction_formula
from sat_anchor import compress_file
from sat_search import sha256, write_dimacs


class IncomingEncoding(ModularEncoding):
    """Add only the complete minimal incoming pair/triple capacity clauses."""

    def __init__(self, n=77, *, nonregular=False, fixed_extras=None):
        if n not in (77, 78):
            raise ValueError("incoming obstruction theorem requires order 77 or 78")
        if nonregular and n != 78:
            raise ValueError("the nonregular search target is restricted to order 78")
        super().__init__(n, nonregular=nonregular, fixed_extras=fixed_extras)
        self.incoming_pairs, self.incoming_triples = obstruction_formula(n)

    def incoming_clauses(self):
        for v in range(self.n):
            for pattern in (*self.incoming_pairs, *self.incoming_triples):
                yield tuple(-self.choices[(v - s) % self.n, s] for s in pattern)

    def clauses(self):
        yield from super().clauses()
        yield from self.incoming_clauses()

    def metadata(self):
        result = super().metadata()
        result.update({
            "method": "modular_exact_length_reachability_with_incoming_capacity_clauses",
            "incoming_pairs_per_head": len(self.incoming_pairs),
            "incoming_triples_per_head": len(self.incoming_triples),
            "incoming_capacity_clauses": self.n * (len(self.incoming_pairs) + len(self.incoming_triples)),
            "incoming_capacity_auxiliary_variables": 0,
            "additional_structural_constraints": "only_minimal_incoming_pairs_and_triples",
            "incoming_capacity_theorem": "four_extension_structure.md",
        })
        return result


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver, checker = shutil.which(args.solver), shutil.which(args.checker)
    if solver is None:
        raise ValueError("CaDiCaL unavailable")
    started = time.monotonic()
    fixed, expected, permutation = control_data(args.n, args.control) if args.control else (None, None, None)
    encoding = IncomingEncoding(args.n, nonregular=args.nonregular, fixed_extras=fixed)
    result = {"status": "unknown", "scope": "fixed_control" if args.control else
              "all_fixed_steps_1_through_3_plus_four_extras_with_optional_rotated_indegree_witness",
              "control": args.control, "encoding": encoding.metadata(), "unsat_independently_checked": False,
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("four_extension_incoming.py", "four_extension.py", "four_extension_structure.py",
                                 "four_extension_structure.md", "sat_search.py", "sat_anchor.py", "verify.py")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "proof_wall_seconds": args.proof_seconds}}
    if permutation is not None:
        result["permutation_to_standard"] = permutation
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ch77-four-extension-incoming-") as temporary:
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
