"""Independent exact acceptance of the fixed three-row girth-five completion.

No generator import, graph search or solver. Forward distances, all finite
threshold indices and every committed Hall certificate are reconstructed.
Only committed blocks support an exclusion; a timeout remains incomplete.
"""

from __future__ import annotations

import argparse
from collections import deque
from datetime import datetime, timezone
import hashlib
import importlib.util
from itertools import combinations, permutations, product
import json
from math import comb, isfinite
from pathlib import Path
import platform
import signal
import sys
import time


HERE = Path(__file__).resolve().parent
N, R, G = 77, 7, 5
ACCEPTANCE_SECONDS = 120
TOTAL_BLOCKS, TOTAL_PROFILES = 10954, 56
CYCLE = [12, 55, 59, 58]
VERIFIER_SHA256 = "239c66021ca73a0dfe71f0f6399b6f5f7aad8fc625183bfde834a68df9e123dc"
INPUT_SHA256 = "9d314d37e28b17da7da6623e936d62b3d1c6b4a363a3bf1ad41b4e4537198dea"
GENERATOR_SHA256 = "47ecb31200c052c04393ae3a0c0a57eb34f375c9a86b8e537e8b70b4eafd2a25"
PROTOCOL_SHA256 = "c76f90b8a4ede4f993d9bdc52a1988840cc417afe2ee399d05634b007b4ce6cf"
THEORY_SHA256 = "da73c3d8544132293b503893e3b1cecbb8f5a892917ee0b3118e958539c7f832"
PREDECESSOR_ACCEPTANCE_SHA256 = "026b8eecab84b61c2c3e8fe3cddb392e43d499a7cd26471d7aaf09f75528d75f"
PREDECESSOR_SOURCE_SHA256 = "f6cb3c0eaccb56a6879da4440b2aed0c64fb59b002f84c6fdea51fd097f42006"
PREDECESSOR_PROTOCOL_SHA256 = "ba12979dc88e2bd29d116c150e59f0d33dcb43fb825e52df6b5e45b555d18d39"
PREDECESSOR_ACCEPTOR_SHA256 = "cae6a48369715821fb9d92529efe83ca32821dd73b496b71cf49cb12b97f82a6"
INPUT_ADJACENCY_SHA256 = "0c042256de7404e00249bd320256d03f50434751a002dcc6cb4cc99e83c7d7aa"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def canonical_line(value):
    return encoded(value) + b"\n"


def exact(actual, expected, description):
    require(encoded(actual) == encoded(expected), description)


def object_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON object key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"nonstandard JSON constant {value}")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=object_pairs,
                      parse_constant=reject_constant)


def integer(value, lower, upper, description):
    require(type(value) is int and lower <= value <= upper, description)


def duration(value, description):
    require(type(value) in (int, float) and isfinite(value) and value >= 0, description)


def adjacency_hash(rows):
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def load_verifier():
    path = HERE / "verify.py"
    require(file_hash(path) == VERIFIER_SHA256, "strict verifier byte binding")
    spec = importlib.util.spec_from_file_location("independent_girth_flow_graph_verifier", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def graph_certificate(rows, r, verifier, *, ch77=False):
    require(type(rows) is list and all(type(row) is list and row == sorted(row) for row in rows),
            "adjacency is not canonical")
    result = verifier.verify_graph_data({"n": len(rows), "r": r, "adjacency": rows}, ch77=ch77)
    require(result["algorithms_agree"] and result["positive_degree_cycle_exists"],
            "independent graph algorithms disagree")
    incoming = [0] * len(rows)
    for row in rows:
        for head in row:
            incoming[head] += 1
    require(all(len(row) == r for row in rows), "outdegree not exact")
    return result, incoming


def forward_distance(rows, source):
    """Ordinary forward BFS; no reversed graph or generator helper is used."""
    distances = [None] * len(rows)
    distances[source] = 0
    queue = deque([source])
    while queue:
        tail = queue.popleft()
        for head in rows[tail]:
            if distances[head] is None:
                distances[head] = distances[tail] + 1
                queue.append(head)
    return distances


def short_cycles(rows, maximum):
    """Enumerate simple cycles only through their least labeled vertex."""
    cycles = []
    for start in range(len(rows)):
        stack = [(start, (start,))]
        while stack:
            tail, path = stack.pop()
            for head in reversed(rows[tail]):
                if head == start:
                    cycles.append(list(path))
                elif len(path) < maximum and head > start and head not in path:
                    stack.append((head, path + (head,)))
    return sorted(cycles, key=lambda cycle: (len(cycle), cycle))


def profile_domain():
    return [list(abc) for abc in product(range(1, G), repeat=3) if G <= sum(abc) <= 2 * G]


def threshold_matrix(abc):
    a, b, c = abc
    return [[G, a, G - c], [G - a, G, b], [c, G - b, G]]


def block_data(rows, roots):
    base = [row[:] if tail not in roots else [] for tail, row in enumerate(rows)]
    heads = sorted(set().union(*(set(rows[root]) for root in roots)))
    demands = [sum(head in rows[root] for root in roots) for head in heads]
    distances = []
    for head in heads:
        full = forward_distance(base, head)
        distances.append([full[root] for root in roots])
    return base, heads, demands, distances


def allowed_masks(roots, heads, distances, abc):
    thresholds = threshold_matrix(abc)
    masks = []
    for head, dist in zip(heads, distances):
        mask = 0
        for owner, root in enumerate(roots):
            if head != root and all(d is None or 1 + d >= thresholds[owner][j]
                                    for j, d in enumerate(dist)):
                mask |= 1 << owner
        masks.append(mask)
    return masks


def cut_values(r, demands, masks):
    """Independent capacities of the seven cuts after eliminating head sides."""
    return [sum(min(demand, (mask & chosen).bit_count())
                for demand, mask in zip(demands, masks)) for chosen in range(1, 8)]


def hall_record(r, demands, masks):
    capacities = cut_values(r, demands, masks)
    for chosen, capacity in enumerate(capacities, 1):
        if capacity < r * chosen.bit_count():
            return chosen, capacity
    return None, None


def profile_record(r, roots, heads, demands, distances, abc):
    masks = allowed_masks(roots, heads, distances, abc)
    failure, rhs = hall_record(r, demands, masks)
    return {"abc": abc, "allowed_masks": masks, "first_failed_mask": failure, "rhs": rhs}


def check_flow(flow, r, heads, demands, masks):
    exact(flow["value"], 3 * r, "archived full-flow value")
    rows = flow["rows"]
    require(type(rows) is list and len(rows) == 3, "flow row domain")
    for owner, row in enumerate(rows):
        require(type(row) is list and row == sorted(row) and len(row) == r and len(set(row)) == r,
                "flow row cardinality or duplicate")
        require(all(type(head) is int and head in heads and masks[heads.index(head)] & (1 << owner)
                    for head in row), "flow uses a forbidden edge")
    exact([sum(head in row for row in rows) for head in heads], demands, "flow column demand")
    return rows


def rank_two_minor(original, following, roots):
    """Column conservation bounds rank by two; display the first nonzero minor."""
    differences = [[int(head in following[root]) - int(head in original[root])
                    for head in range(len(original))] for root in roots]
    require(all(sum(row[head] for row in differences) == 0 for head in range(len(original))),
            "selected-row change does not preserve column sums")
    for i, j in combinations(range(3), 2):
        for x, y in combinations(range(len(original)), 2):
            minor = [[differences[i][x], differences[i][y]], [differences[j][x], differences[j][y]]]
            determinant = minor[0][0] * minor[1][1] - minor[0][1] * minor[1][0]
            if determinant:
                return {"rows": [roots[i], roots[j]], "columns": [x, y],
                        "entries": minor, "determinant": determinant}
    return None


def direct_assignments(heads, demands, roots, r):
    """Complete tiny-control row domain, enumerated by column owner subsets."""
    choices = [[owners for owners in combinations(range(3), demand)
                if all(roots[owner] != head for owner in owners)]
               for head, demand in zip(heads, demands)]
    for columns in product(*choices):
        rows = [[] for _ in roots]
        for head, owners in zip(heads, columns):
            for owner in owners:
                rows[owner].append(head)
        if all(len(row) == r for row in rows):
            yield rows


def threshold_control():
    checksum = hashlib.sha256()
    profiles = profile_domain()
    matrices = [threshold_matrix(abc) for abc in profiles]
    arc_order = [(0, 1), (1, 0), (1, 2), (2, 1), (2, 0), (0, 2)]
    # All simple directed root cycles, including both orientations.
    cycles = [cycle for size in (2, 3) for cycle in permutations(range(3), size)
              if cycle[0] == min(cycle)]
    count = safe_count = 0
    for costs in product(range(1, G + 1), repeat=6):
        weights = dict(zip(arc_order, costs))
        safe = all(sum(weights[cycle[i], cycle[(i + 1) % len(cycle)]]
                       for i in range(len(cycle))) >= G for cycle in cycles)
        first = next((index for index, matrix in enumerate(matrices)
                      if all(matrix[u][v] <= weight for (u, v), weight in weights.items())), None)
        require(safe == (first is not None), "normalized profiles miss a weighted root-cycle case")
        checksum.update(canonical_line({"costs": list(costs), "cycle_safe": safe,
                                        "covering_profile_index": first}))
        count += 1
        safe_count += safe
    require(count == 15625, "incomplete weighted-root control domain")
    return {"case_count": count, "safe_count": safe_count, "case_sha256": checksum.hexdigest()}


def abstract_flows(r, demands):
    """Exhaust all partial tiny integer flows, independently of a cut test."""
    choices = [[mask for mask in range(8) if mask.bit_count() <= demand] for demand in demands]
    result = []
    for masks in product(*choices):
        if all(sum(bool(mask & (1 << owner)) for mask in masks) <= r for owner in range(3)):
            result.append((masks, sum(mask.bit_count() for mask in masks)))
    return result


def hall_control():
    checksum = hashlib.sha256()
    families = []
    for r, demands in [(1, [1, 1, 1]), (2, [2, 2, 2]), (2, [1, 2, 3])]:
        assignments = list(direct_assignments([0, 1, 2], demands, [-1, -2, -3], r))
        full_masks = [[sum(1 << owner for owner, row in enumerate(rows) if head in row)
                       for head in range(3)] for rows in assignments]
        partials = abstract_flows(r, demands)
        count = feasible = 0
        histogram = [0] * 7
        for masks in product(range(8), repeat=3):
            raw_count = sum(all(chosen & ~allowed == 0 for chosen, allowed in zip(flow, masks))
                            for flow in full_masks)
            maximum = max(value for flow, value in partials
                          if all(chosen & ~allowed == 0 for chosen, allowed in zip(flow, masks)))
            failure, rhs = hall_record(r, demands, masks)
            capacities = cut_values(r, demands, masks)
            minimum_cut = min([3 * r] + [3 * r - r * mask.bit_count() + capacity
                                         for mask, capacity in enumerate(capacities, 1)])
            require((failure is None) == (raw_count > 0) == (maximum == 3 * r)
                    and maximum == minimum_cut, "tiny full or partial flow/cut equivalence failed")
            checksum.update(canonical_line({"r": r, "demands": demands,
                                            "allowed_masks": list(masks), "raw_feasible_count": raw_count,
                                            "first_failed_mask": failure, "rhs": rhs, "flow_value": maximum}))
            count += 1
            feasible += bool(raw_count)
            if failure is not None:
                histogram[failure - 1] += 1
        require(count == 512, "incomplete tiny allowed-mask domain")
        families.append({"r": r, "demands": demands, "raw_assignment_count": len(assignments),
                         "case_count": count, "feasible_count": feasible,
                         "first_failed_mask_histogram": histogram})
    exact([family["raw_assignment_count"] for family in families], [6, 6, 3], "tiny fibers")
    return {"families": families, "case_count": 1536, "case_sha256": checksum.hexdigest()}


def positive_control(verifier):
    original = [[1], [0], [3], [2], [5], [4]]
    roots = [0, 2, 4]
    base, heads, demands, distances = block_data(original, roots)
    require(not short_cycles(base, G - 1), "positive control retained cycle")
    assignment_records = []
    for rows in direct_assignments(heads, demands, roots, 1):
        following = [row[:] for row in original]
        for root, row in zip(roots, rows):
            following[root] = row
        graph, incoming = graph_certificate(following, 1, verifier)
        require(incoming == [1] * 6, "positive-control degree change")
        assignment_records.append({"rows": rows, "adjacency": following,
                                   "girth": graph["bfs_girth"], "feasible": graph["bfs_girth"] >= G})
    assignment_records.sort(key=lambda case: tuple(tuple(row) for row in case["rows"]))
    require(len(assignment_records) == 6 and sum(case["feasible"] for case in assignment_records) == 2,
            "positive control complete domain")
    records = [profile_record(1, roots, heads, demands, distances, abc) for abc in profile_domain()]
    for record in records:
        raw_count = sum(all(record["allowed_masks"][heads.index(head)] & (1 << owner)
                            for owner, row in enumerate(case["rows"]) for head in row)
                        for case in assignment_records)
        require((record["first_failed_mask"] is None) == (raw_count > 0), "positive profile control")
        for case in assignment_records:
            if all(record["allowed_masks"][heads.index(head)] & (1 << owner)
                   for owner, row in enumerate(case["rows"]) for head in row):
                require(case["feasible"], "allowed profile admits a short-cycle control graph")
    require(all(not case["feasible"] or any(all(record["allowed_masks"][heads.index(head)] & (1 << owner)
                                                for owner, row in enumerate(case["rows"]) for head in row)
                                          for record in records) for case in assignment_records),
            "positive completion missed by normalized profiles")
    fixed = [[3], [0], [5], [2], [1], [4]]
    fixed_graph, incoming = graph_certificate(fixed, 1, verifier)
    require(fixed_graph["bfs_girth"] == 6 and incoming == [1] * 6, "fixed positive completion")
    minor = rank_two_minor(original, fixed, roots)
    require(minor is not None, "fixed positive control has no rank-two minor")
    return {"original": original, "roots": roots, "heads": heads, "demands": demands,
            "distances": distances, "assignments": assignment_records, "profiles": records,
            "fixed": fixed, "fixed_graph": fixed_graph, "fixed_rank_two_minor": minor}


def check_controls(saved, verifier, computation_seconds):
    status = saved["status"]
    if status == "NOT_STARTED":
        exact(saved, {"status": "NOT_STARTED"}, "unstarted control record")
        return {"status": "NOT_STARTED", "complete_control_suite_verified": False}
    if status == "INCOMPLETE":
        require(set(saved) == {"status", "progress"}, "incomplete control fields")
        progress = saved["progress"]
        require(set(progress) == {"suite", "completed_cases"}, "control progress fields")
        limits = {"not_started": 0, "threshold": 15625, "hall": 1536, "positive_graph": 56}
        require(progress["suite"] in limits, "unknown partial control phase")
        integer(progress["completed_cases"], 0, limits[progress["suite"]], "partial control count")
        return {"status": status, "complete_control_suite_verified": False,
                "progress": progress, "scope": "Only progress-field ranges; no unsaved partial case digest is certified."}
    require(status == "PASSED", "control record did not pass or stop at its deadline")
    duration(saved["wall_seconds"], "control duration")
    require(saved["wall_seconds"] <= computation_seconds, "control duration exceeds full computation")
    threshold = threshold_control()
    expected_threshold = {"case_count": threshold["case_count"], "profile_count": TOTAL_PROFILES,
                          "safe_case_count": threshold["safe_count"], "case_sha256": threshold["case_sha256"]}
    hall = hall_control()
    expected_hall = {"case_count": hall["case_count"], "case_sha256": hall["case_sha256"],
                     "families": [{"r": family["r"], "demands": family["demands"],
                                   "raw_row_tuples_enumerated": comb(3, family["r"]) ** 3,
                                   "demand_compatible_assignments": family["raw_assignment_count"],
                                   "mask_cases": family["case_count"],
                                   "feasible_mask_cases": family["feasible_count"]} for family in hall["families"]]}
    positive = positive_control(verifier)
    assignment_hash = hashlib.sha256()
    for case in positive["assignments"]:
        assignment_hash.update(canonical_line({"rows": case["rows"], "girth": case["girth"],
                                                "threshold_covered": case["feasible"]}))
    profile_hash = hashlib.sha256()
    for record in positive["profiles"]:
        profile_hash.update(canonical_line(record))
    difference_rows = [[int(head in positive["fixed"][root]) - int(head in positive["original"][root])
                        for head in positive["heads"]] for root in positive["roots"]]
    top_left_minor = difference_rows[0][0] * difference_rows[1][1] - difference_rows[0][1] * difference_rows[1][0]
    require(top_left_minor != 0 and all(sum(row) == 0 for row in difference_rows)
            and all(sum(row[column] for row in difference_rows) == 0 for column in range(3)),
            "positive archived rank-two certificate")
    expected_positive = {
        "input_adjacency": positive["original"], "roots": positive["roots"], "heads": positive["heads"],
        "demands": positive["demands"], "distances": positive["distances"], "raw_row_tuples_enumerated": 27,
        "demand_compatible_assignments": 6, "girth_five_assignments": 2,
        "assignment_sha256": assignment_hash.hexdigest(), "profiles_checked": TOTAL_PROFILES,
        "passing_profiles": sum(record["first_failed_mask"] is None for record in positive["profiles"]),
        "profile_sha256": profile_hash.hexdigest(), "fixed_rows": [positive["fixed"][root] for root in positive["roots"]],
        "fixed_adjacency": positive["fixed"], "fixed_girth": positive["fixed_graph"]["bfs_girth"],
        "rank_two_certificate": {"changed_roots": positive["roots"], "column_order": positive["heads"],
                                 "difference_rows": difference_rows,
                                 "top_left_minor_determinant": top_left_minor, "row_sum_zero": True}}
    exact(saved, {"status": "PASSED", "threshold": expected_threshold, "hall": expected_hall,
                  "positive_graph": expected_positive, "wall_seconds": saved["wall_seconds"]},
          "independent complete control reconstruction mismatch")
    return {"status": "PASSED", "complete_control_suite_verified": True,
            "threshold": expected_threshold, "hall": expected_hall,
            "positive_graph": expected_positive, "positive_strict_graph": positive["fixed_graph"],
            "independent_max_flow_method": "Exhaust all partial integer incidence assignments in the tiny controls."}


def check_bindings(saved):
    require(all(len(value) == 64 and all(char in "0123456789abcdef" for char in value)
                for value in (GENERATOR_SHA256, PROTOCOL_SHA256, THEORY_SHA256)), "acceptor not frozen")
    bindings = {
        "direction_girth_flow.py": GENERATOR_SHA256, "direction_girth_flow.md": PROTOCOL_SHA256,
        "direction_girth_flow_theory.md": THEORY_SHA256,
        "direction_return_exchange_finish.json": INPUT_SHA256,
        "direction_return_exchange_finish_accept.json": PREDECESSOR_ACCEPTANCE_SHA256,
        "direction_return_exchange_finish.py": PREDECESSOR_SOURCE_SHA256,
        "direction_return_exchange_finish.md": PREDECESSOR_PROTOCOL_SHA256,
        "direction_return_exchange_finish_accept.py": PREDECESSOR_ACCEPTOR_SHA256,
        "verify.py": VERIFIER_SHA256}
    for filename, expected in bindings.items():
        require(file_hash(HERE / filename) == expected, f"frozen source or input differs: {filename}")
    frozen = saved["frozen"]
    constants = {"source_sha256": GENERATOR_SHA256, "protocol_sha256": PROTOCOL_SHA256,
                 "theory_sha256": THEORY_SHA256, "predecessor_generator_sha256": PREDECESSOR_SOURCE_SHA256,
                 "predecessor_protocol_sha256": PREDECESSOR_PROTOCOL_SHA256, "n": N, "r": R, "g": G,
                 "cycle": CYCLE, "total_blocks": TOTAL_BLOCKS, "profiles_per_block": TOTAL_PROFILES,
                 "wall_seconds": 60, "python_version": "3.13.2", "solver_calls": 0, "restarts": 0}
    for key, expected in constants.items():
        exact(frozen[key], expected, f"frozen {key}")
    for name, filename, metadata in [
            ("predecessor_result", "direction_return_exchange_finish.json",
             {"sha256": INPUT_SHA256, "state_index": 60, "adjacency_sha256": INPUT_ADJACENCY_SHA256}),
            ("predecessor_acceptance", "direction_return_exchange_finish_accept.json",
             {"sha256": PREDECESSOR_ACCEPTANCE_SHA256, "source_sha256": PREDECESSOR_ACCEPTOR_SHA256})]:
        record = frozen[name]
        require(type(record["path"]) is str and Path(record["path"]).name == filename,
                "predecessor path label")
        exact(record, {"path": record["path"], **metadata}, f"frozen {name}")
    require(type(frozen["platform"]) is str and frozen["platform"], "generator platform metadata")
    require(type(frozen["python_executable"]) is str and frozen["python_executable"], "generator runtime path")
    runtime_hash = frozen["python_executable_sha256"]
    require(type(runtime_hash) is str and len(runtime_hash) == 64
            and all(char in "0123456789abcdef" for char in runtime_hash), "generator runtime hash format")
    runtime_path = Path(frozen["python_executable"])
    runtime_available = runtime_path.exists()
    if runtime_available:
        require(file_hash(runtime_path) == runtime_hash, "available generator runtime hash mismatch")
    expected_keys = set(constants) | {"predecessor_result", "predecessor_acceptance", "platform",
                                     "python_executable", "python_executable_sha256"}
    require(set(frozen) == expected_keys, "unexpected or missing frozen metadata")
    predecessor = load_json(HERE / "direction_return_exchange_finish.json")
    acceptance = load_json(HERE / "direction_return_exchange_finish_accept.json")
    require(predecessor["status"] == acceptance["target_status"] == "EXCHANGE_LOCAL_MINIMUM"
            and acceptance["status"] == "ACCEPTED" and acceptance["exchange_local_minimum_certified"] is True,
            "accepted predecessor stopping certificate")
    exact(acceptance["generator_record_sha256"], INPUT_SHA256, "predecessor result binding")
    exact(acceptance["source_sha256"], PREDECESSOR_ACCEPTOR_SHA256, "predecessor acceptor binding")
    exact(acceptance["generator_bindings"]["source_sha256"], PREDECESSOR_SOURCE_SHA256, "predecessor source binding")
    exact(acceptance["generator_bindings"]["protocol_sha256"], PREDECESSOR_PROTOCOL_SHA256, "predecessor protocol binding")
    endpoint = predecessor["target"]["states"][-1]
    exact(endpoint["state_index"], 60, "wrong predecessor state")
    exact(endpoint["adjacency_sha256"], INPUT_ADJACENCY_SHA256, "wrong predecessor adjacency metadata")
    exact(adjacency_hash(endpoint["adjacency"]), INPUT_ADJACENCY_SHA256, "wrong predecessor adjacency bytes")
    exact(acceptance["graphs"][-1]["canonical_adjacency_sha256"], INPUT_ADJACENCY_SHA256,
          "predecessor accepted another endpoint")
    return endpoint["adjacency"], {"source_input_sha256": bindings,
                                    "runtime_source_available": runtime_available,
                                    "runtime_hash_locally_verified": runtime_available,
                                    "runtime_source_sha256": runtime_hash}


def check_preflight(saved, rows, verifier):
    graph, incoming = graph_certificate(rows, R, verifier, ch77=True)
    require(incoming == [R] * N and graph["bfs_girth"] == 4, "input regularity or actual girth")
    exact(short_cycles(rows, 4), [CYCLE], "input does not have exactly the bound unique short cycle")
    if saved["status"] == "PASSED":
        exact(saved, {"status": "PASSED", "adjacency": rows, "adjacency_sha256": INPUT_ADJACENCY_SHA256,
                      "girth": 4, "short_cycles": [CYCLE], "outdegree": [R] * N, "indegree": incoming},
              "preflight graph record")
    else:
        require(saved["status"] in {"NOT_STARTED", "INCOMPLETE"}, "invalid preflight state")
        exact(saved, {"status": saved["status"]}, "unfinished preflight fields")
    return graph


def check_block(saved, rows, roots, number, profiles):
    _, heads, demands, distances = block_data(rows, roots)
    require(1 <= len(heads) <= 3 * R and sum(demands) == 3 * R
            and all(1 <= demand <= 3 for demand in demands), "old selected-row column domain")
    checksum = hashlib.sha256()
    histogram = [0] * 7
    first_passing = None
    count = 0
    for abc in profiles:
        record = profile_record(R, roots, heads, demands, distances, abc)
        checksum.update(canonical_line(record))
        count += 1
        failure = record["first_failed_mask"]
        if failure is None:
            first_passing = record
            break
        histogram[failure - 1] += 1
    if first_passing is None:
        flow = None
        status = "NO_COMPLETION"
        passing_profile = None
        require(count == TOTAL_PROFILES, "negative block has incomplete profile domain")
    else:
        status = "FOUND_COMPLETION"
        passing_profile = first_passing["abc"]
        flow = saved["flow"]
        check_flow(flow, R, heads, demands, first_passing["allowed_masks"])
        require(set(flow) == {"value", "rows"}, "unexpected target flow fields")
    expected = {"block_index": number, "roots": roots, "heads": heads, "demands": demands,
                "distances": distances, "base_girth_lower_bound": G, "profiles_checked": count,
                "profile_sha256": checksum.hexdigest(), "first_failed_mask_histogram": histogram,
                "status": status, "passing_profile": passing_profile, "flow": flow}
    exact(saved, expected, f"committed block {number} differs from complete independent calculation")
    return {"block_index": number, "roots": roots, "profiles_checked": count,
            "profile_sha256": checksum.hexdigest(), "first_failed_mask_histogram": histogram,
            "status": status, "passing_profile": passing_profile}


def check_solution(saved, original, block, verifier):
    roots = block["roots"]
    following = [row[:] for row in original]
    for root, row in zip(roots, block["flow"]["rows"]):
        following[root] = row[:]
    graph, incoming = graph_certificate(following, R, verifier, ch77=True)
    require(incoming == [R] * N and graph["bfs_girth"] >= G, "candidate fails full degree or girth acceptance")
    expected = {"block_index": block["block_index"], "roots": roots, "profile": block["passing_profile"],
                "flow": block["flow"], "adjacency": following, "adjacency_sha256": adjacency_hash(following),
                "girth": graph["bfs_girth"], "outdegree": [R] * N, "indegree": incoming,
                "arc_count": N * R, "is_ch77_counterexample": graph["is_ch77_counterexample"]}
    exact(saved, expected, "saved candidate differs from literal full-row reconstruction")
    changed = [root for root in range(N) if following[root] != original[root]]
    require(set(changed) <= set(roots), "candidate changes a fixed row")
    minor = rank_two_minor(original, following, roots)
    # A positive degree-preserving girth gain contradicts two-row rank-one
    # stationarity unless all three rows change. Verify the actual rank too.
    require(changed == roots and minor is not None, "candidate lacks the required genuine rank-two change")
    return {"strict_graph": graph, "changed_roots": changed, "rank": 2,
            "rank_two_minor": minor, "rank_upper_bound_reason": "Only three rows change and their sum is zero.",
            "full_graph_exact_cover": "11 by the independently checked uniform in/outdegree-seven primal and dual."}


def check_pending(pending, roots_domain, committed_count):
    if pending is None:
        return
    require(committed_count < len(roots_domain), "pending block after domain exhaustion")
    require(type(pending) is dict and set(pending) == {"block_index", "roots", "phase", "profiles_completed"},
            "pending field domain")
    exact(pending["block_index"], committed_count + 1, "pending block is not the next uncommitted block")
    exact(pending["roots"], roots_domain[committed_count], "pending roots are outside the lexicographic prefix")
    phase = pending["phase"]
    require(phase in {"block_setup", "profile_scan", "checking_solution"}, "pending phase")
    integer(pending["profiles_completed"], 0, TOTAL_PROFILES, "pending profile count")
    if phase == "block_setup":
        exact(pending["profiles_completed"], 0, "block setup reports completed profiles")
    elif phase == "checking_solution":
        require(pending["profiles_completed"] >= 1, "solution phase without a profile")


def accept(path):
    saved = load_json(path)
    exact(saved["schema"], "ch77-girth-flow-v1", "generator schema")
    require(saved["status"] in {"FOUND_COMPLETION", "NO_THREE_ROW_COMPLETION", "UNKNOWN_LIMIT"},
            "generator did not reach a valid finite stopping state")
    require(saved["error"] is None and saved["mother_conjecture_exclusion_claim"] is False,
            "generator error or invalid exclusion claim")
    require(type(saved["alarm_fired"]) is bool, "generator alarm metadata")
    duration(saved["computation_wall_seconds"], "generator computation duration")
    duration(saved["alarm_started_monotonic"], "generator alarm clock")
    for field in ("started_utc", "alarm_started_utc", "finished_computation_utc"):
        parsed = datetime.fromisoformat(saved[field])
        require(parsed.tzinfo is not None, "missing UTC offset in lifecycle timestamp")
    require(datetime.fromisoformat(saved["started_utc"]) <= datetime.fromisoformat(saved["alarm_started_utc"])
            <= datetime.fromisoformat(saved["finished_computation_utc"]), "generator lifecycle chronology")
    usage = saved["resource"]
    for field in ("user_cpu_seconds", "system_cpu_seconds", "maximum_rss_native"):
        duration(usage[field], f"resource {field}")
    require(usage["rss_unit"] in {"bytes", "KiB"}, "RSS unit")
    exact(saved["persistence_scope"], "Alarm disabled; at most 10954 complete block records and one full completion graph",
          "persistence scope")
    original, bindings = check_bindings(saved)
    verifier = load_verifier()
    original_graph = check_preflight(saved["preflight"], original, verifier)
    controls = check_controls(saved["controls"], verifier, saved["computation_wall_seconds"])
    if saved["preflight"]["status"] != "PASSED":
        require(saved["controls"]["status"] == "NOT_STARTED", "controls precede successful preflight")
    phase = saved["phase_at_stop"]
    require(phase in {"preflight", "controls", "target"}, "generator stop phase")
    if phase == "preflight":
        require(saved["controls"]["status"] == "NOT_STARTED", "preflight phase has begun controls")
    else:
        require(saved["preflight"]["status"] == "PASSED", "post-preflight phase without acceptance")
    if phase == "target":
        require(saved["controls"]["status"] == "PASSED", "target precedes complete controls")
    profiles = profile_domain()
    require(len(profiles) == TOTAL_PROFILES, "profile-domain cardinality")
    roots_domain = [list(roots) for roots in combinations(range(N), 3) if set(roots).intersection(CYCLE)]
    require(len(roots_domain) == TOTAL_BLOCKS == comb(N, 3) - comb(N - len(CYCLE), 3), "root-domain cardinality")
    target = saved["target"]
    require(set(target) == {"blocks", "profiles_checked", "status", "solution", "blocks_checked", "pending"},
            "target fields")
    exact(target["status"], saved["status"], "global/target status mismatch")
    blocks = target["blocks"]
    require(type(blocks) is list and len(blocks) <= TOTAL_BLOCKS, "committed block count")
    exact(target["blocks_checked"], len(blocks), "committed block count metadata")
    if phase != "target" or saved["controls"]["status"] != "PASSED":
        require(not blocks and target["solution"] is None and target["pending"] is None,
                "target evidence before its prerequisites or phase")
    block_records = []
    for number, block in enumerate(blocks, 1):
        if block_records:
            require(block_records[-1]["status"] == "NO_COMPLETION", "block after first passing profile")
        block_records.append(check_block(block, original, roots_domain[number - 1], number, profiles))
    profile_count = sum(block["profiles_checked"] for block in block_records)
    exact(target["profiles_checked"], profile_count, "committed profile count total")
    found = bool(block_records) and block_records[-1]["status"] == "FOUND_COMPLETION"
    solution = None
    fixed_exclusion = False
    if saved["status"] == "FOUND_COMPLETION":
        require(found and target["pending"] is None and phase == "target", "success without an atomic complete block")
        solution = check_solution(target["solution"], original, blocks[-1], verifier)
    else:
        require(not found and target["solution"] is None, "unreported successful completion")
        if saved["status"] == "NO_THREE_ROW_COMPLETION":
            require(len(blocks) == TOTAL_BLOCKS and profile_count == TOTAL_BLOCKS * TOTAL_PROFILES
                    and target["pending"] is None and phase == "target", "incomplete fixed-neighborhood exclusion")
            fixed_exclusion = True
        else:
            require(saved["alarm_fired"] and len(blocks) < TOTAL_BLOCKS, "invalid incomplete outcome")
            check_pending(target["pending"], roots_domain, len(blocks))
    global_histogram = [sum(block["first_failed_mask_histogram"][mask] for block in block_records)
                        for mask in range(7)]
    require(sum(global_histogram) == profile_count - int(found), "aggregate failing profile count")
    return {"status": "ACCEPTED", "target_status": saved["status"],
            "generator_record_sha256": file_hash(path), "generator_bindings": bindings,
            "generator_imported": False, "predecessor_trajectory_reexecuted": False,
            "predecessor_acceptance_reexecuted": False, "input_graph": original_graph,
            "input_short_cycles": [CYCLE], "controls": controls, "blocks_checked": len(blocks),
            "profiles_checked": profile_count, "total_hitting_triples": TOTAL_BLOCKS,
            "total_profiles_per_triple": TOTAL_PROFILES,
            "nonhitting_triples_excluded_by_retained_cycle": comb(N - len(CYCLE), 3),
            "first_failed_mask_histogram": global_histogram, "blocks": block_records,
            "solution": solution, "fixed_three_row_girth_five_exclusion_certified": fixed_exclusion,
            "mother_conjecture_exclusion_certified": False, "three_row_trace_stationarity_certified": False,
            "research_verdict": "COUNTEREXAMPLE" if solution and solution["strict_graph"]["is_ch77_counterexample"] else "UNKNOWN",
            "pending": target["pending"],
            "pending_scope": "Phase, index and count-range checks only; no partial profile values or uncommitted block exclusion.",
            "scope": "All committed root/profile records on one fixed input. Exhaustion excludes only a degree-preserving at-most-three-row girth-five completion of that input; no all-graph or later-trace exclusion."}


def timeout(signum, frame):
    raise TimeoutError("120-second independent girth-flow acceptance deadline")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", nargs="?", type=Path, default=HERE / "direction_girth_flow.json")
    parser.add_argument("--output", type=Path, default=HERE / "direction_girth_flow_accept.json")
    args = parser.parse_args()
    require(not args.output.exists(), "refusing to overwrite acceptance output")
    require(platform.python_version() == "3.13.2", "requires pinned Python 3.13.2")
    started = time.monotonic()
    started_utc = datetime.now(timezone.utc).isoformat()
    old_handler = signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, ACCEPTANCE_SECONDS)
    try:
        result = accept(args.record)
        result.update(source_sha256=file_hash(Path(__file__).resolve()),
                      acceptance_protocol_sha256=file_hash(Path(__file__).with_suffix(".md")),
                      python=platform.python_version(), python_executable=sys.executable,
                      python_executable_sha256=file_hash(Path(sys.executable)),
                      strict_verifier_sha256=VERIFIER_SHA256,
                      solver_calls=0, optimizer_calls=0, flow_solver_calls=0,
                      started_utc=started_utc, finished_utc=datetime.now(timezone.utc).isoformat(),
                      elapsed_seconds=time.monotonic() - started, limit_seconds=ACCEPTANCE_SECONDS)
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write("\n")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
    print(json.dumps({key: result[key] for key in ("status", "target_status", "blocks_checked", "profiles_checked",
                                                  "fixed_three_row_girth_five_exclusion_certified", "elapsed_seconds")}))


if __name__ == "__main__":
    main()
