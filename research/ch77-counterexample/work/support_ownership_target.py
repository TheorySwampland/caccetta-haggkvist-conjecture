"""One bounded solve of the reviewed full positive-support injection family."""

from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from sat_anchor import compress_file
from sat_search import sha256, write_dimacs
from support_ownership import load_target
from verify_weighted import expand_graph, thin_graph


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def run():
    root = Path(__file__).parent
    output = Path(__file__).with_suffix(".json")
    if output.exists():
        raise ValueError("the one-run record already exists; no restart is authorized")
    solver = shutil.which("cadical")
    if solver is None:
        raise ValueError("CaDiCaL is unavailable")
    started = time.monotonic()
    encoding, binding = load_target()
    result = {"status": "running", "started_utc": timestamp(), "solver_calls": 1,
              "restart_authorized": False, "encoding": encoding.metadata(),
              "scope": "All 48 original rows available to 29 supported owners, injectively; girth only on support.",
              "input_binding": binding, "solver": solver, "solver_sha256": sha256(Path(solver)),
              "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_seconds": 30, "external_seconds": 32,
                        "checker_seconds": 30, "checker_external_seconds": 32, "cpu_process_count": 1},
              "unsat_independently_checked": False,
              "source_sha256": {name: sha256(root / name) for name in
                                ("support_ownership_target.py", "support_ownership.py", "sat_search.py",
                                 "sat_anchor.py", "weighted_verify.py", "verify.py", "verify_weighted.py")}}
    with tempfile.TemporaryDirectory(prefix="ch77-support-ownership-target-") as directory:
        cnf, proof = Path(directory) / "target.cnf", Path(directory) / "target.drat"
        result["clauses"] = write_dimacs(cnf, encoding, [])
        result["cnf_sha256"] = sha256(cnf)
        if (encoding.variables, result["clauses"], result["cnf_sha256"]) != (
                6876, 181172, "54a51baf1985c40e00bc09c06cc56aa71099331c54cd919accf8266b1698acd0"):
            raise ValueError("target differs from the independently reviewed preparation")
        archive = output.with_suffix(".cnf.gz")
        compress_file(cnf, archive)
        result.update(cnf_file=archive.name, cnf_archive_sha256=sha256(archive),
                      cnf_bytes=cnf.stat().st_size)
        command = [solver, "-t", "30", str(cnf), str(proof)]
        result["command"] = command
        result["encoding_seconds"] = round(time.monotonic() - started, 6)
        save_json(output, result)
        print(json.dumps({"phase": "solver_started", "variables": encoding.variables,
                          "clauses": result["clauses"], "seconds": 30, "cnf_sha256": result["cnf_sha256"]}), flush=True)
        solve_started = time.monotonic()
        try:
            solved = subprocess.run(command, capture_output=True, text=True, timeout=32)
            stdout, stderr, code = solved.stdout, solved.stderr, solved.returncode
        except subprocess.TimeoutExpired as error:
            stdout, stderr, code = error.stdout or "", error.stderr or "", None
            if isinstance(stdout, bytes):
                stdout = stdout.decode("utf-8", errors="replace")
            if isinstance(stderr, bytes):
                stderr = stderr.decode("utf-8", errors="replace")
        result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
        result["solver_returncode"] = code
        for label, content in (("stdout", stdout), ("stderr", stderr)):
            path = output.with_suffix("." + label + ".log")
            path.write_text(content)
            result[label + "_file"] = path.name
            result[label + "_sha256"] = sha256(path)
        result["status"] = "unknown"
        if code == 10 and "s SATISFIABLE" in stdout:
            try:
                assignment, graph, checked = encoding.decode(stdout)
                weighted = {"n": encoding.n, "adjacency": graph, "weights": list(encoding.weights),
                            "r": encoding.denominator, "target_n": encoding.expanded_n, "girth": 9}
                base_path = output.with_suffix(".weighted.json")
                save_json(base_path, {"weighted_base": weighted, "supported_row_assignment": assignment,
                                     "support_original_labels": list(encoding.support), "input_binding": binding,
                                     "base_verification": checked, "expanded_verification": "pending"})
                result["weighted_base_file"] = base_path.name
                result["weighted_base_sha256"] = sha256(base_path)
                # Preserve a concrete candidate before the more expensive full
                # independent graph checks. Its pending status is explicit.
                candidate = thin_graph(expand_graph(graph, list(encoding.weights), encoding.denominator))
                candidate_path = output.with_suffix(".candidate_graph.json")
                save_json(candidate_path, candidate)
                result["candidate_graph_file"] = candidate_path.name
                result["candidate_graph_sha256"] = sha256(candidate_path)
                result["status"] = "sat_supported_graph_verified_expanded_verification_pending"
                save_json(output, result)
                print(json.dumps({"phase": "expanded_verification_started",
                                  "candidate_graph_file": candidate_path.name,
                                  "expanded_n": encoding.expanded_n, "r": encoding.denominator}), flush=True)
                result["independent_acceptance"] = encoding.accept(
                    stdout, require_counterexample=True, graph_output=output.with_suffix(".graph.json"))
                result["status"] = "sat_constructed_and_independently_verified"
            except (ValueError, RuntimeError, OSError) as error:
                result["status"] = "sat_verification_failed"
                result["verification_error"] = str(error)
        elif code == 20 and "s UNSATISFIABLE" in stdout:
            result["status"] = "solver_reported_unsat"
            if proof.exists():
                archive = output.with_suffix(".drat.gz")
                compress_file(proof, archive)
                result.update(proof_file=archive.name, proof_sha256=sha256(proof),
                              proof_archive_sha256=sha256(archive), proof_bytes=proof.stat().st_size,
                              proof_scope="complete solver UNSAT trace; validity requires checker")
                checker = shutil.which("drat-trim")
                if checker:
                    check_started = time.monotonic()
                    try:
                        checked = subprocess.run([checker, str(cnf), str(proof), "-t", "30"],
                                                 capture_output=True, text=True, timeout=32)
                        result["proof_check"] = {"checker": checker, "checker_sha256": sha256(Path(checker)),
                                                 "returncode": checked.returncode,
                                                 "stdout": checked.stdout, "stderr": checked.stderr}
                        if checked.returncode == 0 and "s VERIFIED" in checked.stdout:
                            result.update(status="unsat_proof_checked", unsat_independently_checked=True)
                    except subprocess.TimeoutExpired:
                        result["proof_check"] = {"status": "checker_time_limit"}
                    result["checker_seconds"] = round(time.monotonic() - check_started, 6)
                else:
                    result["proof_check"] = {"status": "checker_unavailable"}
            else:
                result["proof_check"] = {"status": "proof_missing"}
        elif code == 0:
            result["stop_reason"] = "solver_time_limit"
        elif code is None:
            result["stop_reason"] = "external_wall_time_limit"
        else:
            result.update(status="solver_error", stop_reason="unexpected_solver_returncode_or_status")
        if result["status"] == "unknown":
            result["partial_proof_retained"] = False
            result["proof_scope"] = "No completed UNSAT proof; any partial solver trace was discarded."
        result["elapsed_seconds"] = round(time.monotonic() - started, 6)
        result["finished_utc"] = timestamp()
        save_json(output, result)
        print(json.dumps({key: result.get(key) for key in
                          ("status", "solver_calls", "solver_returncode", "stop_reason", "solver_seconds",
                           "elapsed_seconds", "unsat_independently_checked")}, indent=2), flush=True)
    return result


if __name__ == "__main__":
    run()
