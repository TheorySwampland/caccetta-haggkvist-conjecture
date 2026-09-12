"""Independent exact acceptance of the single rational-cubic kernel correction.

The frozen independent predecessor supplies arithmetic helpers only. Neither
its main/accept/archive path nor its controls are replayed. No worker, Sage,
supervisor or solver is imported by this acceptor.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import importlib.util
import json
from math import lcm
from pathlib import Path
import platform
import re
import signal
import sys
import time


HERE = Path(__file__).resolve().parent
N, W, ETA = 10, Fraction(3), Fraction(1, 90)
MAX_NEW_ORACLES, MAX_CUMULATIVE_GRADIENT_ORACLES = 23, 24
ACCEPTANCE_SECONDS = 120
DENOMINATOR_BIT_LIMIT = 8192
CORE_SHA256 = "9ac919440e45ce2964a43882c15f9bb68f8a538528144fe9422b704b7ca3c590"
CORE_PROTOCOL_SHA256 = "bd0663ce797edb8ad818063b10c8ef9dc23305ea40375b87aa0a73d677f8d27a"
PREDECESSOR_ACCEPTANCE_SHA256 = "2539a5d27e649a230b800e43b315d922ed4ec43a28182289c961547fa3333dcb"
ORIGINAL_ORACLE_SHA256 = {
    "oracle-0000.json": "f4ea9bf4b5d38a5e6ac9d89cf77c80d2cc22476f4d168e16e8c9ec24543809eb",
    "oracle-0001.json": "7aa795bb3fa89beccab86c25c28ded8e63c828e7bfd37d551468962bc18045cd",
    "step-0001.json": "efefd1e474eb7a3559f1fe5df5302102bfe3e09141edcc201f513b864cdc643d",
}
INPUT_STATE_SHA256 = "0962e8bece5e2b59e0601e053b98ed99fc8b9977b90999be2e1f834b4f5945b3"
STEP_THEORY_SHA256 = "b97c5b4f0c01e42d84b0a0f6375a3c385bc32a255eb2359f2c7d41c5077099c2"
WORKER_SHA256 = "f64616782d03097c0107db0ab3f8756e05636fb210e24cf551ba29407f883e65"
PROTOCOL_SHA256 = "29d000d012f85e8a0801ce74156389974591f50c171d7d876417d019197acbe8"
SUPERVISOR_SHA256 = "954aad1e0eced106cc616e2f459891284ef5babd0b1528d93d061e27dfc3c07b"
WORKER_SCHEMA = "kernel-adaptive-v1"
SUPERVISOR_SCHEMA = "ch77-kernel-adaptive-supervisor-v1"
COUNT_KEYS = ("lp_started", "lp_completed", "certified_oracles", "target_oracles_completed",
              "gradient_oracles_completed", "dyadic_cost_evaluations", "kernel_evaluations",
              "graph_evaluations", "accepted_steps", "safe_cost_evaluations", "coefficient_calculations")
HISTORICAL_COUNTS = dict(zip(COUNT_KEYS, (6, 6, 3, 2, 1, 7, 7, 14, 0, 0, 0)))


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_core():
    source = HERE / "direction_kernel_global_accept.py"
    require(file_hash(source) == CORE_SHA256, "independent predecessor helper source changed")
    require(file_hash(source.with_suffix(".md")) == CORE_PROTOCOL_SHA256, "predecessor acceptance protocol changed")
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("frozen_independent_kernel_arithmetic", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def predecessor(core):
    acceptance_path = HERE / "direction_kernel_global_accept.json"
    require(file_hash(acceptance_path) == PREDECESSOR_ACCEPTANCE_SHA256, "predecessor acceptance bytes changed")
    accepted = core.load_json(acceptance_path)
    core.exact(accepted["status"], "ACCEPTED", "predecessor accepted status")
    core.exact(accepted["source_sha256"], CORE_SHA256, "predecessor independent source")
    core.exact(accepted["protocol_sha256"], CORE_PROTOCOL_SHA256, "predecessor independent protocol")
    core.exact(accepted["verified_target_oracles"], 2, "exact predecessor target oracle count")
    core.exact(accepted["verified_gradient_oracles"], 1, "exact predecessor gradient count")
    core.exact(accepted["verified_strict_mixtures"], 0, "no predecessor accepted mixture")
    core.exact(accepted["checkpoint"]["stop_reason"], "dyadic_grid_stall", "measured correction trigger")
    core.exact(accepted["checkpoint"]["committed_state_sha256"], INPUT_STATE_SHA256, "accepted initial state")
    require(accepted["controls"]["status"] == "VERIFIED", "predecessor semantic control provenance")
    original_directory = HERE / "direction_kernel_global_artifact"
    expected_files = accepted["artifact_sha256"]
    require(len(expected_files) == 13 and sorted(path.name for path in original_directory.iterdir()) == sorted(expected_files),
            "predecessor archive inventory changed")
    for name, digest in expected_files.items():
        require(file_hash(original_directory / name) == digest, f"predecessor archived bytes changed: {name}")
    for name, digest in accepted["source_bindings"].items():
        require(file_hash(HERE / name) == digest, f"accepted predecessor source changed: {name}")
    records = {}
    for name, digest in ORIGINAL_ORACLE_SHA256.items():
        path = HERE / "direction_kernel_global_artifact" / name
        require(file_hash(path) == digest, f"inherited record changed: {name}")
        core.exact(accepted["artifact_sha256"][name], digest, "acceptance-to-inherited-record binding")
        records[name] = core.load_json(path)
    p_record, q_record = records["oracle-0000.json"], records["oracle-0001.json"]
    P = core.rational_matrix(p_record["certificate"]["P"], N)
    x = core.rational_vector(p_record["certificate"]["x"], N)
    Q = core.rational_matrix(q_record["certificate"]["P"], N)
    y = core.rational_vector(q_record["certificate"]["x"], N)
    core.exact(core.state_hash(P, x), INPUT_STATE_SHA256, "literal accepted input hash")
    core.exact(q_record["input_state"], core.state_record(P, x), "accepted first-gradient input")
    core.exact(q_record["costs"], core.strings(core.gradient(P)), "reused gradient for exact input")
    core.exact(records["step-0001.json"]["oracle_gap"], "8100", "accepted positive gap")
    return {"P": P, "x": x, "Q": Q, "y": y, "acceptance": accepted, "records": records,
            "acceptance_sha256": PREDECESSOR_ACCEPTANCE_SHA256,
            "inherited_record_sha256": dict(ORIGINAL_ORACLE_SHA256),
            "scope": "Previously accepted control and oracle certificates referenced by immutable bytes; no replay"}


def expanded_cubic(P, Q):
    """Expand every product placement; no matrix-power or cyclic-trace shortcut."""
    n = len(P)
    D = [[Q[i][j] - P[i][j] for j in range(n)] for i in range(n)]
    t2 = [Fraction(0)] * 3
    t3 = [Fraction(0)] * 4
    for i in range(n):
        for j in range(n):
            p, d = P[i][j], D[i][j]
            q, e = P[j][i], D[j][i]
            t2[0] += p*q
            t2[1] += d*q + p*e
            t2[2] += d*e
            for k in range(n):
                q, e = P[j][k], D[j][k]
                r, f = P[k][i], D[k][i]
                t3[0] += p*q*r
                t3[1] += d*q*r + p*e*r + p*q*f
                t3[2] += d*e*r + d*q*f + p*e*f
                t3[3] += d*e*f
    coefficients = [4050*t2[j] + 243000*t3[j] for j in range(3)] + [243000*t3[3]]
    return {"trace_two_coefficients": t2, "trace_three_coefficients": t3, "F_coefficients": coefficients}


def polynomial(coefficients, gamma):
    answer = Fraction(0)
    for coefficient in reversed(coefficients):
        answer = coefficient + gamma*answer
    return answer


def largest_safe_dyadic(bound):
    require(0 < bound <= Fraction(1, 2), "positive safe bound at most one half")
    exponent = max(1, bound.denominator.bit_length() - bound.numerator.bit_length())
    gamma = Fraction(1, 2**exponent)
    if gamma > bound:
        exponent += 1
        gamma /= 2
    require(gamma <= bound and (exponent == 1 or 2*gamma > bound), "largest admissible safe dyadic")
    return gamma, exponent


def denominator_bits(P, x):
    common = 1
    for row in P:
        for value in row:
            common = lcm(common, value.denominator)
    for value in x:
        common = lcm(common, value.denominator)
    return common.bit_length()


def denominator_record(P, x):
    common = 1
    for value in [value for row in P for value in row] + x:
        common = lcm(common, value.denominator)
    return {"common_denominator": str(common), "bit_length": common.bit_length()}


def adaptive_trials(core, P, x, Q, y):
    expansion = expanded_cubic(P, Q)
    baseline, linear, b, c = expansion["F_coefficients"]
    gap = core.linear_value(core.gradient(P), P) - core.linear_value(core.gradient(P), Q)
    require(gap >= 0 and linear == -gap, "cubic linear term differs from exact global oracle gap")
    C = max(b, 0) + max(c, 0)
    M = max(gap, C)
    safe_bound = gap / (2*M) if gap > 0 else None
    safe, exponent = (None, None) if safe_bound is None else largest_safe_dyadic(safe_bound)
    gammas = list(core.GRID) + ([] if safe is None else [safe])
    rows = []
    best_gamma, best_value, best_index = None, baseline, None
    for index, gamma in enumerate(gammas):
        trial, caps = core.mix(P, x, Q, y, gamma)
        core.check_feasibility(trial, caps, W)
        t2, t3 = core.direct_traces(trial)
        value = 4050*t2 + 243000*t3
        require(t2 == polynomial(expansion["trace_two_coefficients"], gamma)
                and t3 == polynomial(expansion["trace_three_coefficients"], gamma)
                and value == polynomial(expansion["F_coefficients"], gamma), "direct trial/expanded cubic disagreement")
        rows.append({"gamma": str(gamma), "trace_two": str(t2), "trace_three": str(t3), "F": str(value)})
        if value < best_value:
            best_gamma, best_value, best_index = gamma, value, index
    if safe is not None:
        safe_value = core.rational(rows[-1]["F"])
        require(safe_value - baseline <= -gap*safe/2 < 0, "safe-step strict descent inequality")
        require(best_gamma is not None, "positive-gap adaptive step falsely stalled")
    return {"expansion": expansion, "gap": gap, "b": b, "c": c, "C": C, "M": M,
            "safe_gamma_bound": safe_bound, "safe_gamma": safe, "safe_dyadic_exponent": exponent,
            "trials": rows, "best_gamma": best_gamma,
            "best_value": best_value, "best_index": best_index}


def check_evaluation(core, saved, P, x, verifier):
    expected_denominator = denominator_record(P, x)
    core.exact(saved["state_denominator"], expected_denominator, "full kernel/cap denominator certificate")
    original_shape = {key: value for key, value in saved.items() if key != "state_denominator"}
    result = core.check_evaluation(original_shape, P, x, ETA, verifier)
    result["state_denominator"] = expected_denominator
    result["arithmetic_boundary_exceeded"] = expected_denominator["bit_length"] > DENOMINATOR_BIT_LIMIT
    return result


def inherited_name(name):
    return re.fullmatch(r"reused-oracle-000[01]\.json", name) is not None


def archive_check(core, directory, old):
    supervisor = core.load_json(directory / "supervisor.json")
    terminal = core.load_json(directory / "terminal.json")
    core.exact(supervisor["schema"], SUPERVISOR_SCHEMA, "new supervisor schema")
    core.exact(terminal["schema"], SUPERVISOR_SCHEMA, "new terminal schema")
    frozen = supervisor["frozen"]
    core.exact(terminal["frozen"], frozen, "terminal frozen metadata")
    bindings = {"direction_kernel_adaptive.py": WORKER_SHA256,
                "direction_kernel_adaptive.md": PROTOCOL_SHA256,
                "direction_kernel_adaptive_run.py": SUPERVISOR_SHA256,
                "direction_kernel_step.md": STEP_THEORY_SHA256,
                "direction_kernel_adaptive_accept.py": file_hash(Path(__file__).resolve()),
                "direction_kernel_adaptive_accept.md": file_hash(Path(__file__).with_suffix(".md")),
                **old["acceptance"]["source_bindings"]}
    for name, digest in bindings.items():
        require(file_hash(HERE / name) == digest, f"source binding changed: {name}")
    for key, expected in {
        "supervisor_source_sha256": SUPERVISOR_SHA256, "supervisor_primitives_sha256": core.SUPERVISOR_SHA256,
        "worker_source_sha256": WORKER_SHA256, "worker_protocol_sha256": PROTOCOL_SHA256,
        "theory_sha256": core.THEORY_SHA256, "step_theory_sha256": STEP_THEORY_SHA256,
        "acceptor_source_sha256": bindings["direction_kernel_adaptive_accept.py"],
        "acceptor_protocol_sha256": bindings["direction_kernel_adaptive_accept.md"],
        "python_version": "3.13.2", "expected_sage_version": "10.9", "expected_sage_python_version": "3.14.3",
        "sage_launcher_sha256": core.SAGE_LAUNCHER_SHA256, "sage_python_executable_sha256": core.SAGE_PYTHON_SHA256,
        "wall_seconds": 60.0, "term_grace_seconds": 1.0, "kill_reap_seconds": 2.0, "restarts": 0,
        "new_gradient_oracle_limit": 23, "new_lp_solve_limit": 46, "inherited_target_oracles": 2,
        "controls_rerun": False, "old_oracles_rerun": False,
        "environment_overrides": {"DOT_SAGE": "/private/tmp/ch77-kernel-sage",
                                  "UV_CACHE_DIR": "/private/tmp/ch77-uv-cache",
                                  "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache"},
    }.items():
        core.exact(frozen[key], expected, f"frozen adaptive field {key}")
    provenance = frozen["predecessor"]
    core.exact(provenance["acceptance"]["sha256"], PREDECESSOR_ACCEPTANCE_SHA256, "inherited acceptance binding")
    core.exact(provenance["artifact_sha256"], old["acceptance"]["artifact_sha256"], "inherited full artifact inventory")
    core.exact(provenance["source_bindings"], old["acceptance"]["source_bindings"], "inherited source inventory")
    for key, name in (("inherited_initial_oracle", "oracle-0000.json"),
                      ("inherited_first_gradient_oracle", "oracle-0001.json")):
        core.exact(provenance[key], {"file": name, "sha256": ORIGINAL_ORACLE_SHA256[name]}, key)
    runtime_checks = [core.available_executable(frozen["python_executable"], frozen["python_executable_sha256"]),
                      core.available_executable(frozen["sage_launcher"], core.SAGE_LAUNCHER_SHA256),
                      core.available_executable(frozen["sage_python_executable"], core.SAGE_PYTHON_SHA256)]
    argv = frozen["argv"]
    require(type(argv) is list and len(argv) == 9 and Path(argv[2]).name == "direction_kernel_adaptive.py",
            "single adaptive worker command")
    core.exact(argv[:2], [frozen["sage_launcher"], "-python"], "adaptive command prefix")
    core.exact(argv[3:], ["--output-dir", supervisor["output_directory"], "--expect-source-sha256", WORKER_SHA256,
                          "--expect-protocol-sha256", PROTOCOL_SHA256], "adaptive command arguments")
    start, deadline = supervisor["started_monotonic"], supervisor["deadline_monotonic"]
    core.duration(start, "supervisor monotonic start")
    require(deadline == start + 60.0, "single external adaptive time allocation")
    core.exact(terminal["started_monotonic"], start, "terminal start")
    core.exact(terminal["deadline_monotonic"], deadline, "terminal deadline")
    core.exact(terminal["deadline_semantics"], supervisor["deadline_semantics"], "deadline interpretation")
    core.exact(terminal["mathematical_acceptance_claim"], False, "supervisor is not mathematical acceptance")
    core.duration(terminal["worker_lifecycle_wall_seconds"], "worker lifecycle time")
    stopped = start + terminal["worker_lifecycle_wall_seconds"]
    status, process = terminal["status"], terminal["process"]
    require(status in {"WORKER_EXITED", "DEADLINE", "DEADLINE_BEFORE_LAUNCH", "EXTERNAL_INTERRUPT",
                       "LAUNCH_ERROR", "SUPERVISOR_ERROR"}, "adaptive process cleanup incomplete")
    require(type(terminal["deadline_fired"]) is bool, "deadline indicator")
    if terminal["pid"] is None:
        require(terminal["pgid"] is None and process["return_code"] is None and not process["leader_reaped"]
                and not process["process_group_exists"] and not terminal["records_observed_after_group_exit"],
                "unlaunched terminal state")
    else:
        core.integer(terminal["pid"], 1, 2**63 - 1, "worker PID")
        core.exact(terminal["pgid"], terminal["pid"], "isolated worker group")
        require(process["leader_reaped"] is True and process["process_group_exists"] is False
                and type(process["return_code"]) is int and terminal["records_observed_after_group_exit"] is True,
                "inventory lacks terminal worker group")
        require(start <= terminal["launch_started_monotonic"] <= terminal["launch_completed_monotonic"]
                <= process["terminal_poll_monotonic"] <= stopped, "worker launch and terminal chronology")
    if status in {"DEADLINE", "DEADLINE_BEFORE_LAUNCH"}:
        require(terminal["deadline_fired"] and stopped >= deadline, "deadline observation")
    if status == "WORKER_EXITED":
        require(not terminal["deadline_fired"] and terminal["pid"] is not None, "normal exit metadata")
    previous = start
    for event in terminal["signals"]:
        require(event["signal"] in {"SIGTERM", "SIGKILL"} and event["result"] in {"SENT", "GROUP_ABSENT", "ERROR"},
                "termination event")
        moment = event["monotonic"]
        require(previous <= moment <= stopped and moment <= start + event["elapsed_seconds"] + 1e-6
                and start + event["elapsed_seconds"] <= stopped + 1e-6, "separately sampled signal times")
        if event["reason"] == "DEADLINE":
            require(moment >= deadline, "deadline signal before boundary")
        previous = moment
    for request in terminal["external_stop_requests"]:
        require(request["signal"] in {"SIGTERM", "SIGINT"} and start <= request["monotonic"] <= stopped,
                "external stop metadata")
    for key in ("user_cpu_seconds", "system_cpu_seconds", "maximum_rss_native"):
        core.duration(terminal["child_resource"][key], f"worker resource {key}")
    inventory, data, hashes = [], {}, {"terminal.json": file_hash(directory / "terminal.json")}
    for path in sorted(directory.iterdir(), key=lambda item: item.name):
        require(path.is_file() and not path.is_symlink(), "non-file or symlink in frozen adaptive archive")
        if path.name == "terminal.json":
            continue
        kind = "IMMUTABLE_INHERITED_ORACLE" if inherited_name(path.name) else \
            "IMMUTABLE_WORKER_RECORD" if path.name == "reuse.json" else core.file_kind(path.name)
        require(kind != "UNRECOGNIZED", f"unrecognized adaptive file {path.name}")
        hashes[path.name] = file_hash(path)
        inventory.append({"path": path.name, "kind": kind, "sha256": hashes[path.name], "size_bytes": path.stat().st_size})
        if kind == "IMMUTABLE_INHERITED_ORACLE":
            original = path.name.removeprefix("reused-")
            require(hashes[path.name] == ORIGINAL_ORACLE_SHA256[original], "inherited copy is not byte-identical")
        if path.suffix == ".json" and kind not in {"PARTIAL_TEMPORARY", "IMMUTABLE_SUPERVISOR_METADATA"}:
            data[path.name] = core.load_json(path)
    records = terminal["records"]
    core.exact(records["snapshot_errors"], [], "unreadable complete adaptive JSON snapshot")
    core.exact(records["files"], inventory, "posttermination adaptive byte inventory")
    for key, name in (("checkpoint", "checkpoint.json"), ("progress", "progress.json"), ("manifest", "manifest.json"),
                      ("runtime", "runtime.json"), ("reuse", "reuse.json"),
                      ("worker_result", "worker-result.json"), ("worker_error", "worker-error.json")):
        core.exact(records[key], data.get(name), f"raw terminal {key} snapshot")
    oracles = sorted(name for name in data if re.fullmatch(r"oracle-\d{4}\.json", name))
    steps = sorted(name for name in data if re.fullmatch(r"step-\d{4}\.json", name))
    inherited = sorted(name for name in data if inherited_name(name))
    core.exact(oracles, [f"oracle-{j:04d}.json" for j in range(2, len(oracles) + 2)], "new oracle prefix starts at two")
    core.exact(steps, [f"step-{j:04d}.json" for j in range(1, len(steps) + 1)], "adaptive step prefix")
    require(len(oracles) <= 23 and len(steps) <= 24 and len(steps) <= len(oracles) + 1, "new oracle and step limits")
    for key, expected in {"canonical_oracle_files": oracles, "canonical_inherited_oracle_files": inherited,
                          "canonical_step_files": steps,
                          "observed_canonical_counts": {"oracles": len(oracles), "inherited_oracles": len(inherited), "steps": len(steps)},
                          "partial_files": [item["path"] for item in inventory if item["kind"] == "PARTIAL_TEMPORARY"]}.items():
        core.exact(records[key], expected, f"terminal adaptive inventory {key}")
    return {"supervisor": supervisor, "terminal": terminal, "data": data, "hashes": hashes,
            "oracles": oracles, "steps": steps, "inherited": inherited, "start": start, "deadline": deadline,
            "stopped": stopped, "source_bindings": bindings, "runtime_checks": runtime_checks}


def zero_counts():
    return dict.fromkeys(COUNT_KEYS, 0)


def cumulative(counts):
    return {key: counts[key] + HISTORICAL_COUNTS[key] for key in COUNT_KEYS}


def counts_check(core, counts):
    core.exact(sorted(counts), sorted(COUNT_KEYS), "adaptive counter key set")
    limits = (46, 46, 23, 23, 23, 168, 47, 94, 24, 24, 24)
    for key, limit in zip(COUNT_KEYS, limits):
        core.integer(counts[key], 0, limit, f"new-work instrumentation {key}")
    require(counts["lp_completed"] <= counts["lp_started"] <= counts["lp_completed"] + 1,
            "sequential adaptive LP instrumentation")
    require(2*counts["certified_oracles"] <= counts["lp_completed"], "new certificate before two completed solves")
    require(counts["target_oracles_completed"] == counts["gradient_oracles_completed"], "only new gradient oracles selected")
    require(counts["safe_cost_evaluations"] <= counts["coefficient_calculations"], "safe trial before its cubic")


def increment(counts, *, oracle=False, step=False, safe=False, accepted=False):
    result = dict(counts)
    if oracle:
        for key in ("lp_started", "lp_completed"):
            result[key] += 2
        for key in ("certified_oracles", "target_oracles_completed", "gradient_oracles_completed", "kernel_evaluations"):
            result[key] += 1
        result["graph_evaluations"] += 2
    if step:
        result["coefficient_calculations"] += 1
        result["dyadic_cost_evaluations"] += 7
        result["safe_cost_evaluations"] += int(safe)
    if accepted:
        result["accepted_steps"] += 1
        result["kernel_evaluations"] += 1
        result["graph_evaluations"] += 2
    return result


def record_counts(core, record, key, expected):
    counts_check(core, expected)
    core.exact(record[key], expected, f"complete adaptive record {key}")
    core.exact(record["cumulative_counts"], cumulative(expected), "complete cumulative record counts")


def step_check(core, saved, P, x, Q, y, verifier):
    trials = adaptive_trials(core, P, x, Q, y)
    expanded = trials["expansion"]
    expected_cubic = {"gap": str(trials["gap"]), "b": str(trials["b"]), "c": str(trials["c"]),
                      "positive_remainder_bound": str(trials["C"]), "max_bound": str(trials["M"]),
                      "safe_gamma": None if trials["safe_gamma_bound"] is None else str(trials["safe_gamma_bound"]),
                      "safe_dyadic_gamma": None if trials["safe_gamma"] is None else str(trials["safe_gamma"]),
                      "dyadic_exponent": trials["safe_dyadic_exponent"],
                      "trace_D_squared": str(expanded["trace_two_coefficients"][2]),
                      "trace_P_D_squared": str(expanded["trace_three_coefficients"][2]/3),
                      "trace_D_cubed": str(expanded["trace_three_coefficients"][3])}
    core.exact(saved["cubic"], expected_cubic, "all exact cubic coefficients and safe dyadic fields")
    core.exact(saved["oracle_gap"], str(trials["gap"]), "step oracle gap")
    core.exact(saved["first_order_gap_zero"], trials["gap"] == 0, "step zero-gap flag")
    core.exact(saved["input_return_data"], {"trace_two": str(expanded["trace_two_coefficients"][0]),
                                            "trace_three": str(expanded["trace_three_coefficients"][0]),
                                            "F": str(expanded["F_coefficients"][0])}, "step input traces")
    expected_candidates = [{"kind": "grid" if j < 7 else "safe_dyadic", **row}
                           for j, row in enumerate(trials["trials"])]
    core.exact(saved["candidate_trials"], expected_candidates, "ordered full candidate list")
    index, gamma = trials["best_index"], trials["best_gamma"]
    core.exact(saved["chosen_candidate_index"], index, "first strict minimum index")
    core.exact(saved["chosen_candidate_kind"], None if index is None else expected_candidates[index]["kind"],
               "first strict minimum kind")
    core.exact(saved["chosen_gamma"], None if gamma is None else str(gamma), "selected exact step")
    state, evaluation = None, None
    if gamma is None:
        for key in ("accepted_state", "accepted_state_sha256", "accepted_evaluation"):
            core.exact(saved[key], None, f"stalled step {key}")
    else:
        state = core.mix(P, x, Q, y, gamma)
        core.exact(saved["accepted_state"], core.state_record(*state), "complete literal selected state")
        core.exact(saved["accepted_state_sha256"], core.state_hash(*state), "selected state hash")
        evaluation = check_evaluation(core, saved["accepted_evaluation"], *state, verifier)
        require(core.rational(evaluation["F"]) == trials["best_value"] < expanded["F_coefficients"][0],
                "strict selected cost decrease")
        old_denominator = lcm(int(denominator_record(P, x)["common_denominator"]),
                              int(denominator_record(Q, y)["common_denominator"]))
        new_denominator = int(evaluation["state_denominator"]["common_denominator"])
        require((gamma.denominator*old_denominator) % new_denominator == 0,
                "dyadic mixture denominator does not divide the exact endpoint bound")
    return {"state": state, "evaluation": evaluation, "has_safe_trial": trials["safe_gamma"] is not None,
            "chosen_gamma": None if gamma is None else str(gamma), "chosen_candidate_index": index,
            "cubic": expected_cubic, "expanded_trace_two": core.strings(expanded["trace_two_coefficients"]),
            "expanded_trace_three": core.strings(expanded["trace_three_coefficients"]),
            "expanded_objective": core.strings(expanded["F_coefficients"]),
            "safe_strict_decrease_verified": trials["safe_gamma"] is not None,
            "finite_candidate_stall": gamma is None}


def worker_bindings(core, old):
    return {"direction_kernel_global.py": core.GENERATOR_SHA256,
            "direction_kernel_global.md": core.PROTOCOL_SHA256,
            "direction_kernel_rounding.md": core.THEORY_SHA256,
            "direction_kernel_step.md": STEP_THEORY_SHA256,
            "direction_kernel_global_accept.json": PREDECESSOR_ACCEPTANCE_SHA256,
            **{f"direction_kernel_global_artifact/{name}": digest for name, digest in ORIGINAL_ORACLE_SHA256.items()},
            "direction_kernel_global_artifact/worker-result.json": old["acceptance"]["artifact_sha256"]["worker-result.json"]}


def metadata_check(core, archive, old):
    data, hashes = archive["data"], archive["hashes"]
    fresh = {name: record for name, record in data.items() if not inherited_name(name)}
    manifest = data.get("manifest.json")
    if manifest is None:
        require(not data, "adaptive records precede manifest")
        return {"prepared_after_deadline": [], "worker_started_monotonic_seconds": None}
    start = manifest["worker_started_monotonic_seconds"]
    require(archive["start"] <= start <= archive["stopped"], "adaptive worker start")
    historical = {key: value for key, value in HISTORICAL_COUNTS.items() if key not in {"safe_cost_evaluations", "coefficient_calculations"}}
    for key, expected in {
        "source_sha256": WORKER_SHA256, "protocol_sha256": PROTOCOL_SHA256,
        "source_bindings": worker_bindings(core, old), "historical_counts": historical,
        "n": N, "budget": str(W), "eta": str(ETA), "original_grid": core.strings(core.GRID),
        "maximum_new_gradient_oracles": 23, "maximum_combined_gradient_oracles": 24,
        "denominator_bit_limit": DENOMINATOR_BIT_LIMIT,
        "extra_candidate": "largest dyadic at most gap/(2*max(gap,b_positive+c_positive))",
        "objective_coefficients": {"trace_two": 4050, "trace_three": 243000},
        "reused_oracle_records": 2, "old_controls_reexecuted": False, "old_oracle_solves_reexecuted": False,
        "python_version": "3.14.3", "python_executable_sha256": core.SAGE_PYTHON_SHA256,
        "expected_python_version": "3.14.3", "expected_python_executable_sha256": core.SAGE_PYTHON_SHA256,
        "integer_string_conversion_limit": 0, "external_supervisor_required": True, "global_time_limit_seconds": 60,
        "cumulative_counts": HISTORICAL_COUNTS, "denominator_boundary_record": None,
    }.items():
        core.exact(manifest[key], expected, f"adaptive manifest {key}")
    archive["runtime_checks"].append(core.available_executable(manifest["python_executable"], core.SAGE_PYTHON_SHA256))
    late = []
    for name, record in fresh.items():
        core.exact(record["schema"], WORKER_SCHEMA, f"new record schema {name}")
        stamp = record["record_prepared_monotonic_seconds"]
        core.duration(stamp, f"new prepared timestamp {name}")
        require(start <= stamp <= archive["stopped"], f"new prepared time outside worker lifecycle {name}")
        if stamp > archive["deadline"]:
            late.append({"file": name, "prepared_overshoot_seconds": stamp-archive["deadline"]})
        if "elapsed_worker_seconds" in record:
            core.duration(record["elapsed_worker_seconds"], f"elapsed {name}")
            require(start+record["elapsed_worker_seconds"] <= stamp+1e-6, f"elapsed/prepared order {name}")
        derived = {key: record["cumulative_counts"][key]-HISTORICAL_COUNTS[key] for key in COUNT_KEYS}
        counts_check(core, derived)
        core.exact(record["cumulative_counts"], cumulative(derived), f"cumulative counter keys {name}")
    runtime = data.get("runtime.json")
    if runtime is not None:
        for key, expected in {"python_version": "3.14.3", "python_executable": manifest["python_executable"],
                              "python_executable_sha256": core.SAGE_PYTHON_SHA256,
                              "expected_sage_version_text": "SageMath version 10.9", "expected_sage_release_date": "2026-05-04",
                              "integer_string_conversion_limit": 0, "cumulative_counts": HISTORICAL_COUNTS,
                              "denominator_boundary_record": None}.items():
            core.exact(runtime[key], expected, f"adaptive runtime {key}")
        require("SageMath version 10.9" in runtime["sage_version"] and "2026-05-04" in runtime["sage_version"],
                "adaptive Sage identity")
        require(manifest["record_prepared_monotonic_seconds"] <= runtime["record_prepared_monotonic_seconds"],
                "runtime before manifest")
    core.exact(archive["inherited"], [f"reused-oracle-{j:04d}.json" for j in range(len(archive["inherited"]))],
               "inherited copy publication order")
    if archive["inherited"]:
        require(runtime is not None, "inherited copies before runtime validation")
    reuse = data.get("reuse.json")
    if reuse is not None:
        core.exact(archive["inherited"], ["reused-oracle-0000.json", "reused-oracle-0001.json"], "complete inherited copy pair")
        core.exact(reuse["source_bindings"], worker_bindings(core, old), "reuse source/input bindings")
        core.exact(reuse["predecessor_acceptance"], {"file": "direction_kernel_global_accept.json",
                    "sha256": PREDECESSOR_ACCEPTANCE_SHA256, "status": "ACCEPTED"}, "reuse acceptance")
        core.exact(reuse["historical_counts"], historical, "reuse historical counts")
        core.exact(reuse["copied_oracles"], [core.reference(name, hashes) for name in archive["inherited"]], "copied oracle references")
        core.exact(reuse["initial_state_sha256"], core.state_hash(old["P"], old["x"]), "reused initial state")
        core.exact(reuse["first_oracle_state_sha256"], core.state_hash(old["Q"], old["y"]), "reused oracle state")
        record_counts(core, reuse, "counts", zero_counts())
        core.exact(reuse["denominator_boundary_record"], None, "no initial denominator boundary")
        require(runtime["record_prepared_monotonic_seconds"] <= reuse["record_prepared_monotonic_seconds"], "reuse before runtime")
    require(reuse is not None or (not archive["oracles"] and not archive["steps"]), "new math before complete reuse")
    return {"prepared_after_deadline": late, "worker_started_monotonic_seconds": start,
            "inherited_record_timestamps_are_historical": True, "prepared_timestamps_are_publication_timestamps": False}


def evaluation_stop(evaluation, ref):
    if evaluation["has_weighted_witness"]:
        return {"reason": "weighted_counterexample_witness", "candidate": ref, "denominator_boundary": None}
    if evaluation["arithmetic_boundary_exceeded"]:
        return {"reason": "denominator_bit_limit", "candidate": None, "denominator_boundary": ref}
    return None


def sequence_check(core, archive, old, verifier):
    data, hashes = archive["data"], archive["hashes"]
    counts, commits, oracles, steps = zero_counts(), {}, [], []
    state = previous = last_oracle = last_step = trigger = None
    if "manifest.json" in data:
        previous = core.reference("manifest.json", hashes)
        commits["manifest.json"] = {"state": None, "counts": dict(counts), "last_oracle": None, "last_step": None}
    if "reuse.json" in data:
        state = (old["P"], old["x"])
        previous = core.reference("reuse.json", hashes)
        last_oracle = core.reference("reused-oracle-0001.json", hashes)
        commits["reuse.json"] = {"state": state, "counts": dict(counts), "last_oracle": last_oracle, "last_step": None}
    final_index = max(len(archive["steps"]), len(archive["oracles"])+1 if archive["oracles"] else 0)
    for j in range(1, final_index+1):
        require(trigger is None and state is not None, "new work after a stopping trigger or before inherited input")
        before, oracle_name = state, f"oracle-{j:04d}.json"
        if j == 1:
            Q, y = old["Q"], old["y"]
        else:
            require(oracle_name in data and f"step-{j-1:04d}.json" in data, "new oracle lacks previous accepted step")
            record = data[oracle_name]
            core.exact(record["index"], j, "fresh oracle index")
            core.exact(record["kind"], "gradient", "fresh oracle kind")
            core.exact(record["budget"], str(W), "fresh oracle budget")
            core.exact(record["previous_commit"], previous, "fresh oracle predecessor")
            core.exact(record["input_state"], core.state_record(*before), "fresh full oracle input")
            core.exact(record["input_state_sha256"], core.state_hash(*before), "fresh oracle input hash")
            cost = core.gradient(before[0])
            core.exact(record["costs"], core.strings(cost), "fresh full global gradient")
            core.exact(record["costs_sha256"], hashlib.sha256(core.canonical(core.strings(cost))).hexdigest(), "fresh cost hash")
            Q, y, optimum = core.oracle_certificate(record["certificate"], cost, W)
            core.exact(record["returned_state_sha256"], core.state_hash(Q, y), "fresh returned state hash")
            evaluation = check_evaluation(core, record["evaluation"], Q, y, verifier)
            counts = increment(counts, oracle=True)
            record_counts(core, record, "counts_after_oracle", counts)
            core.exact(record["denominator_boundary_record"], None, "boundary set before oracle publication")
            last_oracle = core.reference(oracle_name, hashes)
            oracles.append({"file": oracle_name, "sha256": hashes[oracle_name], "linear_objective": str(optimum),
                            "evaluation": evaluation, "counts": dict(counts)})
            require(data[previous["file"]]["record_prepared_monotonic_seconds"] <= record["record_prepared_monotonic_seconds"],
                    "fresh oracle precedes input commit")
            trigger = evaluation_stop(evaluation, last_oracle)
        step_name = f"step-{j:04d}.json"
        if step_name not in data:
            require(j == final_index, "missing intermediate step")
            continue
        require(trigger is None, "adaptive step follows an oracle witness or arithmetic boundary")
        saved = data[step_name]
        core.exact(saved["index"], j, "adaptive step index")
        core.exact(saved["previous_commit"], previous, "adaptive step predecessor")
        core.exact(saved["oracle"], last_oracle, "adaptive step exact oracle binding")
        core.exact(saved["input_state_sha256"], core.state_hash(*before), "adaptive step exact input")
        result = step_check(core, saved, *before, Q, y, verifier)
        accepted = result["state"] is not None
        counts = increment(counts, step=True, safe=result["has_safe_trial"], accepted=accepted)
        record_counts(core, saved, "counts_after_step", counts)
        core.exact(saved["denominator_boundary_record"], None, "boundary set before step publication")
        if accepted:
            state = result["state"]
        last_step = core.reference(step_name, hashes)
        previous = last_step
        commits[step_name] = {"state": state, "counts": dict(counts), "last_oracle": last_oracle, "last_step": last_step}
        steps.append({"file": step_name, "sha256": hashes[step_name],
                      **{key: value for key, value in result.items() if key != "state"}, "counts": dict(counts),
                      "first_order_stationary_on_selected_polytope": result["cubic"]["gap"] == "0"})
        predecessor_time = data[saved["previous_commit"]["file"]]["record_prepared_monotonic_seconds"]
        if j > 1:
            predecessor_time = max(predecessor_time, data[oracle_name]["record_prepared_monotonic_seconds"])
        require(predecessor_time <= saved["record_prepared_monotonic_seconds"], "step prepared before its new inputs")
        if not accepted:
            trigger = {"reason": "adaptive_candidate_stall", "candidate": None, "denominator_boundary": None}
        else:
            trigger = evaluation_stop(result["evaluation"], last_step)
        if j == 24 and trigger is None:
            trigger = {"reason": "combined_gradient_oracle_limit", "candidate": None, "denominator_boundary": None}
    require(len(oracles) == len(archive["oracles"]) and len(steps) == len(archive["steps"]), "unverified new complete file")
    return {"commits": commits, "oracles": oracles, "steps": steps, "counts": counts, "state": state,
            "last_commit": previous, "last_oracle": last_oracle, "last_step": last_step, "trigger": trigger}


def checkpoint_check(core, archive, sequence):
    data, hashes, inventory = archive["data"], archive["hashes"], archive["terminal"]["records"]
    checkpoint = data.get("checkpoint.json")
    committed_steps = committed_accepted = 0
    state = stop_reason = candidate = boundary = None
    if checkpoint is None:
        require(not any(name in data for name in ("runtime.json", "reuse.json", "worker-result.json"))
                and not archive["oracles"] and not archive["steps"], "mandatory checkpoint missing")
    else:
        phase, commit = checkpoint["phase"], checkpoint["last_commit"]
        require(phase in {"manifest_complete", "reused_start_complete", "step_complete", "finished"}, "adaptive checkpoint phase")
        require(type(commit) is dict and commit["file"] in sequence["commits"], "adaptive checkpoint commit")
        core.exact(commit, core.reference(commit["file"], hashes), "checkpoint commit bytes")
        snapshot = sequence["commits"][commit["file"]]
        expected_counts = snapshot["counts"]
        last_oracle, last_step = snapshot["last_oracle"], snapshot["last_step"]
        if phase == "finished":
            trigger = sequence["trigger"]
            require(trigger is not None, "finished adaptive checkpoint lacks verified stop")
            core.exact(commit, sequence["last_commit"], "finished adaptive commit")
            expected_counts, last_oracle, last_step = sequence["counts"], sequence["last_oracle"], sequence["last_step"]
            stop_reason, candidate, boundary = trigger["reason"], trigger["candidate"], trigger["denominator_boundary"]
        elif phase == "manifest_complete":
            core.exact(commit["file"], "manifest.json", "manifest checkpoint")
            require(not archive["oracles"] and not archive["steps"], "new work before reused-start checkpoint")
        elif phase == "reused_start_complete":
            core.exact(commit["file"], "reuse.json", "reused-start checkpoint")
            require(not archive["oracles"], "new oracle before first-step checkpoint")
        else:
            require(re.fullmatch(r"step-\d{4}\.json", commit["file"]), "step checkpoint identity")
        record_counts(core, checkpoint, "counts", expected_counts)
        for key, expected in {"last_complete_oracle": last_oracle, "last_complete_step": last_step,
                              "stop_reason": stop_reason, "candidate_record": candidate,
                              "denominator_boundary_record": boundary}.items():
            core.exact(checkpoint[key], expected, f"checkpoint {key}")
        state = snapshot["state"]
        core.exact(checkpoint["current_state"], None if state is None else core.state_record(*state), "checkpoint full state")
        core.exact(checkpoint["current_state_sha256"], None if state is None else core.state_hash(*state), "checkpoint state hash")
        committed_steps = 0 if last_step is None else data[last_step["file"]]["index"]
        committed_accepted = snapshot["counts"]["accepted_steps"]
        require(len(archive["steps"]) <= committed_steps+1 and len(archive["oracles"]) <= committed_steps,
                "more than one next oracle/step outside checkpoint prefix")
        for ref in (commit, last_oracle, last_step, boundary, candidate):
            if ref is not None and not inherited_name(ref["file"]):
                require(data[ref["file"]]["record_prepared_monotonic_seconds"] <= checkpoint["record_prepared_monotonic_seconds"],
                        "checkpoint before its new reference")
    prefix = [f"step-{j:04d}.json" for j in range(1, committed_steps+1)]
    used = ([] if state is None else ["reused-oracle-0000.json"])
    if committed_steps:
        used += ["reused-oracle-0001.json"] + [f"oracle-{j:04d}.json" for j in range(2, committed_steps+1)]
    used.sort()
    outside_new = [name for name in archive["oracles"] if name not in used]
    outside_old = [name for name in archive["inherited"] if name not in used]
    outside_steps = [name for name in archive["steps"] if name not in prefix]
    for key, expected in {"checkpoint_reported_step_prefix": prefix, "observed_checkpoint_step_prefix": prefix,
                          "missing_checkpoint_step_files": [], "checkpoint_transition_oracle_references": used,
                          "oracle_files_outside_checkpoint_transition_prefix": outside_new,
                          "inherited_oracle_files_outside_checkpoint_transition_prefix": outside_old,
                          "step_files_outside_checkpoint_prefix": outside_steps}.items():
        core.exact(inventory[key], expected, f"checkpoint inventory {key}")
    if checkpoint is not None and checkpoint["phase"] != "finished":
        for name in outside_new + outside_steps:
            require(checkpoint["record_prepared_monotonic_seconds"] <= data[name]["record_prepared_monotonic_seconds"],
                    "complete orphan predates its checkpoint input")
    result = data.get("worker-result.json")
    if result is not None:
        require(checkpoint is not None and checkpoint["phase"] == "finished", "worker result before finished checkpoint")
        core.exact(result["status"], "worker_finished", "worker final status")
        core.exact(result["full_counterexample_goal_completed"], False, "worker cannot complete independent expansion validation")
        for key in ("stop_reason", "candidate_record", "denominator_boundary_record", "counts", "cumulative_counts",
                    "last_complete_oracle", "last_complete_step", "last_commit", "current_state_sha256"):
            core.exact(result[key], checkpoint[key], f"result/checkpoint {key}")
        require(checkpoint["record_prepared_monotonic_seconds"] <= result["record_prepared_monotonic_seconds"], "result prepared before checkpoint")
    if archive["terminal"]["process"]["return_code"] == 0:
        require(result is not None, "normal worker return without immutable final result")
    counter_names = {"checkpoint": "checkpoint.json", "progress": "progress.json", "worker_result": "worker-result.json",
                     "worker_error": "worker-error.json", "reuse": "reuse.json"}
    for field, inventory_key in (("counts", "worker_reported_counts"), ("cumulative_counts", "worker_reported_cumulative_counts")):
        core.exact(inventory[inventory_key], {key: None if name not in data else data[name][field]
                                              for key, name in counter_names.items()}, f"raw {inventory_key}")
    progress = data.get("progress.json")
    core.exact(inventory["worker_reported_stage"], {
        "checkpoint_phase": None if checkpoint is None else checkpoint["phase"], "checkpoint_stop_reason": stop_reason,
        "progress_stage": None if progress is None else progress["stage"],
        "progress_oracle_index": None if progress is None else progress["oracle_index"],
        "progress_lp_role": None if progress is None else progress.get("lp_role"),
        "worker_result_stop_reason": None if result is None else result["stop_reason"]}, "raw adaptive stage snapshots")
    return {"phase": None if checkpoint is None else checkpoint["phase"], "stop_reason": stop_reason,
            "candidate_record": candidate, "denominator_boundary_record": boundary,
            "committed_step_files": committed_steps, "committed_accepted_steps": committed_accepted,
            "committed_state_sha256": None if state is None else core.state_hash(*state),
            "new_oracles_outside_checkpoint_prefix": outside_new, "inherited_oracles_outside_checkpoint_prefix": outside_old,
            "steps_outside_checkpoint_prefix": outside_steps, "unfinished_worker_scope": stop_reason is None}


def progress_check(core, archive, sequence, old):
    data, progress = archive["data"], archive["data"].get("progress.json")
    if progress is None:
        require("runtime.json" not in data and "reuse.json" not in data, "missing progress after runtime work")
        return {"status": "ABSENT", "unsaved_certificates_accepted": 0}
    core.exact(progress["committed"], False, "progress is not committed mathematical evidence")
    counts_check(core, progress["counts"])
    core.exact(progress["cumulative_counts"], cumulative(progress["counts"]), "progress cumulative counts")
    stage, index = progress["stage"], progress["oracle_index"]
    expected = None
    if stage in {"runtime_verification", "sage_import", "validate_reused_state"}:
        require(index is None, "early stage has a target index")
        expected = zero_counts()
    elif stage in {"build_primal", "build_dual", "lp_solve", "lp_solved", "oracle_certified", "oracle_graph_evaluation"}:
        core.integer(index, 2, 24, "fresh LP progress index")
        prior = f"step-{index-1:04d}.json"
        require(prior in sequence["commits"], "pending LP lacks accepted input")
        expected = dict(sequence["commits"][prior]["counts"])
        if stage in {"build_primal", "build_dual", "oracle_certified"}:
            core.exact(progress["oracle_kind"], "gradient", "only fresh gradient solves")
        if stage == "build_dual":
            expected["lp_started"] += 1
            expected["lp_completed"] += 1
        elif stage in {"lp_solve", "lp_solved"}:
            role = progress["lp_role"]
            require(role in {"primal", "dual"}, "LP role")
            expected["lp_started"] += 1 if role == "primal" else 2
            expected["lp_completed"] += (0 if role == "primal" else 1) + int(stage == "lp_solved")
        elif stage in {"oracle_certified", "oracle_graph_evaluation"}:
            expected["lp_started"] += 2
            expected["lp_completed"] += 2
            expected["certified_oracles"] += 1
    elif stage in {"cubic_coefficients", "candidate_cost_evaluation", "accepted_mixture_graph_evaluation"}:
        core.integer(index, 1, 24, "adaptive candidate progress index")
        if index == 1:
            require("reuse.json" in data, "first candidate lacks inherited input")
            expected, P, Q = zero_counts(), old["P"], old["Q"]
        else:
            name = f"oracle-{index:04d}.json"
            require(name in data, "candidate phase lacks complete new oracle")
            expected = dict(data[name]["counts_after_oracle"])
            P = core.rational_matrix(data[name]["input_state"]["P"], N)
            Q = core.rational_matrix(data[name]["certificate"]["P"], N)
        if stage != "cubic_coefficients":
            expected["coefficient_calculations"] += 1
        if stage == "accepted_mixture_graph_evaluation":
            cost = core.gradient(P)
            gap = core.linear_value(cost, P)-core.linear_value(cost, Q)
            expected["dyadic_cost_evaluations"] += 7
            expected["safe_cost_evaluations"] += int(gap > 0)
    elif stage == "finished":
        require("worker-result.json" in data, "finished progress before result")
        expected = data["worker-result.json"]["counts"]
        core.exact(progress["stop_reason"], data["worker-result.json"]["stop_reason"], "finished progress reason")
    else:
        require(stage == "worker_error" and type(progress["error_type"]) is str and type(progress["error"]) is str,
                "unknown or malformed progress phase")
    if expected is not None:
        core.exact(progress["counts"], expected, "saved progress stage counters")
    trigger_time = None
    if sequence["trigger"] is not None:
        trigger_ref = (sequence["trigger"]["candidate"] or sequence["trigger"]["denominator_boundary"]
                       or sequence["last_step"])
        require(trigger_ref is not None, "stopping trigger lacks a complete retained record")
        trigger_time = data[trigger_ref["file"]]["record_prepared_monotonic_seconds"]
        if progress["record_prepared_monotonic_seconds"] > trigger_time:
            require(stage in {"finished", "worker_error"}, "new work phase after the selected stopping trigger")
    snapshots = []
    for name, record in data.items():
        if inherited_name(name):
            continue
        key = "counts_after_oracle" if name.startswith("oracle-") else "counts_after_step" if name.startswith("step-") else "counts"
        counters = record.get(key, zero_counts())
        counts_check(core, counters)
        core.exact(record["cumulative_counts"], cumulative(counters), f"record counter scope {name}")
        if trigger_time is not None and record["record_prepared_monotonic_seconds"] >= trigger_time:
            core.exact(counters, sequence["counts"], f"new work counted after the stopping trigger: {name}")
        snapshots.append((record["record_prepared_monotonic_seconds"], name, counters))
        boundary = record["denominator_boundary_record"]
        if boundary is not None:
            require(sequence["trigger"] is not None and boundary == sequence["trigger"]["denominator_boundary"], "unverified denominator boundary")
            require(record["record_prepared_monotonic_seconds"] >= data[boundary["file"]]["record_prepared_monotonic_seconds"],
                    "denominator boundary precedes retained point")
    prior = zero_counts()
    for stamp, name, counters in sorted(snapshots):
        require(all(counters[key] >= prior[key] for key in COUNT_KEYS), f"time-ordered counters decrease at {name}")
        prior = counters
    return {"status": "VERIFIED_SNAPSHOT", "stage": stage, "oracle_index": index, "reported_counts": progress["counts"],
            "exact_phase_counts_checked": expected is not None, "unsaved_certificates_accepted": 0,
            "worker_error_counts_scope": "bounded instrumentation only" if stage == "worker_error" else None}


def accept(directory):
    core = load_core()
    old = predecessor(core)
    archive = archive_check(core, directory, old)
    metadata = metadata_check(core, archive, old)
    verifier = core.load_verifier()
    sequence = sequence_check(core, archive, old, verifier)
    checkpoint = checkpoint_check(core, archive, sequence)
    progress = progress_check(core, archive, sequence, old)
    evaluations = [item["evaluation"] for item in sequence["oracles"]]
    evaluations += [item["evaluation"] for item in sequence["steps"] if item["evaluation"] is not None]
    witnesses = [item["file"] for item in sequence["oracles"]+sequence["steps"]
                 if item["evaluation"] is not None and item["evaluation"]["has_weighted_witness"]]
    terminal = archive["terminal"]
    return {"schema": "ch77-kernel-adaptive-accept-v1", "status": "ACCEPTED",
            "source_sha256": archive["source_bindings"]["direction_kernel_adaptive_accept.py"],
            "protocol_sha256": archive["source_bindings"]["direction_kernel_adaptive_accept.md"],
            "source_bindings": archive["source_bindings"], "artifact_directory": str(directory), "artifact_sha256": archive["hashes"],
            "predecessor_acceptance_sha256": PREDECESSOR_ACCEPTANCE_SHA256,
            "independent_helper_reuse": {"source_sha256": CORE_SHA256, "old_controls_replayed": False,
                                         "old_oracle_certificates_replayed": False, "old_archive_acceptance_replayed": False},
            "inherited_target_oracles": 2, "inherited_gradient_oracles": 1, "inherited_control_certificates": 1,
            "verified_new_gradient_oracles": len(sequence["oracles"]), "verified_new_step_files": len(sequence["steps"]),
            "verified_new_strict_mixtures": sum(item["chosen_gamma"] is not None for item in sequence["steps"]),
            "verified_new_kernel_evaluations": len(evaluations), "verified_new_graph_evaluations": 2*len(evaluations),
            "verified_complete_new_counts": sequence["counts"], "verified_complete_cumulative_counts": cumulative(sequence["counts"]),
            "oracle_records": sequence["oracles"], "step_records": sequence["steps"], "checkpoint": checkpoint, "progress": progress,
            "weighted_witness_records": witnesses, "explicit_expansion_verified": False, "full_counterexample_goal_completed": False,
            "completed_adaptive_stall_certifies_first_order_stationarity": checkpoint["stop_reason"] == "adaptive_candidate_stall",
            "nonlinear_local_or_global_optimum_certified": False, "decoded_cover_optimality_certified": False,
            "support_exhaustion_or_all_graph_exclusion": False, "acceptance_solver_calls": 0,
            "python_version": platform.python_version(), "python_executable": sys.executable,
            "python_executable_sha256": file_hash(Path(sys.executable)), "integer_string_conversion_limit": sys.get_int_max_str_digits(),
            "acceptance_wall_limit_seconds": ACCEPTANCE_SECONDS, "runtime_checks": archive["runtime_checks"],
            "resource": {"supervisor_status": terminal["status"], "worker_return_code": terminal["process"]["return_code"],
                         "deadline_fired": terminal["deadline_fired"], "signals": terminal["signals"],
                         "worker_lifecycle_wall_seconds": terminal["worker_lifecycle_wall_seconds"],
                         "lifecycle_overshoot_seconds": max(0.0, archive["stopped"]-archive["deadline"]),
                         "record_metadata": metadata, "durable_publication_before_deadline_certified": False}}


def timeout(signum, frame):
    raise TimeoutError("120-second independent adaptive acceptance deadline")


def main():
    sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact_directory", nargs="?", type=Path, default=HERE / "direction_kernel_adaptive_artifact")
    parser.add_argument("--output", type=Path, default=HERE / "direction_kernel_adaptive_accept.json")
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "use pinned CPython 3.13.2 through uv")
    directory, output = args.artifact_directory.resolve(), args.output.resolve()
    require(directory.is_dir(), "adaptive artifact directory missing")
    require(not output.exists() and output.parent.is_dir(), "refusing existing acceptance or missing output parent")
    require(directory not in output.parents, "acceptance must be outside the frozen archive")
    started = time.monotonic()
    previous_handler = signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, ACCEPTANCE_SECONDS)
    try:
        result = accept(directory)
        result["verification_wall_seconds"] = time.monotonic()-started
        result["accepted_utc"] = datetime.now(timezone.utc).isoformat()
        with output.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
            stream.write("\n")
        print(json.dumps({"status": "ACCEPTED", "verification_wall_seconds": result["verification_wall_seconds"],
                          "verified_new_gradient_oracles": result["verified_new_gradient_oracles"],
                          "verified_new_step_files": result["verified_new_step_files"],
                          "committed_accepted_steps": result["checkpoint"]["committed_accepted_steps"],
                          "stop_reason": result["checkpoint"]["stop_reason"], "output_sha256": file_hash(output)}), flush=True)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)


if __name__ == "__main__":
    main()
