"""Supervise one frozen joint graph/cover MILP invocation; no graph imports."""

import argparse
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import platform
import signal
import subprocess
import sys
import time
import traceback


BASELINE = "2dbf1082ed90d60d0c4cc52fdc378c690680bbf5"
TARGET = {"n": 13, "girth_min": 5, "cover_max": "22/5"}
LIMITS = {"wall_seconds": 60.0, "byte_cap": 33554432, "solver_seconds": 45.0}
ENV = {"DOT_SAGE": "/private/tmp/ch77-kernel-sage",
       "UV_CACHE_DIR": "/private/tmp/ch77-uv-cache",
       "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache",
       "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
       "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"}
SAGE = Path("/usr/local/bin/sage")
SAGE_PYTHON = Path("/var/tmp/sage-10.9-current/local/bin/python3")
SCIPY_OPTIMIZE = Path("/var/tmp/sage-10.9-current/local/lib/python3.14/site-packages/scipy/optimize")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def observed_bytes(directory):
    total = 0
    for path in directory.rglob("*"):
        try:
            if path.is_file():
                total += path.stat().st_size
        except FileNotFoundError:
            pass  # A worker may publish or remove an artifact atomically.
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use uv Python 3.13.2")
    require(args.freeze.is_absolute() and args.out.is_absolute(), "Use absolute paths")
    source = Path(__file__).resolve()
    directory = args.out.resolve()
    require(not directory.exists(), "Refusing existing output directory")
    directory.mkdir()
    started = time.monotonic()
    wall, cap = LIMITS["wall_seconds"], LIMITS["byte_cap"]
    deadline = started + wall
    process, helper = None, None
    events, requests = [], []
    reason, failure = "NOT_LAUNCHED", None
    max_bytes, cap_observation = 0, None
    process_result = {"return_code": None, "leader_reaped": False,
                      "process_group_exists": False}

    def interrupted(sig, frame):
        requests.append({"signal": signal.Signals(sig).name,
                         "monotonic": time.monotonic()})

    old = {sig: signal.signal(sig, interrupted)
           for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        frozen = json.loads(args.freeze.read_bytes())
        require(frozen["schema"] == "ch77-cover-lift-freeze-v1", "Freeze schema")
        require(frozen["baseline_commit"] == BASELINE, "Baseline")
        require(frozen["limits"] == LIMITS, "Frozen limits")
        require(frozen["target"] == TARGET, "Target")
        entries = frozen["sources"] + frozen["tools"] + frozen["inputs"]
        require(len({e["path"] for e in entries}) == len(entries), "Duplicate binding")
        for entry in entries:
            path = Path(entry["path"])
            require(path.is_absolute() and path.is_file(), "Missing bound path")
            require(path.stat().st_size == entry["bytes"]
                    and digest(path) == entry["sha256"], f"Changed binding: {path}")
        required_sources = {source, source.with_name("direction_cover_lift.py"),
                            source.with_name("direction_cover_lift_accept.py"),
                            source.with_name("direction_cover_lift_run.md"),
                            source.with_name("direction_cover_lift.md"),
                            source.with_name("direction_kernel_global_run.py"),
                            source.with_name("direction_joint_tight.md"),
                            source.with_name("direction_sms_proof_result.md")}
        require(required_sources <= {Path(e["path"]) for e in frozen["sources"]},
                "Source scope")
        required_inputs = {source.with_name("direction_sms_proof_accept.json"),
                           source.parent.parent / "output" / "sms-thirteen-check.json"}
        require(required_inputs <= {Path(e["path"]) for e in frozen["inputs"]},
                "Input scope")
        required_tools = {SAGE, SAGE_PYTHON, SCIPY_OPTIMIZE / "_milp.py",
                          SCIPY_OPTIMIZE / "_highspy" / "_highs_wrapper.py",
                          SCIPY_OPTIMIZE / "_highspy" / "_core.cpython-314-darwin.so",
                          SCIPY_OPTIMIZE / "_highspy" / "_highs_options.cpython-314-darwin.so"}
        require({Path(e["path"]) for e in frozen["tools"]} == required_tools,
                "Tool scope")
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location(
            "cover_lift_cleanup", source.with_name("direction_kernel_global_run.py"))
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        helper.atomic_new_json(directory / "bindings.json", frozen)
        argv = [str(SAGE), "-python", str(source.with_name("direction_cover_lift.py")),
                "--out", str(directory), "--bindings", str(directory / "bindings.json"),
                "--supervisor-start-monotonic", str(started),
                "--wall-seconds", str(wall), "--byte-cap", str(cap),
                "--solver-seconds", str(LIMITS["solver_seconds"])]
        helper.atomic_new_json(directory / "supervisor.json", {
            "schema": "ch77-cover-lift-supervisor-v1",
            "started_monotonic": started, "deadline_monotonic": deadline,
            "wall_seconds": wall, "byte_cap": cap,
            "solver_seconds": LIMITS["solver_seconds"], "argv": argv,
            "freeze_sha256": digest(args.freeze), "environment": ENV,
            "python_version": platform.python_version(), "executable": sys.executable,
            "executable_sha256": digest(Path(sys.executable)), "restarts": 0,
            "wall_scope": "Binding validation, Sage startup, worker and all descendants",
            "byte_scope": "All artifact files, sampled while live"})
        environment = os.environ.copy()
        environment.update(ENV)
        with (directory / "stdout.log").open("xb") as stdout, (directory / "stderr.log").open("xb") as stderr:
            if requests:
                reason = "EXTERNAL_INTERRUPT"
            elif time.monotonic() >= deadline:
                reason = "DEADLINE"
            else:
                process = subprocess.Popen(argv, cwd=source.parent.parent, env=environment,
                                           stdin=subprocess.DEVNULL, stdout=stdout,
                                           stderr=stderr, start_new_session=True)
                print(json.dumps({"event": "launched", "pid": process.pid,
                                  "deadline": deadline}), flush=True)
                while True:
                    if requests:
                        reason = "EXTERNAL_INTERRUPT"
                        break
                    if time.monotonic() >= deadline:
                        reason = "DEADLINE"
                        break
                    size = observed_bytes(directory)
                    max_bytes = max(max_bytes, size)
                    if size >= cap:
                        cap_observation = {"bytes": size, "monotonic": time.monotonic()}
                        reason = "ARTIFACT_CAP"
                        break
                    if process.poll() is not None:
                        reason = "WORKER_EXITED"
                        break
                    time.sleep(min(0.02, max(0.0, deadline - time.monotonic())))
    except BaseException:
        failure = traceback.format_exc()
        reason = "SUPERVISOR_ERROR"
    finally:
        if process is not None:
            process_result = helper.stop_and_reap(process, reason, events, started)
        for sig, handler in old.items():
            signal.signal(sig, handler)
    stopped = time.monotonic()
    if process is not None and (not process_result["leader_reaped"]
                               or process_result["process_group_exists"]):
        reason = "CLEANUP_INCOMPLETE"
    paths = sorted(p for p in directory.rglob("*") if p.is_file())
    terminal = {"schema": "ch77-cover-lift-supervisor-v1",
                "status": reason, "started_monotonic": started,
                "deadline_monotonic": deadline,
                "worker_lifecycle_wall_seconds": stopped - started,
                "maximum_observed_bytes": max_bytes, "cap_observation": cap_observation,
                "signals": events, "external_stop_requests": requests,
                "process": process_result, "supervisor_error": failure,
                "artifact_sha256": {str(p.relative_to(directory)): digest(p) for p in paths},
                "artifact_size_bytes": {str(p.relative_to(directory)): p.stat().st_size for p in paths},
                "mathematical_acceptance_claim": False,
                "limit_semantics": "First scheduled observation; cleanup may exceed deadline",
                "finalization_scope": "Posttermination hashing and terminal serialization only"}
    with (directory / "terminal.json").open("x") as stream:
        json.dump(terminal, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({"status": reason, "process": process_result,
                      "worker_lifecycle_wall_seconds": stopped - started,
                      "terminal_sha256": digest(directory / "terminal.json")}), flush=True)
    if failure or reason in {"CLEANUP_INCOMPLETE", "EXTERNAL_INTERRUPT"}:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
