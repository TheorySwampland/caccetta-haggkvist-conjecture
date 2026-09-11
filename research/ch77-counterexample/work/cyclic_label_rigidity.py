"""Reconstruct explicit circulant copies retaining three cyclic short steps."""

import hashlib
import json
from pathlib import Path

from verify import canonical_adjacency_sha256, verify_graph_data


def check():
    records = []
    for n in (77, 78):
        permutation = [(2 * u) % n if n == 77 else (4 * (u // 2) + u % 2) % n
                       for u in range(n)]
        assert sorted(permutation) == list(range(n))
        inverse = [0] * n
        for u, v in enumerate(permutation):
            inverse[v] = u
        graph = [sorted(inverse[(permutation[u] + step) % n] for step in range(1, 8))
                 for u in range(n)]
        baseline = [sorted((u + step) % n for step in range(1, 8)) for u in range(n)]
        assert graph != baseline
        for u in range(n):
            assert {(permutation[v] - permutation[u]) % n for v in graph[u]} == set(range(1, 8))
            assert all((u + step) % n in graph[u] for step in (1, 2, 3))
            assert (u + 4) % n not in graph[u]
        report = verify_graph_data({'n': n, 'r': 7, 'adjacency': graph})
        assert report['algorithms_agree'] and report['bfs_girth'] == (11 if n == 77 else 12)
        assert not report['is_counterexample']
        records.append({'n': n, 'degree': 7, 'permutation_to_standard': permutation,
                        'adjacency': graph, 'adjacency_sha256': canonical_adjacency_sha256(graph),
                        'fixed_steps_present': [1, 2, 3], 'step_four_absent_at_every_row': True,
                        'nonbaseline_but_isomorphic': True, 'verification': report})
    return {'status': 'pass', 'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'record': records}


if __name__ == '__main__':
    result = check()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'controls': len(result['record'])}))
