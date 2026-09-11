"""Exact controls for critical-cycle attachment geometry; no ownership search."""

from collections import deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations
from math import factorial, prod
from pathlib import Path
import argparse
import json
import platform
import time


def girth(adj):
    best = len(adj) + 1
    for root in range(len(adj)):
        distance = [-1] * len(adj)
        distance[root] = 0
        todo = deque([root])
        while todo:
            u = todo.popleft()
            for v in adj[u]:
                if v == root:
                    best = min(best, distance[u] + 1)
                if distance[v] < 0:
                    distance[v] = distance[u] + 1
                    todo.append(v)
    return best


def window_controls():
    count = 0
    for g in range(3, 11):
        for length in range(2, g):
            for i in range(g):
                for j in range(g):
                    advance = (j - i) % g
                    return_length = (i - j) % g
                    assert (length + return_length >= g) == (1 <= advance <= length)
                    count += 1
    capacities = 0
    for g in range(3, 10):
        for mask in range(1, 1 << g):
            heads = {j for j in range(g) if mask >> j & 1}
            entries = [i for i in range(g) if heads <= {(i + 1) % g, (i + 2) % g}]
            adjacent = any(heads == {j, (j + 1) % g} for j in range(g))
            expected = 2 if len(heads) == 1 else (1 if len(heads) == 2 and adjacent else 0)
            assert len(entries) == expected
            capacities += 1
    return {"short_excursion_cases": count, "nonempty_head_sets": capacities}


def individually_safe_controls():
    count = 0
    for g in range(3, 7):
        outside = g
        for incoming_mask in range(1 << g):
            incoming = {i for i in range(g) if incoming_mask >> i & 1}
            base = [[(i + 1) % g] + ([outside] if i in incoming else []) for i in range(g)]
            for head_mask in range(1, 1 << g):
                heads = {j for j in range(g) if head_mask >> j & 1}
                expected = all(heads <= {(i + 1) % g, (i + 2) % g} for i in incoming)
                for loop in (False, True):
                    adj = base + [sorted(heads) + ([outside] if loop else [])]
                    assert (girth(adj) >= g) == (expected and not loop)
                    count += 1
    return {"all_partial_graph_cases": count}


def block_count(n, edges):
    neighbors = [set() for _ in range(n)]
    for u, v in edges:
        neighbors[u].add(v)
        neighbors[v].add(u)
    if any(len(row) > 2 for row in neighbors):
        return 0
    components = []
    unseen = set(range(n))
    while unseen:
        root = min(unseen)
        todo, component = [root], set()
        while todo:
            u = todo.pop()
            if u in component:
                continue
            component.add(u)
            todo.extend(neighbors[u] - component)
        unseen -= component
        components.append(component)
    for component in components:
        if all(len(neighbors[u]) == 2 for u in component):
            return 2 if len(component) == n else 0
    nontrivial = sum(len(component) > 1 for component in components)
    return factorial(len(components) - 1) * 2 ** nontrivial


def path_block_controls():
    output = []
    for n in range(3, 6):
        pairs = list(combinations(range(n), 2))
        edge_index = {edge: i for i, edge in enumerate(pairs)}
        cycle_masks = []
        for tail in permutations(range(1, n)):
            cycle = (0,) + tail
            mask = 0
            for i, u in enumerate(cycle):
                v = cycle[(i + 1) % n]
                mask |= 1 << edge_index[tuple(sorted((u, v)))]
            cycle_masks.append(mask)
        for mask in range(1 << len(pairs)):
            edges = [edge for i, edge in enumerate(pairs) if mask >> i & 1]
            brute = sum(mask & candidate == mask for candidate in cycle_masks)
            assert block_count(n, edges) == brute
        output.append({"vertices": n, "undirected_graphs": 1 << len(pairs),
                       "directed_cycle_orders": factorial(n - 1)})
    return output


def excursion_condition(adj, g):
    for i in range(g):
        for entry in adj[i]:
            if entry < g:
                continue
            distance = {entry: 0}
            todo = deque([entry])
            while todo:
                u = todo.popleft()
                for v in adj[u]:
                    if v >= g and v not in distance:
                        distance[v] = distance[u] + 1
                        todo.append(v)
            for u, dist in distance.items():
                length = dist + 2
                if length < g:
                    for j in adj[u]:
                        if j < g and not 1 <= (j - i) % g <= length:
                            return False
    return True


def fixture_controls():
    negative = [[1, 4], [2], [3], [0], [1, 5], [1, 6], [1, 4]]
    positive = [[1, 4], [2], [3], [0], [1, 5], [1]]
    assert excursion_condition(negative, 4) and girth(negative) == 3
    assert excursion_condition(positive, 4) and girth(positive) == 4
    return {"return_condition_does_not_exclude_outside_cycle": negative,
            "negative_girth": 3, "positive_fixture": positive, "positive_girth": 4}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("direction_constructive_result.json"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = time.perf_counter()
    raw = args.input.read_bytes()
    data = json.loads(raw)["main_diagnostic"][0]
    x = list(map(F, data["fractional_domination"]["primal"]))
    support = [v for v, value in enumerate(x) if value > 0]
    weight = {v: int(x[v] * 441) for v in support}
    assert len(support) == 29 and all(F(weight[v], 441) == x[v] for v in support)
    transversal = [10, 12, 17, 20, 21, 38, 44, 45, 47]
    rows = [sorted(set(row) & set(support)) for row in data["set_system"]]
    heads = [sorted(set(row) & set(transversal)) for row in rows]
    assert all(1 <= len(h) <= 3 for h in heads)
    singleton_groups = {str(v): [i for i, h in enumerate(heads) if h == [v]] for v in transversal}
    assert prod(map(len, singleton_groups.values())) == 25920
    row_records = [{"original_row": i, "projected_row": row, "heads": heads[i],
                    "integer_weight": sum(weight[v] for v in row),
                    "slack_above_441": sum(weight[v] for v in row) - 441}
                   for i, row in enumerate(rows)]
    assert all(r["slack_above_441"] >= 0 for r in row_records)
    cycle_weight = sum(weight[v] for v in transversal)
    outside_weight = sum(weight.values()) - cycle_weight
    assert (cycle_weight, outside_weight) == (1631, 1684)
    aggregate_bound = cycle_weight + 2 * outside_weight
    assert aggregate_bound == 4999 and aggregate_bound - 9 * 441 == 1030
    result = {"scope": "General attachment proof controls and frozen48/29 arithmetic; no row-choice or ownership search",
              "python": platform.python_version(),
              "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "input_file": args.input.name, "input_sha256": sha256(raw).hexdigest(),
              "positive_original_columns": support, "transversal_original_columns": transversal,
              "integer_weight_by_original_column": {str(v): weight[v] for v in support},
              "all_48_row_records": row_records,
              "singleton_rows_by_head": singleton_groups,
              "singleton_row_choice_count": 25920,
              "aggregate": {"demand": 441, "cycle_weight": cycle_weight,
                            "outside_weight": outside_weight, "selected_row_plus_penalty_bound": aggregate_bound,
                            "selected_row_slack_plus_penalty_bound": 1030},
              "window_controls": window_controls(),
              "individual_row_controls": individually_safe_controls(),
              "path_block_controls": path_block_controls(),
              "outside_cycle_controls": fixture_controls(),
              "elapsed_seconds": time.perf_counter() - started}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"passed": True, "window_controls": result["window_controls"],
                      "individual_row_controls": result["individual_row_controls"],
                      "path_block_controls": result["path_block_controls"],
                      "aggregate": result["aggregate"],
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
