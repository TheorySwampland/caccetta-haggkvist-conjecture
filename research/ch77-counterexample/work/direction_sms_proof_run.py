"""One frozen ordinary-CaDiCaL proof attempt and one conditional DRAT check.

Run with uv's Python 3.13.2. Preparation reconstructs one accepted formula;
no historical graph, LP, control or orbit computation is repeated. Native
phases have separate process groups and bounded cleanup. Raw proofs, including
partial proofs, remain in the new archive. Existing evidence is read only.
"""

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


HERE = Path(__file__).resolve().parent
BASELINE = "7b380d45044e784dd3e39e4aae1eb87aafd2640f"
RECEIPT_SHA = "115354b6ac698aa3b096903b799654a9f681038ac7031c064db1dab1ec83fc52"
ACCEPTOR_SHA = "73421f9b2190a797db376fa854fa2b9bc7335b73ce5b2e9c39a3e89e5d1be869"
CLEANUP_SHA = "62048d210052421fc7136374909a6eb663e293464424b6e9221894e425eaec6d"
TOOLS_SHA = "c97d9bba11dc6bb3ecede03c37a4d8398c1a0e5786bda6de6bb559d76358ac74"
FINAL_SHA = "0dbf6223042292c85ce1fd0b405567ed3163c27769e8648ebf0a603fee926105"
TOOL_HASHES = {
    "/opt/homebrew/bin/cadical": "601c9fa8ba5d09fd81bb00c89b3e54832f138bccc3422bd8652e8cda4d74d1fa",
    "/Users/Reiko/.local/bin/drat-trim": "f58f63b0f76945d4c4c9ff6e87afaf870f579e67c0f7cca589492df8fc7ebd47"}
LIMITS = {"preparation_seconds": 30.0, "generation_seconds": 60.0, "checking_seconds": 120.0,
          "byte_cap": 33554432, "poll_seconds": 0.02, "term_grace_seconds": 1.0, "kill_reap_seconds": 2.0}
sys.dont_write_bytecode = True


class StageStop(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def binding(path, tick=lambda: None):
    path = Path(path)
    digest, size = sha256(), 0
    with path.open("rb") as stream:
        remaining = os.fstat(stream.fileno()).st_size
        while remaining:
            block = stream.read(min(1 << 20, remaining))
            require(bool(block), "file shrank during hashing: " + str(path))
            tick()
            digest.update(block)
            size += len(block)
            remaining -= len(block)
        require(stream.read(1) == b"", "file grew during hashing: " + str(path))
    tick()
    return {"path": str(path.absolute()), "sha256": digest.hexdigest(), "bytes": size}


def check_binding(item, tick):
    require(Path(item["path"]).is_absolute(), "binding path must be absolute")
    actual = binding(item["path"], tick)
    require(all(actual[key] == item[key] for key in ("sha256", "bytes")), "changed binding: " + item["path"])
    return actual


def load(path):
    return json.loads(Path(path).read_bytes())


def json_write(path, value, exclusive=True):
    raw = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    if exclusive:
        os.link(temporary, path)
        temporary.unlink()
    else:
        temporary.replace(path)


def cnf_bytes(variables, clauses):
    return (f"p cnf {variables} {len(clauses)}\n" +
            "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses)).encode()


def imported(path, name, expected):
    require(binding(path)["sha256"] == expected, "helper source changed")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_inputs(freeze, tick):
    require(freeze["schema"] == "ch77-sms-proof-freeze-v1" and freeze["baseline_commit"] == BASELINE,
            "wrong proof freeze")
    require(freeze["limits"] == LIMITS, "changed selected limits")
    source_names = {"direction_sms_proof_run.py", "direction_sms_proof_accept.py", "direction_sms_proof.md",
                    "direction_kernel_global_run.py", "direction_sms_packing_accept.py"}
    require({Path(item["path"]) for item in freeze["sources"]} == {HERE / name for name in source_names},
            "wrong five-source scope")
    require(len(freeze["tools"]) == 2 and len(freeze["inputs"]) == 2, "wrong tool/input scope")
    require({item["path"]: item["sha256"] for item in freeze["tools"]} == TOOL_HASHES, "wrong native tools")
    require(freeze["cadical"] == "/opt/homebrew/bin/cadical" and
            freeze["drat_trim"] == "/Users/Reiko/.local/bin/drat-trim", "wrong native commands")
    entries = freeze["sources"] + freeze["tools"] + freeze["inputs"]
    require(len({item["path"] for item in entries}) == len(entries), "duplicate freeze binding")
    for item in entries:
        check_binding(item, tick)
    inputs = {item["path"]: item for item in freeze["inputs"]}
    require(inputs[freeze["packing_acceptance"]]["sha256"] == RECEIPT_SHA, "wrong accepted predecessor")
    require(inputs[freeze["tool_provenance"]]["sha256"] == TOOLS_SHA, "wrong installed-tool provenance")
    provenance = load(freeze["tool_provenance"])
    require(provenance["schema"] == "ch77-sms-proof-tool-provenance-v1" and
            provenance["tools"] == freeze["tools"] and len(provenance["installed_metadata"]) == 3,
            "tool provenance mismatch")
    for item in provenance["installed_metadata"]:
        check_binding(item, tick)
        require(Path(item["path"]).read_bytes() == item["content"].encode(), "installed metadata text changed")
    receipt = load(freeze["packing_acceptance"])
    require(receipt["schema"] == "ch77-sms-packing-acceptance-v1" and receipt["mode"] == "target" and
            receipt["status"] == "CHECKED_SAVED_EVIDENCE" and receipt["acceptor_sha256"] == ACCEPTOR_SHA,
            "predecessor acceptance identity")
    require(receipt["counts_from_saved_rounds"] == {"sat_calls_started": 24, "lp_calls_started": 46,
            "completed_pairs": 23, "cuts_completed": 23}, "predecessor counts")
    require(receipt["worker_reported_result"]["status"] == "solver_UNSAT_UNVERIFIED" and
            receipt["solver_UNSAT_proof_checked"] is False, "predecessor proof status")
    for old in (receipt["source_bindings"], receipt["inherited_control"]["source_bindings"]):
        for item in old["sources"] + old["tools"] + old["inputs"]:
            check_binding(item, tick)
    old_control = load(receipt["inherited_control"]["binding"]["path"])
    check_binding(receipt["inherited_control"]["binding"], tick)
    require(old_control["schema"] == "ch77-sms-acceptance-v1" and old_control["mode"] == "control" and
            old_control["control_passed"] is True and old_control["status"] == "CHECKED_SAVED_EVIDENCE" and
            old_control["source_bindings"] == receipt["inherited_control"]["source_bindings"], "inherited control mismatch")
    archive = Path(freeze["packing_artifact"])
    require(archive.is_absolute() and archive.is_dir(), "missing immutable predecessor archive")
    hashes = receipt["artifact_sha256"]
    require(len(hashes) == 129 and {path.name for path in archive.iterdir()} == set(hashes), "predecessor inventory scope")
    terminal = load(archive / "terminal.json")
    require(terminal["artifact_sha256"] == {name: value for name, value in hashes.items() if name != "terminal.json"},
            "predecessor terminal inventory mismatch")
    for name, expected in hashes.items():
        path = archive / name
        require(path.is_file() and not path.is_symlink(), "invalid predecessor artifact")
        actual = binding(path, tick)
        require(actual["sha256"] == expected, "changed predecessor artifact: " + name)
        if name != "terminal.json":
            require(actual["bytes"] == terminal["artifact_size_bytes"][name], "predecessor artifact size")
    return {"receipt": receipt, "archive": archive, "provenance": provenance,
            "summary": {"source_bindings": len(freeze["sources"]), "tool_bindings": 2,
                        "input_bindings": 2, "packing_artifact_files": 129,
                        "historical_graph_lp_orbit_replays": 0}}


def prepare_formula(freeze, out, tick):
    validated = validate_inputs(freeze, tick)
    helper = imported(HERE / "direction_sms_packing_accept.py", "sms_packing_proof_helpers", ACCEPTOR_SHA)
    archive = validated["archive"]
    variables, clauses = helper.read_dimacs(archive / "base.cnf")
    require(variables == 495 and len(clauses) == 3292, "accepted base dimensions")
    parts = [binding(archive / "base.cnf", tick)]
    for k in range(23):
        tick()
        record = load(archive / f"round_{k:03d}.json")
        require(record["round"] == k and record["stage"] == "cut_complete", "accepted cut stage")
        path = archive / f"round_{k:03d}.cut.cnf"
        actual = binding(path, tick)
        require(all(actual[key] == record["cut"]["delta_cnf"][key] for key in ("path", "sha256", "bytes")),
                "cut delta binding")
        variables, delta = helper.read_dimacs(path)
        require(variables == 505 + 10 * k and len(delta) == record["cut"]["delta_cnf"]["clauses"] and
                delta == record["cut"]["clauses"], "cut delta contents/header")
        clauses.extend(delta)
        parts.append(actual)
    final = load(archive / "round_023.json")
    require(final["round"] == 23 and final["sat"]["returncode"] == 20 and
            final["sat"]["status"] == "UNSATISFIABLE" and final["stage"] == "input_released", "final native state")
    supplied = cnf_bytes(variables, clauses)
    require(variables == 725 and len(clauses) == 6115 and sha256(supplied).hexdigest() == FINAL_SHA and
            final["cnf"]["sha256"] == FINAL_SHA and len(supplied) == final["cnf"]["bytes"], "final supplied CNF mismatch")
    witness_path = archive / "round_023.witness.json"
    witness_binding = binding(witness_path, tick)
    require(witness_binding == final["sat"]["witness"], "final witness binding")
    witness = load(witness_path)
    require(set(witness) == {"sym_clauses"} and len(witness["sym_clauses"]) == 706, "final witness count")
    symmetry = []
    for item in witness["sym_clauses"]:
        tick()
        symmetry.append(helper.symmetry_witness(item, 10))
    augmented = cnf_bytes(variables, clauses + symmetry)
    tick()
    with (out / "input.cnf").open("xb") as stream:
        stream.write(augmented)
    formula = {"schema": "ch77-sms-proof-formula-v1", "packing_acceptance": binding(freeze["packing_acceptance"], tick),
        "accepted_parts": parts, "accepted_final_round": binding(archive / "round_023.json", tick),
        "supplied_formula": {"variables": 725, "clauses": 6115, "bytes": len(supplied), "sha256": FINAL_SHA},
        "symmetry_witness": witness_binding, "symmetry_clauses": symmetry, "symmetry_witnesses_checked": 706,
        "input_cnf": {**binding(out / "input.cnf", tick), "variables": 725, "clauses": 6821},
        "validation": validated["summary"], "scope": "One exact reconstructed CNF; no graph-domain exclusion claimed by driver"}
    json_write(out / "formula.json", formula)
    tick()
    return formula


def run(args):
    require(platform.python_version() == "3.13.2", "Use uv Python 3.13.2")
    out = args.out
    require(out.is_absolute() and args.bindings.is_absolute(), "absolute archive/freeze paths required")
    require(not out.exists(), "refusing existing proof archive")
    out.mkdir()
    started = time.monotonic()
    stop_requests, phase_records, error = [], {}, None
    freeze, formula, cleanup = None, None, None
    status = "PREPARATION_INCOMPLETE"

    def stop_request(sig, frame):
        stop_requests.append({"signal": signal.Signals(sig).name, "monotonic": time.monotonic()})

    def preparation_alarm(sig, frame):
        raise StageStop("PREPARATION_DEADLINE")

    def archive_bytes():
        require(all(path.is_file() and not path.is_symlink() for path in out.iterdir()), "nonflat or symlink archive")
        return sum(path.stat().st_size for path in out.iterdir())

    def progress(stage, record=None):
        json_write(out / "progress.json", {"stage": stage, "record": record,
                   "monotonic": time.monotonic(), "external_stop_requests": stop_requests}, exclusive=False)

    def guard(deadline):
        if stop_requests:
            raise StageStop("EXTERNAL_INTERRUPT")
        if time.monotonic() >= deadline:
            raise StageStop("DEADLINE")
        if archive_bytes() > LIMITS["byte_cap"]:
            raise StageStop("ARTIFACT_CAP")

    def native_phase(name, command, seconds, expected_input, expected_proof=None):
        begun = time.monotonic()
        deadline = begun + seconds
        record = {"schema": "ch77-sms-proof-phase-v1", "phase": name, "command": command,
            "started_monotonic": begun, "deadline_monotonic": deadline, "wall_seconds": seconds,
            "byte_cap": LIMITS["byte_cap"], "poll_seconds": LIMITS["poll_seconds"],
            "term_grace_seconds": 1.0, "kill_reap_seconds": 2.0, "signals": [], "pid": None, "pgid": None,
            "input_before": None, "proof_before": None, "maximum_observed_bytes": archive_bytes(),
            "cap_observation": None, "validation": None, "error": None, "status": "NOT_LAUNCHED"}
        process = None
        phase_records[name] = record
        native_stdout, native_stderr = out / (name + ".stdout"), out / (name + ".stderr")
        progress(name + "_validation", record)
        try:
            checked = validate_inputs(freeze, lambda: guard(deadline))
            record["validation"] = checked["summary"]
            record["input_before"] = check_binding(expected_input, lambda: guard(deadline))
            if expected_proof is not None:
                record["proof_before"] = check_binding(expected_proof, lambda: guard(deadline))
            else:
                require(not (out / "proof.drat").exists(), "refusing existing proof")
            with native_stdout.open("xb") as stdout, native_stderr.open("xb") as stderr:
                guard(deadline)
                record["launch_started_monotonic"] = time.monotonic()
                process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                           start_new_session=True, cwd=out)
                record.update(pid=process.pid, pgid=process.pid, status="RUNNING",
                              launch_completed_monotonic=time.monotonic())
                progress(name + "_running", record)
                while True:
                    observed, size = time.monotonic(), archive_bytes()
                    record["maximum_observed_bytes"] = max(record["maximum_observed_bytes"], size)
                    if size > LIMITS["byte_cap"]:
                        record["cap_observation"] = {"monotonic": observed, "bytes": size}
                        raise StageStop("ARTIFACT_CAP")
                    guard(deadline)
                    if process.poll() is not None:
                        record["status"] = "NORMAL_RETURN"
                        break
                    time.sleep(min(LIMITS["poll_seconds"], max(0.0, deadline - time.monotonic())))
        except StageStop as exc:
            record["status"] = str(exc)
            if str(exc) == "ARTIFACT_CAP" and record["cap_observation"] is None:
                record["cap_observation"] = {"monotonic": time.monotonic(), "bytes": archive_bytes()}
        except BaseException:
            record["status"], record["error"] = "PHASE_ERROR", traceback.format_exc()
        finally:
            record["process"] = {"return_code": None, "leader_reaped": False, "process_group_exists": False,
                                 "terminal_poll_monotonic": time.monotonic()}
            if process is not None:
                record["process"] = cleanup.stop_and_reap(process, record["status"], record["signals"], begun)
                if not record["process"]["leader_reaped"] or record["process"]["process_group_exists"]:
                    record["status"] = "CLEANUP_INCOMPLETE"
            record["finished_monotonic"] = time.monotonic()
            record["lifecycle_seconds"] = record["finished_monotonic"] - begun
        record.update(input_after=None, proof_after=None, stdout=None, stderr=None)
        try:
            record["input_after"] = binding(out / "input.cnf")
            if not record["process"]["process_group_exists"]:
                record["proof_after"] = binding(out / "proof.drat") if (out / "proof.drat").is_file() else None
                record["stdout"] = binding(native_stdout) if native_stdout.is_file() else None
                record["stderr"] = binding(native_stderr) if native_stderr.is_file() else None
        except BaseException:
            record["status"], record["error"] = "POSTPROCESS_ERROR", traceback.format_exc()
        record["input_unchanged"] = record["input_before"] == record["input_after"]
        record["proof_unchanged"] = expected_proof is not None and record["proof_before"] == record["proof_after"]
        expected_line = "s UNSATISFIABLE" if name == "generation" else "s VERIFIED"
        record["required_output_line"] = expected_line
        record["required_output_line_present"] = record["stdout"] is not None and expected_line in native_stdout.read_text(errors="replace").splitlines()
        record["maximum_observed_bytes"] = max(record["maximum_observed_bytes"], archive_bytes())
        normal = record["status"] == "NORMAL_RETURN" and not record["signals"] and not stop_requests
        proof_ready = record["proof_after"] is not None and record["proof_after"]["bytes"] > 0
        record["phase_passed"] = bool(normal and record["input_unchanged"] and record["required_output_line_present"] and
            record["process"]["return_code"] == (20 if name == "generation" else 0) and proof_ready and
            (name == "generation" or record["proof_unchanged"]) and record["maximum_observed_bytes"] <= LIMITS["byte_cap"])
        json_write(out / (name + ".json"), record)
        progress(name + "_finished", record)
        return record

    handlers = {sig: signal.signal(sig, stop_request) for sig in (signal.SIGINT, signal.SIGTERM)}
    old_alarm = signal.signal(signal.SIGALRM, preparation_alarm)
    preparation = {"schema": "ch77-sms-proof-preparation-v1", "started_monotonic": started,
                   "deadline_monotonic": started + LIMITS["preparation_seconds"], "wall_seconds": 30.0,
                   "status": "RUNNING", "error": None}
    try:
        signal.setitimer(signal.ITIMER_REAL, max(0.001, preparation["deadline_monotonic"] - time.monotonic()))
        freeze_raw = args.bindings.read_bytes()
        freeze = json.loads(freeze_raw)
        with (out / "bindings.json").open("xb") as stream:
            stream.write(freeze_raw)
        progress("preparation_running", preparation)
        formula = prepare_formula(freeze, out, lambda: guard(preparation["deadline_monotonic"]))
        cleanup = imported(HERE / "direction_kernel_global_run.py", "sms_proof_cleanup", CLEANUP_SHA)
        guard(preparation["deadline_monotonic"])
        preparation["status"] = "COMPLETE"
    except BaseException:
        preparation["status"], preparation["error"] = "PREPARATION_INCOMPLETE", traceback.format_exc()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_alarm)
        preparation["finished_monotonic"] = time.monotonic()
        preparation["elapsed_seconds"] = preparation["finished_monotonic"] - started
        preparation["artifact_bytes"] = archive_bytes()
        json_write(out / "preparation.json", preparation)
    try:
        if preparation["status"] == "COMPLETE":
            status = "GENERATION_UNVERIFIED"
            generation = native_phase("generation", [freeze["cadical"], str(out / "input.cnf"), str(out / "proof.drat")],
                                      LIMITS["generation_seconds"], formula["input_cnf"])
            if generation["phase_passed"]:
                status = "CHECKING_UNVERIFIED"
                checking = native_phase("checking", [freeze["drat_trim"], str(out / "input.cnf"), str(out / "proof.drat")],
                    LIMITS["checking_seconds"], formula["input_cnf"], generation["proof_after"])
                if checking["phase_passed"]:
                    status = "VERIFIED_FIXED_CNF"
    except BaseException:
        error = traceback.format_exc()
    finally:
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
    progress("finished", {"status": status})
    inventory = {path.name: binding(path) for path in sorted(out.iterdir()) if path.is_file() and path.name != "terminal.json"}
    terminal = {"schema": "ch77-sms-proof-run-v1", "status": status, "baseline_commit": BASELINE,
        "source": binding(__file__), "runtime": {"python_version": platform.python_version(), "executable": binding(sys.executable)},
        "limits": LIMITS, "started_monotonic": started, "finished_monotonic": time.monotonic(),
        "preparation_status": preparation["status"], "generation_calls": int("generation" in phase_records and phase_records["generation"]["pid"] is not None),
        "checking_calls": int("checking" in phase_records and phase_records["checking"]["pid"] is not None),
        "phase_records": phase_records,
        "verified_fixed_cnf": status == "VERIFIED_FIXED_CNF", "graph_domain_exclusion_claimed": False,
        "external_stop_requests": stop_requests, "error": error, "artifact_inventory": inventory,
        "artifact_bytes_before_terminal": archive_bytes(), "historical_graph_lp_orbit_replays": 0,
        "finalization_scope": "Posttermination hashing and terminal serialization; raw partial proof retained",
        "scope": "Only external checking of one bound fixed CNF; graph-domain implication belongs to the reviewed protocol"}
    json_write(out / "terminal.json", terminal)
    return terminal


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--bindings", type=Path, required=True)
    result = run(parser.parse_args())
    print(json.dumps({key: result[key] for key in ("status", "generation_calls", "checking_calls", "verified_fixed_cnf")}))
