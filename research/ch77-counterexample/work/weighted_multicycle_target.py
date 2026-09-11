"""Exactly one authorized 30-second all-free two-cycle target SAT call."""

from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from sat_anchor import compress_file
from sat_search import sha256, write_dimacs
from verify_weighted import write_verified_graph
from weighted_multicycle import MulticycleEncoding
from weighted_multicycle_accept import accept_model


def run():
    root = Path(__file__).parent
    output = Path(__file__).with_suffix(".json")
    if output.exists():
        raise ValueError("this one-run record already exists; no automatic rerun is authorized")
    started = time.monotonic()
    solver = shutil.which("cadical")
    if solver is None:
        raise ValueError("CaDiCaL is unavailable")
    encoding = MulticycleEncoding(2, 7, 77)
    result = {"status": "unknown", "n": 24, "r": 7, "target_n": 77, "girth": 12,
              "encoding": encoding.metadata(), "forced_cycles": encoding.forced_cycles,
              "scope": "All positive-weight order24 bases with two vertex-disjoint directed12cycles; all cross arcs and weights free.",
              "solver_calls": 1, "restart_authorized": False,
              "limit": {"solver_wall_seconds": 30, "external_wall_seconds": 32, "cpu_process_count": 1},
              "started_utc": datetime.now(timezone.utc).isoformat(),
              "solver": solver, "solver_sha256": sha256(Path(solver)),
              "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "seed": 240712, "unsat_independently_checked": False,
              "source_sha256": {name: sha256(root / name) for name in
                                ("weighted_multicycle_target.py", "weighted_multicycle.py",
                                 "weighted_multicycle_accept.py", "sat_weighted.py", "sat_anchor.py",
                                 "sat_search.py", "verify.py", "verify_weighted.py")}}
    with tempfile.TemporaryDirectory(prefix="ch77-weighted-multicycle-") as directory:
        cnf = Path(directory) / "target.cnf"
        proof = Path(directory) / "target.drat"
        result["clauses"] = write_dimacs(cnf, encoding, [])
        result["cnf_sha256"] = sha256(cnf)
        assert result["clauses"] == 172602 and encoding.variables == 41277
        target_cnf = output.with_suffix(".cnf.gz")
        compress_file(cnf, target_cnf)
        result["cnf_file"] = target_cnf.name
        result["compressed_cnf_sha256"] = sha256(target_cnf)
        result["encoding_seconds"] = round(time.monotonic() - started, 6)
        command = [solver, "--seed=240712", "-t", "30", str(cnf), str(proof)]
        result["command"] = command
        output.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({"phase": "solver_started", "solver": solver, "seed": 240712,
                          "variables": encoding.variables, "clauses": result["clauses"],
                          "seconds": 30, "cnf_sha256": result["cnf_sha256"]}), flush=True)
        solve_started = time.monotonic()
        try:
            completed = subprocess.run(command, capture_output=True, text=True, timeout=32)
            stdout, stderr = completed.stdout, completed.stderr
            result["solver_returncode"] = completed.returncode
        except subprocess.TimeoutExpired as error:
            stdout = error.stdout or ""
            stderr = error.stderr or ""
            if isinstance(stdout, bytes):
                stdout = stdout.decode("utf-8", errors="replace")
            if isinstance(stderr, bytes):
                stderr = stderr.decode("utf-8", errors="replace")
            result["solver_returncode"] = None
            result["stop_reason"] = "external_wall_limit"
        result["solver_wall_seconds"] = round(time.monotonic() - solve_started, 6)
        for label, data in (("stdout", stdout), ("stderr", stderr)):
            path = output.with_suffix("." + label + ".log")
            path.write_text(data)
            result[label + "_file"] = path.name
            result[label + "_sha256"] = sha256(path)
        if proof.exists():
            compressed_proof = output.with_suffix(".drat.gz")
            compress_file(proof, compressed_proof)
            result["proof_file"] = compressed_proof.name
            result["proof_sha256"] = sha256(proof)
            result["compressed_proof_sha256"] = sha256(compressed_proof)
            result["proof_bytes"] = proof.stat().st_size
        code = result["solver_returncode"]
        if code == 10 and "s SATISFIABLE" in stdout:
            weighted, verified = accept_model(encoding, stdout, require_counterexample=True)
            result.update(weighted)
            result["independent_verification"] = verified
            result["written_graph_verification"] = write_verified_graph(verified, output.with_suffix(".graph.json"))
            result["status"] = "sat_constructed_and_independently_verified"
        elif code == 20 and "s UNSATISFIABLE" in stdout:
            result["status"] = "solver_reported_unsat"
            checker = shutil.which("drat-trim")
            if checker:
                try:
                    checked = subprocess.run([checker, str(cnf), str(proof)], capture_output=True,
                                             text=True, timeout=30)
                    result["proof_check"] = {"checker": checker, "checker_sha256": sha256(Path(checker)),
                                             "returncode": checked.returncode,
                                             "stdout": checked.stdout, "stderr": checked.stderr}
                    if checked.returncode == 0 and "s VERIFIED" in checked.stdout:
                        result["unsat_independently_checked"] = True
                        result["status"] = "unsat_proof_checked"
                except subprocess.TimeoutExpired:
                    result["proof_check"] = "checker_time_limit"
            else:
                result["proof_check"] = "checker_unavailable"
        elif code == 0:
            result["stop_reason"] = "solver_time_limit"
        elif code is not None:
            result["status"] = "solver_error"
            result["stop_reason"] = "unexpected_solver_returncode"
        result["elapsed_seconds"] = round(time.monotonic() - started, 6)
        result["finished_utc"] = datetime.now(timezone.utc).isoformat()
        output.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({key: result.get(key) for key in
                          ("status", "solver_calls", "solver_returncode", "stop_reason",
                           "solver_wall_seconds", "elapsed_seconds", "cnf_sha256",
                           "unsat_independently_checked")}, indent=2), flush=True)
    return result


if __name__ == "__main__":
    run()
