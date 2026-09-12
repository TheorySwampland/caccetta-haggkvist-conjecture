"""Exact catalogue correspondence for the single unit-weight core exclusion."""

from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import time

from direction_core_contraction import determinant
from verify import verify_graph_data


def run():
    started = time.monotonic()
    root = Path(__file__).parent
    gate = json.loads((root / 'direction_spectrum_gate.json').read_text())
    catalogue = json.loads((root / 'direction_core_search.json').read_text())
    for data in (gate, catalogue):
        for name, digest in data['source_sha256'].items():
            assert sha256((root / name).read_bytes()).hexdigest() == digest
    rows = []
    for record in gate['records']:
        s = record['spectrum']
        if record['transversal']['minimum'] < 5 or s['primitive_high'] != s['denominator']:
            continue
        index = record['frozen_spectrum_index']
        assert s == catalogue['surviving_spectra'][index]
        assert s['high_multiplicity'] == s['primitive_low'] == 1
        a, d = s['low_multiplicity'], s['denominator']
        assert 1 + Fraction(a, d) == Fraction(s['objective']) < Fraction(10, 3)
        density_failure = 2 * d > a - 1
        if not density_failure:
            assert (a, d) == (9, 4)
        rows.append({'frozen_spectrum_index': index, 'a': a, 'D': d,
                     'tau': s['objective'], 'transversal': record['transversal']['minimum'],
                     'rejection': 'oriented_arc_count' if density_failure else 'triangle_free_tournament_deletion',
                     'raw_labeled_row_choices': s['labeled_row_choice_product']})
    assert [r['frozen_spectrum_index'] for r in rows] == [23, 67, 155, 158, 326, 330, 333]
    interval = [(a, d) for a in range(3, 10) for d in range(1, a)
                if 7 * d > 3 * a and 2 * d <= a - 1]
    assert interval == [(9, 4)]
    assert 9 * 4 == 9 * 8 // 2 and 8 - 1 > 4
    base = [sorted([(u + 1) % 7, (u + 2) % 7]) for u in range(7)]
    graph = [[7]] + [row[:] for row in base[1:]] + [base[0][:]]
    x = [Fraction(1, 2)] * 7 + [Fraction(1)]
    y = [Fraction(1)] + [Fraction(1, 2)] * 7
    assert all(sum(x[v] for v in row) == 1 for row in graph)
    assert all(sum(y[u] for u, row in enumerate(graph) if v in row) == 1 for v in range(8))
    assert sum(x) == sum(y) == Fraction(9, 2)
    assert determinant(graph) == -2
    suppressed = [graph[7]] + graph[1:7]
    assert suppressed == base
    checked = verify_graph_data({'n': 8, 'r': 1, 'adjacency': graph})
    assert checked['valid_graph'] and checked['algorithms_agree'] and checked['bfs_girth'] == 4
    assert not checked['is_counterexample']
    names = ['direction_spectrum_unit.py', 'direction_spectrum_unit.md',
             'direction_spectrum_gate.json', 'direction_core_search.json',
             'direction_core_contraction.py', 'verify.py']
    return {'verified': True, 'scope': 'Exactly one high coordinate of value one in a positive tight invertible girth-four core, order at most ten and tau below 10/3.',
            'excluded': rows, 'remaining_integer_pair': interval,
            'excluded_raw_row_domain_sum': sum(r['raw_labeled_row_choices'] for r in rows),
            'positive_premise_control': {'adjacency': graph, 'primal': list(map(str, x)),
                                         'dual': list(map(str, y)), 'tau': '9/2', 'determinant': -2,
                                         'suppressed_adjacency': suppressed, 'graph_verification': checked,
                                         'meets_strict_benchmark': False},
            'solver_calls': 0, 'target_graph_enumerations': 0,
            'source_sha256': {name: sha256((root / name).read_bytes()).hexdigest() for name in names},
            'seconds': round(time.monotonic() - started, 6)}


if __name__ == '__main__':
    result = run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'verified': result['verified'], 'excluded': len(result['excluded']), 'seconds': result['seconds']}))
