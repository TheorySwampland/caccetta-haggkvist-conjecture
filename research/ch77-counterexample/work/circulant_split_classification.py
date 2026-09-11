"""Exhaustive small-parameter checks for the one-split covering dichotomy."""

from collections import Counter, deque
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from verify import verify_graph_data


def distances(graph, start):
    found = [-1] * len(graph)
    found[start] = 0
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if found[v] < 0:
                found[v] = found[u] + 1
                queue.append(v)
    return found


def seed(k, d, partition):
    n = k * d + 1
    graph = [sorted((u + step) % n for step in range(1, d + 1)) for u in range(n)]
    graph.append(list(range(1, d + 1)))
    for j, u in enumerate(range(n - d + 1, n)):
        if not (partition >> j & 1):
            graph[u] = sorted(n if v == 0 else v for v in graph[u])
    return graph


def check_certificate_and_support(graph, k, d):
    n = k * d + 1
    incoming = set(range(n - d, n))
    full = [c for c in (0, n) if all(c in graph[u] for u in incoming)]
    if full:
        selected = next(c for c in full if (len(full) == 1 or (n - c) not in graph[c]))
        support, denominator = [selected] + list(range(1, n)), d
    else:
        removed = set(range(0, (k - 1) * d + 1, d))
        support, denominator = [u for u in range(n) if u not in removed], d - 1
    positive = set(support)
    assert all(len(positive.intersection(row)) >= denominator for row in graph)
    assert all(sum(v in graph[u] for u in positive) <= denominator for v in range(n + 1))
    for j, u in enumerate(support):
        assert positive.intersection(graph[u]) == {
            support[(j + step) % len(support)] for step in range(1, denominator + 1)}
    value = Fraction(len(support), denominator)
    assert value == k + Fraction(1, denominator)
    return value, support


def check(seconds=15):
    started = time.monotonic()
    records = []
    cases = [(k, d) for d in (2, 3, 4) for k in (2, 3, 4)]
    for k, d in cases:
        for partition in range(2 ** (d - 1) - 1):
            n = k * d + 1
            original = seed(k, d, partition)
            ds = [distances(original, v) for v in range(n + 1)]
            assert all(value >= 0 for row in ds for value in row)
            available = [(u, v) for u in range(n + 1) for v in range(n + 1)
                         if u != v and v not in original[u] and ds[v][u] >= k]
            assert all(u in (0, n) or v in (0, n) for u, v in available)
            histogram = Counter()
            stream = hashlib.sha256()
            for subset in range(1 << len(available)):
                graph = [list(row) for row in original]
                for j, (u, v) in enumerate(available):
                    if subset >> j & 1:
                        graph[u].append(v)
                report = verify_graph_data({'n': n + 1, 'r': d, 'adjacency': graph})
                assert report['algorithms_agree']
                if report['bfs_girth'] >= k + 1:
                    assert report['bfs_girth'] == k + 1 and not report['is_counterexample']
                    optimum, support = check_certificate_and_support(graph, k, d)
                    histogram[str(optimum)] += 1
                    stream.update(json.dumps([subset, str(optimum), support], separators=(',', ':')).encode() + b'\n')
            records.append({'k': k, 'd': d, 'base_order': n, 'partition': partition,
                            'available_arcs': available, 'subsets_checked': 1 << len(available),
                            'admissible_optimum_count': dict(histogram), 'certificate_stream_sha256': stream.hexdigest()})
            if time.monotonic() - started > seconds:
                return {'status': 'time_limit', 'record': records, 'completed_parameter_grid': False,
                        'elapsed_seconds': time.monotonic() - started}
    complete = [[v for v in range(4) if v != u] for u in range(4)]
    report = verify_graph_data({'n': 4, 'r': 3, 'adjacency': complete})
    assert report['algorithms_agree'] and report['bfs_girth'] == 2 and not report['is_counterexample']
    assert all(len(row) == 3 for row in complete)
    assert all(sum(v in row for row in complete) == 3 for v in range(4))
    assert all(set(row) <= set(complete[u]) for u, row in enumerate(seed(1, 2, 0)))
    return {'status': 'pass', 'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'scope': 'All proper normalized partitions and all individually safe arc subsets for k=2,3,4 and d=2,3,4.',
            'completed_parameter_grid': True, 'record': records,
            'total_subsets_checked': sum(row['subsets_checked'] for row in records),
            'total_admissible_certificates': sum(sum(row['admissible_optimum_count'].values()) for row in records),
            'k_one_control': {'graph': complete, 'girth': 2, 'uniform_primal_and_dual': ['1/3'] * 4,
                              'optimum': '4/3', 'predicted_value_if_hypothesis_dropped': '3/2'},
            'counterexample': False, 'elapsed_seconds': time.monotonic() - started}


if __name__ == '__main__':
    result = check()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: value for key, value in result.items() if key not in ('record', 'k_one_control')}, indent=2))
