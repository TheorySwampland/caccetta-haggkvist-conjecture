"""One fixed orbit-count audit of the majority full-row covering obstruction.

No adjacency export, covering optimizer, coefficient scan, or support search.
"""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
STATES = list(product(range(4), repeat=3))
INDEX = {v: i for i, v in enumerate(STATES)}
UPPER = [[5, 15, 0, 0], [5, 10, 1, 0], [5, 10, 1, 3], [5, 11, 0, 3]]
INDEPENDENT_SPLITS = [
    [5, 13, 0, 0], [5, 12, 0, 0], [5, 15, 0, 0], [5, 14, 0, 0],
    [5, 9, 0, 0], [5, 8, 1, 0], [5, 8, 0, 0], [5, 10, 0, 0],
    [5, 10, 0, 1], [5, 9, 0, 1], [5, 8, 1, 3], [5, 8, 0, 2],
    [5, 11, 0, 2], [5, 10, 0, 1], [5, 9, 0, 1], [5, 8, 0, 3],
]


def key(state, order, coefficient):
    a, b, c = [(t - order) % 4 for t in state]
    return coefficient * a + 4 * b + c, a, b, c


def order_record(coefficient):
    orders = [sorted(range(64), key=lambda v: key(STATES[v], j, coefficient))
              for j in range(4)]
    ranks = [{v: rank for rank, v in enumerate(order)} for order in orders]
    for order in orders:
        assert sorted(order) == list(range(64))
    key_identities = 0
    for v in STATES:
        shifted = tuple((t + 1) % 4 for t in v)
        reflected = tuple(3 - t for t in v)
        for j in range(4):
            assert key(shifted, j, coefficient) == key(v, (j - 1) % 4, coefficient)
            original = key(v, (-j) % 4, coefficient)
            assert key(reflected, j, coefficient) == (
                3 * coefficient + 15 - original[0],
                3 - original[1], 3 - original[2], 3 - original[3])
            key_identities += 2
    records = []
    vote_histogram = Counter()
    for b, c in product(range(4), repeat=2):
        u = INDEX[0, b, c]
        split = [0, 0, 0, 0]
        for v, state in enumerate(STATES):
            votes = sum(rank[u] < rank[v] for rank in ranks)
            vote_histogram[votes] += 1
            if votes >= 3:
                split[state[0]] += 1
        if coefficient == 16:
            assert split == [5, 16, 0, 0]
        else:
            assert all(x <= bound for x, bound in zip(split, UPPER[b]))
            assert split == INDEPENDENT_SPLITS[4 * b + c]
        records.append({'source': [0, b, c], 'destination_first_coordinate_count': split,
                        'outdegree': sum(split)})
    degrees = [row['outdegree'] for row in records]
    degree_histogram = {str(d): 4 * count for d, count in sorted(Counter(degrees).items())}
    return {
        'coefficient': coefficient, 'orders_by_vertex_id': orders,
        'source_representatives': records, 'destination_comparisons': 16 * 64,
        'order_votes_per_comparison': 4,
        'shift_and_reflection_key_identities': key_identities,
        'vote_histogram_including_self_comparisons': dict(sorted(vote_histogram.items())),
        'in_and_outdegree_histogram': degree_histogram,
        'minimum_in_and_outdegree': min(degrees), 'maximum_in_and_outdegree': max(degrees),
        'arc_count_from_orbits': 4 * sum(degrees),
    }


def report():
    started = perf_counter()
    proposal = HERE / 'direction_construction_proposal.md'
    assert sha256(proposal.read_bytes()).hexdigest() == (
        'df30b6c6c155d9c1ce1b03982b4b497230e220bdf1d70f8bc08a63a8dcc44c4e')
    control = order_record(16)
    candidate = order_record(7)
    assert control['minimum_in_and_outdegree'] == control['maximum_in_and_outdegree'] == 21
    assert candidate['minimum_in_and_outdegree'] == 13
    assert candidate['maximum_in_and_outdegree'] == 20
    assert candidate['arc_count_from_orbits'] == 1032
    assert control['arc_count_from_orbits'] == 1344
    candidate_lower = Fraction(64, 20)
    control_tau = Fraction(64, 21)
    assert candidate_lower - control_tau == Fraction(16, 105)
    witnesses = []
    for u, v in [((0, 1, 1), (2, 0, 0)), ((0, 0, 0), (2, 0, 0))]:
        differences = [key(v, j, 7)[0] - key(u, j, 7)[0] for j in range(4)]
        votes = sum(key(u, j, 7) < key(v, j, 7) for j in range(4))
        control_votes = sum(key(u, j, 16) < key(v, j, 16) for j in range(4))
        witnesses.append({'source': u, 'destination': v, 'candidate_score_differences': differences,
                          'candidate_votes': votes, 'control_votes': control_votes})
    assert witnesses[0]['candidate_score_differences'] == [9, 1, -19, 9]
    assert witnesses[0]['candidate_votes'] == 3 and witnesses[0]['control_votes'] == 2
    assert witnesses[1]['candidate_votes'] == witnesses[1]['control_votes'] == 2
    # Fixed coordinate cycles certify attainment of the proved girth lower bound.
    for coefficient in (16, 7):
        for c in range(4):
            u, v = (0, 0, c), (0, 0, (c + 1) % 4)
            assert sum(key(u, j, coefficient) < key(v, j, coefficient) for j in range(4)) == 3
    elapsed = round(perf_counter() - started, 6)
    assert elapsed < 5
    names = ['direction_construction_proposal.md', 'direction_majority_bound.md',
             'direction_majority_bound.py']
    return {
        'verified': True,
        'scope': 'One fixed candidate and matched control; orbit neighbor counts corroborate a hand degree proof. No claim about arbitrary induced supports or all majority digraphs.',
        'control': control, 'candidate': candidate,
        'candidate_class_upper_bounds_by_b_minus_a': UPPER,
        'witness': witnesses,
        'cover_certificate': {
            'control_uniform_primal_and_dual_coordinate': '1/21', 'control_exact_tau': str(control_tau),
            'candidate_uniform_dual_coordinate': '1/20', 'candidate_tau_lower_bound': str(candidate_lower),
            'candidate_uniform_feasible_primal_coordinate': '1/13',
            'candidate_tau_upper_bound': str(Fraction(64, 13)),
            'lower_bound_excess_over_control': str(candidate_lower - control_tau),
            'candidate_exact_optimum_claimed': False,
            'all_64_row_demands_retained': True,
        },
        'girth': {'global_vote_count_lower_bound': 4, 'attained_by_fixed_coordinate_cycle': True,
                  'exact_girth_each': 4, 'general_m_orders_m_minus_one_votes_girth_at_least_m': True},
        'decision': {
            'prescribed_full_graph_improvement_possible': False,
            'full_graph_gain_disproved_before_optimizer': True,
            'original_secondary_support_objective_unsettled_by_bound': True,
            'induced_support_optimization_excluded': False,
            'broader_majority_class_excluded': False,
            'alternative_substitution_structures_excluded': False,
            'automatic_parameter_or_order_change': False,
        },
        'computation': {'fixed_graph_parameters': [16, 7], 'family_search': False,
                        'candidate_destination_comparisons': 1024, 'control_destination_comparisons': 1024,
                        'candidate_adjacency_export': False, 'covering_lp_calls': 0,
                        'target_solver_calls': 0, 'support_searches': 0,
                        'independent_table_source': 'Exact_search used direct full-tuple comparisons; root derives votes from sorted order ranks.',
                        'seconds': elapsed, 'seconds_limit': 5},
        'source_sha256': {name: sha256((HERE / name).read_bytes()).hexdigest() for name in names},
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = report()
    if args.check:
        saved = json.loads(Path(__file__).with_suffix('.json').read_text())
        result['computation']['seconds'] = saved['computation']['seconds']
        assert json.loads(json.dumps(result)) == saved
    else:
        with args.output.open('x') as handle:
            handle.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'verified': True, 'candidate_degree_range': [13, 20],
                      'candidate_arcs': 1032, 'candidate_tau_lower_bound': '16/5',
                      'control_exact_tau': '64/21', 'covering_lp_calls': 0,
                      'seconds': result['computation']['seconds']}))
