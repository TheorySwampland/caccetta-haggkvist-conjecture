"""Independent exact acceptance of one balanced-exchange continuation.

No generator import or solver. Matrix powers multiply on the right; signed
trace changes use formal inversion and convolution. Only complete archived
states and complete scans can support mathematical acceptance. Transparent
fork of the frozen original independent acceptor: mathematical routines are
unchanged. Its control and matching routines remain visible but are not called;
the bound original acceptance supplies that already completed validation.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.util
from itertools import combinations, product
import json
from math import isfinite
from pathlib import Path
import platform
import random
import signal
import time


HERE = Path(__file__).resolve().parent
N, R, K, SEED, MAX_MOVES = 77, 7, 11, 20260913, 341
ACCEPTANCE_SECONDS = 120
VERIFIER_SHA256 = "239c66021ca73a0dfe71f0f6399b6f5f7aad8fc625183bfde834a68df9e123dc"
THEORY_SHA256 = "6101891ab1395abe2a349adf32d366d45bbd5a606d41df69957633c3f4ab1591"
ENGINE_SHA256 = "330cf2ea36f072b458dcdb1569dad4d90b977f47e6bf2c6feb7d8cc45116fd50"
ENGINE_PROTOCOL_SHA256 = "37d06c1afc9c87d0f15c2369e1e5b8ec7514830919131e35172b4b14d296e65b"
INPUT_SHA256 = "9a85c153f540be51a00098406361af333059b6180f2ee720a2a7b80d541500b0"
INPUT_ADJACENCY_SHA256 = "e14795dc34c38e40205fdf033fe6b63fbbf88049ee21e6be16bf64ec27e78f60"
PREDECESSOR_SHA256 = "2d918ed7ffa2d302b3ebc76cea7c36618aed7cee692a003b99b0b261e0f1e43a"
PREDECESSOR_ACCEPTOR_SHA256 = "354a091e669323b8d32f0fae961792490105dc143543ee14419c1dc1db49e33b"
GENERATOR_SHA256 = "f6cb3c0eaccb56a6879da4440b2aed0c64fb59b002f84c6fdea51fd097f42006"
PROTOCOL_SHA256 = "ba12979dc88e2bd29d116c150e59f0d33dcb43fb825e52df6b5e45b555d18d39"
PREDECESSOR_MOVES, CUMULATIVE_MAX_MOVES = 171, 512


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_line(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def adjacency_digest(rows):
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def integer_powers(rows):
    """Return I,A,...,A^11 by multiplying every existing row by A."""
    n = len(rows)
    powers = [[[int(i == j) for j in range(n)] for i in range(n)]]
    for _ in range(K):
        following = []
        for old in powers[-1]:
            new = [0] * n
            for u, value in enumerate(old):
                if value:
                    for v in rows[u]:
                        new[v] += value
            following.append(new)
        powers.append(following)
    return powers


def traces(powers):
    return [sum(matrix[u][u] for u in range(len(matrix))) for matrix in powers[2:]]


def inverse_trace_change(f):
    """Coefficients of z F'(z) times the independent inverse of 1-F(z)."""
    check(len(f) == K and all(type(v) is int for v in f), "signed coefficient domain")
    support = [(i, value) for i, value in enumerate(f, 1) if value]
    if not support:
        return [0] * K
    inverse = [1] + [0] * K
    for k in range(1, K + 1):
        inverse[k] = sum(value * inverse[k - i] for i, value in support if i <= k)
    return [sum(i * value * inverse[k - i] for i, value in support if i <= k)
            for k in range(1, K + 1)]


def pools(rows, x, y):
    plus = [u for u, row in enumerate(rows) if u != y and x in row and y not in row]
    minus = [u for u, row in enumerate(rows) if u != x and y in row and x not in row]
    return plus, minus


def profile(powers, x, y, u):
    return tuple(matrix[y][u] - matrix[x][u] for matrix in powers[:K])


def make_candidate(powers, x, y, plus, minus):
    plus, minus = sorted(plus), sorted(minus)
    f = [sum(matrix[y][u] - matrix[x][u] for u in plus)
         - sum(matrix[y][u] - matrix[x][u] for u in minus) for matrix in powers[:K]]
    change = inverse_trace_change(f)
    check(f[0] == change[0] == 0, "legal exchange must preserve absence of loops")
    return {"x": x, "y": y, "m": len(plus), "P": plus, "M": minus,
            "f": f, "delta": change[1:]}


def pair_candidates(rows, powers, x, y):
    plus, minus = pools(rows, x, y)
    all_profiles = {u: profile(powers, x, y, u) for u in plus + minus}
    plus.sort(key=lambda u: (all_profiles[u], u))
    # Negate only the profile. Label ties are still ascending.
    minus.sort(key=lambda u: (tuple(-v for v in all_profiles[u]), u))
    f = [0] * K
    for size in range(min(len(plus), len(minus)) + 1):
        if size:
            added, subtracted = all_profiles[plus[size - 1]], all_profiles[minus[size - 1]]
            f = [a + b - c for a, b, c in zip(f, added, subtracted)]
        change = inverse_trace_change(f)
        check(f[0] == change[0] == 0, "exchange candidate has nonzero first trace change")
        yield {"x": x, "y": y, "m": size, "P": sorted(plus[:size]), "M": sorted(minus[:size]),
               "f": f[:], "delta": change[1:]}


def candidate_key(candidate):
    return (tuple(candidate["f"]), candidate["x"], candidate["y"], candidate["m"],
            tuple(candidate["P"]), tuple(candidate["M"]))


def complete_scan(rows, powers):
    checksum = hashlib.sha256()
    count = improving = pair_count = 0
    best = None
    zero = (0,) * K
    for x, y in combinations(range(len(rows)), 2):
        pair_count += 1
        for candidate in pair_candidates(rows, powers, x, y):
            checksum.update(canonical_line(candidate))
            count += 1
            improving += tuple(candidate["f"]) < zero
            if best is None or candidate_key(candidate) < candidate_key(best):
                best = candidate
    return {"pair_count": pair_count, "candidate_count": count,
            "candidate_sha256": checksum.hexdigest(), "best": best,
            "strict_improving_move_count": improving}


def apply_exchange(rows, candidate):
    x, y = candidate["x"], candidate["y"]
    plus, minus = candidate["P"], candidate["M"]
    allowed_plus, allowed_minus = pools(rows, x, y)
    check(0 <= x < y < len(rows), "exchange target pair")
    check(plus == sorted(set(plus)) and minus == sorted(set(minus)), "exchange owner lists")
    check(len(plus) == len(minus) == candidate["m"], "unbalanced exchange")
    check(set(plus) <= set(allowed_plus) and set(minus) <= set(allowed_minus), "illegal exchange source")
    new = [set(row) for row in rows]
    for u in plus:
        new[u].remove(x)
        new[u].add(y)
    for u in minus:
        new[u].remove(y)
        new[u].add(x)
    result = [sorted(row) for row in new]
    check([len(row) for row in result] == [len(row) for row in rows], "outdegree changed")
    check(Counter(v for row in result for v in row) == Counter(v for row in rows for v in row),
          "indegree changed")
    return result


def exhaustive_suite(graphs):
    """Check every literal balanced subset choice against full matrix powers."""
    checksum = hashlib.sha256()
    graph_count = pair_count = choices = optima = maximum = 0
    for graph_index, rows in enumerate(graphs):
        graph_count += 1
        powers = integer_powers(rows)
        old_traces = traces(powers)
        for x, y in combinations(range(len(rows)), 2):
            pair_count += 1
            plus, minus = pools(rows, x, y)
            representatives = list(pair_candidates(rows, powers, x, y))
            for size in range(min(len(plus), len(minus)) + 1):
                maximum = max(maximum, size)
                brute_best = None
                for p in combinations(plus, size):
                    for m in combinations(minus, size):
                        candidate = make_candidate(powers, x, y, p, m)
                        changed = apply_exchange(rows, candidate)
                        changed_powers = integer_powers(changed)
                        new_traces = traces(changed_powers)
                        check(sum(changed_powers[1][u][u] - powers[1][u][u] for u in range(len(rows))) == 0,
                              "first trace differs from zero signed coefficient")
                        check([b - a for a, b in zip(old_traces, new_traces)] == candidate["delta"],
                              "signed trace identity failed direct finite control")
                        record = {"graph_index": graph_index, **candidate, "direct_traces": new_traces}
                        checksum.update(canonical_line(record))
                        key = (tuple(new_traces), tuple(p), tuple(m))
                        brute_best = key if brute_best is None or key < brute_best else brute_best
                        choices += 1
                representative = representatives[size]
                predicted = [a + b for a, b in zip(old_traces, representative["delta"])]
                check((tuple(predicted), tuple(representative["P"]), tuple(representative["M"])) == brute_best,
                      "fixed-size signed sorting or ascending-label tie rule failed")
                optima += 1
    return {"graph_count": graph_count, "pair_count": pair_count, "subset_choice_count": choices,
            "fixed_m_optima_checked": optima, "recurrence_length_comparisons": choices * K,
            "case_sha256": checksum.hexdigest(), "maximum_m": maximum}


def finite_controls(verifier):
    def four_graphs():
        for degree in (1, 2):
            row_choices = [list(combinations([v for v in range(4) if v != u], degree)) for u in range(4)]
            for selected in product(*row_choices):
                yield list(map(list, selected))
    four = exhaustive_suite(four_graphs())
    check((four["graph_count"], four["pair_count"], four["subset_choice_count"],
           four["fixed_m_optima_checked"], four["recurrence_length_comparisons"], four["maximum_m"])
          == (162, 972, 1188, 1188, 13068, 1), "complete four-vertex domain count")
    rows = [[1, 4], [2, 4], [3, 5], [0, 5], [0, 1], [2, 3]]
    six = exhaustive_suite([rows])
    check(six["maximum_m"] == 2, "six-vertex control must exercise two owners per side")
    graph = verifier.verify_graph_data({"n": 6, "r": 2, "adjacency": rows})
    check(graph["algorithms_agree"], "six-vertex independent girth")
    six.update(adjacency=rows, traces=traces(integer_powers(rows)), girth=graph["bfs_girth"])
    rows = [[(u + 1) % 12] for u in range(12)]
    powers = integer_powers(rows)
    scan = complete_scan(rows, powers)
    check(traces(powers) == [0] * (K - 1) and scan["strict_improving_move_count"] == 0,
          "twelve-cycle zero-cost control")
    graph = verifier.verify_graph_data({"n": 12, "r": 1, "adjacency": rows})
    check(graph["algorithms_agree"] and graph["bfs_girth"] == 12, "twelve-cycle independent girth")
    twelve = {key: scan[key] for key in ("pair_count", "candidate_count", "candidate_sha256",
                                        "strict_improving_move_count")}
    twelve.update(adjacency=rows, traces=traces(powers), girth=12)
    return {"four_vertex": four, "six_vertex": six, "twelve_cycle": twelve}


def iterative_matching(root_order, priorities):
    """Replay depth-first Kuhn paths using explicit stacks, never recursion."""
    n = len(root_order)
    matched_head = [-1] * n
    for root in root_order:
        visited = set()
        # Each frame owns an iterator and the edge used by its parent frame.
        stack = [(root, iter(priorities[root]), None)]
        augmented = False
        while stack:
            owner, iterator, parent_head = stack[-1]
            head = next(iterator, None)
            if head is None:
                stack.pop()
                continue
            if head in visited:
                continue
            visited.add(head)
            previous_owner = matched_head[head]
            if previous_owner < 0:
                matched_head[head] = owner
                for index in range(len(stack) - 1, 0, -1):
                    matched_head[stack[index][2]] = stack[index - 1][0]
                augmented = True
                break
            stack.append((previous_owner, iter(priorities[previous_owner]), head))
        check(augmented, "archived regular bipartite round lacks augmenting path")
    result = [-1] * n
    for head, owner in enumerate(matched_head):
        check(owner >= 0 and result[owner] == -1, "matching is not a permutation")
        result[owner] = head
    return result


def load_verifier():
    path = HERE / "verify.py"
    check(digest(path) == VERIFIER_SHA256, "strict verifier changed")
    spec = importlib.util.spec_from_file_location("return_exchange_strict_verifier", path)
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    return verifier


def bounded_integer(value, low, high, name):
    check(type(value) is int and low <= value <= high, f"invalid {name}")


def duration(value, name):
    check(type(value) in (int, float) and isfinite(value) and value >= 0, f"invalid {name}")


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            check(key not in result, f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError(f"nonfinite JSON constant: {value}")

    return json.loads(path.read_bytes(), object_pairs_hook=unique, parse_constant=reject_constant)


def check_construction(construction):
    check(type(construction) is dict and construction["seed"] == SEED, "construction metadata")
    rounds = construction["rounds"]
    check(type(rounds) is list and len(rounds) <= R, "matching round limit")
    rng = random.Random(SEED)
    rows = [[] for _ in range(N)]
    for number, saved in enumerate(rounds, 1):
        order = list(range(N))
        rng.shuffle(order)
        priorities = []
        for u in range(N):
            heads = [v for v in range(N) if v != u and v not in rows[u]]
            rng.shuffle(heads)
            priorities.append(heads)
        check(saved["round"] == number and type(saved["round"]) is int, "matching chronology")
        check(saved["root_order"] == order and saved["priorities"] == priorities, "random shuffle stream changed")
        matching = iterative_matching(order, priorities)
        check(saved["matching"] == matching, "independent augmenting-path replay differs")
        rows = [sorted(row + [matching[u]]) for u, row in enumerate(rows)]
        check(all(len(row) == number and len(set(row)) == number and u not in row
                  for u, row in enumerate(rows)), "matching union rows")
        check(Counter(v for row in rows for v in row) == Counter({v: number for v in range(N)}),
              "matching union incoming degrees")
        check(saved["adjacency_sha256"] == adjacency_digest(rows), "matching prefix adjacency hash")
    status, pending = construction["status"], construction["pending"]
    check(status in {"NOT_STARTED", "INCOMPLETE", "COMPLETE"}, "construction status")
    if status == "COMPLETE":
        check(len(rounds) == R and pending is None, "incomplete construction called complete")
        check(construction["final_adjacency_sha256"] == adjacency_digest(rows), "initial graph hash")
    else:
        check(len(rounds) < R and construction["final_adjacency_sha256"] is None, "partial construction final hash")
        if status == "NOT_STARTED":
            check(not rounds and pending is None, "not-started construction has progress")
        if pending is not None:
            check(set(pending) == {"round", "phase", "roots_completed"}, "construction partial schema")
            check(pending["round"] == len(rounds) + 1, "pending matching round")
            check(pending["phase"] in {"priorities", "matching"}, "pending matching phase")
            bounded_integer(pending["roots_completed"], 0, N, "completed matching roots")
            if pending["phase"] == "priorities":
                check(pending["roots_completed"] == 0, "priority phase already matched roots")
    return rows


def check_partial_controls(record):
    check(record["status"] == "INCOMPLETE" and set(record) == {"status", "progress"}, "partial control schema")
    progress = record["progress"]
    check(set(progress) == {"suite", "completed_graphs", "completed_pairs", "completed_subset_choices",
                            "completed_fixed_m_optima"}, "partial control progress schema")
    suite = progress["suite"]
    limits = {"not_started": (0, 0, 0, 0), "four_vertex": (162, 972, 1188, 1188),
              "six_vertex": (1, 15, 90, 45), "twelve_cycle": (0, 66, 132, 132)}
    check(suite in limits, "unknown partial control suite")
    for key, limit in zip(("completed_graphs", "completed_pairs", "completed_subset_choices",
                           "completed_fixed_m_optima"), limits[suite]):
        bounded_integer(progress[key], 0, limit, f"partial control {key}")
    check(progress["completed_fixed_m_optima"] <= progress["completed_subset_choices"], "control counts out of order")
    if suite == "twelve_cycle":
        check(progress["completed_fixed_m_optima"] == progress["completed_subset_choices"], "C12 candidate progress mismatch")
    return {"status": "PARTIAL_METADATA_ONLY", "progress": progress,
            "scope": "Suite-local ranges only; unfinished checks and absent control values are not reconstructed or certified."}


def check_pending(pending, rows, iteration_count):
    if pending is None:
        return
    check(set(pending) == {"iteration", "phase", "pairs_completed", "candidates_completed"}, "pending target schema")
    if rows is None:
        check(pending == {"iteration": None, "phase": "initial_powers", "pairs_completed": 0,
                          "candidates_completed": 0}, "pending initial powers")
        return
    check(type(pending["iteration"]) is int and pending["iteration"] == iteration_count + 1, "pending iteration chronology")
    check(pending["phase"] in {"pair_scan", "checking_proposed_state"}, "pending target phase")
    prefix = [0]
    for x, y in combinations(range(N), 2):
        plus, minus = pools(rows, x, y)
        prefix.append(prefix[-1] + 1 + min(len(plus), len(minus)))
    bounded_integer(pending["pairs_completed"], 0, len(prefix) - 1, "partial completed pairs")
    pairs = pending["pairs_completed"]
    bounded_integer(pending["candidates_completed"], prefix[pairs], prefix[min(pairs + 1, len(prefix) - 1)],
                    "partial completed candidates")
    if pending["phase"] == "checking_proposed_state":
        check(pairs == len(prefix) - 1 and pending["candidates_completed"] == prefix[-1], "proposed-state phase lacks full scan")


def check_frozen(saved):
    check(saved["schema"] == "ch77-return-exchange-finish-v1", "record schema")
    frozen = saved["frozen"]
    for key, filename in (("source_sha256", "direction_return_exchange_finish.py"),
                          ("protocol_sha256", "direction_return_exchange_finish.md"),
                          ("theory_sha256", "direction_return_exchange.md")):
        check(frozen[key] == digest(HERE / filename), f"bound {key} changed")
    check(frozen["theory_sha256"] == THEORY_SHA256, "reviewed signed-exchange theory changed")
    check(frozen["source_sha256"] == GENERATOR_SHA256 and frozen["protocol_sha256"] == PROTOCOL_SHA256,
          "reviewed generator or protocol changed")
    check(frozen["engine_sha256"] == ENGINE_SHA256 == digest(HERE / "direction_return_exchange_run.py"),
          "original engine changed")
    check(frozen["engine_protocol_sha256"] == ENGINE_PROTOCOL_SHA256 == digest(HERE / "direction_return_exchange_run.md"),
          "original engine protocol changed")
    for key, value in {"n": N, "r": R, "K": K, "max_accepted_moves": MAX_MOVES,
                       "cumulative_max_accepted_moves": CUMULATIVE_MAX_MOVES,
                       "predecessor_accepted_moves": PREDECESSOR_MOVES,
                       "wall_seconds": 60, "solver_calls": 0, "restarts": 0}.items():
        check(type(frozen[key]) is int and frozen[key] == value, f"frozen {key}")
    check(PREDECESSOR_MOVES + MAX_MOVES == CUMULATIVE_MAX_MOVES, "continuation exceeds original cumulative move cap")
    check(frozen["semantic_controls_rerun"] is False and frozen["construction_rerun"] is False,
          "continuation claims repeated original controls/construction")
    check(frozen["trace_lengths"] == list(range(2, K + 1)) and frozen["f_lengths"] == list(range(1, K + 1)),
          "frozen trace/coefficient lengths")
    check(frozen["python_version"] == "3.13.2", "generator interpreter version")
    check(type(frozen["platform"]) is str and frozen["platform"], "missing runtime platform")
    executable = Path(frozen["python_executable"])
    runtime_hash = frozen["python_executable_sha256"]
    check(type(runtime_hash) is str and len(runtime_hash) == 64 and all(c in "0123456789abcdef" for c in runtime_hash),
          "runtime hash declaration")
    runtime_available = executable.is_file()
    if runtime_available:
        check(digest(executable) == runtime_hash, "available archived runtime executable changed")
    return {"source_sha256": frozen["source_sha256"], "protocol_sha256": frozen["protocol_sha256"],
            "theory_sha256": frozen["theory_sha256"], "runtime_source_sha256": runtime_hash,
            "engine_sha256": ENGINE_SHA256, "engine_protocol_sha256": ENGINE_PROTOCOL_SHA256,
            "runtime_source_available": runtime_available, "runtime_hash_locally_verified": runtime_available}


def check_predecessor(saved):
    """Reference the completed independent original audit, without replaying it."""
    input_path = HERE / "direction_return_exchange_run.json"
    acceptance_path = HERE / "direction_return_exchange_accept.json"
    check(digest(input_path) == INPUT_SHA256 and digest(acceptance_path) == PREDECESSOR_SHA256,
          "immutable predecessor record or acceptance changed")
    check(digest(HERE / "direction_return_exchange_accept.py") == PREDECESSOR_ACCEPTOR_SHA256,
          "immutable original independent acceptor changed")
    original, accepted = read_json(input_path), read_json(acceptance_path)
    frozen = saved["frozen"]
    input_binding, acceptance_binding = frozen["predecessor_result"], frozen["predecessor_acceptance"]
    check(input_binding["sha256"] == INPUT_SHA256 and input_binding["state_index"] == PREDECESSOR_MOVES
          and input_binding["adjacency_sha256"] == INPUT_ADJACENCY_SHA256, "predecessor endpoint binding")
    check(Path(input_binding["path"]).name == input_path.name and Path(acceptance_binding["path"]).name == acceptance_path.name,
          "predecessor path labels")
    check(acceptance_binding["sha256"] == PREDECESSOR_SHA256
          and acceptance_binding["source_sha256"] == PREDECESSOR_ACCEPTOR_SHA256, "predecessor acceptance binding")
    check(accepted["status"] == "ACCEPTED" and accepted["source_sha256"] == PREDECESSOR_ACCEPTOR_SHA256
          and accepted["generator_record_sha256"] == INPUT_SHA256, "missing exact predecessor acceptance")
    check(accepted["generator_bindings"]["source_sha256"] == ENGINE_SHA256
          and accepted["generator_bindings"]["protocol_sha256"] == ENGINE_PROTOCOL_SHA256
          and accepted["generator_bindings"]["theory_sha256"] == THEORY_SHA256, "predecessor source/theory acceptance")
    check(original["frozen"]["source_sha256"] == ENGINE_SHA256
          and original["frozen"]["protocol_sha256"] == ENGINE_PROTOCOL_SHA256
          and original["frozen"]["theory_sha256"] == THEORY_SHA256, "predecessor raw source bindings")
    check(original["status"] == accepted["target_status"] == "UNKNOWN_LIMIT"
          and accepted["exchange_local_minimum_certified"] is False, "wrong predecessor stopping state")
    check(original["target"]["accepted_moves"] == accepted["accepted_moves"] == PREDECESSOR_MOVES
          and accepted["states_checked"] == len(original["target"]["states"]) == PREDECESSOR_MOVES + 1,
          "predecessor accepted chronology")
    check(accepted["matching_rounds_checked"] == R and original["construction"]["status"] == "COMPLETE"
          and original["controls"]["status"] == "PASSED" and accepted["semantic_control"]["status"] == "RECONSTRUCTED",
          "original controls/construction lack independent acceptance")
    for name in ("four_vertex", "six_vertex", "twelve_cycle"):
        check(original["controls"][name] == accepted["semantic_control"][name], "accepted original control binding")
    reference = {"status": "ACCEPTED_PREDECESSOR", "result_sha256": INPUT_SHA256,
                 "acceptance_sha256": PREDECESSOR_SHA256}
    check(saved["controls"] == saved["construction"] == reference, "continuation must reference accepted original controls")
    last = original["target"]["states"][-1]
    check(last["state_index"] == PREDECESSOR_MOVES and last["adjacency_sha256"] == INPUT_ADJACENCY_SHA256
          and adjacency_digest(last["adjacency"]) == INPUT_ADJACENCY_SHA256, "fixed accepted initial adjacency")
    check(accepted["graphs"][-1]["canonical_adjacency_sha256"] == INPUT_ADJACENCY_SHA256,
          "initial adjacency absent from independent predecessor verification")
    return last["adjacency"], {**reference, "source_sha256": PREDECESSOR_ACCEPTOR_SHA256,
                               "controls_reexecuted": False, "matching_reconstructed": False}


def terminal_structure(rows, powers, girth):
    """Extract the fixed final graph's SCCs and invariant rooted counts."""
    reach = []
    for root in range(N):
        seen, pending = {root}, [root]
        while pending:
            for head in rows[pending.pop()]:
                if head not in seen:
                    seen.add(head)
                    pending.append(head)
        reach.append(seen)
    remaining, components = set(range(N)), []
    while remaining:
        root = min(remaining)
        component = {v for v in range(N) if v in reach[root] and root in reach[v]}
        check(component and component <= remaining, "SCC partition overlap")
        for u in component:
            check({v for v in range(N) if v in reach[u] and u in reach[v]} == component,
                  "SCC mutual-reachability inconsistency")
        components.append(sorted(component))
        remaining.difference_update(component)
    owner = {u: index for index, component in enumerate(components) for u in component}
    check(all(owner[u] == owner[v] for u, row in enumerate(rows) for v in row),
          "balanced graph has an external SCC edge")
    for component in components:
        domain = set(component)
        check(len(component) >= R + 1 and all(len(set(rows[u]) & domain) == R for u in component),
              "component outgoing degree")
        check(all(sum(v in rows[u] for u in component) == R for v in component), "component incoming degree")
    rooted = [powers[girth][u][u] for u in range(N)] if girth <= K else None
    histogram = None if rooted is None else dict(sorted(Counter(rooted).items()))
    nontransitive = rooted is not None and len(histogram) > 1
    result = {"components_in_original_labels": components, "component_sizes": [len(c) for c in components],
              "strongly_connected": len(components) == 1, "all_components_have_no_external_edges": True,
              "rooted_count_length": girth if rooted is not None else None,
              "rooted_closed_walk_counts": rooted, "rooted_count_histogram": histogram,
              "non_vertex_transitivity_certified": nontransitive,
              "vertex_transitivity_status": "DISPROVED_BY_ROOTED_COUNTS" if nontransitive else "UNRESOLVED",
              "scope": "Only the final archived graph. Unequal rooted counts certify nontransitivity; equal counts provide no isomorphism or transitivity classification."}
    if rooted is not None:
        check(sum(rooted) % girth == 0, "shortest-cycle rooted count divisibility")
        result["shortest_directed_cycles"] = sum(rooted) // girth
        result["cycle_count_reason"] = "At actual girth every closed walk is a simple cycle, counted once at each of its girth roots."
    return result


def accept(path):
    saved = read_json(path)
    bindings = check_frozen(saved)
    status = saved["status"]
    check(status in {"CH77_CANDIDATE", "EXCHANGE_LOCAL_MINIMUM", "MOVE_LIMIT", "UNKNOWN_LIMIT"}, "unfinished/error record")
    check(saved["error"] is None and saved["general_optimality_claim"] is False, "error or unscoped optimality claim")
    check(type(saved["alarm_fired"]) is bool, "alarm flag")
    duration(saved["computation_wall_seconds"], "generator computation wall")
    check(saved["computation_wall_seconds"] <= 62, "generator exceeded finite wall envelope")
    if saved["alarm_fired"]:
        check(saved["computation_wall_seconds"] >= 59, "premature alarm metadata")
    if status == "UNKNOWN_LIMIT":
        check(saved["alarm_fired"], "UNKNOWN without declared alarm")
    started = datetime.fromisoformat(saved["started_utc"])
    alarm_started = datetime.fromisoformat(saved["alarm_started_utc"])
    finished = datetime.fromisoformat(saved["finished_computation_utc"])
    check(started.tzinfo is not None and alarm_started.tzinfo is not None and finished.tzinfo is not None,
          "UTC timestamps must include timezone")
    check(started <= alarm_started <= finished, "generator timestamp chronology")
    check(abs((finished - alarm_started).total_seconds() - saved["computation_wall_seconds"]) < 1,
          "generator elapsed timestamp mismatch")
    duration(saved["alarm_started_monotonic"], "alarm start monotonic")
    resource = saved["resource"]
    for key in ("user_cpu_seconds", "system_cpu_seconds", "maximum_rss_native"):
        duration(resource[key], f"resource {key}")
    check(resource["rss_unit"] in {"bytes", "KiB"}, "RSS unit")
    verifier = load_verifier()
    initial_rows, predecessor = check_predecessor(saved)
    target = saved["target"]
    check(target["status"] == status, "top-level/target status mismatch")
    states, iterations = target["states"], target["iterations"]
    check(type(states) is list and type(iterations) is list, "target history lists")
    bounded_integer(target["accepted_moves"], 0, MAX_MOVES, "accepted moves")
    bounded_integer(target["complete_iteration_count"], 0, MAX_MOVES, "complete iteration count")
    check(target["complete_iteration_count"] == len(iterations), "complete iteration count mismatch")
    check(len(states) <= MAX_MOVES + 1, "state limit")
    if not states:
        check(not iterations and target["accepted_moves"] == 0 and status == "UNKNOWN_LIMIT", "empty target history")
        check_pending(target["pending"], None, 0)
        return {"status": "ACCEPTED", "research_verdict": "UNKNOWN", "generator_record_sha256": digest(path),
                "generator_bindings": bindings, "generator_imported": False, "states_checked": 0,
                "complete_scans_checked": 0, "matching_rounds_checked": 0,
                "accepted_predecessor": predecessor, "target_status": status,
                "accepted_moves": 0, "cumulative_accepted_moves": PREDECESSOR_MOVES,
                "semantic_controls_reexecuted": False, "construction_reexecuted": False,
                "independent_mathematical_routines_reused_from_sha256": PREDECESSOR_ACCEPTOR_SHA256,
                "pending_metadata": target["pending"], "target_exclusion_certified": False,
                "exchange_local_minimum_certified": False,
                "scope": "Bound original acceptance referenced; no complete continuation graph was archived and no original control or matching was rerun."}
    check(states[0]["adjacency"] == initial_rows, "continuation start differs from exact accepted endpoint")
    graph_records = []
    scan_records = []
    cardinalities = Counter()
    changed_row_counts = Counter()
    previous_rows = previous_traces = previous_powers = None
    last_powers = None
    distinct = set()
    for index, state in enumerate(states):
        check(type(state["state_index"]) is int and state["state_index"] == index, "state chronology")
        check(state["accepted_from_iteration"] == (index if index else None), "state acceptance chronology")
        rows = state["adjacency"]
        graph = verifier.verify_graph_data({"n": N, "r": R, "adjacency": rows}, ch77=True)
        check(graph["algorithms_agree"] and graph["positive_degree_cycle_exists"], "independent graph girth disagreement")
        check(all(row == sorted(row) for row in rows), "unsorted archived adjacency")
        indegrees = [sum(v in row for row in rows) for v in range(N)]
        check(indegrees == [R] * N == state["indegree"] == state["outdegree"], "full incoming/outgoing degree certificate")
        check(state["arc_count"] == N * R and state["adjacency_sha256"] == adjacency_digest(rows), "state arc/hash metadata")
        powers = integer_powers(rows)
        actual_traces = traces(powers)
        check(state["traces"] == actual_traces and all(type(value) is int for value in state["traces"]), "full integer trace mismatch")
        check(state["girth"] == graph["bfs_girth"], "state actual girth")
        first = next((length for length, value in enumerate(actual_traces, 2) if value), None)
        check(first == (state["girth"] if state["girth"] <= K else None), "trace zero-prefix/girth mismatch")
        check(state["adjacency_sha256"] not in distinct, "repeated graph under strict descent")
        distinct.add(state["adjacency_sha256"])
        if index:
            check(index - 1 < len(iterations), "state has no committed transition")
            iteration = iterations[index - 1]
            scan = complete_scan(previous_rows, previous_powers)
            check_iteration(iteration, index, index - 1, scan)
            best = scan["best"]
            check(iteration["decision"] == "ACCEPTED" and iteration["chosen"] == best,
                  "selected exchange differs from complete independent optimum")
            check(tuple(best["f"]) < (0,) * K and tuple(best["delta"]) < (0,) * (K - 1), "non-strict selected move")
            check(iteration["output_state_index"] == index and rows == apply_exchange(previous_rows, best),
                  "literal simultaneous adjacency update differs")
            changed_rows = sum(old != new for old, new in zip(previous_rows, rows))
            check(changed_rows == 2 * best["m"], "actual changed-row count differs from balanced cardinality")
            cardinalities[best["m"]] += 1
            changed_row_counts[changed_rows] += 1
            check(actual_traces == [a + b for a, b in zip(previous_traces, best["delta"])]
                  and tuple(actual_traces) < tuple(previous_traces), "selected full-graph trace decrease")
            duration(iteration["iteration_wall_seconds"], "complete iteration wall")
            scan_records.append({key: scan[key] for key in ("pair_count", "candidate_count", "candidate_sha256")})
        graph_records.append(graph)
        previous_rows, previous_traces, previous_powers = rows, actual_traces, powers
        last_powers = powers
    moves = len(states) - 1
    check(target["accepted_moves"] == moves, "accepted move/state count")
    local_minimum = status == "EXCHANGE_LOCAL_MINIMUM"
    if local_minimum:
        check(len(iterations) == moves + 1 and moves < MAX_MOVES, "terminal full-scan count")
        iteration = iterations[-1]
        scan = complete_scan(previous_rows, last_powers)
        check_iteration(iteration, moves + 1, moves, scan)
        check(iteration["decision"] == status and iteration["chosen"] is None and iteration["output_state_index"] == moves,
              "local-minimum terminal iteration")
        check(tuple(scan["best"]["f"]) == (0,) * K and scan["strict_improving_move_count"] == 0,
              "false balanced-exchange local minimum")
        duration(iteration["iteration_wall_seconds"], "terminal scan wall")
        scan_records.append({key: scan[key] for key in ("pair_count", "candidate_count", "candidate_sha256")})
    else:
        check(len(iterations) == moves, "unexplained complete iteration")
    if status == "MOVE_LIMIT":
        check(moves == MAX_MOVES, "wrong move-limit outcome")
    elif status == "UNKNOWN_LIMIT":
        check(moves < MAX_MOVES, "UNKNOWN after move limit")
    if status == "CH77_CANDIDATE":
        check(graph_records[-1]["is_ch77_counterexample"] and not any(previous_traces), "candidate fails strict CH77 verifier")
    else:
        check(not graph_records[-1]["is_ch77_counterexample"] and any(previous_traces), "unreported verified candidate")
    if status != "UNKNOWN_LIMIT":
        check(target["pending"] is None, "normal terminal record has pending work")
    check_pending(target["pending"], previous_rows, len(iterations))
    check(sum(iteration["iteration_wall_seconds"] for iteration in iterations) <= saved["computation_wall_seconds"],
          "complete scan durations exceed computation")
    structure = terminal_structure(previous_rows, last_powers, graph_records[-1]["bfs_girth"])
    return {"status": "ACCEPTED", "research_verdict": "COUNTEREXAMPLE" if status == "CH77_CANDIDATE" else "UNKNOWN",
            "generator_record_sha256": digest(path), "generator_bindings": bindings, "generator_imported": False,
            "accepted_predecessor": predecessor, "matching_rounds_checked": 0,
            "semantic_controls_reexecuted": False, "construction_reexecuted": False,
            "independent_mathematical_routines_reused_from_sha256": PREDECESSOR_ACCEPTOR_SHA256,
            "states_checked": len(states), "distinct_labeled_graphs": len(distinct), "accepted_moves": moves,
            "cumulative_accepted_moves": PREDECESSOR_MOVES + moves,
            "complete_scans_checked": len(iterations), "candidate_representatives_checked": sum(s["candidate_count"] for s in scan_records),
            "selected_cardinality_histogram": dict(sorted(cardinalities.items())),
            "actual_changed_row_histogram": dict(sorted(changed_row_counts.items())),
            "terminal_structure": structure,
            "scan_records": scan_records, "graphs": graph_records,
            "girth_histogram": dict(sorted(Counter(graph["bfs_girth"] for graph in graph_records).items())),
            "target_status": status, "exchange_local_minimum_certified": local_minimum,
            "target_exclusion_certified": False, "pending_metadata": target["pending"],
            "pending_scope": "Exact domain counts and phase chronology only; no partial candidate values or proposed adjacency are archived.",
            "full_graph_exact_cover": "77/7 = 11 by checked uniform incoming/outgoing degrees",
            "scope": "Every archived complete continuation graph and committed candidate scan; the bound original acceptance supplies earlier control and matching verification without repetition. Canonical fixed-size representatives cover legal subsets by the reviewed signed sorting theorem. No global optimum or all-graph exclusion."}


def check_iteration(iteration, number, input_index, scan):
    check(type(iteration["iteration"]) is int and iteration["iteration"] == number
          and iteration["input_state_index"] == input_index, "complete scan chronology")
    for key in ("pair_count", "candidate_count", "candidate_sha256"):
        check(iteration[key] == scan[key], f"complete scan {key} mismatch")
    check(scan["pair_count"] == N * (N - 1) // 2, "incomplete pair domain")


def timeout(signum, frame):
    raise TimeoutError("120-second independent acceptance limit")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", nargs="?", type=Path, default=HERE / "direction_return_exchange_finish.json")
    parser.add_argument("--output", type=Path, default=HERE / "direction_return_exchange_finish_accept.json")
    args = parser.parse_args()
    check(not args.output.exists(), "refusing to overwrite acceptance output")
    check(platform.python_version() == "3.13.2", "requires pinned Python 3.13.2")
    started = time.monotonic()
    started_utc = datetime.now(timezone.utc).isoformat()
    old_handler = signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, ACCEPTANCE_SECONDS)
    try:
        result = accept(args.record)
        result.update(source_sha256=digest(Path(__file__).resolve()), python=platform.python_version(),
                      strict_verifier_sha256=VERIFIER_SHA256, solver_calls=0, optimizer_calls=0,
                      started_utc=started_utc, finished_utc=datetime.now(timezone.utc).isoformat(),
                      elapsed_seconds=time.monotonic() - started, limit_seconds=ACCEPTANCE_SECONDS)
        with args.output.open("x") as stream:
            json.dump(result, stream, indent=2, sort_keys=True)
            stream.write("\n")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
    print(json.dumps({key: result[key] for key in ("status", "target_status", "states_checked", "complete_scans_checked",
                                                  "exchange_local_minimum_certified", "elapsed_seconds")}))


if __name__ == "__main__":
    main()
