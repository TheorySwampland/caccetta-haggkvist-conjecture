"""Exact critical-cycle choice screen and forced partial-owner propagation.

All 29 support owners and all 48 projected rows remain in scope. No solver or
branching search over outside ownerships is used.
"""

from collections import Counter, deque
from hashlib import sha256
from itertools import permutations, product
import argparse
import json
from pathlib import Path
import time


HERE = Path(__file__).resolve().parent


def head_graph(rows, chosen, outside):
    incidence = {x: [h for h, row in enumerate(chosen) if x in rows[row]] for x in outside}
    graph = [set() for _ in chosen]
    for heads in incidence.values():
        for a in heads:
            graph[a].update(set(heads) - {a})
    return incidence, graph


def components(graph):
    unseen, result = set(range(len(graph))), []
    while unseen:
        reached, todo = set(), [min(unseen)]
        while todo:
            u = todo.pop()
            if u not in reached:
                reached.add(u)
                todo.extend(graph[u] - reached)
        unseen -= reached
        result.append(reached)
    return result


def compatible_orders(graph):
    parts = components(graph)
    if all(len(graph[u]) == 2 for u in range(9)):
        assert len(parts) == 1
        orders = []
        for neighbor in sorted(graph[0]):
            order = [0, neighbor]
            while len(order) < 9:
                order.append(next(iter(graph[order[-1]] - {order[-2]})))
            assert set(order) == set(range(9)) and 0 in graph[order[-1]]
            orders.append(tuple(order))
        return sorted(orders), []
    paths = []
    for part in parts:
        ends = [u for u in part if len(graph[u]) <= 1]
        assert ends
        path = [min(ends)]
        previous = None
        while graph[path[-1]] - {previous}:
            following = next(iter(graph[path[-1]] - {previous}))
            previous = path[-1]
            path.append(following)
        assert set(path) == part
        paths.append(path)
    orders = set()
    for permutation in permutations(range(len(paths))):
        for oriented in product(*[[path, path[::-1]] if len(path) > 1 else [path] for path in paths]):
            order = sum((oriented[i] for i in permutation), [])
            first = order.index(0)
            order = tuple(order[first:] + order[:first])
            assert set(order) == set(range(9))
            position = {u: i for i, u in enumerate(order)}
            assert all((position[u] - position[v]) % 9 in (1, 8)
                       for u in range(9) for v in graph[u])
            orders.add(order)
    return sorted(orders), paths


def screen_choices(rows, transversal):
    outside = sorted(set(range(29)) - set(transversal))
    classes = [[i for i, row in enumerate(rows) if row & set(transversal) == {head}]
               for head in transversal]
    assert list(map(len, classes)) == [4, 3, 5, 3, 3, 4, 2, 3, 2]
    rejected = {"outside_triple": [], "head_degree_above_two": [], "proper_cycle": []}
    survivors = []
    for number, chosen in enumerate(product(*classes)):
        assert len(set(chosen)) == 9
        incidence, graph = head_graph(rows, chosen, outside)
        witness = next((x for x in outside if len(incidence[x]) > 2), None)
        if witness is not None:
            rejected["outside_triple"].append([number, witness])
            continue
        witness = next((h for h in range(9) if len(graph[h]) > 2), None)
        if witness is not None:
            rejected["head_degree_above_two"].append([number, witness])
            continue
        witness = next((min(part) for part in components(graph)
                        if len(part) < 9 and all(len(graph[h]) == 2 for h in part)), None)
        if witness is not None:
            rejected["proper_cycle"].append([number, witness])
            continue
        orders, paths = compatible_orders(graph)
        survivors.append({"product_index": number, "selected_row_by_head": list(chosen),
                          "head_graph_edges": [[a, b] for a in range(9) for b in sorted(graph[a]) if a < b],
                          "path_components": paths, "compatible_head_orders": [list(order) for order in orders]})
    assert number + 1 == 25920
    assert [len(rejected[key]) for key in rejected] == [25663, 251, 0]
    assert len(survivors) == 6
    assert [len(record["compatible_head_orders"]) for record in survivors] == [8, 8, 8, 4, 4, 4]
    return {"head_classes_original_row_indices": classes, "choices_checked": number + 1,
            "rejection_witness_format": "[lexicographic product index, local outside column or head index]",
            "rejection_witnesses": rejected, "survivors": survivors}


def partial_graph(rows, ownership):
    assert set(ownership).issubset(range(29))
    assert set(ownership.values()).issubset(range(48))
    assert len(set(ownership.values())) == len(ownership)
    return [rows[ownership[u]].copy() if u in ownership else set() for u in range(29)]


def directed_girth(graph):
    best = None
    for source in range(len(graph)):
        distance = {source: 0}
        todo = deque([source])
        while todo:
            u = todo.popleft()
            for v in graph[u]:
                if v == source:
                    length = distance[u] + 1
                    best = length if best is None else min(best, length)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    todo.append(v)
    return best


def safe_domains(rows, ownership):
    graph = partial_graph(rows, ownership)
    incoming = [set() for _ in range(29)]
    for u, neighbors in enumerate(graph):
        for v in neighbors:
            incoming[v].add(u)
    unused = sorted(set(range(48)) - set(ownership.values()))
    domains, excluded = {}, {}
    for owner in sorted(set(range(29)) - set(ownership)):
        paths = {owner: [owner]}
        todo = deque([owner])
        while todo:
            v = todo.popleft()
            if len(paths[v]) - 1 == 7:
                continue
            for u in sorted(incoming[v]):
                if u not in paths:
                    paths[u] = [u] + paths[v]
                    todo.append(u)
        domains[owner] = []
        for row in unused:
            intersection = rows[row] & paths.keys()
            if intersection:
                excluded[owner, row] = paths[min(intersection)]
            else:
                domains[owner].append(row)
    return domains, excluded


def path_witness(rows, ownership, owner, row, path):
    graph = partial_graph(rows, ownership)
    assert owner not in ownership and row not in ownership.values()
    assert path[0] in rows[row] and path[-1] == owner
    assert len(path) == len(set(path)) and len(path) - 1 <= 7
    assert all(v in graph[u] for u, v in zip(path, path[1:]))
    return {"owner": owner, "row": row, "return_path": path}


def certify_case(rows, transversal, chosen, order, forced_owner, empty_owner):
    ownership = {transversal[order[j]]: chosen[order[(j + 1) % 9]] for j in range(9)}
    initial = dict(ownership)
    assert directed_girth(partial_graph(rows, ownership)) == 9
    domains, excluded = safe_domains(rows, ownership)
    assert len(domains[forced_owner]) == 1
    row = domains[forced_owner][0]
    assert row in (16, 28)
    alternatives = sorted(set(range(48)) - set(ownership.values()) - {row})
    assert len(alternatives) == 38
    forced = {"owner": forced_owner, "row": row,
              "excluded_alternatives": [path_witness(rows, ownership, forced_owner, other,
                                                     excluded[forced_owner, other]) for other in alternatives]}
    ownership[forced_owner] = row
    assert directed_girth(partial_graph(rows, ownership)) == 9
    final_domains, final_excluded = safe_domains(rows, ownership)
    assert final_domains[empty_owner] == []
    unused = sorted(set(range(48)) - set(ownership.values()))
    assert len(unused) == 38
    witnesses = [path_witness(rows, ownership, empty_owner, other, final_excluded[empty_owner, other])
                 for other in unused]
    return {"head_order": list(order), "initial_ownership": initial,
            "initial_domains": domains, "forced_step": forced,
            "terminal_ownership": ownership, "empty_owner": empty_owner,
            "forbidden_empty_owner_rows": witnesses,
            "terminal_reason": "empty_domain"}


def report():
    started = time.perf_counter()
    source = HERE / "support_ownership_structure_result.json"
    original = HERE / "direction_constructive_result.json"
    data = json.loads(source.read_text())
    assert sha256(original.read_bytes()).hexdigest() == data["input_sha256"]
    rows = [set(row) for row in data["projected_rows_local_columns"]]
    transversal = data["transversal_local_columns"]
    support = data["positive_column_map"]
    raw_rows = json.loads(original.read_text())["main_diagnostic"][0]["set_system"]
    lookup = {v: i for i, v in enumerate(support)}
    assert rows == [{lookup[v] for v in row if v in lookup} for row in raw_rows]
    assert len(rows) == 48 and len(support) == 29 and len(set(transversal)) == 9
    assert all(row & set(transversal) for row in rows)
    screen = screen_choices(rows, transversal)
    cases = []
    forced_owner, empty_owner = support.index(0), support.index(7)
    for index, survivor in enumerate(screen["survivors"]):
        for order in survivor["compatible_head_orders"]:
            case = certify_case(rows, transversal, survivor["selected_row_by_head"], order,
                                forced_owner, empty_owner)
            case["survivor_index"] = index
            cases.append(case)
    assert len(cases) == 36
    assert Counter(case["forced_step"]["row"] for case in cases) == Counter({16: 18, 28: 18})
    return {"schema_version": 1, "source_sha256": {
                name: sha256((HERE / name).read_bytes()).hexdigest()
                for name in ["critical_cycle_obstruction.py", "critical_cycle_obstruction.md",
                             source.name, original.name]},
            "positive_column_map": support, "transversal_local_columns": transversal,
            "transversal_original_columns": [support[v] for v in transversal],
            "projected_rows_local_columns": [sorted(row) for row in rows],
            "choice_screen": screen, "cases": cases,
            "cycle_cases_checked": len(cases),
            "forced_original_owner": support[forced_owner],
            "empty_original_owner": support[empty_owner],
            "forced_row_distribution": dict(Counter(case["forced_step"]["row"] for case in cases)),
            "terminal_reason_distribution": dict(Counter(case["terminal_reason"] for case in cases)),
            "return_path_certificates": sum(len(case["forced_step"]["excluded_alternatives"])
                                             + len(case["forbidden_empty_owner_rows"]) for case in cases),
            "conclusion": "No injection of the 29 positive support owners into all48 projected original rows has directed girth at least9.",
            "scope": "All 29 labeled support owners and all 48 projected indexed rows; no tight-row restriction, no fixed cyclic order, and no branching over outside-owner assignments.",
            "elapsed_seconds": time.perf_counter() - started}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = report()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ["cycle_cases_checked", "forced_row_distribution",
                      "terminal_reason_distribution", "return_path_certificates", "elapsed_seconds"]}, indent=2))
