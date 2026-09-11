"""No-solver semantic checks for variable-order critical-cycle reduction."""

from collections import deque
from fractions import Fraction
import hashlib
from itertools import permutations, product
import json
from math import factorial, prod
from pathlib import Path
import time


def shortest_cycle(graph, allowed=None):
    vertices = set(range(len(graph))) if allowed is None else set(allowed)
    best = None
    for source in vertices:
        distance, queue = {source: 0}, deque([source])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v not in vertices:
                    continue
                if v == source:
                    length = distance[u] + 1
                    best = length if best is None else min(best, length)
                if v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return best


def outside_distances(graph, source, outside):
    distance, queue = {source: 0}, deque([source])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if v in outside and v not in distance:
                distance[v] = distance[u] + 1
                queue.append(v)
    return distance


def excursion_condition(graph, cycle, *, single_outside_only=False):
    """Check precisely T->X->T returns, or all relevant exterior excursions."""
    k = len(cycle)
    position = {v: i for i, v in enumerate(cycle)}
    outside = set(range(len(graph))) - set(cycle)
    distance = {x: outside_distances(graph, x, outside) for x in outside}
    for j, u in enumerate(cycle):
        for x in graph[u]:
            if x not in outside:
                continue
            for y, length in distance[x].items():
                if length > k - 3 or (single_outside_only and length != 0):
                    continue
                for v in graph[y]:
                    if v in position:
                        advance = (position[v] - j) % k
                        if not 1 <= advance <= length + 2:
                            return False
    return True


def exact_decomposition(graph, cycle):
    k = len(cycle)
    outside = set(range(len(graph))) - set(cycle)
    exterior_girth = shortest_cycle(graph, outside)
    return (exterior_girth is None or exterior_girth >= k) and excursion_condition(graph, cycle)


def reduced_assignments(rows, cycle_vertices, vertex_count):
    """Every order fixing only its first vertex, then all legal row choices."""
    anchor = min(cycle_vertices)
    T = set(cycle_vertices)
    groups = {v: [i for i, row in enumerate(rows) if set(row) & T == {v}] for v in T}
    outside = sorted(set(range(vertex_count)) - T)
    for rest in permutations(sorted(T - {anchor})):
        cycle = (anchor,) + rest
        for selected in product(*(groups[v] for v in cycle)):
            # selected[j] has unique T-head cycle[j], hence belongs to predecessor.
            assignment = [-1] * vertex_count
            for j, i in enumerate(selected):
                assignment[cycle[(j - 1) % len(cycle)]] = i
            remaining = sorted(set(range(len(rows))) - set(selected))
            for exterior_rows in permutations(remaining, len(outside)):
                candidate = assignment[:]
                for u, i in zip(outside, exterior_rows):
                    candidate[u] = i
                if all(u not in rows[i] for u, i in enumerate(candidate)):
                    yield tuple(candidate)


def audit():
    started = time.monotonic()
    root = Path(__file__).parent
    source = root / "direction_constructive_result.json"
    item = json.loads(source.read_text())["main_diagnostic"][0]
    support = {v for v, value in enumerate(item["fractional_domination"]["primal"]) if Fraction(value) > 0}
    T = {10, 12, 17, 20, 21, 38, 44, 45, 47}
    rows = [set(row) & support for row in item["set_system"]]
    assert T <= support and all(row & T for row in rows)
    groups = {v: [i for i, row in enumerate(rows) if row & T == {v}] for v in sorted(T)}
    group_sizes = [len(groups[v]) for v in sorted(T)]
    assert group_sizes == [4, 3, 5, 3, 3, 4, 2, 3, 2]
    outside_choice_count = sum(u not in row for u in support - T for row in rows)
    assert outside_choice_count == 831
    # This does not enumerate target row choices, orders, or graphs.
    incidence_summary = {"T_original_labels": sorted(T), "singleton_head_rows": groups,
                         "singleton_row_choices": sum(group_sizes),
                         "head_choice_product": prod(group_sizes),
                         "directed_orders_fixing_only_first": factorial(len(T) - 1),
                         "outside_owner_choices_before_row_conflicts": outside_choice_count}

    # An exterior DAG, all rows hit T, but a three-edge excursion closes too soon.
    positive = [[1, 5], [2], [3], [4], [0], [2], [4]]
    negative = [row[:] for row in positive]
    negative[5].append(6)
    cycle = list(range(5))
    assert all(set(row) & set(cycle) for row in negative)
    assert excursion_condition(negative, cycle, single_outside_only=True)
    assert shortest_cycle(negative, {5, 6}) is None
    assert not excursion_condition(negative, cycle)
    assert shortest_cycle(negative) == 4 and shortest_cycle(positive) == 5
    assert exact_decomposition(positive, cycle) and not exact_decomposition(negative, cycle)
    witness = [0, 5, 6, 4, 0]
    assert all(v in negative[u] for u, v in zip(witness, witness[1:]))

    # All oriented C4+two-exterior graphs in which every exterior row hits C4.
    k = 4
    attachments = [state for state in product(range(3), repeat=k) if 2 in state]
    exhaustive_count = local_only_false_positives = valid_count = 0
    for left, right, interior in product(attachments, attachments, range(3)):
        graph = [[(u + 1) % k] for u in range(k)] + [[], []]
        for x, state in enumerate((left, right), k):
            for u, value in enumerate(state):
                if value == 1:
                    graph[u].append(x)
                elif value == 2:
                    graph[x].append(u)
        if interior == 1:
            graph[4].append(5)
        elif interior == 2:
            graph[5].append(4)
        girth = shortest_cycle(graph)
        expected = girth >= k
        assert exact_decomposition(graph, list(range(k))) == expected
        if excursion_condition(graph, list(range(k)), single_outside_only=True) and not expected:
            local_only_false_positives += 1
        exhaustive_count += 1
        valid_count += expected
    assert exhaustive_count == 12675 and local_only_false_positives > 0

    # Exhaustively compare full injections with the reduced head/order format.
    small_rows = [[1, 3], [2], [0], [1], [2, 3]]
    full = set()
    full_cycles = set()
    for assignment in permutations(range(5), 4):
        graph = [small_rows[i] for i in assignment]
        if any(u in row for u, row in enumerate(graph)):
            continue
        if shortest_cycle(graph) >= 3:
            full.add(assignment)
            successor = {u: next(v for v in graph[u] if v < 3) for u in range(3)}
            full_cycles.add((0, successor[0], successor[successor[0]]))
    reduced_before_girth = list(reduced_assignments(small_rows, [0, 1, 2], 4))
    assert len(reduced_before_girth) == len(set(reduced_before_girth))
    reduced = {assignment for assignment in reduced_before_girth
               if shortest_cycle([small_rows[i] for i in assignment]) >= 3}
    assert full == reduced and full_cycles == {(0, 1, 2), (0, 2, 1)}
    return {"verified": True, "solver_calls": 0, "target_assignments_enumerated": 0,
            "input_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "incidence": incidence_summary,
            "strict_control": {"positive_graph": positive, "negative_graph": negative,
                               "cycle": cycle, "all_rows_hit_cycle": True, "exterior_acyclic": True,
                               "single_outside_returns_pass": True, "negative_girth": 4,
                               "positive_girth": 5, "forbidden_cycle": witness,
                               "full_excursion_condition_rejects_negative": True},
            "exhaustive_C4_plus_two": {"graphs": exhaustive_count, "valid_girth4": valid_count,
                                     "local_only_false_positives": local_only_false_positives,
                                     "full_decomposition_discrepancies": 0},
            "small_injection_equivalence": {"all_injections": 120,
                                           "reduced_loopless_assignments": len(reduced_before_girth),
                                           "valid_girth3_injections": len(full),
                                           "both_directed_orders_present": sorted(full_cycles)},
            "elapsed_seconds": round(time.monotonic() - started, 6)}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in
                      ("verified", "solver_calls", "target_assignments_enumerated",
                       "exhaustive_C4_plus_two", "small_injection_equivalence", "elapsed_seconds")}, indent=2))
