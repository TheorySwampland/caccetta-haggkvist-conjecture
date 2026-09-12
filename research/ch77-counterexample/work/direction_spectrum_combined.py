"""Combine disjoint proved exclusions without changing the frozen stage records."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def run():
    names = ['direction_core_search', 'direction_spectrum_gate',
             'direction_spectrum_structure', 'direction_spectrum_unit']
    data = {name: json.loads((HERE / (name + '.json')).read_text()) for name in names}
    for record in data.values():
        for name, digest in record['source_sha256'].items():
            assert sha256((HERE / name).read_bytes()).hexdigest() == digest, name
    spectra = data['direction_core_search']['surviving_spectra']
    gate = data['direction_spectrum_gate']
    structure = data['direction_spectrum_structure']
    unit = data['direction_spectrum_unit']
    universe = set(range(len(spectra)))
    excluded = {
        'transversal_at_most_three': {r['frozen_spectrum_index'] for r in gate['records']
                                      if r['transversal']['minimum'] <= 3},
        'critical_four_transversal': {r['frozen_spectrum_index'] for r in structure['records']},
        'single_unit_coordinate': {r['frozen_spectrum_index'] for r in unit['excluded']},
    }
    assert list(map(len, excluded.values())) == [121, 127, 7]
    assert sum(map(len, excluded.values())) == len(set().union(*excluded.values()))
    assert excluded['critical_four_transversal'] == {
        r['frozen_spectrum_index'] for r in gate['records'] if r['transversal']['minimum'] == 4}
    assert excluded['single_unit_coordinate'] == {
        r['frozen_spectrum_index'] for r in gate['records'] if r['transversal']['minimum'] >= 5
        and r['spectrum']['primitive_high'] == r['spectrum']['denominator']}

    def summary(indices):
        groups = {key: [] for key in ['below_three', 'equal_three', 'benchmark_only']}
        for i in sorted(indices):
            tau = Fraction(spectra[i]['objective'])
            assert tau < Fraction(10, 3)
            groups['below_three' if tau < 3 else 'equal_three' if tau == 3 else 'benchmark_only'].append(i)
        return {'spectrum_count': len(indices),
                'raw_labeled_row_choice_product_sum': sum(spectra[i]['labeled_row_choice_product'] for i in indices),
                'group': {key: {'count': len(values), 'frozen_indices': values,
                                'raw_labeled_row_choice_product_sum': sum(
                                    spectra[i]['labeled_row_choice_product'] for i in values)}
                          for key, values in groups.items()}}

    remaining = universe.copy()
    stages = {'original': summary(remaining)}
    exclusions = {}
    for name, indices in excluded.items():
        assert indices <= remaining
        exclusions[name] = summary(indices)
        remaining -= indices
        stages['after_' + name] = summary(remaining)
    assert remaining == set(structure['remaining_spectrum_indices']) - excluded['single_unit_coordinate']
    assert len(remaining) == 81
    assert [record['spectrum_count'] for record in stages.values()] == [336, 215, 88, 81]
    assert [record['group']['benchmark_only']['count'] for record in stages.values()] == [22, 22, 13, 12]
    final = summary(remaining)
    assert [group['count'] for group in final['group'].values()] == [57, 12, 12]
    assert all(spectra[i]['primitive_high'] < spectra[i]['denominator'] for i in remaining)
    sources = ['direction_spectrum_combined.py'] + [name + '.json' for name in names]
    return {'verified': True,
            'scope': 'Exactly two distinct optimal weights in the minimum-order strict-threshold core branch; girth at least four, order at most ten, tau below 10/3. Other weight branches remain open.',
            'stage': stages, 'disjoint_exclusion': exclusions,
            'remaining_spectrum_indices': sorted(remaining),
            'remaining_transversal_histogram': dict(sorted(Counter(
                gate['records'][i]['transversal']['minimum'] for i in remaining).items())),
            'all_remaining_high_weights_strictly_below_one': True,
            'excluded_spectrum_count': len(universe - remaining),
            'excluded_raw_labeled_row_choice_product_sum': sum(
                spectra[i]['labeled_row_choice_product'] for i in universe - remaining),
            'realizability_claim': False, 'raw_product_is_solver_work_lower_bound': False,
            'target_solver_calls': 0, 'target_graph_enumerations': 0,
            'source_sha256': {name: sha256((HERE / name).read_bytes()).hexdigest() for name in sources}}


if __name__ == '__main__':
    result = run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({name: {'total': value['spectrum_count'],
                             'group_count': {key: item['count'] for key, item in value['group'].items()},
                             'raw_product_sum': value['raw_labeled_row_choice_product_sum']}
                      for name, value in result['stage'].items()}, indent=2))
