"""Supervise one frozen Sage kernel diagnostic under one external deadline.

Invoke with Python 3.13.2 through uv. The only option selects a new output
directory. This supervisor never imports the mathematical worker. Worker
records are inventoried, not mathematically accepted, by this process.
"""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import re
import resource
import signal
import subprocess
import sys
import time
import traceback


SCHEMA = "ch77-kernel-global-supervisor-v1"
WALL_SECONDS = 60.0
TERM_GRACE_SECONDS = 1.0
KILL_REAP_SECONDS = 2.0
POLL_SECONDS = 0.02
SAGE_LAUNCHER = Path("/usr/local/bin/sage")
SAGE_PYTHON = Path("/var/tmp/sage-10.9-current/local/bin/python3")
SAGE_LAUNCHER_SHA256 = "9efabd3eb4d5955d119ce0d8b2c5e96d098479f126d46ccb2d3740413a9db1dc"
SAGE_PYTHON_SHA256 = "8613b82ac3d429b4ee02d03200da80a1a863b903b71cd54e9bbe65ae6bff3f78"
THEORY_SHA256 = "140811cae6d4d923119a0bef0914c2bba2a7a628acf6f64f4fb4a38690cde656"
ENVIRONMENT_OVERRIDES = {"DOT_SAGE": "/private/tmp/ch77-kernel-sage",
                         "UV_CACHE_DIR": "/private/tmp/ch77-uv-cache",
                         "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache"}
ORACLE_PATTERN = re.compile(r"oracle-[0-9]{4}\.json\Z")
STEP_PATTERN = re.compile(r"step-[0-9]{4}\.json\Z")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def utc():
    return datetime.now(timezone.utc).isoformat()


def file_digest(path):
    checksum = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    return checksum.hexdigest()


def atomic_new_json(path, value):
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("xb") as stream:
        stream.write(json.dumps(value, indent=2, ensure_ascii=False).encode() + b"\n")
        stream.flush()
        os.fsync(stream.fileno())
    # A link is an atomic exclusive publication; an existing record is never
    # replaced. A crash before unlinking merely leaves the temporary alias.
    os.link(temporary, path)
    temporary.unlink()


def process_group_exists(pgid):
    try:
        os.killpg(pgid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def signal_group(pgid, sig, reason, events, started):
    event = {"signal": signal.Signals(sig).name, "reason": reason, "utc": utc(),
             "monotonic": time.monotonic(), "elapsed_seconds": time.monotonic() - started}
    try:
        os.killpg(pgid, sig)
        event["result"] = "SENT"
    except ProcessLookupError:
        event["result"] = "GROUP_ABSENT"
    except OSError as exc:
        event["result"] = "ERROR"
        event["error"] = str(exc)
    events.append(event)


def stop_and_reap(process, reason, events, started):
    pgid = process.pid
    if process.poll() is None or process_group_exists(pgid):
        term_start = time.monotonic()
        signal_group(pgid, signal.SIGTERM, reason, events, started)
        grace_end = term_start + TERM_GRACE_SECONDS
        while time.monotonic() < grace_end:
            if process.poll() is not None and not process_group_exists(pgid):
                break
            time.sleep(min(POLL_SECONDS, max(0.0, grace_end - time.monotonic())))
        if process.poll() is None or process_group_exists(pgid):
            signal_group(pgid, signal.SIGKILL, reason, events, started)
    reap_end = time.monotonic() + KILL_REAP_SECONDS
    while time.monotonic() < reap_end:
        if process.poll() is not None and not process_group_exists(pgid):
            break
        time.sleep(min(POLL_SECONDS, max(0.0, reap_end - time.monotonic())))
    return_code = process.poll()
    if return_code is not None:
        return_code = process.wait(timeout=0)
    return {"return_code": return_code, "leader_reaped": return_code is not None,
            "process_group_exists": process_group_exists(pgid),
            "terminal_poll_monotonic": time.monotonic()}


def classification(name):
    if name.endswith(".tmp") or ".tmp" in name or name.startswith("."):
        return "PARTIAL_TEMPORARY"
    if ORACLE_PATTERN.fullmatch(name):
        return "IMMUTABLE_ORACLE"
    if STEP_PATTERN.fullmatch(name):
        return "IMMUTABLE_STEP"
    if name in {"manifest.json", "runtime.json", "controls.json",
                "worker-result.json", "worker-error.json"}:
        return "IMMUTABLE_WORKER_RECORD"
    if name == "checkpoint.json":
        return "ATOMIC_WORKER_CHECKPOINT"
    if name == "progress.json":
        return "ATOMIC_WORKER_PROGRESS"
    if name == "supervisor.json":
        return "IMMUTABLE_SUPERVISOR_METADATA"
    if name in {"stdout.log", "stderr.log"}:
        return "WORKER_LOG"
    return "UNRECOGNIZED"


def read_json_snapshot(path, errors):
    if not path.exists():
        return None
    try:
        return json.loads(path.read_bytes())
    except (OSError, ValueError) as exc:
        errors.append({"path": path.name, "error": str(exc)})
        return None


def reported_value(record, key):
    return record.get(key) if isinstance(record, dict) else None


def inventory(directory):
    files = []
    errors = []
    for path in sorted(directory.iterdir(), key=lambda value: value.name):
        if path.name == "terminal.json":
            continue
        if path.is_symlink():
            files.append({"path": path.name, "kind": "SYMLINK", "target": os.readlink(path)})
        elif path.is_file():
            files.append({"path": path.name, "kind": classification(path.name),
                          "sha256": file_digest(path), "size_bytes": path.stat().st_size})
        else:
            files.append({"path": path.name, "kind": "UNRECOGNIZED_DIRECTORY"})
    checkpoint = read_json_snapshot(directory / "checkpoint.json", errors)
    progress = read_json_snapshot(directory / "progress.json", errors)
    manifest = read_json_snapshot(directory / "manifest.json", errors)
    runtime = read_json_snapshot(directory / "runtime.json", errors)
    worker_result = read_json_snapshot(directory / "worker-result.json", errors)
    worker_error = read_json_snapshot(directory / "worker-error.json", errors)
    oracle_files = [item["path"] for item in files if item["kind"] == "IMMUTABLE_ORACLE"]
    step_files = [item["path"] for item in files if item["kind"] == "IMMUTABLE_STEP"]
    # This is a description of the worker's checkpoint, not an independent
    # chain or certificate check. Preserve every canonical file outside it.
    last_step = reported_value(checkpoint, "last_complete_step")
    last_step_name = reported_value(last_step, "file")
    prefix_length = 0
    if isinstance(last_step_name, str) and STEP_PATTERN.fullmatch(last_step_name):
        prefix_length = int(last_step_name[5:9])
        if not 1 <= prefix_length <= 24:
            errors.append({"path": "checkpoint.json", "error": "step index outside frozen range"})
            prefix_length = 0
    elif last_step is not None:
        errors.append({"path": "checkpoint.json", "error": "unrecognized last_complete_step reference"})
    expected_prefix = [f"step-{index:04d}.json" for index in range(1, prefix_length + 1)]
    observed_prefix = [name for name in expected_prefix if name in step_files]
    referenced_oracles = set()
    if reported_value(checkpoint, "current_state") is not None:
        referenced_oracles.add("oracle-0000.json")
    for name in observed_prefix:
        step = read_json_snapshot(directory / name, errors)
        oracle = reported_value(reported_value(step, "oracle"), "file")
        if isinstance(oracle, str) and ORACLE_PATTERN.fullmatch(oracle):
            referenced_oracles.add(oracle)
        else:
            errors.append({"path": name, "error": "unrecognized oracle reference"})
    return {"files": files, "checkpoint": checkpoint, "progress": progress,
            "manifest": manifest, "runtime": runtime, "worker_result": worker_result,
            "worker_error": worker_error, "snapshot_errors": errors,
            "canonical_oracle_files": oracle_files, "canonical_step_files": step_files,
            "observed_canonical_counts": {"oracles": len(oracle_files), "steps": len(step_files)},
            "checkpoint_reported_step_prefix": expected_prefix,
            "observed_checkpoint_step_prefix": observed_prefix,
            "missing_checkpoint_step_files": [name for name in expected_prefix if name not in step_files],
            "checkpoint_transition_oracle_references": sorted(referenced_oracles),
            "oracle_files_outside_checkpoint_transition_prefix": [name for name in oracle_files if name not in referenced_oracles],
            "step_files_outside_checkpoint_prefix": [name for name in step_files if name not in expected_prefix],
            "worker_reported_counts": {"checkpoint": reported_value(checkpoint, "counts"),
                                       "progress": reported_value(progress, "counts"),
                                       "worker_result": reported_value(worker_result, "counts"),
                                       "worker_error": reported_value(worker_error, "counts")},
            "worker_reported_stage": {"checkpoint_phase": reported_value(checkpoint, "phase"),
                                      "checkpoint_stop_reason": reported_value(checkpoint, "stop_reason"),
                                      "progress_stage": reported_value(progress, "stage"),
                                      "progress_oracle_index": reported_value(progress, "oracle_index"),
                                      "progress_lp_role": reported_value(progress, "lp_role"),
                                      "worker_result_stop_reason": reported_value(worker_result, "stop_reason")},
            "prefix_scope": "Checkpoint-reported transition prefix only; all complete orphan oracle and step files remain archived for independent acceptance",
            "partial_files": [item["path"] for item in files if item["kind"] == "PARTIAL_TEMPORARY"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=Path(__file__).resolve().parent / "direction_kernel_global_artifact")
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use pinned Python 3.13.2 through uv")
    directory = args.output_dir.resolve()
    if directory.exists():
        raise SystemExit(f"Refusing to overwrite an existing run directory: {directory}")
    source = Path(__file__).resolve()
    worker = source.with_name("direction_kernel_global.py")
    protocol = worker.with_suffix(".md")
    theory = source.with_name("direction_kernel_rounding.md")
    acceptor = source.with_name("direction_kernel_global_accept.py")
    acceptance_protocol = acceptor.with_suffix(".md")
    worker_hash, protocol_hash = file_digest(worker), file_digest(protocol)
    require(file_digest(SAGE_LAUNCHER) == SAGE_LAUNCHER_SHA256, "Frozen Sage launcher changed")
    require(file_digest(SAGE_PYTHON) == SAGE_PYTHON_SHA256, "Frozen Sage Python binary changed")
    require(file_digest(theory) == THEORY_SHA256, "Frozen kernel theory changed")
    argv = [str(SAGE_LAUNCHER), "-python", str(worker), "--output-dir", str(directory),
            "--expect-source-sha256", worker_hash, "--expect-protocol-sha256", protocol_hash]
    frozen = {"supervisor_source_sha256": file_digest(source), "worker_source_sha256": worker_hash,
              "worker_protocol_sha256": protocol_hash, "python_version": platform.python_version(),
              "python_executable": sys.executable, "python_executable_sha256": file_digest(Path(sys.executable)),
              "sage_launcher": str(SAGE_LAUNCHER), "sage_launcher_sha256": file_digest(SAGE_LAUNCHER),
              "sage_python_executable": str(SAGE_PYTHON.resolve()), "sage_python_executable_sha256": SAGE_PYTHON_SHA256,
              "expected_sage_version": "10.9", "expected_sage_python_version": "3.14.3", "theory_sha256": THEORY_SHA256,
              "acceptor_source_sha256": file_digest(acceptor) if acceptor.is_file() else None,
              "acceptor_protocol_sha256": file_digest(acceptance_protocol) if acceptance_protocol.is_file() else None,
              "platform": platform.platform(), "argv": argv, "environment_overrides": ENVIRONMENT_OVERRIDES,
              "wall_seconds": WALL_SECONDS, "term_grace_seconds": TERM_GRACE_SECONDS,
              "kill_reap_seconds": KILL_REAP_SECONDS, "restarts": 0}
    directory.mkdir()
    process = None
    events = []
    stop_requests = []
    failure = None
    deadline_fired = False
    launch_started = None
    launch_completed = None
    process_result = {"return_code": None, "leader_reaped": False,
                      "process_group_exists": False, "terminal_poll_monotonic": None}
    started = time.monotonic()
    deadline = started + WALL_SECONDS
    metadata = {"schema": SCHEMA, "frozen": frozen, "started_utc": utc(), "started_monotonic": started,
                "deadline_monotonic": deadline, "output_directory": str(directory),
                "budget_scope": "Sage startup, all worker controls and target work, and worker snapshot writes",
                "deadline_semantics": "Terminate at the first scheduled observation of the deadline; raw worker status alone does not establish durable publication before the boundary"}
    atomic_new_json(directory / "supervisor.json", metadata)
    environment = os.environ.copy()
    environment.update(ENVIRONMENT_OVERRIDES)
    reason = "NOT_LAUNCHED"
    with (directory / "stdout.log").open("xb") as stdout, (directory / "stderr.log").open("xb") as stderr:
        def request_stop(sig, frame):
            stop_requests.append({"signal": signal.Signals(sig).name, "monotonic": time.monotonic(), "utc": utc()})

        old_handlers = {sig: signal.signal(sig, request_stop) for sig in (signal.SIGTERM, signal.SIGINT)}
        try:
            if stop_requests:
                reason = "EXTERNAL_INTERRUPT"
            elif time.monotonic() >= deadline:
                deadline_fired = True
                reason = "DEADLINE_BEFORE_LAUNCH"
            else:
                launch_started = time.monotonic()
                process = subprocess.Popen(argv, cwd=source.parent.parent, env=environment,
                                           stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                           start_new_session=True)
                launch_completed = time.monotonic()
                print(json.dumps({"event": "launched", "pid": process.pid, "pgid": process.pid,
                                  "started_monotonic": started, "deadline_monotonic": deadline}), flush=True)
                while True:
                    if stop_requests:
                        reason = "EXTERNAL_INTERRUPT"
                        break
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        deadline_fired = True
                        reason = "DEADLINE"
                        break
                    if process.poll() is not None:
                        reason = "WORKER_EXITED"
                        break
                    time.sleep(min(POLL_SECONDS, remaining))
        except BaseException:
            failure = traceback.format_exc()
            reason = "SUPERVISOR_ERROR" if process is not None else "LAUNCH_ERROR"
        finally:
            if process is not None:
                cleanup_reason = reason
                if reason == "WORKER_EXITED" and process_group_exists(process.pid):
                    cleanup_reason = "WORKER_EXITED_WITH_RESIDUAL_GROUP"
                process_result = stop_and_reap(process, cleanup_reason, events, started)
            for sig, handler in old_handlers.items():
                signal.signal(sig, handler)
    stopped = time.monotonic()
    if process is not None and (not process_result["leader_reaped"] or process_result["process_group_exists"]):
        reason = "CLEANUP_INCOMPLETE"
    finalize_started = time.monotonic()
    records = inventory(directory)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    terminal = {"schema": SCHEMA, "status": reason, "frozen": frozen,
                "started_monotonic": started, "deadline_monotonic": deadline,
                "launch_started_monotonic": launch_started, "launch_completed_monotonic": launch_completed,
                "pid": None if process is None else process.pid, "pgid": None if process is None else process.pid,
                "deadline_fired": deadline_fired, "signals": events, "process": process_result,
                "external_stop_requests": stop_requests,
                "worker_lifecycle_wall_seconds": stopped - started, "finished_worker_utc": utc(),
                "supervisor_error": failure, "records": records,
                "child_resource": {"user_cpu_seconds": usage.ru_utime, "system_cpu_seconds": usage.ru_stime,
                                   "maximum_rss_native": usage.ru_maxrss,
                                   "rss_unit": "bytes" if sys.platform == "darwin" else "KiB"},
                "record_scope": "Canonical files and raw checkpoint/progress are inventoried, not mathematically accepted; temporary files are incomplete",
                "records_observed_after_group_exit": process is not None and process_result["leader_reaped"] and not process_result["process_group_exists"],
                "deadline_semantics": metadata["deadline_semantics"],
                "mathematical_acceptance_claim": False, "finalization_scope": "Posttermination file hashing and terminal serialization only"}
    atomic_new_json(directory / "terminal.json", terminal)
    print(json.dumps({"status": reason, "return_code": process_result["return_code"],
                      "leader_reaped": process_result["leader_reaped"], "process_group_exists": process_result["process_group_exists"],
                      "deadline_fired": deadline_fired, "finalization_wall_seconds": time.monotonic() - finalize_started,
                      "terminal_sha256": file_digest(directory / "terminal.json"), "output_directory": str(directory)}), flush=True)
    if reason in {"LAUNCH_ERROR", "SUPERVISOR_ERROR", "EXTERNAL_INTERRUPT", "CLEANUP_INCOMPLETE"}:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
