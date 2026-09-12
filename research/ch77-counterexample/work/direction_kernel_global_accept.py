"""Independent rational acceptance of one globally coupled kernel diagnostic.

Standard library only. No Sage or generator import, solver, optimization,
rounding trial or repeated trajectory. The archived primal/dual equalities
certify linear-oracle optima; no nonlinear global optimum is inferred.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import importlib.util
import json
from math import gcd, isfinite, lcm
from pathlib import Path
import platform
import re
import signal
import sys
import time


HERE = Path(__file__).resolve().parent
N, W, MAX_ORACLES = 10, Fraction(3), 24
ETA = Fraction(1, 90)
GRID = [Fraction(1, 2 ** power) for power in range(7)]
ACCEPTANCE_SECONDS = 120
VERIFIER_SHA256 = "239c66021ca73a0dfe71f0f6399b6f5f7aad8fc625183bfde834a68df9e123dc"
GENERATOR_SHA256 = "5fa5c86bf30ec0d89cfb4a0a277faebbb850fb86d2b4adf39fb8ae8b1f5c6213"
PROTOCOL_SHA256 = "5b37349ead4e830a6c229d75f11a60fb32ff554d47e0b06e2d5b247267eba992"
SUPERVISOR_SHA256 = "62048d210052421fc7136374909a6eb663e293464424b6e9221894e425eaec6d"
THEORY_SHA256 = "140811cae6d4d923119a0bef0914c2bba2a7a628acf6f64f4fb4a38690cde656"
SAGE_LAUNCHER_SHA256 = "9efabd3eb4d5955d119ce0d8b2c5e96d098479f126d46ccb2d3740413a9db1dc"
SAGE_PYTHON_SHA256 = "8613b82ac3d429b4ee02d03200da80a1a863b903b71cd54e9bbe65ae6bff3f78"
WORKER_SCHEMA = "kernel-global-v1"
SUPERVISOR_SCHEMA = "ch77-kernel-global-supervisor-v1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def exact(actual, expected, description):
    require(canonical(actual) == canonical(expected), description)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON object key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"nonstandard JSON constant {value}")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object,
                      parse_constant=reject_constant)


def rational(value):
    require(type(value) is str, "rational must be a canonical string")
    answer = Fraction(value)
    require(str(answer) == value, "noncanonical rational string")
    return answer


def rational_vector(values, n):
    require(type(values) is list and len(values) == n, "rational-vector dimension")
    return [rational(value) for value in values]


def rational_matrix(values, n):
    require(type(values) is list and len(values) == n, "rational-matrix dimension")
    return [rational_vector(row, n) for row in values]


def strings(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, list):
        return [strings(item) for item in value]
    if isinstance(value, dict):
        return {key: strings(item) for key, item in value.items()}
    return value


def integer(value, lower, upper, description):
    require(type(value) is int and lower <= value <= upper, description)


def duration(value, description):
    require(type(value) in (int, float) and isfinite(value) and value >= 0, description)


def initial_cost(n=N):
    return [[Fraction(0) if i == j else Fraction(1 + int(hashlib.sha256(
        f"kernel-global/20260913/{i}/{j}".encode("ascii")).hexdigest()[:4], 16))
             for j in range(n)] for i in range(n)]


def check_feasibility(P, x, budget):
    n = len(P)
    require(len(x) == n and all(len(row) == n for row in P), "kernel dimension")
    require(all(0 <= value <= 1 for value in x) and sum(x) <= budget, "shared-cap budget or coordinate")
    for i, row in enumerate(P):
        require(row[i] == 0 and sum(row) == 1, "kernel diagonal or row sum")
        require(all(0 <= value <= x[j] for j, value in enumerate(row)), "nonnegative kernel/cap inequality")


def direct_traces(P):
    """Expand the two closed-walk sums directly, without matrix powering."""
    n = len(P)
    t2 = sum(P[i][j] * P[j][i] for i in range(n) for j in range(n))
    t3 = sum(P[i][j] * P[j][k] * P[k][i] for i in range(n) for j in range(n) for k in range(n))
    return [t2, t3]


def objective(P):
    t2, t3 = direct_traces(P)
    return 4050 * t2 + 243000 * t3


def gradient(P):
    """Off-diagonal derivative via paths j -> k -> i; diagonal is fixed."""
    n = len(P)
    return [[Fraction(0) if i == j else 8100 * P[j][i]
             + 729000 * sum(P[j][k] * P[k][i] for k in range(n))
             for j in range(n)] for i in range(n)]


def linear_value(cost, P):
    return sum(value * P[i][j] for i, row in enumerate(cost) for j, value in enumerate(row))


def dual_value_and_check(cost, dual, budget):
    """Check the explicit nonnegative-cost LP dual, never a solver status."""
    n = len(cost)
    lam = rational_vector(dual["lambda"], n)
    a = rational_matrix(dual["a"], n)
    mu = rational(dual["mu"])
    nu = rational_vector(dual["nu"], n)
    require(all(value >= 0 for value in lam + nu) and mu >= 0,
            "nonnegative dual multiplier")
    require(all(a[i][i] == 0 for i in range(n)) and all(value >= 0 for row in a for value in row),
            "dual cap multiplier or diagonal")
    for i in range(n):
        for j in range(n):
            if i != j:
                require(lam[i] - a[i][j] <= cost[i][j], "dual kernel inequality")
    require(all(sum(a[i][j] for i in range(n)) <= mu + nu[j] for j in range(n)),
            "dual cap-coordinate inequality")
    return sum(lam) - budget * mu - sum(nu)


def oracle_certificate(saved, cost, budget):
    n = len(cost)
    P = rational_matrix(saved["P"], n)
    x = rational_vector(saved["x"], n)
    check_feasibility(P, x, budget)
    primal = linear_value(cost, P)
    exact(saved["primal_objective"], str(primal), "claimed primal linear objective")
    prices = saved["dual"]
    normalized = {"lambda": prices["row_price"], "a": prices["capacity_price"],
                  "mu": prices["mass_price"], "nu": prices["upper_price"]}
    dual = dual_value_and_check(cost, normalized, budget)
    exact(prices["objective"], str(dual), "claimed dual objective")
    require(primal == dual, "nonzero exact primal-dual gap")
    return P, x, primal


def state_record(P, x):
    return {"P": strings(P), "x": strings(x)}


def state_hash(P, x):
    return hashlib.sha256(canonical(state_record(P, x))).hexdigest()


def mix(P, x, Q, y, gamma):
    return ([[a + gamma * (b - a) for a, b in zip(row, other)] for row, other in zip(P, Q)],
            [a + gamma * (b - a) for a, b in zip(x, y)])


def complete_grid(P, x, Q, y, budget):
    baseline = objective(P)
    best_value = baseline
    best_gamma = None
    trials = []
    for gamma in GRID:
        trial, caps = mix(P, x, Q, y, gamma)
        check_feasibility(trial, caps, budget)
        t2, t3 = direct_traces(trial)
        value = 4050 * t2 + 243000 * t3
        trials.append({"gamma": str(gamma), "tr2": str(t2), "tr3": str(t3), "F": str(value)})
        # The listed grid order breaks exact objective ties.
        if value < best_value:
            best_value, best_gamma = value, gamma
    return trials, best_gamma, best_value


def load_verifier():
    path = HERE / "verify.py"
    require(file_hash(path) == VERIFIER_SHA256, "strict verifier bytes changed")
    spec = importlib.util.spec_from_file_location("independent_kernel_graph_verifier", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def graph_certificate(rows, verifier):
    require(type(rows) is list and all(type(row) is list and row == sorted(row) for row in rows),
            "noncanonical graph rows")
    r = min(len(row) for row in rows)
    require(r >= 1, "decoded graph has an empty outgoing row")
    result = verifier.verify_graph_data({"n": len(rows), "r": r, "adjacency": rows})
    require(result["algorithms_agree"] and result["positive_degree_cycle_exists"],
            "independent graph algorithms disagree")
    return result


def outgoing_cover(rows, weights):
    require(len(rows) == len(weights) and all(weight >= 0 for weight in weights), "cover domain")
    row_masses = [sum(weights[head] for head in row) for row in rows]
    require(all(mass >= 1 for mass in row_masses), "a complete outgoing cover inequality fails")
    return row_masses


def decode(P, x, eta, verifier):
    n = len(P)
    rows = [[j for j, value in enumerate(row) if i != j and value >= eta]
            for i, row in enumerate(P)]
    masses = [sum(P[i][j] for j in row) for i, row in enumerate(rows)]
    retained = min(masses)
    require(retained > 0, "empty retained kernel row")
    untrimmed = [cap / retained for cap in x]
    raw_cover_rows = outgoing_cover(rows, untrimmed)
    z = [min(Fraction(1), value) for value in untrimmed]
    cover_rows = outgoing_cover(rows, z)
    if n == N and eta == ETA:
        require(retained > Fraction(9, 10) and sum(untrimmed) < Fraction(10, 3)
                and sum(z) <= sum(untrimmed), "target threshold mass or cover bound")
    graph = graph_certificate(rows, verifier)
    g = graph["bfs_girth"]
    return {"adjacency": rows, "row_retained_mass": strings(masses), "h": str(retained),
            "raw_cover": strings(untrimmed), "raw_cover_mass": str(sum(untrimmed)),
            "raw_cover_row_masses": strings(raw_cover_rows),
            "cover": strings(z), "cover_row_masses": strings(cover_rows), "cover_mass": str(sum(z)),
            "girth": g, "weighted_certificate": sum(z) <= g - 1,
            "strict_graph": graph}


def raw_support(P, x, verifier):
    rows = [[j for j, value in enumerate(row) if value > 0] for row in P]
    masses = outgoing_cover(rows, x)
    graph = graph_certificate(rows, verifier)
    return {"adjacency": rows, "cover": strings(x), "cover_mass": str(sum(x)),
            "cover_row_masses": strings(masses), "girth": graph["bfs_girth"],
            "weighted_certificate": sum(x) <= graph["bfs_girth"] - 1, "strict_graph": graph}


def fixed_control_inputs():
    """Definitions of the three selected controls, independent of saved data."""
    half = Fraction(1, 2)
    linear = {"n": 3, "budget": Fraction(3, 2),
              "cost": [[Fraction(0), Fraction(0), Fraction(2)],
                       [Fraction(0), Fraction(0), Fraction(3)],
                       [Fraction(1), Fraction(0), Fraction(0)]],
              "P": [[Fraction(0) if i == j else half for j in range(3)] for i in range(3)],
              "x": [half] * 3, "objective": Fraction(3)}
    epsilon = Fraction(1, 100)
    caps = [1 - epsilon] * 4 + [epsilon] * 2
    adjacency = [[1, 4], [2, 5], [3, 5], [0, 4], [1, 5], [3, 4]]
    P = [[caps[j] if j in row else Fraction(0) for j in range(6)] for row in adjacency]
    loss = {"n": 6, "budget": Fraction(4), "P": P, "x": caps,
            "thresholds": [epsilon, 2 * epsilon],
            "traces": [2 * epsilon ** 2, 6 * epsilon ** 2 * (1 - epsilon)]}
    clockwise = [[Fraction(int(j == (i + 1) % 3)) for j in range(3)] for i in range(3)]
    counterclockwise = [[Fraction(int(j == (i - 1) % 3)) for j in range(3)] for i in range(3)]
    caps = [Fraction(1)] * 3
    midpoint, midpoint_caps = mix(clockwise, caps, counterclockwise, caps, half)
    mixture = {"n": 3, "budget": Fraction(3), "P": clockwise, "Q": counterclockwise,
               "x": caps, "midpoint": midpoint, "midpoint_x": midpoint_caps,
               "endpoint_F": Fraction(729000), "midpoint_F": Fraction(188325)}
    return linear, loss, mixture


def weighted_witness(rows, weights, girth, verifier):
    labels = [i for i, weight in enumerate(weights) if weight > 0]
    indices = {old: new for new, old in enumerate(labels)}
    supported = [[indices[head] for head in rows[tail] if head in indices] for tail in labels]
    supported_weights = [weights[label] for label in labels]
    outgoing_cover(supported, supported_weights)
    supported_graph = graph_certificate(supported, verifier)
    require(supported_graph["bfs_girth"] == girth, "positive-label restriction changed actual girth")
    denominator = lcm(*(weight.denominator for weight in supported_weights))
    multiplicities = [int(weight * denominator) for weight in supported_weights]
    common = gcd(*multiplicities)
    primitive = [value // common for value in multiplicities]
    demand = min(sum(primitive[head] for head in row) for row in supported)
    order = sum(primitive)
    threshold = (order + demand - 1) // demand
    require(girth > threshold and 1 <= demand < order, "weighted finite-expansion inequality")
    return {"positive_labels": labels, "adjacency": supported, "weights": [str(value) for value in primitive],
            "minimum_outdegree": str(demand), "expanded_order": str(order), "base_girth": girth,
            "ceiling_order_over_degree": str(threshold),
            "status": "exact_weighted_witness_explicit_expansion_pending"}


def graph_record(rows, weights, graph, verifier):
    masses = outgoing_cover(rows, weights)
    require(all(weights[head] > 0 for row in rows for head in row), "arc into a zero-cap label")
    mass = sum(weights)
    girth = graph["bfs_girth"]
    return {"adjacency": rows, "adjacency_sha256": hashlib.sha256(canonical(rows)).hexdigest(),
            "girth": girth, "cover": strings(weights), "cover_mass": str(mass),
            "row_masses": strings(masses), "positive_labels": [i for i, value in enumerate(weights) if value > 0],
            "cover_is_asserted_optimal": False,
            "girth_four_benchmark_improved": girth >= 4 and mass < Fraction(10, 3),
            "weighted_counterexample_witness": weighted_witness(rows, weights, girth, verifier)
            if mass <= girth - 1 else None}


def check_evaluation(saved, P, x, eta, verifier):
    t2, t3 = direct_traces(P)
    F = 4050 * t2 + 243000 * t3
    raw = raw_support(P, x, verifier)
    threshold = decode(P, x, eta, verifier)
    raw_record = graph_record(raw["adjacency"], x, raw["strict_graph"], verifier)
    threshold_record = graph_record(threshold["adjacency"], rational_vector(threshold["cover"], len(P)),
                                    threshold["strict_graph"], verifier)
    gate = t2 < 2 * eta ** 2 and t3 < 3 * eta ** 3
    if gate:
        require(threshold["girth"] >= 4, "strict trace gate failed on actual threshold graph")
    if F == 0:
        require(raw["girth"] >= 4, "zero return objective has a raw short cycle")
    if len(P) == N and eta == ETA and F < 1:
        require(threshold["girth"] >= 4, "target objective gate failed")
    expected = {"trace_two": str(t2), "trace_three": str(t3), "F": str(F), "raw_graph": raw_record,
                "threshold": {"eta": str(eta), "h": threshold["h"],
                              "retained_transition_masses": threshold["row_retained_mass"],
                              "raw_cover": threshold["raw_cover"], "raw_cover_mass": threshold["raw_cover_mass"],
                              "trace_gate_passed": gate, "graph": threshold_record}}
    exact(saved, expected, "kernel, graph or cover evaluation mismatch")
    return {"state_sha256": state_hash(P, x), "trace_two": str(t2), "trace_three": str(t3), "F": str(F),
            "raw": {"graph": raw["strict_graph"], "cover": raw_record["cover"],
                    "cover_mass": raw_record["cover_mass"], "witness": raw_record["weighted_counterexample_witness"]},
            "threshold": {"graph": threshold["strict_graph"], "h": threshold["h"],
                          "raw_cover": threshold["raw_cover"], "raw_cover_mass": threshold["raw_cover_mass"],
                          "raw_cover_row_masses": threshold["raw_cover_row_masses"],
                          "cover": threshold_record["cover"], "cover_mass": threshold_record["cover_mass"],
                          "witness": threshold_record["weighted_counterexample_witness"]},
            "has_weighted_witness": raw_record["weighted_counterexample_witness"] is not None
            or threshold_record["weighted_counterexample_witness"] is not None,
            "selected_girth_four_cover_comparison_met": threshold_record["girth_four_benchmark_improved"],
            "decoded_cover_optimality_certified": False, "explicit_expansion_verified": False}


COUNT_KEYS = ("lp_started", "lp_completed", "certified_oracles", "target_oracles_completed",
              "gradient_oracles_completed", "dyadic_cost_evaluations", "kernel_evaluations",
              "graph_evaluations", "accepted_steps")


def control_counts():
    return dict(zip(COUNT_KEYS, (2, 2, 1, 0, 0, 0, 5, 10, 0)))


def updated_counts(counts, *, oracle=False, gradient_oracle=False, step=False, accepted=False):
    answer = dict(counts)
    if oracle:
        answer["lp_started"] += 2
        answer["lp_completed"] += 2
        answer["certified_oracles"] += 1
        answer["target_oracles_completed"] += 1
        answer["gradient_oracles_completed"] += int(gradient_oracle)
        answer["kernel_evaluations"] += 1
        answer["graph_evaluations"] += 2
    if step:
        answer["dyadic_cost_evaluations"] += len(GRID)
    if accepted:
        answer["kernel_evaluations"] += 1
        answer["graph_evaluations"] += 2
        answer["accepted_steps"] += 1
    return answer


def check_controls(saved, verifier):
    linear, loss, mixture = fixed_control_inputs()
    case = saved["fractional_oracle"]
    exact(case["n"], linear["n"], "control order")
    exact(case["budget"], str(linear["budget"]), "control budget")
    exact(case["costs"], strings(linear["cost"]), "control costs")
    P, x, optimum = oracle_certificate(case["certificate"], linear["cost"], linear["budget"])
    require(P == linear["P"] and x == linear["x"] and optimum == linear["objective"], "fixed exact LP control")
    require(rational(case["certificate"]["dual"]["mass_price"]) > 0, "control does not exercise the mass price")
    boundary = saved["threshold_boundary"]
    exact(boundary["epsilon"], "1/100", "control epsilon")
    exact(boundary["state"], state_record(loss["P"], loss["x"]), "six-label control kernel")
    check_feasibility(loss["P"], loss["x"], loss["budget"])
    require(direct_traces(loss["P"]) == loss["traces"], "six-label exact trace identity")
    first = check_evaluation(boundary["at_epsilon"], loss["P"], loss["x"], loss["thresholds"][0], verifier)
    second = check_evaluation(boundary["at_twice_epsilon"], loss["P"], loss["x"], loss["thresholds"][1], verifier)
    require(first["threshold"]["graph"]["bfs_girth"] == 2 and first["threshold"]["h"] == "1"
            and second["threshold"]["graph"]["bfs_girth"] == 4 and second["threshold"]["h"] == "99/100",
            "threshold equality/deletion controls")
    exact(second["threshold"]["cover"], ["1"] * 4 + ["1/99"] * 2, "clipped control cover")
    union = saved["mixture_union"]
    points = [(mixture["P"], mixture["x"]), (mixture["Q"], mixture["x"]),
              (mixture["midpoint"], mixture["midpoint_x"])]
    exact(union["states"], [state_record(P, x) for P, x in points], "mixture support control points")
    require(len(union["evaluations"]) == 3, "mixture evaluation count")
    evaluations = []
    for (P, x), evaluation in zip(points, union["evaluations"]):
        check_feasibility(P, x, mixture["budget"])
        evaluations.append(check_evaluation(evaluation, P, x, ETA, verifier))
    exact([item["raw"]["graph"]["bfs_girth"] for item in evaluations], [3, 3, 2], "mixture girth control")
    exact([item["F"] for item in evaluations], ["729000", "729000", "188325"], "mixture objective control")
    exact(saved["schema"], "kernel-global-v1", "control schema")
    require(saved["all_controls_passed"] is True, "control status")
    exact(saved["counts_after_controls"], control_counts(), "complete control counters")
    return {"status": "VERIFIED", "linear_oracles": 1, "LP_certificates": 1,
            "kernel_evaluations": 5, "graph_evaluations": 10, "counts": control_counts(),
            "threshold_boundary": [first, second], "mixture_union": evaluations}


def zero_counts():
    return dict.fromkeys(COUNT_KEYS, 0)


def check_counts(counts):
    exact(sorted(counts), sorted(COUNT_KEYS), "counter key set")
    limits = (52, 52, 26, 25, 24, 168, 54, 108, 24)
    for key, limit in zip(COUNT_KEYS, limits):
        integer(counts[key], 0, limit, f"bounded instrumentation {key}")
    require(counts["lp_completed"] <= counts["lp_started"] <= counts["lp_completed"] + 1,
            "sequential LP call instrumentation")
    require(2 * counts["certified_oracles"] <= counts["lp_completed"], "certificate precedes two solves")
    require(counts["gradient_oracles_completed"] <= counts["target_oracles_completed"]
            <= counts["gradient_oracles_completed"] + 1, "target oracle instrumentation")


def reference(name, hashes):
    require(name in hashes, f"missing referenced file {name}")
    return {"file": name, "sha256": hashes[name]}


def file_kind(name):
    if name.endswith(".tmp") or ".tmp" in name or name.startswith("."):
        return "PARTIAL_TEMPORARY"
    if re.fullmatch(r"oracle-\d{4}\.json", name):
        return "IMMUTABLE_ORACLE"
    if re.fullmatch(r"step-\d{4}\.json", name):
        return "IMMUTABLE_STEP"
    if name in {"manifest.json", "runtime.json", "controls.json", "worker-result.json", "worker-error.json"}:
        return "IMMUTABLE_WORKER_RECORD"
    return {"checkpoint.json": "ATOMIC_WORKER_CHECKPOINT", "progress.json": "ATOMIC_WORKER_PROGRESS",
            "supervisor.json": "IMMUTABLE_SUPERVISOR_METADATA", "stdout.log": "WORKER_LOG",
            "stderr.log": "WORKER_LOG"}.get(name, "UNRECOGNIZED")


def available_executable(path, expected):
    require(type(path) is str and Path(path).is_absolute(), "recorded executable path")
    available = Path(path).is_file()
    if available:
        require(file_hash(Path(path)) == expected, "available recorded executable bytes changed")
    return {"path": path, "sha256": expected, "available_and_hash_checked": available}


def check_archive(directory):
    supervisor = load_json(directory / "supervisor.json")
    terminal = load_json(directory / "terminal.json")
    exact(supervisor["schema"], SUPERVISOR_SCHEMA, "supervisor schema")
    exact(terminal["schema"], SUPERVISOR_SCHEMA, "terminal schema")
    frozen = supervisor["frozen"]
    exact(terminal["frozen"], frozen, "terminal frozen metadata")
    source_bindings = {"direction_kernel_global.py": GENERATOR_SHA256,
                       "direction_kernel_global.md": PROTOCOL_SHA256,
                       "direction_kernel_global_run.py": SUPERVISOR_SHA256,
                       "direction_kernel_rounding.md": THEORY_SHA256,
                       "verify.py": VERIFIER_SHA256,
                       "direction_kernel_global_accept.py": file_hash(Path(__file__).resolve()),
                       "direction_kernel_global_accept.md": file_hash(Path(__file__).with_suffix(".md"))}
    for name, expected in source_bindings.items():
        require(file_hash(HERE / name) == expected, f"frozen source {name}")
    for key, expected in {
        "supervisor_source_sha256": SUPERVISOR_SHA256, "worker_source_sha256": GENERATOR_SHA256,
        "worker_protocol_sha256": PROTOCOL_SHA256, "theory_sha256": THEORY_SHA256,
        "acceptor_source_sha256": source_bindings["direction_kernel_global_accept.py"],
        "acceptor_protocol_sha256": source_bindings["direction_kernel_global_accept.md"],
        "python_version": "3.13.2", "expected_sage_version": "10.9",
        "expected_sage_python_version": "3.14.3", "sage_launcher_sha256": SAGE_LAUNCHER_SHA256,
        "sage_python_executable_sha256": SAGE_PYTHON_SHA256,
        "wall_seconds": 60.0, "term_grace_seconds": 1.0, "kill_reap_seconds": 2.0, "restarts": 0,
        "environment_overrides": {"DOT_SAGE": "/private/tmp/ch77-kernel-sage",
                                  "UV_CACHE_DIR": "/private/tmp/ch77-uv-cache",
                                  "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache"},
    }.items():
        exact(frozen[key], expected, f"frozen {key}")
    runtime_checks = [available_executable(frozen["python_executable"], frozen["python_executable_sha256"]),
                      available_executable(frozen["sage_launcher"], SAGE_LAUNCHER_SHA256),
                      available_executable(frozen["sage_python_executable"], SAGE_PYTHON_SHA256)]
    argv = frozen["argv"]
    require(type(argv) is list and len(argv) == 9 and Path(argv[2]).name == "direction_kernel_global.py",
            "single prescribed Sage worker command")
    exact(argv[:2], [frozen["sage_launcher"], "-python"], "Sage command prefix")
    exact(argv[3:], ["--output-dir", supervisor["output_directory"], "--expect-source-sha256",
                     GENERATOR_SHA256, "--expect-protocol-sha256", PROTOCOL_SHA256], "worker arguments")
    start, deadline = supervisor["started_monotonic"], supervisor["deadline_monotonic"]
    duration(start, "supervisor start")
    require(deadline == start + 60.0, "external deadline interval")
    exact(terminal["started_monotonic"], start, "terminal start")
    exact(terminal["deadline_monotonic"], deadline, "terminal deadline")
    exact(terminal["mathematical_acceptance_claim"], False, "supervisor makes no mathematical verdict")
    exact(terminal["deadline_semantics"], supervisor["deadline_semantics"], "recorded deadline scope")
    require(type(terminal["deadline_fired"]) is bool, "deadline indicator")
    duration(terminal["worker_lifecycle_wall_seconds"], "worker lifecycle time")
    stopped = start + terminal["worker_lifecycle_wall_seconds"]
    status = terminal["status"]
    require(status in {"WORKER_EXITED", "DEADLINE", "DEADLINE_BEFORE_LAUNCH", "EXTERNAL_INTERRUPT",
                       "LAUNCH_ERROR", "SUPERVISOR_ERROR"}, "supervisor did not establish terminal cleanup")
    proc = terminal["process"]
    if terminal["pid"] is None:
        require(terminal["pgid"] is None and proc["return_code"] is None
                and not proc["leader_reaped"] and not proc["process_group_exists"], "unlaunched process state")
        require(not terminal["records_observed_after_group_exit"], "unlaunched observation scope")
    else:
        integer(terminal["pid"], 1, 2**63 - 1, "worker PID")
        exact(terminal["pgid"], terminal["pid"], "new process group")
        require(proc["leader_reaped"] is True and proc["process_group_exists"] is False
                and type(proc["return_code"]) is int, "worker group not terminal")
        require(terminal["records_observed_after_group_exit"] is True, "inventory before group exit")
        for key in ("launch_started_monotonic", "launch_completed_monotonic"):
            duration(terminal[key], key)
        require(start <= terminal["launch_started_monotonic"] <= terminal["launch_completed_monotonic"]
                <= proc["terminal_poll_monotonic"] <= stopped, "launch/termination chronology")
    if status in {"DEADLINE", "DEADLINE_BEFORE_LAUNCH"}:
        require(terminal["deadline_fired"] and stopped >= deadline, "deadline terminal chronology")
    if status == "WORKER_EXITED":
        require(not terminal["deadline_fired"] and terminal["pid"] is not None, "normal terminal metadata")
    previous_signal = start
    for event in terminal["signals"]:
        require(event["signal"] in {"SIGTERM", "SIGKILL"} and event["result"] in {"SENT", "GROUP_ABSENT", "ERROR"},
                "termination event")
        moment = event["monotonic"]
        require(previous_signal <= moment <= start + event["elapsed_seconds"] <= stopped,
                "signal chronology")
        if event["reason"] == "DEADLINE":
            require(moment >= deadline, "deadline signal arrived before its declared boundary")
        previous_signal = moment
    for request in terminal["external_stop_requests"]:
        require(request["signal"] in {"SIGTERM", "SIGINT"} and start <= request["monotonic"] <= stopped,
                "external stop chronology")
    for key in ("user_cpu_seconds", "system_cpu_seconds", "maximum_rss_native"):
        duration(terminal["child_resource"][key], f"resource {key}")
    records = terminal["records"]
    exact(records["snapshot_errors"], [], "unreadable archived complete snapshot")
    inventory, data, hashes = [], {}, {"terminal.json": file_hash(directory / "terminal.json")}
    for path in sorted(directory.iterdir(), key=lambda item: item.name):
        require(path.is_file() and not path.is_symlink(), "archive contains a directory or symbolic link")
        if path.name == "terminal.json":
            continue
        kind = file_kind(path.name)
        require(kind != "UNRECOGNIZED", f"unrecognized archived file {path.name}")
        digest = file_hash(path)
        hashes[path.name] = digest
        inventory.append({"path": path.name, "kind": kind, "sha256": digest, "size_bytes": path.stat().st_size})
        if path.suffix == ".json" and kind not in {"PARTIAL_TEMPORARY", "IMMUTABLE_SUPERVISOR_METADATA"}:
            data[path.name] = load_json(path)
    exact(records["files"], inventory, "posttermination complete byte inventory")
    for key, name in (("checkpoint", "checkpoint.json"), ("progress", "progress.json"),
                      ("manifest", "manifest.json"), ("runtime", "runtime.json"),
                      ("worker_result", "worker-result.json"), ("worker_error", "worker-error.json")):
        exact(records[key], data.get(name), f"terminal raw {key} snapshot")
    oracles = sorted(name for name in data if re.fullmatch(r"oracle-\d{4}\.json", name))
    steps = sorted(name for name in data if re.fullmatch(r"step-\d{4}\.json", name))
    exact(records["canonical_oracle_files"], oracles, "oracle file list")
    exact(records["canonical_step_files"], steps, "step file list")
    exact(records["observed_canonical_counts"], {"oracles": len(oracles), "steps": len(steps)}, "file counts")
    exact(records["partial_files"], [item["path"] for item in inventory if item["kind"] == "PARTIAL_TEMPORARY"],
          "partial file inventory")
    exact(oracles, [f"oracle-{j:04d}.json" for j in range(len(oracles))], "complete oracle prefix")
    exact(steps, [f"step-{j:04d}.json" for j in range(1, len(steps) + 1)], "complete step prefix")
    require(len(oracles) <= MAX_ORACLES + 1 and len(steps) <= MAX_ORACLES
            and len(steps) <= max(0, len(oracles) - 1), "selected target limits")
    return {"supervisor": supervisor, "terminal": terminal, "data": data, "hashes": hashes,
            "oracles": oracles, "steps": steps, "start": start, "deadline": deadline, "stopped": stopped,
            "source_bindings": source_bindings, "runtime_checks": runtime_checks}


def check_record_metadata(archive):
    data = archive["data"]
    manifest = data.get("manifest.json")
    if manifest is None:
        require(not data, "worker record exists before its immutable manifest")
        return {"worker_started_monotonic_seconds": None, "prepared_after_deadline": []}
    worker_start = manifest["worker_started_monotonic_seconds"]
    require(archive["start"] <= worker_start <= archive["stopped"], "worker start outside lifecycle")
    for key, expected in {
        "source_sha256": GENERATOR_SHA256, "protocol_sha256": PROTOCOL_SHA256, "n": N,
        "budget": str(W), "eta": str(ETA), "maximum_gradient_oracles": MAX_ORACLES,
        "gammas": strings(GRID), "objective_coefficients": {"trace_two": 4050, "trace_three": 243000},
        "initial_cost_prefix": "kernel-global/20260913", "initial_costs": strings(initial_cost()),
        "initial_costs_sha256": hashlib.sha256(canonical(strings(initial_cost()))).hexdigest(),
        "python_version": "3.14.3", "python_executable_sha256": SAGE_PYTHON_SHA256,
        "expected_python_version": "3.14.3", "expected_python_executable_sha256": SAGE_PYTHON_SHA256,
        "external_supervisor_required": True, "worker_time_limit_seconds": None,
        "global_time_limit_seconds": 60, "controls_share_global_limit": True,
        "oracle_optimality_certification": "exact rational primal and dual equality; no vertex assertion",
    }.items():
        exact(manifest[key], expected, f"worker manifest {key}")
    archive["runtime_checks"].append(available_executable(manifest["python_executable"], SAGE_PYTHON_SHA256))
    late = []
    for name, record in data.items():
        exact(record["schema"], WORKER_SCHEMA, f"worker schema {name}")
        stamp = record["record_prepared_monotonic_seconds"]
        duration(stamp, f"prepared timestamp {name}")
        require(worker_start <= stamp <= archive["stopped"], f"prepared record outside worker lifetime {name}")
        if stamp > archive["deadline"]:
            late.append({"file": name, "prepared_overshoot_seconds": stamp - archive["deadline"]})
        if "elapsed_worker_seconds" in record:
            duration(record["elapsed_worker_seconds"], f"worker elapsed {name}")
            require(worker_start + record["elapsed_worker_seconds"] <= stamp + 1e-6,
                    f"elapsed/prepared chronology {name}")
    runtime = data.get("runtime.json")
    if runtime is not None:
        require(manifest["record_prepared_monotonic_seconds"] <= runtime["record_prepared_monotonic_seconds"],
                "runtime before manifest")
        for key, expected in {"python_version": "3.14.3", "python_executable": manifest["python_executable"],
                              "python_executable_sha256": SAGE_PYTHON_SHA256,
                              "expected_sage_version_text": "SageMath version 10.9",
                              "expected_sage_release_date": "2026-05-04"}.items():
            exact(runtime[key], expected, f"worker runtime {key}")
        require("SageMath version 10.9" in runtime["sage_version"] and "2026-05-04" in runtime["sage_version"],
                "Sage version declaration")
    if "controls.json" in data:
        require(runtime is not None and runtime["record_prepared_monotonic_seconds"]
                <= data["controls.json"]["record_prepared_monotonic_seconds"], "controls before bound runtime")
    return {"worker_started_monotonic_seconds": worker_start, "prepared_after_deadline": late,
            "prepared_timestamps_are_publication_timestamps": False}


def check_sequence(archive, verifier):
    data, hashes = archive["data"], archive["hashes"]
    controls = None
    summaries, transitions, commits = [], [], {}
    counts, current, previous, last_oracle, last_step = zero_counts(), None, None, None, None
    if "manifest.json" in data:
        previous = reference("manifest.json", hashes)
        commits["manifest.json"] = {"counts": dict(counts), "state": None, "last_oracle": None, "last_step": None}
    if "controls.json" in data:
        exact(data["controls.json"]["all_controls_passed"], True, "complete control status")
        controls = check_controls(data["controls.json"], verifier)
        counts, previous = control_counts(), reference("controls.json", hashes)
        commits["controls.json"] = {"counts": dict(counts), "state": None, "last_oracle": None, "last_step": None}
    require(not archive["oracles"] or controls is not None, "target before complete semantic controls")
    terminal_trigger = None
    for j, name in enumerate(archive["oracles"]):
        require(terminal_trigger is None, "target continued after its selected stopping trigger")
        if j >= 2:
            require(f"step-{j - 1:04d}.json" in data, "gradient oracle without previous complete transition")
        record = data[name]
        integer(record["index"], 0, MAX_ORACLES, "oracle index domain")
        exact(record["index"], j, "oracle index order")
        exact(record["kind"], "initial" if j == 0 else "gradient", "oracle kind")
        exact(record["budget"], str(W), "oracle budget")
        exact(record["previous_commit"], previous, "oracle predecessor")
        before = current
        expected_state = None if before is None else state_record(*before)
        exact(record["input_state"], expected_state, "full oracle input")
        exact(record["input_state_sha256"], None if before is None else state_hash(*before), "oracle input hash")
        cost = initial_cost() if j == 0 else gradient(before[0])
        exact(record["costs"], strings(cost), "exact initial or global gradient costs")
        exact(record["costs_sha256"], hashlib.sha256(canonical(strings(cost))).hexdigest(), "cost matrix hash")
        P, x, optimum = oracle_certificate(record["certificate"], cost, W)
        exact(record["returned_state_sha256"], state_hash(P, x), "returned oracle state hash")
        evaluation = check_evaluation(record["evaluation"], P, x, ETA, verifier)
        counts = updated_counts(counts, oracle=True, gradient_oracle=(j > 0))
        exact(record["counts_after_oracle"], counts, "complete oracle counters")
        require(data[previous["file"]]["record_prepared_monotonic_seconds"] <= record["record_prepared_monotonic_seconds"],
                "oracle prepared before predecessor")
        last_oracle = reference(name, hashes)
        summaries.append({"file": name, "index": j, "sha256": hashes[name], "linear_objective": str(optimum),
                          "evaluation": evaluation, "counts": dict(counts)})
        if j == 0:
            current, previous = (P, x), last_oracle
            commits[name] = {"counts": dict(counts), "state": current, "last_oracle": last_oracle, "last_step": None}
        if evaluation["has_weighted_witness"]:
            terminal_trigger = {"reason": "weighted_counterexample_witness", "candidate": last_oracle}
        step_name = f"step-{j:04d}.json"
        if j == 0 or step_name not in data:
            continue
        require(terminal_trigger is None, "step followed a qualifying oracle witness")
        step = data[step_name]
        exact(step["index"], j, "step index")
        exact(step["previous_commit"], previous, "step predecessor")
        exact(step["oracle"], last_oracle, "step oracle binding")
        exact(step["input_state_sha256"], state_hash(*before), "step input state")
        t2, t3 = direct_traces(before[0])
        exact(step["input_return_data"], {"trace_two": str(t2), "trace_three": str(t3), "F": str(4050*t2+243000*t3)},
              "step input returns")
        gap = linear_value(cost, before[0]) - optimum
        require(gap >= 0, "feasible prior kernel beats certified oracle optimum")
        exact(step["oracle_gap"], str(gap), "linearized gap")
        exact(step["first_order_gap_zero"], gap == 0, "zero-gap indicator")
        trials, gamma, best_value = complete_grid(*before, P, x, W)
        exact(step["dyadic_trials"], [{"gamma": trial["gamma"], "trace_two": trial["tr2"],
                                        "trace_three": trial["tr3"], "F": trial["F"]} for trial in trials],
              "all seven exact grid returns")
        exact(step["chosen_gamma"], None if gamma is None else str(gamma), "first best strict grid choice")
        accepted_evaluation = None
        if gamma is None:
            for key in ("accepted_state", "accepted_state_sha256", "accepted_evaluation"):
                exact(step[key], None, f"stalled step {key}")
            terminal_trigger = {"reason": "dyadic_grid_stall", "candidate": None}
        else:
            current = mix(*before, P, x, gamma)
            exact(step["accepted_state"], state_record(*current), "literal kernel and cap mixture")
            exact(step["accepted_state_sha256"], state_hash(*current), "accepted mixture hash")
            accepted_evaluation = check_evaluation(step["accepted_evaluation"], *current, ETA, verifier)
            require(rational(accepted_evaluation["F"]) == best_value < 4050*t2+243000*t3, "strict accepted objective")
        counts = updated_counts(counts, step=True, accepted=(gamma is not None))
        exact(step["counts_after_step"], counts, "complete step counters")
        require(record["record_prepared_monotonic_seconds"] <= step["record_prepared_monotonic_seconds"],
                "step prepared before oracle")
        last_step = reference(step_name, hashes)
        previous = last_step
        commits[step_name] = {"counts": dict(counts), "state": current, "last_oracle": last_oracle, "last_step": last_step}
        transitions.append({"file": step_name, "sha256": hashes[step_name], "oracle_gap": str(gap),
                            "chosen_gamma": None if gamma is None else str(gamma), "evaluation": accepted_evaluation,
                            "strict_improving_infinitesimal_direction_certified": gap > 0,
                            "finite_grid_stall": gamma is None, "counts": dict(counts)})
        if accepted_evaluation is not None and accepted_evaluation["has_weighted_witness"]:
            terminal_trigger = {"reason": "weighted_counterexample_witness", "candidate": last_step}
        if j == MAX_ORACLES and terminal_trigger is None:
            terminal_trigger = {"reason": "gradient_oracle_limit", "candidate": None}
    require(len(transitions) == len(archive["steps"]), "unverified complete step file")
    return {"controls": controls, "oracles": summaries, "steps": transitions, "commits": commits,
            "final_counts": counts, "last_oracle": last_oracle, "last_step": last_step,
            "last_commit": previous, "current_state": current, "terminal_trigger": terminal_trigger}


def check_checkpoint(archive, sequence):
    data, hashes, records = archive["data"], archive["hashes"], archive["terminal"]["records"]
    checkpoint = data.get("checkpoint.json")
    committed_steps, committed_oracles, committed_accepted = 0, [], 0
    committed_state, stop_reason, candidate = None, None, None
    if checkpoint is None:
        require(not any(name in data for name in ("runtime.json", "controls.json", "worker-result.json"))
                and not archive["oracles"] and not archive["steps"], "missing mandatory earlier checkpoint")
    else:
        phase = checkpoint["phase"]
        require(phase in {"manifest_complete", "controls_complete", "initial_complete", "step_complete", "finished"},
                "checkpoint phase")
        commit = checkpoint["last_commit"]
        require(type(commit) is dict and commit["file"] in sequence["commits"], "unknown checkpoint commit")
        exact(commit, reference(commit["file"], hashes), "checkpoint commit hash")
        snapshot = sequence["commits"][commit["file"]]
        if phase == "finished":
            require(sequence["terminal_trigger"] is not None, "finished checkpoint lacks a verified stopping trigger")
            exact(commit, sequence["last_commit"], "finished checkpoint commit")
            expected_counts = sequence["final_counts"]
            expected_oracle, expected_step = sequence["last_oracle"], sequence["last_step"]
            stop_reason = sequence["terminal_trigger"]["reason"]
            candidate = sequence["terminal_trigger"]["candidate"]
        else:
            expected_counts = snapshot["counts"]
            expected_oracle, expected_step = snapshot["last_oracle"], snapshot["last_step"]
            if phase == "manifest_complete":
                exact(commit["file"], "manifest.json", "manifest checkpoint identity")
                require(not archive["oracles"], "target precedes controls checkpoint")
            elif phase == "controls_complete":
                exact(commit["file"], "controls.json", "controls checkpoint identity")
                require(len(archive["oracles"]) <= 1 and not archive["steps"], "target exceeds uncommitted initial oracle")
            elif phase == "initial_complete":
                exact(commit["file"], "oracle-0000.json", "initial checkpoint identity")
            else:
                require(re.fullmatch(r"step-\d{4}\.json", commit["file"]) is not None, "step checkpoint identity")
        exact(checkpoint["counts"], expected_counts, "checkpoint completed counts")
        exact(checkpoint["last_complete_oracle"], expected_oracle, "checkpoint last oracle")
        exact(checkpoint["last_complete_step"], expected_step, "checkpoint last step")
        exact(checkpoint["stop_reason"], stop_reason, "checkpoint stopping reason")
        exact(checkpoint["candidate_record"], candidate, "checkpoint weighted witness reference")
        committed_state = snapshot["state"]
        exact(checkpoint["current_state"], None if committed_state is None else state_record(*committed_state),
              "checkpoint full committed state")
        exact(checkpoint["current_state_sha256"], None if committed_state is None else state_hash(*committed_state),
              "checkpoint committed state hash")
        stamp = checkpoint["record_prepared_monotonic_seconds"]
        for ref in (commit, expected_oracle, expected_step):
            if ref is not None:
                require(data[ref["file"]]["record_prepared_monotonic_seconds"] <= stamp,
                        "checkpoint prepared before its referenced complete record")
        if expected_step is not None:
            committed_steps = data[expected_step["file"]]["index"]
        if committed_state is not None:
            committed_oracles = ["oracle-0000.json"] + [f"oracle-{j:04d}.json" for j in range(1, committed_steps + 1)]
        committed_accepted = snapshot["counts"]["accepted_steps"]
        require(len(archive["steps"]) <= committed_steps + 1, "more than one step outside checkpoint prefix")
        if committed_state is not None:
            require(len(archive["oracles"]) <= committed_steps + 2, "more than one next oracle outside checkpoint prefix")
        if phase != "finished":
            for name in archive["oracles"] + archive["steps"]:
                if name not in committed_oracles and name not in archive["steps"][:committed_steps]:
                    require(stamp <= data[name]["record_prepared_monotonic_seconds"], "orphan record predates its checkpoint")
    prefix = [f"step-{j:04d}.json" for j in range(1, committed_steps + 1)]
    outside_oracles = [name for name in archive["oracles"] if name not in committed_oracles]
    outside_steps = [name for name in archive["steps"] if name not in prefix]
    for key, expected in {
        "checkpoint_reported_step_prefix": prefix, "observed_checkpoint_step_prefix": prefix,
        "missing_checkpoint_step_files": [], "checkpoint_transition_oracle_references": committed_oracles,
        "oracle_files_outside_checkpoint_transition_prefix": outside_oracles,
        "step_files_outside_checkpoint_prefix": outside_steps,
    }.items():
        exact(records[key], expected, f"inventoried checkpoint scope {key}")
    result = data.get("worker-result.json")
    if result is not None:
        require(checkpoint is not None and checkpoint["phase"] == "finished", "worker result without finished checkpoint")
        exact(result["status"], "worker_finished", "worker result status")
        exact(result["full_counterexample_goal_completed"], False, "worker cannot complete expansion validation")
        for key in ("stop_reason", "candidate_record", "counts", "last_complete_oracle", "last_complete_step",
                    "last_commit", "current_state_sha256"):
            exact(result[key], checkpoint[key], f"worker result/checkpoint {key}")
        require(checkpoint["record_prepared_monotonic_seconds"] <= result["record_prepared_monotonic_seconds"],
                "worker result before finished checkpoint")
    error = data.get("worker-error.json")
    if error is not None:
        require(type(error["error_type"]) is str and type(error["error"]) is str, "worker error record")
        check_counts(error["counts"])
    if archive["terminal"]["process"]["return_code"] == 0:
        require(result is not None, "normal worker return without immutable final result")
    reported_counts = {}
    for key, name in (("checkpoint", "checkpoint.json"), ("progress", "progress.json"),
                      ("worker_result", "worker-result.json"), ("worker_error", "worker-error.json")):
        record = data.get(name)
        reported_counts[key] = None if record is None else record["counts"]
    exact(records["worker_reported_counts"], reported_counts, "raw counter snapshots")
    progress = data.get("progress.json")
    expected_stage = {"checkpoint_phase": None if checkpoint is None else checkpoint["phase"],
                      "checkpoint_stop_reason": stop_reason,
                      "progress_stage": None if progress is None else progress["stage"],
                      "progress_oracle_index": None if progress is None else progress["oracle_index"],
                      "progress_lp_role": None if progress is None else progress.get("lp_role"),
                      "worker_result_stop_reason": None if result is None else result["stop_reason"]}
    exact(records["worker_reported_stage"], expected_stage, "raw stage snapshots")
    return {"phase": None if checkpoint is None else checkpoint["phase"], "stop_reason": stop_reason,
            "candidate_record": candidate, "committed_step_files": committed_steps,
            "committed_accepted_steps": committed_accepted,
            "committed_state_sha256": None if committed_state is None else state_hash(*committed_state),
            "oracles_outside_checkpoint_transition_prefix": outside_oracles,
            "steps_outside_checkpoint_prefix": outside_steps,
            "all_complete_orphan_records_mathematically_verified": True,
            "unfinished_worker_scope": stop_reason is None}


def check_progress(archive, sequence):
    """Check the one saved stage, without inventing unsaved returns or counters."""
    data = archive["data"]
    progress = data.get("progress.json")
    if progress is None:
        require("runtime.json" not in data and "controls.json" not in data and not archive["oracles"],
                "missing progress after runtime work")
        return {"status": "ABSENT", "unsaved_certificates_accepted": 0}
    exact(progress["committed"], False, "progress is not an atomic mathematical commit")
    counts = progress["counts"]
    check_counts(counts)
    index, stage = progress["oracle_index"], progress["stage"]
    if index is not None:
        integer(index, 0, MAX_ORACLES, "pending oracle index")
    allowed = {"runtime_verification", "sage_import", "control_oracle", "control_threshold", "control_union",
               "build_primal", "build_dual", "lp_solve", "lp_solved", "oracle_certified",
               "oracle_graph_evaluation", "dyadic_cost_evaluation", "accepted_mixture_graph_evaluation",
               "finished", "worker_error"}
    require(stage in allowed, "pending worker phase")
    expected = None
    if stage in {"runtime_verification", "sage_import", "control_oracle"}:
        require(index is None, "early control stage has target index")
        expected = zero_counts()
    elif stage in {"control_threshold", "control_union"}:
        require(index is None, "pure control stage has target index")
        expected = zero_counts()
        expected.update(lp_started=2, lp_completed=2, certified_oracles=1)
        if stage == "control_union":
            expected.update(kernel_evaluations=2, graph_evaluations=4)
    elif stage in {"build_primal", "build_dual", "lp_solve", "lp_solved", "oracle_certified", "oracle_graph_evaluation"}:
        if index is None:
            base = zero_counts()
        elif index == 0:
            require("controls.json" in data, "target progress lacks complete controls")
            base = control_counts()
        else:
            prior = "oracle-0000.json" if index == 1 else f"step-{index - 1:04d}.json"
            require(prior in sequence["commits"], "pending gradient lacks its completed input")
            base = dict(sequence["commits"][prior]["counts"])
        expected = dict(base)
        if stage in {"build_primal", "build_dual", "oracle_certified"}:
            exact(progress["oracle_kind"], "control" if index is None else "initial" if index == 0 else "gradient",
                  "pending oracle kind")
        if stage == "build_dual":
            expected["lp_started"] += 1
            expected["lp_completed"] += 1
        elif stage in {"lp_solve", "lp_solved"}:
            role = progress["lp_role"]
            require(role in {"primal", "dual"}, "LP solve role")
            expected["lp_started"] += 1 if role == "primal" else 2
            expected["lp_completed"] += (0 if role == "primal" else 1) + int(stage == "lp_solved")
        elif stage in {"oracle_certified", "oracle_graph_evaluation"}:
            expected["lp_started"] += 2
            expected["lp_completed"] += 2
            expected["certified_oracles"] += 1
        if stage == "oracle_graph_evaluation":
            require(index is not None, "control has no oracle kernel evaluation")
    elif stage in {"dyadic_cost_evaluation", "accepted_mixture_graph_evaluation"}:
        require(index is not None and 1 <= index <= MAX_ORACLES, "grid progress index")
        name = f"oracle-{index:04d}.json"
        require(name in data, "grid progress without complete oracle certificate")
        expected = dict(data[name]["counts_after_oracle"])
        if stage == "accepted_mixture_graph_evaluation":
            expected["dyadic_cost_evaluations"] += 7
    elif stage == "finished":
        result = data.get("worker-result.json")
        require(result is not None, "finished progress without immutable result")
        expected = result["counts"]
        exact(progress["stop_reason"], result["stop_reason"], "finished progress reason")
    else:
        require(type(progress["error_type"]) is str and type(progress["error"]) is str, "error progress")
    if expected is not None:
        exact(counts, expected, "saved stage instrumentation")
    # A progress snapshot can predate later immutable records and checkpoints.
    # Compare only records already prepared when this stage was prepared.
    snapshots = [(name, record) for name, record in data.items() if "counts" in record]
    for name, record in data.items():
        key = "counts_after_controls" if name == "controls.json" else "counts_after_oracle" if name.startswith("oracle-") \
            else "counts_after_step" if name.startswith("step-") else None
        if key is not None:
            snapshots.append((name, {"counts": record[key],
                                     "record_prepared_monotonic_seconds": record["record_prepared_monotonic_seconds"]}))
    snapshots.sort(key=lambda pair: pair[1]["record_prepared_monotonic_seconds"])
    previous_counts = zero_counts()
    for name, record in snapshots:
        check_counts(record["counts"])
        require(all(record["counts"][key] >= previous_counts[key] for key in COUNT_KEYS),
                f"counter snapshots reverse chronological progress at {name}")
        previous_counts = record["counts"]
    return {"status": "VERIFIED_SNAPSHOT", "stage": stage, "oracle_index": index, "reported_counts": counts,
            "exact_phase_counts_checked": expected is not None, "unsaved_certificates_accepted": 0,
            "worker_error_counts_scope": "bounded instrumentation only" if stage == "worker_error" else None}


def accept(directory):
    archive = check_archive(directory)
    metadata = check_record_metadata(archive)
    verifier = load_verifier()
    sequence = check_sequence(archive, verifier)
    checkpoint = check_checkpoint(archive, sequence)
    progress = check_progress(archive, sequence)
    evaluations = [item["evaluation"] for item in sequence["oracles"]]
    evaluations += [item["evaluation"] for item in sequence["steps"] if item["evaluation"] is not None]
    witness_records = [item["file"] for item in sequence["oracles"] if item["evaluation"]["has_weighted_witness"]]
    witness_records += [item["file"] for item in sequence["steps"]
                        if item["evaluation"] is not None and item["evaluation"]["has_weighted_witness"]]
    terminal = archive["terminal"]
    return {"schema": "ch77-kernel-global-accept-v1", "status": "ACCEPTED",
            "source_sha256": archive["source_bindings"]["direction_kernel_global_accept.py"],
            "protocol_sha256": archive["source_bindings"]["direction_kernel_global_accept.md"],
            "source_bindings": archive["source_bindings"], "artifact_directory": str(directory),
            "artifact_sha256": archive["hashes"], "runtime_checks": archive["runtime_checks"],
            "python_version": platform.python_version(), "python_executable": sys.executable,
            "python_executable_sha256": file_hash(Path(sys.executable)), "acceptance_wall_limit_seconds": ACCEPTANCE_SECONDS,
            "controls": sequence["controls"], "verified_target_oracles": len(sequence["oracles"]),
            "verified_gradient_oracles": max(0, len(sequence["oracles"]) - 1),
            "verified_step_files": len(sequence["steps"]),
            "verified_strict_mixtures": sum(item["chosen_gamma"] is not None for item in sequence["steps"]),
            "verified_dyadic_cost_evaluations": 7 * len(sequence["steps"]),
            "verified_target_kernel_evaluations": len(evaluations), "verified_target_graph_evaluations": 2 * len(evaluations),
            "verified_linear_oracle_certificates": len(sequence["oracles"]) + int(sequence["controls"] is not None),
            "oracle_records": sequence["oracles"], "step_records": sequence["steps"],
            "checkpoint": checkpoint, "progress": progress,
            "weighted_witness_records": witness_records, "explicit_expansion_verified": False,
            "full_counterexample_goal_completed": False, "nonlinear_global_optimum_certified": False,
            "finite_grid_stall_is_stationarity": False, "decoded_cover_optimality_certified": False,
            "support_exhaustion_or_all_graph_exclusion": False, "acceptance_solver_calls": 0,
            "resource": {"supervisor_status": terminal["status"], "worker_return_code": terminal["process"]["return_code"],
                         "deadline_fired": terminal["deadline_fired"], "signals": terminal["signals"],
                         "worker_lifecycle_wall_seconds": terminal["worker_lifecycle_wall_seconds"],
                         "lifecycle_overshoot_seconds": max(0.0, archive["stopped"] - archive["deadline"]),
                         "record_metadata": metadata, "durable_publication_before_deadline_certified": False,
                         "scope": "Mathematical validity of complete records is separate from resource timing; pending work is not promoted"}}


def timeout(signum, frame):
    raise TimeoutError("120-second independent kernel acceptance deadline")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact_directory", nargs="?", type=Path, default=HERE / "direction_kernel_global_artifact")
    parser.add_argument("--output", type=Path, default=HERE / "direction_kernel_global_accept.json")
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "use pinned CPython 3.13.2 through uv")
    directory, output = args.artifact_directory.resolve(), args.output.resolve()
    require(directory.is_dir(), "artifact directory missing")
    require(not output.exists() and output.parent.is_dir(), "refusing existing output or missing output parent")
    require(directory not in output.parents, "acceptance output must be outside the frozen artifact directory")
    started = time.monotonic()
    old_handler = signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, ACCEPTANCE_SECONDS)
    try:
        result = accept(directory)
        result["verification_wall_seconds"] = time.monotonic() - started
        result["accepted_utc"] = datetime.now(timezone.utc).isoformat()
        # Opening exclusively also protects against a file appearing after preflight.
        with output.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write("\n")
        print(json.dumps({"status": "ACCEPTED", "verification_wall_seconds": result["verification_wall_seconds"],
                          "verified_target_oracles": result["verified_target_oracles"],
                          "verified_step_files": result["verified_step_files"],
                          "committed_accepted_steps": result["checkpoint"]["committed_accepted_steps"],
                          "stop_reason": result["checkpoint"]["stop_reason"],
                          "weighted_witness_records": result["weighted_witness_records"],
                          "output_sha256": file_hash(output)}), flush=True)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)


if __name__ == "__main__":
    main()
