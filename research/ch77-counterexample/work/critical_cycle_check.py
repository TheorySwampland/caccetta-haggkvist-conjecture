"""Independent full coverage and forward-path audit of the critical-cycle proof."""

from collections import Counter, deque
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
import argparse
import json
import time

from verify import bfs_shortest_cycle, boolean_matrix_girth


HERE = Path(__file__).resolve().parent


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def forward_domains(rows, owned):
    n = 29
    graph = [rows[owned[u]] if u in owned else set() for u in range(n)]
    reaches = []
    for root in range(n):
        distance, queue = {root: 0}, deque([root])
        while queue:
            u = queue.popleft()
            if distance[u] == 7:
                continue
            for v in graph[u]:
                if v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
        reaches.append(set(distance))
    return {u: [i for i, row in enumerate(rows) if i not in owned.values()
                and all(u not in reaches[v] for v in row)]
            for u in range(n) if u not in owned}


def path_check(rows, owned, owner, row, witness):
    assert witness['owner'] == owner and witness['row'] == row
    path = witness['return_path']
    assert owner not in owned and row not in owned.values()
    assert 1 <= len(path) <= 8 and len(path) == len(set(path))
    assert path[0] in rows[row] and path[-1] == owner
    assert all(u in owned and v in rows[owned[u]] for u, v in zip(path, path[1:]))


def graph_check(rows, owned):
    graph = [sorted(rows[owned[u]]) if u in owned else [] for u in range(29)]
    assert all(u not in row for u, row in enumerate(graph))
    cycle = bfs_shortest_cycle(graph)
    assert cycle is not None and len(cycle) - 1 == 9
    assert boolean_matrix_girth(graph) == 9


def audit():
    started = time.perf_counter()
    artifact = HERE / 'critical_cycle_obstruction_result.json'
    saved = json.loads(artifact.read_text())
    for name, expected in saved['source_sha256'].items():
        assert digest(HERE / name) == expected, name
    raw = json.loads((HERE / 'direction_constructive_result.json').read_text())['main_diagnostic'][0]
    x = list(map(Fraction, raw['fractional_domination']['primal']))
    support = [v for v, weight in enumerate(x) if weight > 0]
    assert len(support) == 29 and support == saved['positive_column_map']
    assert sum(x) == Fraction(1105, 147)
    assert all(sum(x[v] for v in row) >= 1 for row in raw['set_system'])
    label = {v: u for u, v in enumerate(support)}
    rows = [{label[v] for v in row if v in label} for row in raw['set_system']]
    assert len(rows) == 48 and [sorted(row) for row in rows] == saved['projected_rows_local_columns']
    T = [label[v] for v in [10, 12, 17, 20, 21, 38, 44, 45, 47]]
    assert T == saved['transversal_local_columns']
    assert all(row & set(T) for row in rows)
    outside = set(range(29)) - set(T)
    groups = [[i for i, row in enumerate(rows) if row & set(T) == {h}] for h in T]
    screen = saved['choice_screen']
    assert groups == screen['head_classes_original_row_indices']
    masks = [sum(1 << v for v in row & outside) for row in rows]
    rejection = {}
    for reason, records in screen['rejection_witnesses'].items():
        for index, witness in records:
            assert index not in rejection
            rejection[index] = reason, witness
    survivors = {r['product_index']: r for r in screen['survivors']}
    assert len(survivors) == len(screen['survivors']) == 6
    counts, expected_cases = Counter(), set()
    for index, choice in enumerate(product(*groups)):
        counts['choices'] += 1
        assert len(set(choice)) == 9
        multiplicity = {v: sum(v in rows[i] for i in choice) for v in outside}
        edges = {frozenset((a, b)) for a, b in combinations(range(9), 2)
                 if masks[choice[a]] & masks[choice[b]]}
        degree = [sum(v in edge for edge in edges) for v in range(9)]
        if index in rejection:
            reason, witness = rejection[index]
            if reason == 'outside_triple':
                assert multiplicity[witness] >= 3
            elif reason == 'head_degree_above_two':
                assert max(multiplicity.values()) <= 2 and degree[witness] >= 3
            else:
                raise AssertionError('This certificate has no proper-cycle rejection')
            counts[reason] += 1
            assert index not in survivors
            continue
        assert index in survivors and max(multiplicity.values()) <= 2 and max(degree) <= 2
        r = survivors[index]
        assert list(choice) == r['selected_row_by_head']
        assert {frozenset(e) for e in r['head_graph_edges']} == edges
        orders = set()
        # Full directed-order enumeration, independent of path-block compression.
        for tail in permutations(range(1, 9)):
            order = (0,) + tail
            cycle_edges = {frozenset((order[j], order[(j + 1) % 9])) for j in range(9)}
            if edges <= cycle_edges:
                orders.add(order)
        assert orders == set(map(tuple, r['compatible_head_orders']))
        assert len(orders) == len(r['compatible_head_orders'])
        expected_cases.update((tuple(choice), order) for order in orders)
    assert counts == Counter(choices=25920, outside_triple=25663, head_degree_above_two=251)
    assert set(rejection) | set(survivors) == set(range(25920))
    assert len(expected_cases) == len(saved['cases']) == 36
    seen, path_count, forced_rows = set(), 0, Counter()
    for case in saved['cases']:
        r = screen['survivors'][case['survivor_index']]
        choice, order = r['selected_row_by_head'], case['head_order']
        key = tuple(choice), tuple(order)
        assert key in expected_cases and key not in seen
        seen.add(key)
        owned = {T[order[j]]: choice[order[(j + 1) % 9]] for j in range(9)}
        assert owned == {int(k): v for k, v in case['initial_ownership'].items()}
        graph_check(rows, owned)
        domains = forward_domains(rows, owned)
        assert domains == {int(k): v for k, v in case['initial_domains'].items()}
        step = case['forced_step']
        owner, selected = label[0], step['row']
        assert step['owner'] == owner and domains[owner] == [selected] and selected in (16, 28)
        alternatives = set(range(48)) - set(owned.values()) - {selected}
        witnesses = step['excluded_alternatives']
        assert len(witnesses) == 38 and {w['row'] for w in witnesses} == alternatives
        for witness in witnesses:
            path_check(rows, owned, owner, witness['row'], witness)
            path_count += 1
        owned[owner] = selected
        forced_rows[selected] += 1
        assert owned == {int(k): v for k, v in case['terminal_ownership'].items()}
        graph_check(rows, owned)
        assert case['empty_owner'] == label[7] and forward_domains(rows, owned)[label[7]] == []
        witnesses = case['forbidden_empty_owner_rows']
        assert len(witnesses) == 38
        assert {w['row'] for w in witnesses} == set(range(48)) - set(owned.values())
        for witness in witnesses:
            path_check(rows, owned, label[7], witness['row'], witness)
            path_count += 1
        assert case['terminal_reason'] == 'empty_domain'
    assert seen == expected_cases and path_count == saved['return_path_certificates'] == 2736
    assert forced_rows == Counter({16: 18, 28: 18})
    sources = ['critical_cycle_check.py', 'critical_cycle_obstruction.py',
               'critical_cycle_obstruction.md', 'critical_cycle_obstruction_result.json',
               'direction_constructive_result.json', 'support_ownership_structure_result.json', 'verify.py']
    return {'status': 'pass', 'scope': 'All injections on the fixed 29-owner support into all 48 rows have girth at most eight.',
            'choices': 25920, 'triple_rejections': 25663, 'degree_rejections': 251,
            'survivors': 6, 'directed_orders_tested': 6 * 40320, 'cycle_cases': 36,
            'partial_graphs_checked_with_BFS_and_Boolean': 72, 'return_path_certificates': path_count,
            'forced_original_owner': 0, 'empty_original_owner': 7,
            'forced_row_distribution': dict(forced_rows),
            'target_solver_calls': 0, 'outside_assignment_searches': 0,
            'source_sha256': {name: digest(HERE / name) for name in sources},
            'elapsed_seconds': time.perf_counter() - started}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = audit()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
