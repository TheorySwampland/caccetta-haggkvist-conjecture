"""Accept saved evidence from one fixed SMS formula proof attempt.

Standard library only: no solver, proof checker, generator or predecessor import.
Historical mathematical acceptance is reused by immutable hash, not replayed.
Root owns execution after complete source review and freeze.
"""

import argparse
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import platform
import signal
import sys
import time


HERE = Path(__file__).resolve().parent
BASELINE = "7b380d45044e784dd3e39e4aae1eb87aafd2640f"
PACKING_ACCEPT_SHA = "115354b6ac698aa3b096903b799654a9f681038ac7031c064db1dab1ec83fc52"
PACKING_SOURCE_SHA = "73421f9b2190a797db376fa854fa2b9bc7335b73ce5b2e9c39a3e89e5d1be869"
OLD_CONTROL_SHA = "e58d0ac436cbe219b4c43581b5e02ad5280bc55e8b22bc11cf7b5375a68574c6"
SUPPLIED_SHA = "0dbf6223042292c85ce1fd0b405567ed3163c27769e8648ebf0a603fee926105"
BYTE_CAP = 33554432
TOOLS_SHA = "c97d9bba11dc6bb3ecede03c37a4d8398c1a0e5786bda6de6bb559d76358ac74"
CADICAL = Path("/opt/homebrew/bin/cadical")
DRAT_TRIM = Path("/Users/Reiko/.local/bin/drat-trim")
TOOL_HASHES = {
    CADICAL: "601c9fa8ba5d09fd81bb00c89b3e54832f138bccc3422bd8652e8cda4d74d1fa",
    DRAT_TRIM: "f58f63b0f76945d4c4c9ff6e87afaf870f579e67c0f7cca589492df8fc7ebd47"}
LIMITS = {"preparation_seconds": 30, "generation_seconds": 60, "checking_seconds": 120,
          "byte_cap": BYTE_CAP, "poll_seconds": 0.02, "term_grace_seconds": 1, "kill_reap_seconds": 2}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same(actual, expected, message):
    require(actual == expected, message)


def integer(value, message, minimum=0):
    require(type(value) is int and value >= minimum, message)
    return value


def finite(value, message):
    require(type(value) in (float, int) and isfinite(value) and value >= 0, message)
    return value


def duplicate_free(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=duplicate_free,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def digest(path):
    with path.open("rb") as stream:
        value = sha256()
        while block := stream.read(1 << 20):
            value.update(block)
    return value.hexdigest()


def binding(record):
    path = Path(record["path"])
    require(path.is_absolute() and path.is_file(), "bound absolute file unavailable")
    same(path.stat().st_size, integer(record["bytes"], "bound byte count"), "bound size changed")
    same(digest(path), record["sha256"], "bound bytes changed: " + str(path))
    return path


def local(directory, name):
    require(type(name) is str and name == Path(name).name and name not in ("", ".", ".."),
            "artifact must be a flat filename")
    path = directory / name
    require(path.is_file() and not path.is_symlink(), "missing regular artifact: " + name)
    return path


def local_binding(directory, record):
    path = binding(record)
    same(path.parent.resolve(), directory, "artifact binding outside selected archive")
    same(local(directory, path.name), path, "artifact binding identity")
    return path


def canonical_cnf(variables, clauses):
    return (f"p cnf {variables} {len(clauses)}\n" +
            "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses)).encode("ascii")


def read_cnf(path):
    lines = path.read_text(encoding="ascii").splitlines()
    require(lines, "empty DIMACS file")
    header = lines[0].split()
    require(len(header) == 4 and header[:2] == ["p", "cnf"], "exact DIMACS header")
    variables, count = int(header[2]), int(header[3])
    require(variables > 0 and count >= 0, "DIMACS header range")
    clauses = []
    for line in lines[1:]:
        values = [int(token) for token in line.split()]
        require(values and values[-1] == 0 and all(0 < abs(v) <= variables for v in values[:-1]),
                "one complete bounded clause per DIMACS line")
        clauses.append(values[:-1])
    same(len(clauses), count, "DIMACS clause count")
    same(path.read_bytes(), canonical_cnf(variables, clauses), "exact canonical DIMACS bytes")
    return variables, clauses


def symmetry_clause(record):
    require(type(record) is list and len(record) == 2, "symmetry certificate pair")
    literals, permutation = record
    require(type(permutation) is list and len(permutation) == 10 and
            all(type(v) is int for v in permutation) and sorted(permutation) == list(range(10)),
            "new-position to old-vertex permutation")
    require(type(literals) is list, "symmetry literal list")
    for item in literals:
        require(type(item) is list and len(item) == 3, "signed-arc triple")
        sign, u, v = item
        require(type(sign) is int and sign in (-1, 1) and type(u) is int and type(v) is int and
                0 <= u < 10 and 0 <= v < 10 and u != v, "valid signed off-diagonal arc")
    moving = []
    for lower in range(9):
        for orientation in (0, 1):
            for higher in range(lower + 1, 10):
                u, v = (lower, higher) if orientation == 0 else (higher, lower)
                if (permutation[u], permutation[v]) != (u, v):
                    moving.append((u, v))
    k = len(literals) - 2
    require(0 <= k < len(moving), "strict-comparison prefix length")
    for index, (u, v) in enumerate(moving[:k]):
        require(literals[index] in ([-1, u, v], [1, permutation[u], permutation[v]]),
                "prefix must consume its exact nonfixed strip position")
    u, v = moving[k]
    same(literals[k:], [[-1, u, v], [1, permutation[u], permutation[v]]],
         "exact final strict-comparison pair")
    # Falsity forbids an earlier 0-versus-1 comparison and forces a final
    # 1-versus-0 comparison. Thus a falsifying graph cannot be strip-minimal.
    return [sign * (9 * u + v + (1 if v < u else 0)) for sign, u, v in literals]


def predecessor(acceptance_binding):
    same(acceptance_binding["sha256"], PACKING_ACCEPT_SHA, "selected packing acceptance")
    path = binding(acceptance_binding)
    same(path, HERE / "direction_sms_packing_accept.json", "selected predecessor receipt path")
    record = load(path)
    same(record["schema"], "ch77-sms-packing-acceptance-v1", "predecessor schema")
    same(record["status"], "CHECKED_SAVED_EVIDENCE", "predecessor acceptance passed")
    same(record["mode"], "target", "predecessor target mode")
    same(record["acceptor_sha256"], PACKING_SOURCE_SHA, "predecessor independent acceptor identity")
    same(record["counts_from_saved_rounds"], {"sat_calls_started": 24, "lp_calls_started": 46,
         "completed_pairs": 23, "cuts_completed": 23}, "accepted predecessor count scope")
    same(record["worker_reported_result"]["status"], "solver_UNSAT_UNVERIFIED", "predecessor stop")
    same(record["solver_UNSAT_proof_checked"], False, "predecessor did not check a proof")
    same(record["global_exclusion_verified"], False, "predecessor did not establish exclusion")
    frozen = record["source_bindings"]
    entries = frozen["sources"] + frozen["tools"] + frozen["inputs"]
    paths = [binding(item) for item in entries]
    same(len(paths), len(set(paths)), "duplicate predecessor binding")
    same(digest(HERE / "direction_sms_packing_accept.py"), PACKING_SOURCE_SHA,
         "unchanged predecessor acceptor source")
    same(len(frozen["inputs"]), 1, "single inherited control receipt")
    same(frozen["inputs"][0]["sha256"], OLD_CONTROL_SHA, "inherited original control identity")
    control = load(binding(frozen["inputs"][0]))
    same(control["status"], "CHECKED_SAVED_EVIDENCE", "old control acceptance status")
    same(control["control_passed"], True, "old control passed")
    for item in control["source_bindings"]["sources"] + control["source_bindings"]["tools"]:
        binding(item)
    directory = (HERE / "direction_sms_packing_artifact").resolve()
    actual_names = {path.name for path in directory.iterdir()}
    same(actual_names, set(record["artifact_sha256"]), "complete predecessor artifact inventory")
    for name, expected in record["artifact_sha256"].items():
        same(digest(local(directory, name)), expected, "unchanged accepted predecessor artifact: " + name)
    same(len(record["rounds"]), 24, "accepted predecessor round prefix")
    same(record["rounds"][-1]["native_return_code"], 20, "final unverified predecessor return")
    return record, directory


def reconstruct(record, directory):
    manifest = load(local(directory, "manifest.json"))
    base = local_binding(directory, manifest["base_cnf"])
    variables, clauses = read_cnf(base)
    same((variables, len(clauses)), (495, 3292), "accepted initial formula size")
    same(clauses, manifest["base_clauses"], "accepted initial literal sequence")
    for index in range(23):
        accepted = record["rounds"][index]
        same(accepted["round"], index, "accepted cut order")
        same(accepted["worker_stage"], "cut_complete", "cut must be committed")
        require(accepted["cut_checked"] and accepted["matching_pair_checked"], "cut mathematics accepted previously")
        saved = load(local(directory, f"round_{index:03d}.json"))
        delta = local_binding(directory, saved["cut"]["delta_cnf"])
        same(delta.name, f"round_{index:03d}.cut.cnf", "ordered accepted cut filename")
        variables, appended = read_cnf(delta)
        same(variables, 505 + 10 * index, "accepted selector extension")
        same(appended, saved["cut"]["clauses"], "literal accepted cut identity")
        clauses.extend(appended)
    supplied = canonical_cnf(variables, clauses)
    same((variables, len(clauses)), (725, 6115), "complete accepted supplied formula")
    same(sha256(supplied).hexdigest(), SUPPLIED_SHA, "reconstructed final supplied bytes")
    final = load(local(directory, "round_023.json"))
    same(final["cnf"]["sha256"], SUPPLIED_SHA, "bound final native query")
    same(final["cnf"]["bytes"], len(supplied), "bound supplied formula byte length")
    witness_path = local_binding(directory, final["sat"]["witness"])
    same(witness_path.name, "round_023.witness.json", "final-query witness source")
    witnesses = load(witness_path)
    same(set(witnesses), {"sym_clauses"}, "complete final witness JSON schema")
    require(type(witnesses["sym_clauses"]) is list, "final witness list")
    symmetry = [symmetry_clause(item) for item in witnesses["sym_clauses"]]
    same(len(symmetry), 706, "all final-query witnesses checked")
    clauses.extend(symmetry)
    same(len(clauses), 6821, "exact joined fixed formula")
    joined = canonical_cnf(variables, clauses)
    return joined, {"variables": variables, "supplied_clauses": 6115,
                    "symmetry_clauses": len(symmetry), "clauses": len(clauses),
                    "supplied_sha256": SUPPLIED_SHA, "sha256": sha256(joined).hexdigest(),
                    "bytes": len(joined), "historical_mathematical_suites_replayed": 0}


def tool_provenance(item, tools):
    same(item["sha256"], TOOLS_SHA, "selected installed-tool provenance receipt")
    path = binding(item)
    same(path, HERE / "direction_sms_proof_tools.json", "tool receipt path")
    record = load(path)
    same(record["schema"], "ch77-sms-proof-tool-provenance-v1", "tool provenance schema")
    same(record["tools"], tools, "tool receipt and selected executable bytes")
    same({Path(entry["path"]): entry["sha256"] for entry in tools}, TOOL_HASHES,
         "selected ordinary CaDiCaL and DRAT-trim identities")
    same(len(record["installed_metadata"]), 3, "installed provenance record count")
    for entry in record["installed_metadata"]:
        source = binding(entry)
        same(source.read_bytes(), entry["content"].encode("utf-8"), "literal installed metadata content")
    same(record["cadical_version_from_installed_receipt"], "3.0.1", "installed solver version")
    same(record["drat_trim_source_commit_from_install_record"],
         "2e3b2dc0ecf938addbd779d42877b6ed69d9a985", "installed checker source identity")
    same(record["scope"], {"downloads_or_builds": 0, "solver_or_checker_or_control_invocations": 0},
         "metadata inspection did not invoke proof tools")
    return {"binding": item, "installed_metadata_files_checked": 3,
            "matching_full_source_trees_available": record["contract"]["matching_full_source_trees_available"]}


def plain_binding(path):
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": digest(path)}


def validation_summary():
    return {"source_bindings": 5, "tool_bindings": 2, "input_bindings": 2,
            "packing_artifact_files": 129, "historical_graph_lp_orbit_replays": 0}


def frozen_inputs(directory):
    freeze = load(local(directory, "bindings.json"))
    same(freeze["schema"], "ch77-sms-proof-freeze-v1", "new proof freeze schema")
    same(freeze["baseline_commit"], BASELINE, "selected proof baseline")
    same(freeze["limits"], LIMITS, "selected separate phase allocations")
    same({Path(item["path"]) for item in freeze["sources"]}, {HERE / name for name in (
        "direction_sms_proof_run.py", "direction_sms_proof_accept.py", "direction_sms_proof.md",
        "direction_kernel_global_run.py", "direction_sms_packing_accept.py")}, "exact five-source scope")
    same(len(freeze["tools"]), 2, "exact proof-tool count")
    same(len(freeze["inputs"]), 2, "exact inherited-input count")
    entries = freeze["sources"] + freeze["tools"] + freeze["inputs"]
    paths = [binding(item) for item in entries]
    same(len(paths), len(set(paths)), "duplicate new frozen binding")
    same(freeze["cadical"], str(CADICAL), "ordinary solver command")
    same(freeze["drat_trim"], str(DRAT_TRIM), "independent checker command")
    inputs = {item["path"]: item for item in freeze["inputs"]}
    same(set(inputs), {str(HERE / "direction_sms_packing_accept.json"),
                       str(HERE / "direction_sms_proof_tools.json")}, "selected input paths")
    same(freeze["packing_acceptance"], str(HERE / "direction_sms_packing_accept.json"), "receipt pointer")
    same(freeze["tool_provenance"], str(HERE / "direction_sms_proof_tools.json"), "tool-provenance pointer")
    provenance = tool_provenance(inputs[freeze["tool_provenance"]], freeze["tools"])
    receipt, old_directory = predecessor(inputs[freeze["packing_acceptance"]])
    same(Path(freeze["packing_artifact"]), old_directory, "fixed accepted archive pointer")
    return freeze, receipt, old_directory, provenance


def formula_record(directory, freeze, old_directory, joined, summary):
    path = directory / "formula.json"
    if not path.exists():
        return None
    record = load(local(directory, path.name))
    same(record["schema"], "ch77-sms-proof-formula-v1", "formula certificate schema")
    same(record["packing_acceptance"], plain_binding(Path(freeze["packing_acceptance"])),
         "formula inherited acceptance binding")
    parts = [old_directory / "base.cnf"] + [old_directory / f"round_{k:03d}.cut.cnf" for k in range(23)]
    same(record["accepted_parts"], list(map(plain_binding, parts)), "exact ordered accepted CNF parts")
    same(record["accepted_final_round"], plain_binding(old_directory / "round_023.json"), "final round binding")
    same(record["supplied_formula"], {"variables": 725, "clauses": 6115,
         "bytes": 124748, "sha256": SUPPLIED_SHA}, "accepted supplied formula metadata")
    same(record["symmetry_witness"], plain_binding(old_directory / "round_023.witness.json"),
         "final-query witness binding")
    same(record["symmetry_witnesses_checked"], 706, "driver final-witness count")
    path = local_binding(directory, record["input_cnf"])
    same(path.name, "input.cnf", "fixed standalone proof input")
    same(path.read_bytes(), joined, "independently reconstructed joined bytes")
    variables, clauses = read_cnf(path)
    same((variables, len(clauses)), (725, 6821), "joined input dimensions")
    same(record["input_cnf"], dict(plain_binding(path), variables=725, clauses=6821), "joined formula binding")
    same(record["symmetry_clauses"], clauses[6115:], "exact independently reconstructed final clauses")
    same(record["validation"], validation_summary(), "preparation provenance scope")
    return record


def phase_check(directory, name, record, committed, formula, proof, requests):
    same(record["schema"], "ch77-sms-proof-phase-v1", "native phase schema")
    same(record["phase"], name, "native phase identity")
    same(record["command"], [str(CADICAL if name == "generation" else DRAT_TRIM),
         str(directory / "input.cnf"), str(directory / "proof.drat")], "exact native argument vector")
    allowance = LIMITS[name + "_seconds"]
    start = finite(record["started_monotonic"], "native phase start")
    deadline = finite(record["deadline_monotonic"], "native phase deadline")
    same(deadline, start + allowance, "native phase deadline origin")
    same(record["wall_seconds"], allowance, "native phase allowance")
    for key in ("byte_cap", "poll_seconds", "term_grace_seconds", "kill_reap_seconds"):
        same(record[key], LIMITS[key], "native phase limit " + key)
    if record["validation"] is not None:
        same(record["validation"], validation_summary(), "pre-native repeated metadata validation")
    expected_input = {key: formula["input_cnf"][key] for key in ("path", "sha256", "bytes")}
    for key in ("input_before", "input_after"):
        if record.get(key) is not None:
            same(record[key], expected_input, "unchanged fixed CNF " + key)
            local_binding(directory, record[key])
    if name == "generation":
        same(record["proof_before"], None, "fresh generation must start without a proof")
    elif record["proof_before"] is not None:
        same(record["proof_before"], proof, "checker receives exact generated proof")
        local_binding(directory, record["proof_before"])
    launched = record["pid"] is not None
    if launched:
        integer(record["pid"], "native PID", 1)
        same(record["pgid"], record["pid"], "isolated native process group")
        same(record["validation"], validation_summary(), "native launch after complete provenance validation")
        same(record["input_before"], expected_input, "native launch after exact CNF binding")
        if name == "checking":
            same(record["proof_before"], proof, "checker launch after generated-proof binding")
        launch_start = finite(record["launch_started_monotonic"], "native launch start")
        launch_end = finite(record["launch_completed_monotonic"], "native launch return")
        require(start <= launch_start <= launch_end, "native launch chronology")
    else:
        same(record["pgid"], None, "no process group without a native process")
    require(record["status"] in {"NOT_LAUNCHED", "NORMAL_RETURN", "DEADLINE", "ARTIFACT_CAP",
            "EXTERNAL_INTERRUPT", "PHASE_ERROR", "POSTPROCESS_ERROR", "CLEANUP_INCOMPLETE"}, "phase status")
    if "process" not in record:
        require(not committed and not launched and not record.get("phase_passed", False),
                "missing cleanup record cannot certify a native phase")
        return {"launched": False, "passed": False, "committed": False,
                "status": record["status"], "started_monotonic": start, "finished_monotonic": start}
    process = record["process"]
    same(process["process_group_exists"], False, "a native process group remains alive")
    if launched:
        same(process["leader_reaped"], True, "native leader must be reaped")
        require(type(process["return_code"]) is int, "saved native exit code")
    else:
        same(process["return_code"], None, "unlaunched native return code")
        same(process["leader_reaped"], False, "unlaunched native reaping flag")
    end = finite(record["finished_monotonic"], "native phase finish")
    require(end >= start, "native lifecycle order")
    if launched:
        require(launch_end <= end, "launch exceeds cleanup finish")
    same(record["lifecycle_seconds"], end - start, "native lifecycle duration")
    require(start <= finite(process["terminal_poll_monotonic"], "final native poll") <= end,
            "native final-poll chronology")
    for event in record["signals"]:
        require(event["signal"] in {"SIGTERM", "SIGKILL"}, "bounded cleanup signal")
        moment = finite(event["monotonic"], "cleanup signal time")
        elapsed = finite(event["elapsed_seconds"], "cleanup signal elapsed time")
        require(start <= moment <= end and elapsed + 1e-9 >= moment - start and elapsed <= end - start,
                "cleanup signal chronology")
        require(event["result"] in {"SENT", "GROUP_ABSENT", "ERROR"}, "cleanup signal result")
    maximum = integer(record["maximum_observed_bytes"], "maximum observed phase storage")
    observation = record["cap_observation"]
    if observation is not None:
        require(integer(observation["bytes"], "cap-observed bytes") > BYTE_CAP, "cap observation below threshold")
        require(start <= finite(observation["monotonic"], "cap observation time") <= end,
                "cap observation chronology")
        require(observation["bytes"] <= maximum, "cap observation exceeds maximum")
    for key in ("stdout", "stderr", "proof_after"):
        if record.get(key) is not None:
            path = local_binding(directory, record[key])
            same(path.name, "proof.drat" if key == "proof_after" else name + "." + key,
                 "native output filename")
    if not committed:
        return {"launched": launched, "passed": False, "committed": False, "status": record["status"],
                "started_monotonic": start, "finished_monotonic": end,
                "scope": "Uncommitted native phase retained without a proof claim"}
    input_unchanged = record["input_before"] == record["input_after"]
    proof_unchanged = name == "checking" and record["proof_before"] == record["proof_after"]
    same(record["input_unchanged"], input_unchanged, "phase input stability flag")
    same(record["proof_unchanged"], proof_unchanged, "phase proof stability flag")
    line = "s UNSATISFIABLE" if name == "generation" else "s VERIFIED"
    same(record["required_output_line"], line, "phase exact required output line")
    line_present = record["stdout"] is not None and line in local_binding(directory, record["stdout"]).read_text(
        errors="replace").splitlines()
    same(record["required_output_line_present"], line_present, "raw native result-line check")
    proof_ready = record["proof_after"] is not None and record["proof_after"]["bytes"] > 0
    early_stop = any(request["monotonic"] <= end for request in requests)
    prerequisites = (launched and record["status"] == "NORMAL_RETURN" and not record["signals"] and
                     not early_stop and input_unchanged and line_present and proof_ready and
                     process["return_code"] == (20 if name == "generation" else 0) and
                     (name == "generation" or proof_unchanged) and maximum <= BYTE_CAP)
    require(type(record["phase_passed"]) is bool, "phase passed boolean")
    require(not record["phase_passed"] or prerequisites, "phase success lacks exact native verification conditions")
    if not requests:
        same(record["phase_passed"], prerequisites, "complete uninterrupted phase verdict")
    if record["phase_passed"]:
        same(record["error"], None, "successful native phase has error metadata")
    return {"launched": launched, "passed": record["phase_passed"], "committed": True,
            "status": record["status"], "return_code": process["return_code"],
            "started_monotonic": start, "finished_monotonic": end,
            "lifecycle_seconds": end - start, "allowance_seconds": allowance,
            "lifecycle_overshoot_seconds": max(0, end - start - allowance),
            "maximum_observed_bytes": maximum, "cap_observation": observation,
            "proof_after": record["proof_after"], "exact_required_line_present": line_present}


def accept(directory):
    terminal = load(local(directory, "terminal.json"))
    same(terminal["schema"], "ch77-sms-proof-run-v1", "terminal proof-run schema")
    same(terminal["baseline_commit"], BASELINE, "terminal selected baseline")
    same(terminal["limits"], LIMITS, "terminal allocations")
    same(binding(terminal["source"]), HERE / "direction_sms_proof_run.py", "driver source binding")
    same(terminal["runtime"]["python_version"], "3.13.2", "driver pinned runtime")
    binding(terminal["runtime"]["executable"])
    same(terminal["historical_graph_lp_orbit_replays"], 0, "driver replay count")
    same(terminal["graph_domain_exclusion_claimed"], False, "driver scope is a fixed formula")
    fixed = {"bindings.json", "progress.json", "preparation.json", "formula.json", "input.cnf", "proof.drat",
             "generation.json", "generation.stdout", "generation.stderr", "checking.json", "checking.stdout",
             "checking.stderr", "terminal.json"}
    actual_paths = list(directory.iterdir())
    for path in actual_paths:
        plain = path.name[:-4] if path.name.endswith(".tmp") else path.name
        require(plain in fixed and path.is_file() and not path.is_symlink(), "unexpected proof artifact")
    names = {path.name for path in actual_paths if path.name != "terminal.json"}
    same(set(terminal["artifact_inventory"]), names, "complete new artifact inventory")
    total, hashes = 0, {}
    for name, item in terminal["artifact_inventory"].items():
        same(local_binding(directory, item).name, name, "terminal artifact binding")
        total += item["bytes"]
        hashes[name] = item["sha256"]
    same(terminal["artifact_bytes_before_terminal"], total, "final preterminal archive size")
    hashes["terminal.json"] = digest(directory / "terminal.json")
    start = finite(terminal["started_monotonic"], "proof allocation start")
    end = finite(terminal["finished_monotonic"], "proof allocation finish")
    require(end >= start, "whole attempt time order")
    requests = terminal["external_stop_requests"]
    require(type(requests) is list, "external stop request list")
    for request in requests:
        require(request["signal"] in {"SIGTERM", "SIGINT"}, "external stop signal")
        require(start <= finite(request["monotonic"], "external stop time") <= end, "external stop chronology")
    freeze, inherited, old_directory, tools = frozen_inputs(directory)
    joined, reconstruction = reconstruct(inherited, old_directory)
    formula = formula_record(directory, freeze, old_directory, joined, reconstruction)
    preparation = load(local(directory, "preparation.json"))
    same(preparation["schema"], "ch77-sms-proof-preparation-v1", "preparation schema")
    same(preparation["started_monotonic"], start, "preparation allocation origin")
    same(preparation["deadline_monotonic"], start + 30, "preparation deadline")
    same(preparation["wall_seconds"], 30, "preparation allowance")
    prepared_end = finite(preparation["finished_monotonic"], "preparation finish")
    require(start <= prepared_end <= end, "preparation time order")
    same(preparation["elapsed_seconds"], prepared_end - start, "preparation elapsed interval")
    integer(preparation["artifact_bytes"], "preparation observed archive size")
    require(preparation["status"] in {"COMPLETE", "PREPARATION_INCOMPLETE"}, "preparation terminal status")
    same(terminal["preparation_status"], preparation["status"], "preparation/terminal status identity")
    prepared = preparation["status"] == "COMPLETE"
    if prepared:
        require(formula is not None and preparation["error"] is None, "complete preparation lacks exact formula")
    else:
        require(preparation["error"] is not None, "incomplete preparation lacks diagnostic")
    phase_records = terminal["phase_records"]
    require(type(phase_records) is dict and set(phase_records) <= {"generation", "checking"}, "phase record scope")
    require("checking" not in phase_records or "generation" in phase_records, "checker without generation phase")
    require(prepared or not phase_records, "native work after incomplete preparation")
    phases, prior_end, proof = {}, prepared_end, None
    for name in ("generation", "checking"):
        path = directory / (name + ".json")
        if name not in phase_records:
            require(not path.exists(), "published phase absent from terminal record")
            same(terminal[name + "_calls"], 0, "unrecorded phase claims a call")
            continue
        if name == "checking":
            require(phases["generation"]["passed"], "checker ran without complete accepted generation")
        committed = path.exists()
        record = phase_records[name]
        if committed:
            same(load(local(directory, path.name)), record, "immutable phase and terminal snapshot identity")
        summary = phase_check(directory, name, record, committed, formula, proof, requests)
        require(prior_end <= summary["started_monotonic"] <= summary["finished_monotonic"] <= end,
                "sequential native phase chronology")
        prior_end = summary["finished_monotonic"]
        same(terminal[name + "_calls"], int(summary["launched"]), "actual native call accounting")
        phases[name] = summary
        if name == "generation" and summary["passed"]:
            proof = summary["proof_after"]
    verified = bool(phases.get("generation", {}).get("passed") and phases.get("checking", {}).get("passed"))
    status = terminal["status"]
    require(status in {"PREPARATION_INCOMPLETE", "GENERATION_UNVERIFIED", "CHECKING_UNVERIFIED", "VERIFIED_FIXED_CNF"},
            "whole proof attempt status")
    same(terminal["verified_fixed_cnf"], status == "VERIFIED_FIXED_CNF", "driver fixed-CNF success flag")
    if terminal["error"] is None:
        expected = ("PREPARATION_INCOMPLETE" if not prepared else "VERIFIED_FIXED_CNF" if verified else
                    "CHECKING_UNVERIFIED" if phases.get("generation", {}).get("passed") else "GENERATION_UNVERIFIED")
        same(status, expected, "whole attempt follows completed phase verdicts")
    if status == "VERIFIED_FIXED_CNF":
        require(verified and terminal["error"] is None and
                not any(request["monotonic"] <= phases["checking"]["finished_monotonic"] for request in requests),
                "fixed-CNF claim lacks complete uninterrupted proof checking")
    else:
        verified = False
    progress = load(local(directory, "progress.json"))
    same(progress["stage"], "finished", "terminal progress stage")
    same(progress["record"], {"status": status}, "final progress outcome")
    same(progress["external_stop_requests"], requests, "final progress external-stop history")
    require(start <= finite(progress["monotonic"], "final progress time") <= end, "final progress chronology")
    return {"schema": "ch77-sms-proof-acceptance-v1", "status": "CHECKED_SAVED_EVIDENCE",
            "acceptor_sha256": digest(Path(__file__).resolve()), "python_version": platform.python_version(),
            "source_bindings": freeze, "tool_provenance": tools, "artifact_sha256": hashes,
            "driver_status": status, "formula_reconstruction": reconstruction,
            "formula_record_committed": formula is not None, "phases": phases,
            "generation_calls": terminal["generation_calls"], "checking_calls": terminal["checking_calls"],
            "verified_fixed_cnf": verified, "fixed_domain_exclusion_verified": verified,
            "fixed_domain": {"n": 10, "loopless": True, "sinkless": True, "girth_min": 5,
                             "full_outgoing_cover_maximum_inclusive": "4"},
            "arbitrary_order_exclusion_claimed": False, "mother_conjecture_settled": False,
            "counterexample_found": False, "historical_mathematical_suites_replayed": 0,
            "acceptor_solver_or_checker_invocations": 0,
            "inherited_acceptance_sha256": PACKING_ACCEPT_SHA,
            "inherited_artifact_files_bound": len(inherited["artifact_sha256"]),
            "resource": {"limits": LIMITS, "whole_attempt_seconds": end - start,
                         "preparation_seconds": prepared_end - start,
                         "preparation_overshoot_seconds": max(0, prepared_end - start - 30),
                         "archive_bytes_before_terminal": total,
                         "archive_bytes_including_terminal": total + (directory / "terminal.json").stat().st_size},
            "scope": "The fixed formula is reconstructed independently and every appended symmetry witness is checked. "
                     "Historical graph/cover/cut acceptance is reused by immutable hashes. A successful proof claim "
                     "uses the pinned external DRAT-trim verdict on the unchanged bound CNF and proof; this acceptor "
                     "does not rerun the checker. Failed, interrupted or uncommitted phases establish no exclusion. "
                     "The graph-domain implication also uses the reviewed necessary-cut and canonical-preservation proof."}


def main():
    signal.signal(signal.SIGALRM, lambda sig, frame: (_ for _ in ()).throw(TimeoutError("120-second acceptance limit")))
    signal.setitimer(signal.ITIMER_REAL, 120)
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact_directory", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use uv Python 3.13.2")
    directory, output = args.artifact_directory.resolve(), args.output.resolve()
    require(not output.exists() and output.parent != directory, "output exists or would mutate proof archive")
    result = accept(directory)
    result["acceptance_seconds_before_serialization"] = time.monotonic() - started
    with output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    signal.setitimer(signal.ITIMER_REAL, 0)
    print(json.dumps({"status": result["status"], "verified_fixed_cnf": result["verified_fixed_cnf"],
                      "fixed_domain_exclusion_verified": result["fixed_domain_exclusion_verified"],
                      "generation_calls": result["generation_calls"], "checking_calls": result["checking_calls"],
                      "output": str(output)}))


if __name__ == "__main__":
    main()
