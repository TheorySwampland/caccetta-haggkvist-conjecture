"""One additional bounded ten-round suffix of the accepted half-integral run; no mathematical worker imports."""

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


SCHEMA = "ch77-cover-half-suffix-supervisor-v1"
HELPER_SHA = "62048d210052421fc7136374909a6eb663e293464424b6e9221894e425eaec6d"
WALL_SECONDS = 60
BYTE_CAP = 33554432
PARAMETERS = {"n": 10, "threshold": "10/3", "start_round": 54, "max_new_rounds": 10, "max_total_rounds": 64,
              "worker_wall_seconds": WALL_SECONDS, "artifact_byte_cap": BYTE_CAP, "packing_owner_count": 4, "half_integral_dual": True}
BASELINE = "37ed02df1fe255fcfb99d1a0b629af9c9403cf1b"
ENV = {"DOT_SAGE": "/private/tmp/ch77-kernel-sage",
       "UV_CACHE_DIR": "/private/tmp/ch77-uv-cache",
       "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache",
       "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(test, message):
    if not test:
        raise ValueError(message)


def observed_bytes(directory):
    total = 0
    for path in directory.iterdir():
        try:
            total += path.stat().st_size
        except FileNotFoundError:
            # An atomic worker publication may rename a temporary record.
            pass
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", required=True, type=Path)
    parser.add_argument("--output-dir", type=Path,
                        default=Path(__file__).resolve().with_name("direction_cover_half_suffix_artifact"))
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use uv Python 3.13.2")
    directory, source = args.output_dir.resolve(), Path(__file__).resolve()
    require(not directory.exists(), "Refusing existing output directory")
    directory.mkdir()
    started = time.monotonic()
    deadline = started + WALL_SECONDS
    process = None
    signals, requests = [], []
    failure, reason = None, "NOT_LAUNCHED"
    deadline_fired = byte_cap_fired = False
    maximum_observed_bytes, cap_observation = 0, None
    helper = None
    process_result = {"return_code": None, "leader_reaped": False,
                      "process_group_exists": False}

    def interrupted(sig, frame):
        requests.append({"signal": signal.Signals(sig).name, "monotonic": time.monotonic()})

    old = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        frozen = json.loads(args.freeze.read_bytes())
        require(frozen["schema"] == "ch77-cover-half-suffix-freeze-v1", "Freeze schema")
        require(frozen["baseline_commit"] == BASELINE, "Baseline")
        require(frozen["parameters"] == PARAMETERS, "Frozen parameters")
        for entry in frozen["sources"] + frozen["tools"] + frozen["inputs"]:
            path = Path(entry["path"])
            require(path.is_absolute() and path.is_file(), "Missing bound path")
            require(path.stat().st_size == entry["bytes"] and digest(path) == entry["sha256"],
                    f"Frozen bytes changed: {path}")
        required = {source, source.with_name("direction_cover_half_suffix.py"),
                    source.with_name("direction_cover_half_suffix.md"),
                    source.with_name("direction_cover_half_suffix_accept.py"),
                    source.with_name("direction_cover_half_suffix_accept.md"),
                    source.with_name("direction_cover_half.py"),
                    source.with_name("direction_cover_half_accept.py"),
                    source.with_name("direction_cover_half_result.md"),
                    source.with_name("direction_kernel_global_run.py")}
        require(len(frozen["sources"]) == 9 and
                {Path(e["path"]) for e in frozen["sources"]} == required, "Frozen source scope")
        old_directory = source.with_name("direction_cover_half_artifact")
        required_inputs = {source.with_name("direction_cover_half_accept.json"),
                           old_directory / "terminal.json", old_directory / "manifest.json"}
        required_inputs.update(old_directory / f"round_{k:03d}.json" for k in range(54))
        require(len(frozen["inputs"]) == 57 and
                {Path(e["path"]) for e in frozen["inputs"]} == required_inputs,
                "Frozen accepted-prefix input scope")
        require(len(frozen["tools"]) == 3, "Frozen tool count")
        require({e["path"] for e in frozen["tools"]} == {
            "/usr/local/bin/sage", "/var/tmp/sage-10.9-current/local/bin/python3",
            "/opt/homebrew/bin/cadical"}, "Frozen tool scope")
        helper_path = source.with_name("direction_kernel_global_run.py")
        require(digest(helper_path) == HELPER_SHA, "Cleanup helper changed")
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location("cover_dual_cleanup", helper_path)
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        helper.atomic_new_json(directory / "bindings.json", frozen)
        argv = ["/usr/local/bin/sage", "-python", str(source.with_name("direction_cover_half_suffix.py")),
                "--artifact-dir", str(directory), "--supervisor-start-monotonic", str(started),
                "--protocol", str(source.with_name("direction_cover_half_suffix.md")),
                "--bindings", str(directory / "bindings.json")]
        helper.atomic_new_json(directory / "supervisor.json", {
            "schema": SCHEMA, "started_monotonic": started, "deadline_monotonic": deadline,
            "frozen": frozen, "argv": argv, "environment_overrides": ENV,
            "python_version": platform.python_version(), "executable": sys.executable,
            "executable_sha256": digest(Path(sys.executable)), "restarts": 0,
            "wall_scope": "Source and accepted-input validation, Sage startup, new graph and LP work, worker writes",
            "allocation_scope": "Additional invocation and resources; old archive remains immutable and outside this new per-run cap",
            "byte_scope": "All files in the artifact directory, sampled while the worker lives"})
        environment = os.environ.copy()
        environment.update(ENV)
        with (directory / "stdout.log").open("xb") as stdout, (directory / "stderr.log").open("xb") as stderr:
            if requests:
                reason = "EXTERNAL_INTERRUPT"
            elif time.monotonic() >= deadline:
                deadline_fired, reason = True, "DEADLINE"
            else:
                process = subprocess.Popen(argv, cwd=source.parent.parent, env=environment,
                                           stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                           start_new_session=True)
                print(json.dumps({"event": "launched", "pid": process.pid,
                                  "deadline_monotonic": deadline}), flush=True)
                while True:
                    if requests:
                        reason = "EXTERNAL_INTERRUPT"
                        break
                    if time.monotonic() >= deadline:
                        deadline_fired, reason = True, "DEADLINE"
                        break
                    total = observed_bytes(directory)
                    maximum_observed_bytes = max(maximum_observed_bytes, total)
                    if total >= BYTE_CAP:
                        cap_observation = {"bytes": total, "monotonic": time.monotonic()}
                        byte_cap_fired, reason = True, "ARTIFACT_CAP"
                        break
                    if process.poll() is not None:
                        reason = "WORKER_EXITED"
                        break
                    time.sleep(min(0.02, max(0, deadline - time.monotonic())))
    except BaseException:
        failure = traceback.format_exc()
        reason = "SUPERVISOR_ERROR"
    finally:
        if process is not None:
            process_result = helper.stop_and_reap(process, reason, signals, started)
        for sig, handler in old.items():
            signal.signal(sig, handler)
    stopped = time.monotonic()
    if process is not None and (not process_result["leader_reaped"] or process_result["process_group_exists"]):
        reason = "CLEANUP_INCOMPLETE"
    paths = sorted(p for p in directory.iterdir() if p.is_file())
    terminal = {"schema": SCHEMA, "status": reason, "started_monotonic": started,
                "deadline_monotonic": deadline, "worker_lifecycle_wall_seconds": stopped - started,
                "deadline_fired": deadline_fired, "byte_cap_fired": byte_cap_fired,
                "maximum_observed_bytes": maximum_observed_bytes,
                "cap_observation": cap_observation,
                "signals": signals, "external_stop_requests": requests, "process": process_result,
                "artifact_sha256": {p.name: digest(p) for p in paths},
                "artifact_size_bytes": {p.name: p.stat().st_size for p in paths},
                "partial_files": [p.name for p in paths if p.name.endswith((".tmp", ".part"))],
                "partial_filename_scope": "Temporary suffix only; round stages determine unfinished CNF, solver and LP work",
                "supervisor_error": failure, "mathematical_acceptance_claim": False,
                "deadline_semantics": "First scheduled observation; cleanup may exceed the work deadline",
                "finalization_scope": "Posttermination file hashing and terminal serialization only"}
    target = directory / "terminal.json"
    with target.open("x") as stream:
        json.dump(terminal, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({"status": reason, "process": process_result,
                      "worker_lifecycle_wall_seconds": stopped - started,
                      "terminal_sha256": digest(target)}), flush=True)
    if failure or reason in {"CLEANUP_INCOMPLETE", "EXTERNAL_INTERRUPT"}:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
