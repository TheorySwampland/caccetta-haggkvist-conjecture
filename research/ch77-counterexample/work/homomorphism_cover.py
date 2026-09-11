"""Reconstruct every normalized proper split of one C78 degree-seven vertex."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path

from verify import canonical_adjacency_sha256, verify_graph_data


def check():
    base = [sorted((u + step) % 78 for step in range(1, 8)) for u in range(78)]
    records = []
    dual = [Fraction(1, 14)] + [Fraction(1, 7)] * 77 + [Fraction(1, 14)]
    assert sum(dual) == Fraction(78, 7)
    support = [u for u in range(78) if u not in range(0, 71, 7)]
    exact = [Fraction(1, 6) if u in support else Fraction(0) for u in range(79)]
    assert len(support) == 67 and sum(exact) == Fraction(67, 6)
    for mask in range(1, 64):
        redirected = [72 + j for j in range(6) if mask >> j & 1]
        graph = [list(row) for row in base] + [list(range(1, 8))]
        for u in redirected:
            graph[u] = sorted(78 if v == 0 else v for v in graph[u])
        collapse = list(range(78)) + [0]
        assert set(collapse) == set(range(78))
        assert all(len(row) == 7 for row in graph)
        assert all(collapse[v] in base[collapse[u]] for u, row in enumerate(graph) for v in row)
        loads = [sum(dual[u] for u, row in enumerate(graph) if v in row) for v in range(79)]
        assert all(value <= 1 for value in loads)
        assert loads[0] < 1 and loads[78] < 1
        assert all(loads[v] == 1 for v in range(1, 78))
        assert all(sum(exact[v] for v in row) >= 1 for row in graph)
        assert all(sum(exact[u] for u, row in enumerate(graph) if v in row) <= 1 for v in range(79))
        for j, u in enumerate(support):
            assert set(graph[u]) & set(support) == {support[(j + k) % 67] for k in range(1, 7)}
        checked = verify_graph_data({'n': 79, 'r': 7, 'adjacency': graph})
        assert checked['algorithms_agree'] and checked['bfs_girth'] == 12
        assert not checked['is_counterexample']
        augmented = [list(row) for row in graph]
        augmented[78].append(8)
        assert 8 not in base[0] and 0 in graph[71] and 78 not in graph[71]
        assert all(sum(exact[v] for v in row) >= 1 for row in augmented)
        assert all(sum(exact[u] for u, row in enumerate(augmented) if v in row) <= 1 for v in range(79))
        added_check = verify_graph_data({'n': 79, 'r': 7, 'adjacency': augmented})
        assert added_check['algorithms_agree'] and added_check['bfs_girth'] == 12
        assert not added_check['is_counterexample']
        records.append({'redirected_incoming_tails': redirected,
                        'seed_sha256': canonical_adjacency_sha256(graph),
                        'augmented_sha256': canonical_adjacency_sha256(augmented),
                        'seed_girth': checked['bfs_girth'], 'augmented_girth': added_check['bfs_girth'],
                        'split_dual_column_loads': [str(loads[0]), str(loads[78])],
                        'added_arc': [78, 8]})
    orbit = [(7 * j) % 78 for j in range(78)]
    assert sorted(orbit) == list(range(78)) and orbit[10] == 70 and orbit[11] == 77
    collapsed = [Fraction(0)] * 78
    for j, vertex in enumerate(orbit):
        collapsed[vertex] = Fraction(-5, 7) + (j >= 11)
    assert sum(collapsed) == Fraction(79, 7)
    assert all(sum(collapsed[u] for u, row in enumerate(base) if v in row) == 1 + (v == 0)
               for v in range(78))
    return {'status': 'pass', 'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'proper_normalized_partitions': len(records), 'graphs_verified_by_both_algorithms': 2 * len(records),
            'seed_dual_objective': str(sum(dual)), 'collapsed_balance_vector': list(map(str, collapsed)),
            'exact_seed_optimum': str(sum(exact)), 'exact_primal_and_dual': list(map(str, exact)),
            'exact_single_arc_augmented_optimum': str(sum(exact)),
            'induced_support_cyclic_order': support,
            'record': records, 'counterexample': False}


if __name__ == '__main__':
    result = check()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ('record', 'collapsed_balance_vector', 'exact_primal_and_dual',
                                     'induced_support_cyclic_order')}, indent=2))
