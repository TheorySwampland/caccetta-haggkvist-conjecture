"""Supervise one frozen SMS control or target invocation; no graph imports."""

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


BASELINE = "e4615c217c6399e9f9c0d66c2b4edcb7f8a8b839"
LIMITS = {"control": (30.0, 8388608), "target": (60.0, 33554432)}
ENV = {"DOT_SAGE": "/private/tmp/ch77-kernel-sage",
       "UV_CACHE_DIR": "/private/tmp/ch77-uv-cache",
       "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache",
       "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
SAGE = Path("/usr/local/bin/sage")
SAGE_PYTHON = Path("/var/tmp/sage-10.9-current/local/bin/python3")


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
            pass  # A worker may publish or remove a transient CNF atomically.
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--mode", choices=LIMITS, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use uv Python 3.13.2")
    source = Path(__file__).resolve()
    directory = args.out.resolve()
    require(not directory.exists(), "Refusing existing output directory")
    directory.mkdir()
    started = time.monotonic()
    wall, cap = LIMITS[args.mode]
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
        require(frozen["schema"] == "ch77-sms-freeze-v1", "Freeze schema")
        require(frozen["baseline_commit"] == BASELINE, "Baseline")
        require(frozen["limits"] == {k: {"wall_seconds": v[0], "byte_cap": v[1]}
                                     for k, v in LIMITS.items()}, "Frozen limits")
        require(frozen["target"] == {"n": 10, "girth_min": 5,
                                     "cover_max": "4", "max_rounds": 16}, "Target")
        entries = frozen["sources"] + frozen["tools"] + frozen["inputs"]
        require(len({e["path"] for e in entries}) == len(entries), "Duplicate binding")
        for entry in entries:
            path = Path(entry["path"])
            require(path.is_absolute() and path.is_file(), "Missing bound path")
            require(path.stat().st_size == entry["bytes"]
                    and digest(path) == entry["sha256"], f"Changed binding: {path}")
        required = {source, source.with_name("direction_sms_worker.py"),
                    source.with_name("direction_sms_accept.py"),
                    source.with_name("direction_sms.md"),
                    source.with_name("direction_sms_build.md"),
                    source.with_name("direction_sms_build.json"),
                    source.with_name("direction_kernel_global_run.py")}
        require({Path(e["path"]) for e in frozen["sources"]} == required,
                "Source scope")
        binary = Path(frozen["sms_binary"])
        libraries = {binary.parent.parent / "lib" / name for name in
                     ("libboost_graph.dylib", "libboost_program_options.dylib")}
        require({Path(e["path"]) for e in frozen["tools"]}
                == {binary, SAGE, SAGE_PYTHON} | libraries, "Tool scope")
        require(len(frozen["inputs"]) == (0 if args.mode == "control" else 1),
                "Control acceptance input scope")
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location(
            "sms_cleanup", source.with_name("direction_kernel_global_run.py"))
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        helper.atomic_new_json(directory / "bindings.json", frozen)
        argv = [str(SAGE), "-python", str(source.with_name("direction_sms_worker.py")),
                "--mode", args.mode, "--binary", str(binary), "--out", str(directory),
                "--wall-seconds", str(wall), "--byte-cap", str(cap),
                "--supervisor-start-monotonic", str(started),
                "--bindings", str(directory / "bindings.json")]
        if args.mode == "target":
            argv.extend(["--control-acceptance", frozen["inputs"][0]["path"]])
        helper.atomic_new_json(directory / "supervisor.json", {
            "schema": "ch77-sms-supervisor-v1", "mode": args.mode,
            "started_monotonic": started, "deadline_monotonic": deadline,
            "wall_seconds": wall, "byte_cap": cap, "argv": argv,
            "freeze_sha256": digest(args.freeze), "environment": ENV,
            "python_version": platform.python_version(), "executable": sys.executable,
            "executable_sha256": digest(Path(sys.executable)), "restarts": 0,
            "wall_scope": "Binding validation, Sage startup, worker and all descendants",
            "byte_scope": "All artifact files including transient CNF, sampled while live"})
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
                print(json.dumps({"event": "launched", "mode": args.mode,
                                  "pid": process.pid, "deadline": deadline}), flush=True)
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
    terminal = {"schema": "ch77-sms-supervisor-v1", "mode": args.mode,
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
