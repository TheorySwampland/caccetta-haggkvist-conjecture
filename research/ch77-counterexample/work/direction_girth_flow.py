"""One finite three-row degree-preserving girth-five completion diagnostic."""

import argparse
from collections import Counter, deque
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, product
import json
import os
from pathlib import Path
import platform
import resource
import signal
import sys
import time
import traceback


SCHEMA = "ch77-girth-flow-v1"
N, R, G = 77, 7, 5
WALL_SECONDS = 60
TOTAL_BLOCKS = 10954
CYCLE = [12, 55, 59, 58]
THEORY_SHA256 = "da73c3d8544132293b503893e3b1cecbb8f5a892917ee0b3118e958539c7f832"
INPUT_SHA256 = "9d314d37e28b17da7da6623e936d62b3d1c6b4a363a3bf1ad41b4e4537198dea"
ACCEPTANCE_SHA256 = "026b8eecab84b61c2c3e8fe3cddb392e43d499a7cd26471d7aaf09f75528d75f"
OLD_SOURCE_SHA256 = "f6cb3c0eaccb56a6879da4440b2aed0c64fb59b002f84c6fdea51fd097f42006"
OLD_PROTOCOL_SHA256 = "ba12979dc88e2bd29d116c150e59f0d33dcb43fb825e52df6b5e45b555d18d39"
OLD_ACCEPTOR_SHA256 = "cae6a48369715821fb9d92529efe83ca32821dd73b496b71cf49cb12b97f82a6"
ADJACENCY_SHA256 = "0c042256de7404e00249bd320256d03f50434751a002dcc6cb4cc99e83c7d7aa"
TERMINAL = {"FOUND_COMPLETION", "NO_THREE_ROW_COMPLETION"}


class BudgetExpired(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def utc():
    return datetime.now(timezone.utc).isoformat()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(value):
    return sha256(value).hexdigest()


def graph_check(adjacency, n, r):
    require(len(adjacency) == n, "Wrong graph order")
    for u, row in enumerate(adjacency):
        require(row == sorted(set(row)) and len(row) == r, "Wrong outgoing row")
        require(all(type(v) is int and 0 <= v < n and v != u for v in row), "Loop or invalid head")
    indegree = [sum(v in row for row in adjacency) for v in range(n)]
    require(indegree == [r] * n, "Incoming degrees are not preserved")
    return indegree


def girth(adjacency):
    best = None
    for root in range(len(adjacency)):
        distance = {root: 0}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in adjacency[u]:
                if v == root:
                    length = distance[u] + 1
                    best = length if best is None else min(best, length)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return best


def short_cycles(adjacency):
    cycles = []
    for root in range(len(adjacency)):
        def visit(path):
            for v in adjacency[path[-1]]:
                if v == root and 2 <= len(path) <= 4:
                    cycles.append(path[:])
                elif len(path) < 4 and v > root and v not in path:
                    visit(path + [v])
        visit([root])
    return sorted(cycles, key=lambda cycle: (len(cycle), cycle))


def profiles():
    return [list(abc) for abc in product(range(1, G), repeat=3) if G <= sum(abc) <= 2 * G]


def threshold_matrix(abc):
    a, b, c = abc
    return [[G, a, G - c], [G - a, G, b], [c, G - b, G]]


def block_domain(adjacency, roots):
    counts = Counter(v for u in roots for v in adjacency[u])
    heads = sorted(counts)
    demands = [counts[x] for x in heads]
    incoming = [[] for _ in adjacency]
    for u, row in enumerate(adjacency):
        if u not in roots:
            for v in row:
                incoming[v].append(u)
    distances = []
    for root in roots:
        distance = [None] * len(adjacency)
        distance[root] = 0
        queue = deque([root])
        while queue:
            v = queue.popleft()
            for u in incoming[v]:
                if distance[u] is None:
                    distance[u] = distance[v] + 1
                    queue.append(u)
        distances.append(distance)
    return heads, demands, [[distances[j][x] for j in range(3)] for x in heads]


def allowed_masks(roots, heads, distances, abc):
    bounds = threshold_matrix(abc)
    result = []
    for x, distance in zip(heads, distances):
        mask = 0
        for i in range(3):
            if x != roots[i] and all(d is None or 1 + d >= bounds[i][j] for j, d in enumerate(distance)):
                mask |= 1 << i
        result.append(mask)
    return result


def hall_failure(masks, demands, r):
    for rows in range(1, 8):
        rhs = sum(min(t, (mask & rows).bit_count()) for t, mask in zip(demands, masks))
        if rhs < r * rows.bit_count():
            return rows, rhs
    return None, None


def integral_flow(heads, demands, masks, r):
    sink = 4 + len(heads)
    size = sink + 1
    capacity = [[0] * size for _ in range(size)]
    for i in range(3):
        capacity[0][1 + i] = r
    for j, (t, mask) in enumerate(zip(demands, masks)):
        capacity[4 + j][sink] = t
        for i in range(3):
            if mask & (1 << i):
                capacity[1 + i][4 + j] = 1
    residual = [row[:] for row in capacity]
    value = 0
    while True:
        parent = [-1] * size
        parent[0] = 0
        queue = deque([0])
        while queue and parent[sink] < 0:
            u = queue.popleft()
            for v in range(size):
                if parent[v] < 0 and residual[u][v] > 0:
                    parent[v] = u
                    queue.append(v)
                    if v == sink:
                        break
        if parent[sink] < 0:
            break
        increment = 3 * r
        v = sink
        while v:
            u = parent[v]
            increment = min(increment, residual[u][v])
            v = u
        v = sink
        while v:
            u = parent[v]
            residual[u][v] -= increment
            residual[v][u] += increment
            v = u
        value += increment
    rows = [[x for j, x in enumerate(heads) if capacity[1 + i][4 + j] - residual[1 + i][4 + j] == 1]
            for i in range(3)]
    return {"value": value, "rows": rows}


def raw_assignments(heads, demands, r):
    assignments = []
    raw_count = 0
    for rows in product(list(combinations(heads, r)), repeat=3):
        raw_count += 1
        if [sum(x in row for row in rows) for x in heads] == demands:
            assignments.append([list(row) for row in rows])
    return raw_count, assignments


def assignment_allowed(rows, heads, masks):
    by_head = dict(zip(heads, masks))
    return all(by_head[x] & (1 << i) for i, row in enumerate(rows) for x in row)


def replace_rows(adjacency, roots, rows):
    changed = [row[:] for row in adjacency]
    for root, row in zip(roots, rows):
        changed[root] = row[:]
    return changed


def profile_record(abc, masks, demands, r):
    failed, rhs = hall_failure(masks, demands, r)
    return {"abc": abc, "allowed_masks": masks, "first_failed_mask": failed, "rhs": rhs}


def semantic_controls(progress, all_profiles):
    progress.update(suite="threshold", completed_cases=0)
    threshold_hash = sha256()
    safe_count = 0
    flattened = [[a, G - a, b, G - b, c, G - c] for a, b, c in all_profiles]
    for index, costs in enumerate(product(range(1, G + 1), repeat=6), 1):
        safe = (all(costs[j] + costs[j + 1] >= G for j in (0, 2, 4))
                and costs[0] + costs[2] + costs[4] >= G and costs[1] + costs[3] + costs[5] >= G)
        covering = next((j for j, bounds in enumerate(flattened) if all(a <= b for a, b in zip(bounds, costs))), None)
        require(safe == (covering is not None), "Pair-tight threshold coverage failed")
        threshold_hash.update(canonical({"costs": list(costs), "cycle_safe": safe,
                                         "covering_profile_index": covering}) + b"\n")
        safe_count += int(safe)
        progress.update(suite="threshold", completed_cases=index)
    threshold = {"case_count": index, "profile_count": len(all_profiles), "safe_case_count": safe_count,
                 "case_sha256": threshold_hash.hexdigest()}
    progress.update(suite="hall", completed_cases=0)
    hall_hash = sha256()
    families = []
    hall_cases = 0
    for r, demands in ((1, [1, 1, 1]), (2, [2, 2, 2]), (2, [1, 2, 3])):
        heads = [0, 1, 2]
        raw_count, assignments = raw_assignments(heads, demands, r)
        feasible_cases = 0
        for masks in product(range(8), repeat=3):
            masks = list(masks)
            feasible = [rows for rows in assignments if assignment_allowed(rows, heads, masks)]
            failed, rhs = hall_failure(masks, demands, r)
            flow = integral_flow(heads, demands, masks, r)
            require((failed is None) == bool(feasible) == (flow["value"] == 3 * r), "Hall/raw/flow feasibility mismatch")
            if flow["value"] == 3 * r:
                require(flow["rows"] in feasible, "Integral control flow is not a raw feasible assignment")
            hall_hash.update(canonical({"r": r, "demands": demands, "allowed_masks": masks,
                                       "raw_feasible_count": len(feasible), "first_failed_mask": failed,
                                       "rhs": rhs, "flow_value": flow["value"]}) + b"\n")
            feasible_cases += int(bool(feasible))
            hall_cases += 1
            progress.update(suite="hall", completed_cases=hall_cases)
        families.append({"r": r, "demands": demands, "raw_row_tuples_enumerated": raw_count,
                         "demand_compatible_assignments": len(assignments), "mask_cases": 512,
                         "feasible_mask_cases": feasible_cases})
    hall = {"case_count": hall_cases, "families": families, "case_sha256": hall_hash.hexdigest()}
    progress.update(suite="positive_graph", completed_cases=0)
    control = [[1], [0], [3], [2], [5], [4]]
    roots = [0, 2, 4]
    heads, demands, distances = block_domain(control, roots)
    raw_count, assignments = raw_assignments(heads, demands, 1)
    assignment_hash = sha256()
    positive_profile_hash = sha256()
    completions = []
    for rows in assignments:
        changed = replace_rows(control, roots, rows)
        graph_check(changed, 6, 1)
        actual_girth = girth(changed)
        covered = any(assignment_allowed(rows, heads, allowed_masks(roots, heads, distances, abc)) for abc in all_profiles)
        require(covered == (actual_girth >= G), "Threshold domain disagrees with actual control girth")
        assignment_hash.update(canonical({"rows": rows, "girth": actual_girth, "threshold_covered": covered}) + b"\n")
        if covered:
            completions.append(rows)
    passing_profiles = 0
    for index, abc in enumerate(all_profiles, 1):
        masks = allowed_masks(roots, heads, distances, abc)
        record = profile_record(abc, masks, demands, 1)
        feasible = [rows for rows in assignments if assignment_allowed(rows, heads, masks)]
        require((record["first_failed_mask"] is None) == bool(feasible), "Positive-control Hall mismatch")
        if feasible:
            flow = integral_flow(heads, demands, masks, 1)
            require(flow["value"] == 3 and flow["rows"] in feasible, "Positive-control flow mismatch")
            require(girth(replace_rows(control, roots, flow["rows"])) >= G, "Positive flow creates a short cycle")
            passing_profiles += 1
        positive_profile_hash.update(canonical(record) + b"\n")
        progress.update(suite="positive_graph", completed_cases=index)
    fixed_rows = [[3], [5], [1]]
    fixed = replace_rows(control, roots, fixed_rows)
    graph_check(fixed, 6, 1)
    require(fixed_rows in completions and girth(fixed) == 6, "Fixed three-row rank-two control failed")
    positive = {"input_adjacency": control, "roots": roots, "heads": heads, "demands": demands,
                "distances": distances, "raw_row_tuples_enumerated": raw_count,
                "demand_compatible_assignments": len(assignments), "girth_five_assignments": len(completions),
                "assignment_sha256": assignment_hash.hexdigest(), "profiles_checked": len(all_profiles),
                "passing_profiles": passing_profiles, "profile_sha256": positive_profile_hash.hexdigest(),
                "fixed_rows": fixed_rows, "fixed_adjacency": fixed, "fixed_girth": 6,
                "rank_two_certificate": {"changed_roots": roots, "column_order": heads,
                                         "difference_rows": [[-1, 1, 0], [0, -1, 1], [1, 0, -1]],
                                         "top_left_minor_determinant": 1, "row_sum_zero": True}}
    require(len(all_profiles) == 56 and threshold["case_count"] == 15625 and hall_cases == 1536,
            "Control domain count mismatch")
    return {"status": "PASSED", "threshold": threshold, "hall": hall, "positive_graph": positive}


def search(adjacency, journal, all_profiles):
    cycle_set = set(CYCLE)
    number = 0
    journal["committed"] = {"blocks": [], "profiles_checked": 0, "status": "RUNNING", "solution": None}
    for roots_tuple in combinations(range(N), 3):
        if not cycle_set.intersection(roots_tuple):
            continue
        number += 1
        roots = list(roots_tuple)
        journal["pending"] = {"block_index": number, "roots": roots, "phase": "block_setup", "profiles_completed": 0}
        heads, demands, distances = block_domain(adjacency, roots)
        checksum = sha256()
        histogram = [0] * 7
        solution = flow = passing_profile = None
        for checked, abc in enumerate(all_profiles, 1):
            journal["pending"] = {"block_index": number, "roots": roots, "phase": "profile_scan", "profiles_completed": checked - 1}
            masks = allowed_masks(roots, heads, distances, abc)
            record = profile_record(abc, masks, demands, R)
            checksum.update(canonical(record) + b"\n")
            if record["first_failed_mask"] is not None:
                histogram[record["first_failed_mask"] - 1] += 1
                journal["pending"] = {"block_index": number, "roots": roots, "phase": "profile_scan", "profiles_completed": checked}
                continue
            journal["pending"] = {"block_index": number, "roots": roots, "phase": "checking_solution", "profiles_completed": checked}
            flow = integral_flow(heads, demands, masks, R)
            require(flow["value"] == 3 * R, "Hall-passing target profile has deficient flow")
            changed = replace_rows(adjacency, roots, flow["rows"])
            indegree = graph_check(changed, N, R)
            actual_girth = girth(changed)
            require(actual_girth is not None and actual_girth >= G, "Passing target completion contains a short cycle")
            passing_profile = abc
            solution = {"block_index": number, "roots": roots, "profile": abc, "flow": flow,
                        "adjacency": changed, "adjacency_sha256": digest(canonical(changed)),
                        "girth": actual_girth, "outdegree": [R] * N, "indegree": indegree,
                        "arc_count": N * R, "is_ch77_counterexample": actual_girth >= 12}
            break
        block = {"block_index": number, "roots": roots, "heads": heads, "demands": demands,
                 "distances": distances, "base_girth_lower_bound": G, "profiles_checked": checked,
                 "profile_sha256": checksum.hexdigest(), "first_failed_mask_histogram": histogram,
                 "status": "FOUND_COMPLETION" if solution is not None else "NO_COMPLETION",
                 "passing_profile": passing_profile, "flow": flow}
        previous = journal["committed"]
        status = "FOUND_COMPLETION" if solution is not None else ("NO_THREE_ROW_COMPLETION" if number == TOTAL_BLOCKS else "RUNNING")
        journal["committed"] = {"blocks": previous["blocks"] + [block],
                                "profiles_checked": previous["profiles_checked"] + checked,
                                "status": status, "solution": solution}
        journal["pending"] = None
        if solution is not None:
            return
    require(number == TOTAL_BLOCKS, "Triple enumeration count mismatch")


def load_input():
    source = Path(__file__).resolve()
    work = source.parent
    paths = {"result": work / "direction_return_exchange_finish.json",
             "acceptance": work / "direction_return_exchange_finish_accept.json"}
    checks = [(paths["result"], INPUT_SHA256), (paths["acceptance"], ACCEPTANCE_SHA256),
              (work / "direction_return_exchange_finish.py", OLD_SOURCE_SHA256),
              (work / "direction_return_exchange_finish.md", OLD_PROTOCOL_SHA256),
              (work / "direction_return_exchange_finish_accept.py", OLD_ACCEPTOR_SHA256),
              (work / "direction_girth_flow_theory.md", THEORY_SHA256)]
    for path, expected in checks:
        require(digest(path.read_bytes()) == expected, f"Frozen input changed: {path.name}")
    result = json.loads(paths["result"].read_bytes())
    acceptance = json.loads(paths["acceptance"].read_bytes())
    require(acceptance["status"] == "ACCEPTED" and acceptance["target_status"] == "EXCHANGE_LOCAL_MINIMUM"
            and acceptance["generator_record_sha256"] == INPUT_SHA256
            and acceptance["source_sha256"] == OLD_ACCEPTOR_SHA256, "Missing accepted predecessor")
    require(acceptance["generator_bindings"]["source_sha256"] == OLD_SOURCE_SHA256
            and acceptance["generator_bindings"]["protocol_sha256"] == OLD_PROTOCOL_SHA256,
            "Predecessor source binding mismatch")
    endpoint = result["target"]["states"][-1]
    require(result["status"] == "EXCHANGE_LOCAL_MINIMUM" and endpoint["state_index"] == 60
            and endpoint["adjacency_sha256"] == ADJACENCY_SHA256, "Wrong predecessor endpoint")
    adjacency = endpoint["adjacency"]
    require(digest(canonical(adjacency)) == ADJACENCY_SHA256, "Endpoint adjacency hash mismatch")
    frozen = {"source_sha256": digest(source.read_bytes()), "protocol_sha256": digest(source.with_suffix(".md").read_bytes()),
              "theory_sha256": THEORY_SHA256, "predecessor_generator_sha256": OLD_SOURCE_SHA256,
              "predecessor_protocol_sha256": OLD_PROTOCOL_SHA256,
              "predecessor_result": {"path": str(paths["result"]), "sha256": INPUT_SHA256,
                                     "state_index": 60, "adjacency_sha256": ADJACENCY_SHA256},
              "predecessor_acceptance": {"path": str(paths["acceptance"]), "sha256": ACCEPTANCE_SHA256,
                                         "source_sha256": OLD_ACCEPTOR_SHA256},
              "n": N, "r": R, "g": G, "cycle": CYCLE, "total_blocks": TOTAL_BLOCKS,
              "profiles_per_block": 56, "wall_seconds": WALL_SECONDS,
              "python_version": platform.python_version(), "python_executable": sys.executable,
              "python_executable_sha256": digest(Path(sys.executable).read_bytes()), "platform": platform.platform(),
              "solver_calls": 0, "restarts": 0}
    return adjacency, frozen


def alarm_handler(signum, frame):
    raise BudgetExpired("Single sixty-second diagnostic alarm")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use pinned Python 3.13.2 through uv")
    output = args.output.resolve()
    if output.exists() or output.with_name(output.name + ".part").exists():
        raise SystemExit(f"Refusing to overwrite existing output or partial file: {output}")
    adjacency, frozen = load_input()
    report = {"schema": SCHEMA, "status": "RUNNING", "frozen": frozen, "started_utc": utc(),
              "preflight": {"status": "NOT_STARTED"}, "controls": {"status": "NOT_STARTED"}, "target": None}
    with output.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    journal = {"committed": {"blocks": [], "profiles_checked": 0, "status": "NOT_STARTED", "solution": None}, "pending": None}
    progress = {"suite": "not_started", "completed_cases": 0}
    phase = "preflight"
    old_handler = signal.signal(signal.SIGALRM, alarm_handler)
    start = time.monotonic()
    report["alarm_started_utc"] = utc()
    report["alarm_started_monotonic"] = start
    alarm_fired = False
    failure = None
    try:
        signal.setitimer(signal.ITIMER_REAL, WALL_SECONDS)
        print(json.dumps({"event": "ready", "pid": os.getpid(), "monotonic": start, "wall_seconds": WALL_SECONDS}), flush=True)
        report["preflight"] = {"status": "RUNNING"}
        indegree = graph_check(adjacency, N, R)
        cycles = short_cycles(adjacency)
        require(cycles == [CYCLE], "Input does not have exactly the prescribed unique short cycle")
        report["preflight"] = {"status": "PASSED", "adjacency": adjacency, "adjacency_sha256": ADJACENCY_SHA256,
                               "girth": 4, "short_cycles": cycles, "outdegree": [R] * N, "indegree": indegree}
        phase = "controls"
        report["controls"] = {"status": "RUNNING"}
        control_start = time.monotonic()
        all_profiles = profiles()
        controls = semantic_controls(progress, all_profiles)
        controls["wall_seconds"] = time.monotonic() - control_start
        report["controls"] = controls
        phase = "target"
        search(adjacency, journal, all_profiles)
    except BudgetExpired:
        alarm_fired = True
    except BaseException:
        failure = traceback.format_exc()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
    committed, pending = journal["committed"], journal["pending"]
    if pending is not None and pending["block_index"] <= len(committed["blocks"]):
        pending = None
    status = committed["status"] if committed["status"] in TERMINAL else ("ERROR" if failure else "UNKNOWN_LIMIT")
    if failure:
        status = "ERROR"
    for stage in ("preflight", "controls"):
        if report[stage]["status"] == "RUNNING":
            report[stage] = {"status": "INCOMPLETE" if alarm_fired else "ERROR"}
            if stage == "controls":
                report[stage]["progress"] = progress
    report["target"] = {**committed, "status": status, "blocks_checked": len(committed["blocks"]), "pending": pending}
    usage = resource.getrusage(resource.RUSAGE_SELF)
    report.update(status=status, phase_at_stop=phase, alarm_fired=alarm_fired, error=failure,
                  computation_wall_seconds=time.monotonic() - start, finished_computation_utc=utc(),
                  resource={"user_cpu_seconds": usage.ru_utime, "system_cpu_seconds": usage.ru_stime,
                            "maximum_rss_native": usage.ru_maxrss, "rss_unit": "bytes" if sys.platform == "darwin" else "KiB"},
                  persistence_scope="Alarm disabled; at most 10954 complete block records and one full completion graph",
                  mother_conjecture_exclusion_claim=False)
    persist_start = time.monotonic()
    temporary = output.with_name(output.name + ".part")
    with temporary.open("xb") as stream:
        stream.write(json.dumps(report, indent=2, ensure_ascii=False).encode() + b"\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, output)
    persistence_seconds = time.monotonic() - persist_start
    print(json.dumps({"status": status, "blocks_checked": len(committed["blocks"]),
                      "profiles_checked": committed["profiles_checked"], "persistence_wall_seconds": persistence_seconds,
                      "output": str(output), "output_sha256": digest(output.read_bytes())}), flush=True)
    if failure:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
