"""Exact accounting of the analytic and proof-checked realization exclusions."""

from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def report():
    names = ['direction_core_search.json', 'direction_spectrum_combined.json',
             'direction_realization_structure.json', 'direction_realization_trace.json']
    source, earlier, structural, trace = [json.loads((HERE / name).read_text()) for name in names]
    for data in (source, earlier, structural, trace):
        for name, digest in data['source_sha256'].items():
            assert sha256((HERE / name).read_bytes()).hexdigest() == digest, name
    assert trace['status'] == 'restricted_unsat_proof_checked' and trace['exclusion_certified']
    assert trace['original_solver_status'] == 'unknown' and trace['new_target_solver_calls'] == 0
    universe = set(earlier['remaining_spectrum_indices'])
    analytic = set(structural['excluded_spectrum_indices'])
    checked = set(trace['frozen_spectrum_indices'])
    assert len(universe) == 81 and len(analytic) == 33 and len(checked) == 43
    assert analytic <= universe and checked <= universe
    assert len(analytic & checked) == 15 and len(checked - analytic) == 28
    spectra = source['surviving_spectra']

    def summary(indices):
        groups = {'below_three': [], 'equal_three': [], 'benchmark_only': []}
        for index in sorted(indices):
            value = Fraction(spectra[index]['objective'])
            key = 'below_three' if value < 3 else 'equal_three' if value == 3 else 'benchmark_only'
            groups[key].append(index)
        return {'count': len(indices), 'frozen_spectrum_indices': sorted(indices),
                'threshold_group': {key: {'count': len(values), 'indices': values}
                                    for key, values in groups.items()},
                'raw_labeled_row_choice_product_sum': sum(
                    spectra[index]['labeled_row_choice_product'] for index in indices)}

    remaining = universe - analytic - checked
    assert len(remaining) == 20
    result = summary(remaining)
    assert result['threshold_group']['benchmark_only']['indices'] == [204, 246, 261]
    bindings = names + ['direction_realization_combined.py']
    return {'verified': True,
            'scope': 'The two-optimal-value branch of a minimum-order core at girth at least four, order at most ten and tau below10/3. Other weight branches and larger orders remain outside this count.',
            'stage': {'previously_remaining': summary(universe),
                      'after_five_transversal': summary(universe - analytic),
                      'after_independently_checked_trace': result},
            'analytic_exclusion': summary(analytic), 'trace_exclusion': summary(checked),
            'overlap': summary(analytic & checked), 'new_trace_exclusion': summary(checked - analytic),
            'original_catalogue_count': 336, 'total_original_spectra_excluded': 316,
            'remaining_spectrum_indices': sorted(remaining),
            'original_81_branch_solver_status': 'unknown',
            'restricted_43_branch_certificate_verified': True,
            'remaining_spectra_are_realized': False, 'automatic_followup': False,
            'source_sha256': {name: sha256((HERE / name).read_bytes()).hexdigest() for name in bindings}}


if __name__ == '__main__':
    result = report()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result['stage']['after_independently_checked_trace'], indent=2))
