"""Exact pattern/fiber controls for the weighted transfer of Razborov's theorem."""

from fractions import Fraction
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import time

from verify import verify_graph_data


PATTERNS = {
    'twisted_circle': [[1, 3], [2], [3], []],
    'in_pendant': [[1, 2], [2], [], [1]],
    'out_pendant': [[1, 2], [2, 3], [], []],
}


def twin_witnesses(pattern):
    result = []
    for u in range(4):
        for v in range(u + 1, 4):
            if v in pattern[u] or u in pattern[v]:
                continue
            for w in range(4):
                if w in (u, v):
                    continue
                if (w in pattern[u]) != (w in pattern[v]):
                    result.append({'pair': [u, v], 'vertex': w, 'direction': 'outgoing'})
                    break
                if (u in pattern[w]) != (v in pattern[w]):
                    result.append({'pair': [u, v], 'vertex': w, 'direction': 'incoming'})
                    break
            else:
                raise AssertionError(('false twins', u, v))
    return result


def expand(graph, sizes):
    parent = [v for v, size in enumerate(sizes) for _ in range(size)]
    adjacency = [[j for j, b in enumerate(parent) if b in graph[a]] for a in parent]
    return adjacency, parent


def embeddings(graph, pattern):
    return [list(p) for p in permutations(range(len(graph)), 4)
            if all((p[v] in graph[p[u]]) == (v in pattern[u])
                   for u in range(4) for v in range(4) if u != v)]


def run():
    started = time.monotonic()
    pattern_record = {}
    for name, pattern in PATTERNS.items():
        assert sum(map(len, pattern)) == 4
        assert all(u not in row and len(row) == len(set(row)) for u, row in enumerate(pattern))
        witnesses = twin_witnesses(pattern)
        graph, parent = expand(pattern, [2, 1, 1, 1])
        copies = embeddings(graph, pattern)
        assert copies
        assert all(len({parent[v] for v in copy}) == 4 for copy in copies)
        pattern_record[name] = {'adjacency': pattern, 'nonadjacent_pair_distinguishers': witnesses,
                                'expanded_adjacency': graph, 'fiber_parent': parent,
                                'all_same_pattern_embeddings': copies}
    sizes = [2, 1, 3, 2]
    graph, parent = expand([[1], [2], [3], [0]], sizes)
    x = [Fraction(1, sizes[v]) for v in parent]
    assert all(sum(x[v] for v in row) == 1 for row in graph)
    assert all(sum(x[u] for u, row in enumerate(graph) if v in row) == 1 for v in range(len(graph)))
    assert sum(x) == 4
    assert all(not embeddings(graph, pattern) for pattern in PATTERNS.values())
    checked = verify_graph_data({'n': len(graph), 'r': min(map(len, graph)), 'adjacency': graph})
    assert checked['valid_graph'] and checked['algorithms_agree'] and checked['bfs_girth'] == 4
    assert not checked['is_counterexample']
    root = Path(__file__).parent
    names = ['direction_pattern_weighted.md', 'direction_pattern_weighted.py',
             'direction_extremal_source.pdf', 'verify.py']
    return {'verified': True, 'scope': 'False-twin-free induced patterns survive independent-fiber expansion; the resulting weighted lower bound is only tau > 3.',
            'pattern': pattern_record,
            'pattern_free_control': {'adjacency': graph, 'fiber_sizes': sizes, 'fiber_parent': parent,
                                     'primal': list(map(str, x)), 'dual': list(map(str, x)), 'tau': '4',
                                     'graph_verification': checked},
            'solver_calls': 0, 'target_graph_search_calls': 0,
            'source_sha256': {name: sha256((root / name).read_bytes()).hexdigest() for name in names},
            'seconds': round(time.monotonic() - started, 6)}


if __name__ == '__main__':
    result = run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'verified': result['verified'], 'seconds': result['seconds']}))
