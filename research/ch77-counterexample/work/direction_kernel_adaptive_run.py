"""Supervise the selected adaptive kernel correction once, under 60 seconds.

Use pinned Python 3.13.2 through uv. Only a fresh output directory is selectable.
The hash-checked predecessor supervisor supplies process cleanup and atomic file
helpers. Neither mathematical worker is imported by this supervisor.
"""

import argparse
from hashlib import sha256
import importlib.util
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


SCHEMA = "ch77-kernel-adaptive-supervisor-v1"
PRIMITIVES_SHA256 = "62048d210052421fc7136374909a6eb663e293464424b6e9221894e425eaec6d"
PREDECESSOR_ACCEPTANCE_SHA256 = "2539a5d27e649a230b800e43b315d922ed4ec43a28182289c961547fa3333dcb"
INHERITED_PATTERN = re.compile(r"reused-oracle-000[01]\.json\Z")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def file_digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load_primitives(directory):
    path = directory / "direction_kernel_global_run.py"
    require(file_digest(path) == PRIMITIVES_SHA256, "Frozen supervisor primitives changed")
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("ch77_frozen_kernel_supervisor", path)
    require(spec is not None and spec.loader is not None, "Cannot load supervisor primitives")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper


def predecessor_binding(directory, helper):
    path = directory / "direction_kernel_global_accept.json"
    require(file_digest(path) == PREDECESSOR_ACCEPTANCE_SHA256, "Frozen predecessor acceptance changed")
    accepted = json.loads(path.read_bytes())
    require(accepted["status"] == "ACCEPTED", "Predecessor was not independently accepted")
    original = directory / "direction_kernel_global_artifact"
    expected_files = accepted["artifact_sha256"]
    require(len(expected_files) == 13, "Unexpected predecessor artifact count")
    require(sorted(item.name for item in original.iterdir()) == sorted(expected_files),
            "Original artifact directory changed")
    for name, expected in expected_files.items():
        require(helper.file_digest(original / name) == expected, f"Original artifact changed: {name}")
    for name, expected in accepted["source_bindings"].items():
        require(helper.file_digest(directory / name) == expected, f"Accepted original source changed: {name}")
    return {"acceptance": {"path": str(path), "sha256": PREDECESSOR_ACCEPTANCE_SHA256},
            "artifact_directory": str(original), "artifact_sha256": expected_files,
            "source_bindings": accepted["source_bindings"],
            "inherited_initial_oracle": {"file": "oracle-0000.json",
                                         "sha256": expected_files["oracle-0000.json"]},
            "inherited_first_gradient_oracle": {"file": "oracle-0001.json",
                                                "sha256": expected_files["oracle-0001.json"]}}


def inventory(directory, helper):
    files, errors = [], []
    for path in sorted(directory.iterdir(), key=lambda item: item.name):
        if path.name == "terminal.json":
            continue
        if path.is_symlink():
            files.append({"path": path.name, "kind": "SYMLINK", "target": os.readlink(path)})
        elif path.is_file():
            kind = helper.classification(path.name)
            if INHERITED_PATTERN.fullmatch(path.name):
                kind = "IMMUTABLE_INHERITED_ORACLE"
            elif path.name == "reuse.json":
                kind = "IMMUTABLE_WORKER_RECORD"
            files.append({"path": path.name, "kind": kind,
                          "sha256": helper.file_digest(path), "size_bytes": path.stat().st_size})
        else:
            files.append({"path": path.name, "kind": "UNRECOGNIZED_DIRECTORY"})
    names = {"checkpoint": "checkpoint.json", "progress": "progress.json",
             "manifest": "manifest.json", "runtime": "runtime.json", "reuse": "reuse.json",
             "worker_result": "worker-result.json", "worker_error": "worker-error.json"}
    snapshots = {key: helper.read_json_snapshot(directory / name, errors) for key, name in names.items()}
    value = helper.reported_value
    checkpoint, progress = snapshots["checkpoint"], snapshots["progress"]
    oracle_files = [item["path"] for item in files if item["kind"] == "IMMUTABLE_ORACLE"]
    inherited_files = [item["path"] for item in files if item["kind"] == "IMMUTABLE_INHERITED_ORACLE"]
    step_files = [item["path"] for item in files if item["kind"] == "IMMUTABLE_STEP"]
    last_step = value(checkpoint, "last_complete_step")
    last_step_name = value(last_step, "file")
    prefix_length = 0
    if isinstance(last_step_name, str) and helper.STEP_PATTERN.fullmatch(last_step_name):
        prefix_length = int(last_step_name[5:9])
        if not 1 <= prefix_length <= 24:
            errors.append({"path": "checkpoint.json", "error": "step index outside frozen range"})
            prefix_length = 0
    elif last_step is not None:
        errors.append({"path": "checkpoint.json", "error": "unrecognized last_complete_step reference"})
    expected_prefix = [f"step-{index:04d}.json" for index in range(1, prefix_length + 1)]
    observed_prefix = [name for name in expected_prefix if name in step_files]
    referenced_oracles = set()
    if value(checkpoint, "current_state") is not None:
        referenced_oracles.add("reused-oracle-0000.json")
    for name in observed_prefix:
        step = helper.read_json_snapshot(directory / name, errors)
        oracle = value(value(step, "oracle"), "file")
        if isinstance(oracle, str) and (helper.ORACLE_PATTERN.fullmatch(oracle)
                                        or INHERITED_PATTERN.fullmatch(oracle)):
            referenced_oracles.add(oracle)
        else:
            errors.append({"path": name, "error": "unrecognized oracle reference"})
    counter_sources = ("checkpoint", "progress", "worker_result", "worker_error", "reuse")
    return {"files": files, **snapshots, "snapshot_errors": errors,
            "canonical_oracle_files": oracle_files, "canonical_inherited_oracle_files": inherited_files,
            "canonical_step_files": step_files,
            "observed_canonical_counts": {"oracles": len(oracle_files), "inherited_oracles": len(inherited_files),
                                          "steps": len(step_files)},
            "checkpoint_reported_step_prefix": expected_prefix,
            "observed_checkpoint_step_prefix": observed_prefix,
            "missing_checkpoint_step_files": [name for name in expected_prefix if name not in step_files],
            "checkpoint_transition_oracle_references": sorted(referenced_oracles),
            "oracle_files_outside_checkpoint_transition_prefix": [name for name in oracle_files if name not in referenced_oracles],
            "inherited_oracle_files_outside_checkpoint_transition_prefix": [name for name in inherited_files if name not in referenced_oracles],
            "step_files_outside_checkpoint_prefix": [name for name in step_files if name not in expected_prefix],
            "worker_reported_counts": {key: value(snapshots[key], "counts") for key in counter_sources},
            "worker_reported_cumulative_counts": {key: value(snapshots[key], "cumulative_counts") for key in counter_sources},
            "worker_reported_stage": {"checkpoint_phase": value(checkpoint, "phase"),
                                      "checkpoint_stop_reason": value(checkpoint, "stop_reason"),
                                      "progress_stage": value(progress, "stage"),
                                      "progress_oracle_index": value(progress, "oracle_index"),
                                      "progress_lp_role": value(progress, "lp_role"),
                                      "worker_result_stop_reason": value(snapshots["worker_result"], "stop_reason")},
            "prefix_scope": "Checkpoint-reported prefix only; inherited copies are prior accepted evidence, and all complete records outside the prefix remain archived",
            "partial_files": [item["path"] for item in files if item["kind"] == "PARTIAL_TEMPORARY"]}


def main():
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=Path(__file__).resolve().parent / "direction_kernel_adaptive_artifact")
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use pinned Python 3.13.2 through uv")
    directory = args.output_dir.resolve()
    require(not directory.exists(), f"Refusing to overwrite an existing run directory: {directory}")
    source = Path(__file__).resolve()
    helper = load_primitives(source.parent)
    predecessor = predecessor_binding(source.parent, helper)
    worker = source.with_name("direction_kernel_adaptive.py")
    protocol = worker.with_suffix(".md")
    theory = source.with_name("direction_kernel_rounding.md")
    step_theory = source.with_name("direction_kernel_step.md")
    acceptor = source.with_name("direction_kernel_adaptive_accept.py")
    acceptance_protocol = acceptor.with_suffix(".md")
    worker_hash, protocol_hash = helper.file_digest(worker), helper.file_digest(protocol)
    require(helper.file_digest(helper.SAGE_LAUNCHER) == helper.SAGE_LAUNCHER_SHA256, "Frozen Sage launcher changed")
    require(helper.file_digest(helper.SAGE_PYTHON) == helper.SAGE_PYTHON_SHA256, "Frozen Sage Python changed")
    require(helper.file_digest(theory) == helper.THEORY_SHA256, "Frozen kernel theory changed")
    argv = [str(helper.SAGE_LAUNCHER), "-python", str(worker), "--output-dir", str(directory),
            "--expect-source-sha256", worker_hash, "--expect-protocol-sha256", protocol_hash]
    frozen = {"supervisor_source_sha256": helper.file_digest(source), "supervisor_primitives_sha256": PRIMITIVES_SHA256,
              "worker_source_sha256": worker_hash, "worker_protocol_sha256": protocol_hash,
              "python_version": platform.python_version(), "python_executable": sys.executable,
              "python_executable_sha256": helper.file_digest(Path(sys.executable)),
              "sage_launcher": str(helper.SAGE_LAUNCHER), "sage_launcher_sha256": helper.SAGE_LAUNCHER_SHA256,
              "sage_python_executable": str(helper.SAGE_PYTHON.resolve()),
              "sage_python_executable_sha256": helper.SAGE_PYTHON_SHA256,
              "expected_sage_version": "10.9", "expected_sage_python_version": "3.14.3",
              "theory_sha256": helper.THEORY_SHA256, "step_theory_sha256": helper.file_digest(step_theory),
              "acceptor_source_sha256": helper.file_digest(acceptor),
              "acceptor_protocol_sha256": helper.file_digest(acceptance_protocol),
              "predecessor": predecessor, "new_gradient_oracle_limit": 23, "new_lp_solve_limit": 46,
              "inherited_target_oracles": 2, "controls_rerun": False, "old_oracles_rerun": False,
              "platform": platform.platform(), "argv": argv, "environment_overrides": helper.ENVIRONMENT_OVERRIDES,
              "wall_seconds": helper.WALL_SECONDS, "term_grace_seconds": helper.TERM_GRACE_SECONDS,
              "kill_reap_seconds": helper.KILL_REAP_SECONDS, "restarts": 0}
    directory.mkdir()
    process, failure = None, None
    events, stop_requests = [], []
    deadline_fired = False
    launch_started = launch_completed = None
    process_result = {"return_code": None, "leader_reaped": False,
                      "process_group_exists": False, "terminal_poll_monotonic": None}
    deadline = started + helper.WALL_SECONDS
    metadata = {"schema": SCHEMA, "frozen": frozen, "started_utc": helper.utc(), "started_monotonic": started,
                "deadline_monotonic": deadline, "output_directory": str(directory),
                "budget_scope": "Supervisor source and predecessor validation, Sage startup, inherited-record loading, all adaptive worker work and snapshot writes",
                "deadline_semantics": "Terminate at the first scheduled observation of the deadline; raw worker status alone does not establish durable publication before the boundary"}
    helper.atomic_new_json(directory / "supervisor.json", metadata)
    environment = os.environ.copy()
    environment.update(helper.ENVIRONMENT_OVERRIDES)
    reason = "NOT_LAUNCHED"
    with (directory / "stdout.log").open("xb") as stdout, (directory / "stderr.log").open("xb") as stderr:
        def request_stop(sig, frame):
            stop_requests.append({"signal": signal.Signals(sig).name, "monotonic": time.monotonic(), "utc": helper.utc()})

        old_handlers = {sig: signal.signal(sig, request_stop) for sig in (signal.SIGTERM, signal.SIGINT)}
        try:
            if stop_requests:
                reason = "EXTERNAL_INTERRUPT"
            elif time.monotonic() >= deadline:
                deadline_fired, reason = True, "DEADLINE_BEFORE_LAUNCH"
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
                        deadline_fired, reason = True, "DEADLINE"
                        break
                    if process.poll() is not None:
                        reason = "WORKER_EXITED"
                        break
                    time.sleep(min(helper.POLL_SECONDS, remaining))
        except BaseException:
            failure = traceback.format_exc()
            reason = "SUPERVISOR_ERROR" if process is not None else "LAUNCH_ERROR"
        finally:
            if process is not None:
                cleanup_reason = reason
                if reason == "WORKER_EXITED" and helper.process_group_exists(process.pid):
                    cleanup_reason = "WORKER_EXITED_WITH_RESIDUAL_GROUP"
                process_result = helper.stop_and_reap(process, cleanup_reason, events, started)
            for sig, handler in old_handlers.items():
                signal.signal(sig, handler)
    stopped = time.monotonic()
    if process is not None and (not process_result["leader_reaped"] or process_result["process_group_exists"]):
        reason = "CLEANUP_INCOMPLETE"
    finalize_started = time.monotonic()
    records = inventory(directory, helper)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    terminal = {"schema": SCHEMA, "status": reason, "frozen": frozen,
                "started_monotonic": started, "deadline_monotonic": deadline,
                "launch_started_monotonic": launch_started, "launch_completed_monotonic": launch_completed,
                "pid": None if process is None else process.pid, "pgid": None if process is None else process.pid,
                "deadline_fired": deadline_fired, "signals": events, "process": process_result,
                "external_stop_requests": stop_requests,
                "worker_lifecycle_wall_seconds": stopped - started, "finished_worker_utc": helper.utc(),
                "supervisor_error": failure, "records": records,
                "child_resource": {"user_cpu_seconds": usage.ru_utime, "system_cpu_seconds": usage.ru_stime,
                                   "maximum_rss_native": usage.ru_maxrss,
                                   "rss_unit": "bytes" if sys.platform == "darwin" else "KiB"},
                "record_scope": "New canonical files, inherited copies and raw snapshots are inventoried, not mathematically accepted; temporary files are incomplete",
                "records_observed_after_group_exit": process is not None and process_result["leader_reaped"] and not process_result["process_group_exists"],
                "deadline_semantics": metadata["deadline_semantics"],
                "mathematical_acceptance_claim": False, "finalization_scope": "Posttermination file hashing and terminal serialization only"}
    helper.atomic_new_json(directory / "terminal.json", terminal)
    print(json.dumps({"status": reason, "return_code": process_result["return_code"],
                      "leader_reaped": process_result["leader_reaped"], "process_group_exists": process_result["process_group_exists"],
                      "deadline_fired": deadline_fired, "finalization_wall_seconds": time.monotonic() - finalize_started,
                      "terminal_sha256": helper.file_digest(directory / "terminal.json"), "output_directory": str(directory)}), flush=True)
    if reason in {"LAUNCH_ERROR", "SUPERVISOR_ERROR", "EXTERNAL_INTERRUPT", "CLEANUP_INCOMPLETE"}:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
