"""Produce or directly check explicit circulant maps for stored LP supports."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


def support_data(item):
    primal = list(map(Fraction, item['fractional_domination']['primal']))
    support = [v for v, value in enumerate(primal) if value > 0]
    values = {primal[v] for v in support}
    return primal, support, values


def recognize(item):
    primal, support, values = support_data(item)
    if len(values) != 1 or next(iter(values)).numerator != 1:
        return None
    degree = next(iter(values)).denominator
    n = len(support)
    if n != 11 * degree + 1:
        return None
    support_set = set(support)
    rows = {u: set(item['adjacency'][u]) & support_set for u in support}
    if not all(len(row) == degree for row in rows.values()):
        return None
    candidates = []
    if degree == 1:
        order = [support[0]]
        for _ in range(n - 1):
            order.append(next(iter(rows[order[-1]])))
        candidates.append(order)
    else:
        near = {u: [v for v in support if v != u and len(rows[u] & rows[v]) == degree - 1]
                for u in support}
        if not all(len(row) == 2 for row in near.values()):
            return None
        for second in near[support[0]]:
            order = [support[0], second]
            for _ in range(n - 2):
                order.append(next(v for v in near[order[-1]] if v != order[-2]))
            candidates.append(order)
    for order in candidates:
        if len(set(order)) == n and all(
                rows[u] == {order[(i + step) % n] for step in range(1, degree + 1)}
                for i, u in enumerate(order)):
            return {'degree': degree, 'support_n': n, 'cycle_position_to_original_vertex': order}
    return None


def generate(source):
    raw = source.read_bytes()
    data = json.loads(raw)
    records = []
    for i, item in enumerate(data['record']):
        primal, support, values = support_data(item)
        mapping = recognize(item)
        records.append({'record': i, 'positive_value': sorted(map(str, values)),
                        'support_n': len(support), 'circulant_map': mapping})
    return {'source_file': str(source), 'source_sha256': sha256(raw).hexdigest(),
            'generator_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
            'record': records, 'matched_count': sum(x['circulant_map'] is not None for x in records),
            'unmatched_record': [x['record'] for x in records if x['circulant_map'] is None],
            'scope': 'Only the particular optimal primal support stored in each source record.'}


def verify_maps(source, result):
    """Check the actual bijections against every original adjacency row.

    This does not call the recognition algorithm or assume overlap uniqueness.
    """
    raw = source.read_bytes()
    assert sha256(raw).hexdigest() == result['source_sha256']
    data = json.loads(raw)
    assert [item['record'] for item in result['record']] == list(range(len(data['record'])))
    matched = 0
    unmatched = []
    for record, item in zip(result['record'], data['record']):
        primal, support, values = support_data(item)
        assert record['positive_value'] == sorted(map(str, values))
        assert record['support_n'] == len(support)
        mapping = record['circulant_map']
        if mapping is None:
            unmatched.append(record['record'])
            continue
        degree, n = mapping['degree'], mapping['support_n']
        order = mapping['cycle_position_to_original_vertex']
        assert type(degree) is int and degree > 0
        assert len(order) == len(set(order)) == n == len(support) == 11 * degree + 1
        assert set(order) == set(support)
        assert values == {Fraction(1, degree)}
        position = {v: i for i, v in enumerate(order)}
        for u in support:
            actual = {position[v] for v in item['adjacency'][u] if v in position}
            expected = {(position[u] + offset) % n for offset in range(1, degree + 1)}
            assert actual == expected
        matched += 1
    assert matched == result['matched_count']
    assert unmatched == result['unmatched_record']
    return {'status': 'pass', 'matched_count': matched, 'unmatched_record': unmatched}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--verify', type=Path)
    args = parser.parse_args()
    if args.verify:
        result = json.loads(args.verify.read_text())
    else:
        result = generate(args.source)
    checked = verify_maps(args.source, result)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(checked, sort_keys=True))


if __name__ == '__main__':
    main()
