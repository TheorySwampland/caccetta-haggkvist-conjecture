"""Exact private-edge contraction controls; no target or optimization search."""

from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import time

from verify import verify_graph_data


def determinant(adjacency):
    n = len(adjacency)
    a = [[Fraction(v in adjacency[u]) for v in range(n)] for u in range(n)]
    result = Fraction(1)
    for j in range(n):
        pivot = next((i for i in range(j, n) if a[i][j]), None)
        if pivot is None:
            return Fraction()
        if pivot != j:
            a[j], a[pivot] = a[pivot], a[j]
            result = -result
        value = a[j][j]
        result *= value
        for i in range(j + 1, n):
            ratio = a[i][j] / value
            for k in range(j, n):
                a[i][k] -= ratio * a[j][k]
    return result


def cycles(adjacency):
    found = []
    for start in range(len(adjacency)):
        def visit(path):
            for v in adjacency[path[-1]]:
                if v == start:
                    found.append(path[:])
                elif v > start and v not in path:
                    visit(path + [v])
        visit([start])
    return found


def certificate(adjacency, x, y):
    n = len(adjacency)
    assert len(x) == len(y) == n and all(value > 0 for value in x + y)
    assert all(sum(x[v] for v in row) == 1 for row in adjacency)
    assert all(sum(y[u] for u in range(n) if v in adjacency[u]) == 1 for v in range(n))
    assert sum(x) == sum(y)
    det = determinant(adjacency)
    assert det
    checked = verify_graph_data({'n': n, 'r': min(map(len, adjacency)), 'adjacency': adjacency})
    assert checked['valid_graph'] and checked['algorithms_agree']
    assert not checked['is_counterexample']
    return {'adjacency': adjacency, 'primal': list(map(str, x)), 'dual': list(map(str, y)),
            'tau': str(sum(x)), 'determinant': str(det), 'graph_verification': checked}


def control(adjacency, primal, dual, u, v):
    x, y = list(map(Fraction, primal)), list(map(Fraction, dual))
    before = certificate(adjacency, x, y)
    assert before['graph_verification']['bfs_girth'] >= 3
    assert adjacency[u] == [v]
    assert [i for i, row in enumerate(adjacency) if v in row] == [u]
    assert x[v] == y[u] == 1
    labels = [i for i in range(len(adjacency)) if i != v]
    index = {old: new for new, old in enumerate(labels)}
    reduced = [[index[w] for w in adjacency[v if old == u else old]] for old in labels]
    xx = [x[old] for old in labels]
    yy = [y[v] if old == u else y[old] for old in labels]
    after = certificate(reduced, xx, yy)
    assert Fraction(after['tau']) == Fraction(before['tau']) - 1
    assert abs(Fraction(after['determinant'])) == abs(Fraction(before['determinant']))
    assert after['graph_verification']['bfs_girth'] >= before['graph_verification']['bfs_girth'] - 1
    lifts = []
    for cycle in cycles(reduced):
        old_cycle = [labels[i] for i in cycle]
        lifted = []
        for w in old_cycle:
            lifted.append(w)
            if w == u:
                lifted.append(v)
        assert len(set(lifted)) == len(lifted)
        assert all(lifted[(i + 1) % len(lifted)] in adjacency[w] for i, w in enumerate(lifted))
        lifts.append({'contracted_cycle': cycle, 'lifted_original_cycle': lifted})
    return {'edge': [u, v], 'before': before, 'after': after,
            'surviving_original_labels': labels, 'all_contracted_cycle_lifts': lifts}


def run():
    started = time.monotonic()
    controls = [
        control([[1], [2], [3], [0]], [1] * 4, [1] * 4, 0, 1),
        control([[1, 4], [2, 4], [0, 4], [0, 1, 2], [3]],
                ['1/3', '1/3', '1/3', '1', '2/3'],
                ['1/3', '1/3', '1/3', '2/3', '1'], 4, 3),
    ]
    root = Path(__file__).parent
    names = ['direction_core_contraction.py', 'direction_core_contraction.md', 'verify.py']
    return {'verified': True, 'control': controls, 'solver_calls': 0, 'graph_search_calls': 0,
            'scope': 'Private-edge contraction and global minimum-counterexample reduction; fixed girth need not survive.',
            'source_sha256': {name: sha256((root / name).read_bytes()).hexdigest() for name in names},
            'seconds': round(time.monotonic() - started, 6)}


if __name__ == '__main__':
    result = run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'verified': result['verified'], 'seconds': result['seconds']}))
