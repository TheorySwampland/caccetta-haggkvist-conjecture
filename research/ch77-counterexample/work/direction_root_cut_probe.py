"""One explicitly authorized proof-disabled repeat of the SAME saved target CNF.

The first call stopped after 66.14 seconds at its proof-volume limit. This
separate protocol amendment changes only proof logging, preserving every old
artifact and every mathematical clause/label. There is one new solver call,
with a 300-second wall bound and no automatic extension after UNKNOWN.

uv run --python 3.13.2 --with python-sat==1.9.dev15 python work/direction_root_cut_probe.py --prepare-only
Normal execution additionally requires --reviewed-script-sha256 SHA.
"""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time
import traceback

import pysat
from pysat.formula import CNF
from pysat.solvers import Cadical195


DIRECTORY = Path(__file__).resolve().parent
ORIGINAL_SOURCE = DIRECTORY / "direction_root_cut_search.py"
ORIGINAL_FORMULA = DIRECTORY / "direction_root_cut_search.cnf"
ORIGINAL_RESULT = DIRECTORY / "direction_root_cut_search.json"
EXPECTED_SOURCE_SHA256 = "abbb8b0dda447951daa9dc80fb6ff645a409cf048aa90310c1bb7fec0f44a575"
EXPECTED_FORMULA_SHA256 = "bacc824c6871c5e82e19155f2c4c7a38ff484067c57094a56acf2c62e4786966"
TIME_LIMIT_SECONDS = 300


def checked_environment():
    if sys.version_info[:3] != (3, 13, 2) or pysat.__version__ != "1.9.dev15":
        raise SystemExit("Use Python 3.13.2 with python-sat==1.9.dev15")
    if sha256(ORIGINAL_SOURCE.read_bytes()).hexdigest() != EXPECTED_SOURCE_SHA256:
        raise SystemExit("Original reviewed source changed; refusing the amendment")
    serialized = ORIGINAL_FORMULA.read_bytes()
    if sha256(serialized).hexdigest() != EXPECTED_FORMULA_SHA256:
        raise SystemExit("Saved target CNF changed; refusing the amendment")
    return serialized


def load_reviewed_source():
    specification = importlib.util.spec_from_file_location("reviewed_root_cut_search", ORIGINAL_SOURCE)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def original_artifact_hashes():
    return {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in sorted(DIRECTORY.glob("direction_root_cut_search.*"))
        if path.is_file()
    }


def worker():
    checked_environment()
    formula = CNF(from_file=str(ORIGINAL_FORMULA))
    assert formula.nv == 6846 and len(formula.clauses) == 23470
    # Identical backend and clause insertion order; no seed or solver options
    # are set. The former prfile/tracepr registration alone is omitted.
    with Cadical195(use_timer=True, with_proof=False) as solver:
        solver.append_formula(formula.clauses)
        ready_monotonic_ns = time.monotonic_ns()
        print(json.dumps({"event": "ready", "variables": solver.nof_vars(), "ready_monotonic_ns": ready_monotonic_ns}), flush=True)
        started = time.perf_counter()
        answer = solver.solve()  # The only NEW target solver call.
        payload = {
            "status": "SAT" if answer else "UNSAT",
            "solve_wall_seconds": time.perf_counter() - started,
            "solve_cpu_seconds": solver.time(),
            "solver_statistics": solver.accum_stats(),
        }
        if answer:
            payload["model"] = solver.get_model()
    print(json.dumps(payload), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--reviewed-script-sha256")
    parser.add_argument("--worker", action="store_true")
    args = parser.parse_args()
    if args.worker:
        worker()
        return
    serialized = checked_environment()
    source_sha = sha256(Path(__file__).read_bytes()).hexdigest()
    if not args.prepare_only and args.reviewed_script_sha256 != source_sha:
        raise SystemExit("This exact wrapper source SHA requires completed independent review")
    original = load_reviewed_source()
    formula = CNF(from_file=str(ORIGINAL_FORMULA))
    assert formula.nv == 6846 and len(formula.clauses) == 23470
    previous = json.loads(ORIGINAL_RESULT.read_text())
    assert previous["status"] == "UNKNOWN" and "proof reached256 MiB" in previous["reason"]
    assert previous["solver_calls_started"] == 1
    assert previous["formula"]["dimacs_sha256"] == EXPECTED_FORMULA_SHA256
    assert previous["script_sha256"] == EXPECTED_SOURCE_SHA256
    output_path = Path(__file__).with_suffix(".json")
    model_path = Path(__file__).with_suffix(".model.json")
    if not args.prepare_only and (output_path.exists() or model_path.exists()):
        raise SystemExit("Refusing another invocation: probe result/model already exists")
    before_hashes = original_artifact_hashes()
    metadata = {
        "experiment": "Explicit operational correction: proof-disabled probe of unchanged all-root target CNF",
        "protocol_amendment": {
            "reason": "First call exhausted its256 MiB raw-proof allowance after66.14 seconds, before the intended300-second search window",
            "authorization": "Root explicitly authorized one new300-second call with proof logging disabled; no parameter growth or automatic continuation",
            "change": "Only proof logging disabled; identical saved CNF/backend/labels and no newly selected seed",
            "prior_result": str(ORIGINAL_RESULT),
            "prior_result_sha256": sha256(ORIGINAL_RESULT.read_bytes()).hexdigest(),
            "prior_status": previous["status"],
            "prior_reason": previous["reason"],
            "prior_observed_solve_wall_seconds": previous["parent_observed_solve_wall_seconds"],
            "prior_target_solver_calls": 1,
            "new_target_solver_calls_authorized": 1,
            "total_target_solver_calls_authorized_across_batch": 2,
        },
        "domain": previous["domain"],
        "formula": dict(previous["formula"], path=str(ORIGINAL_FORMULA), read_saved_bytes_without_reencoding=True),
        "python_version": platform.python_version(), "python_sat_version": pysat.__version__,
        "solver": "CaDiCaL195 (CaDiCaL 1.9.5 backend)", "platform": platform.platform(),
        "script_sha256": source_sha, "reviewed_original_source_sha256": EXPECTED_SOURCE_SHA256,
        "proof_logging_enabled": False, "unsat_proof_checked": False, "seed_override": None,
        "limit": {"new_target_solver_calls": 1, "solver_wall_seconds": TIME_LIMIT_SECONDS, "worker_processes": 1,
                  "proof_file_limit": None, "deadline_origin": "worker monotonic ready marker immediately before sole solve call"},
        "original_artifact_sha256_before": before_hashes,
        "solver_calls_started": 0,
        "total_target_solver_calls_started_across_batch": 1,
    }
    if args.prepare_only:
        metadata["status"] = "PREPARED_ONLY_NO_SOLVER_CALL"
        print(json.dumps(metadata, indent=2))
        return

    metadata.update(status="RUNNING", started_utc=datetime.now(timezone.utc).isoformat())
    output_path.write_text(json.dumps(metadata, indent=2) + "\n")
    usage_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--worker"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    # Use the independently reviewed exact raw-fd reader from the old source.
    ready_line = original.read_ready_marker(process)
    try:
        ready = json.loads(ready_line) if ready_line else {}
    except json.JSONDecodeError:
        ready = {}
    if ready.get("event") != "ready":
        process.kill()
        stdout, stderr = process.communicate()
        metadata.update(status="ERROR", reason="worker did not supply a complete ready marker within20 seconds", stdout=stdout, ready_line=ready_line)
    else:
        metadata["solver_calls_started"] = 1
        metadata["total_target_solver_calls_started_across_batch"] = 2
        metadata["solver_ready"] = ready
        output_path.write_text(json.dumps(metadata, indent=2) + "\n")
        print(json.dumps({"event": "solver_started", "formula_sha256": EXPECTED_FORMULA_SHA256, "total_target_calls_across_batch": 2, "proof_logging_enabled": False}), flush=True)
        deadline_ns = ready["ready_monotonic_ns"] + TIME_LIMIT_SECONDS * 10**9
        remaining = max(0, (deadline_ns - time.monotonic_ns()) / 10**9)
        try:
            stdout, stderr = process.communicate(timeout=remaining)
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate()
            metadata.update(status="UNKNOWN", reason="300-second solver wall limit; worker killed; no further automatic extension")
        else:
            if process.returncode != 0:
                metadata.update(status="UNKNOWN", reason="worker exited unsuccessfully without a complete result", stdout=stdout)
            else:
                try:
                    payload = json.loads(stdout.strip())
                    model = payload.pop("model", None)
                    metadata.update(payload)
                    if metadata["status"] == "SAT":
                        print(json.dumps({"event": "solver_sat", "independent_verification": "starting"}), flush=True)
                        model_path.write_text(json.dumps(model) + "\n")
                        metadata["model_file"] = original.file_record(model_path)
                        reconstructed, arcs, cuts, reaches, _ = original.build_formula("target")
                        assert original.dimacs_bytes(reconstructed) == serialized
                        metadata["verification"] = original.verify_model("target", reconstructed, arcs, cuts, reaches, model)
                except Exception:
                    metadata.update(status="RESULT_VERIFICATION_ERROR", verification_error=traceback.format_exc(), stdout=stdout)
        metadata["parent_observed_solve_wall_seconds"] = (time.monotonic_ns() - ready["ready_monotonic_ns"]) / 10**9
    metadata["worker_returncode"] = process.returncode
    metadata["worker_stderr"] = stderr
    usage_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    metadata["resource"] = {
        "worker_user_cpu_seconds": usage_after.ru_utime - usage_before.ru_utime,
        "worker_system_cpu_seconds": usage_after.ru_stime - usage_before.ru_stime,
        "worker_maximum_resident_set_size_native": usage_after.ru_maxrss,
        "maximum_resident_set_size_unit": "bytes on macOS, kibibytes on Linux",
    }
    metadata["original_artifact_sha256_after"] = original_artifact_hashes()
    metadata["original_artifacts_unchanged"] = metadata["original_artifact_sha256_after"] == before_hashes
    if metadata["status"] == "SAT":
        metadata["interpretation"] = "Independently verified CH counterexample at n21,d+=7,g>=4; literal adjacency and all-root cut certificates exported"
    elif metadata["status"] == "UNSAT":
        metadata["interpretation"] = "Solver-reported UNSAT only; proof logging was disabled, so no independently checked mathematical exclusion is claimed"
    else:
        metadata["interpretation"] = "No satisfiability conclusion or graph exclusion; no further automatic extension"
    metadata["finished_utc"] = datetime.now(timezone.utc).isoformat()
    output_path.write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps({key: metadata[key] for key in ("status", "formula", "solver_calls_started", "total_target_solver_calls_started_across_batch", "resource", "original_artifacts_unchanged", "interpretation")}, indent=2))


if __name__ == "__main__":
    main()
