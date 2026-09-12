"""The frozen majority pair: one ordinary cover and its inherited support.

Run once with Sage; --check uses stored rational certificates and no optimizer.
"""

import argparse
from contextlib import contextmanager
from fractions import Fraction
from hashlib import sha256
import json
from math import lcm
from pathlib import Path
import signal
from time import perf_counter

from direction_fresh import components, induced
from direction_majority_bound import STATES, key
from weighted_verify import check_certificate
import verify
import verify_weighted

HERE = Path(__file__).resolve().parent


def literal(coefficient):
    orders = [sorted(range(64), key=lambda v: key(STATES[v], j, coefficient)) for j in range(4)]
    ranks = [{v: i for i, v in enumerate(order)} for order in orders]
    graph = [[v for v in range(64) if sum(rank[u] < rank[v] for rank in ranks) >= 3]
             for u in range(64)]
    return graph, orders


def facts(graph):
    result = verify.verify_graph_data({'n': len(graph), 'r': min(map(len, graph)), 'adjacency': graph})
    assert result['valid_graph'] and result['algorithms_agree']
    sccs = components(graph)
    sinks = [part for part in sccs if all(v in part for u in part for v in graph[u])]
    return {'adjacency': graph, 'verification': result, 'sccs': sccs, 'sink_sccs': sinks,
            'indegrees': [sum(v in row for row in graph) for v in range(len(graph))]}


def uniform_control(graph):
    assert all(len(row) == 21 for row in graph)
    assert all(sum(v in row for row in graph) == 21 for v in range(64))
    result = {'demand': 1, 'lower_weight': 0, 'optimum': '64/21',
              'primal': ['1/21'] * 64, 'dual': ['1/21'] * 64}
    check_certificate(graph, result)
    return result


def inherited(graph, orders, original_labels, weights):
    assert all(weight > 0 for weight in weights)
    row_masses = [sum(weights[v] for v in row) for row in graph]
    assert min(row_masses) >= 1
    report = facts(graph)
    mass = sum(weights)
    girth = report['verification']['bfs_girth']
    assert girth is not None
    denominator = lcm(*(weight.denominator for weight in weights))
    integers = [int(denominator * weight) for weight in weights]
    n = sum(integers)
    assert n > denominator >= 1
    index = {old: new for new, old in enumerate(original_labels)}
    restricted_orders = [[index[v] for v in order if v in index] for order in orders]
    ranks = [{v: i for i, v in enumerate(order)} for order in restricted_orders]
    assert all(sorted(order) == list(range(len(graph))) for order in restricted_orders)
    assert graph == [[v for v in range(len(graph))
                      if sum(rank[u] < rank[v] for rank in ranks) >= 3]
                     for u in range(len(graph))]
    result = {'original_vertex_labels': original_labels, 'restricted_orders': restricted_orders,
              'graph': report, 'inherited_weights': list(map(str, weights)),
              'row_masses': list(map(str, row_masses)), 'mass': str(mass),
              'ordinary_optimum_of_this_induced_graph_claimed': False,
              'base_rational_gap': str(mass - (girth - 1)),
              'base_integer_slack': n - denominator * (girth - 1),
              'primitive_expansion_specification': {'n': n, 'r': denominator, 'weights': integers},
              'base_mass_and_girth_qualify': mass <= girth - 1}
    if n <= 4096:
        checked = verify_weighted.verify_weighted_data(
            {'adjacency': graph, 'weights': integers, 'r': denominator, 'target_n': n})
        assert checked['valid_construction'] and checked['satisfies_declared_model']
        result['expanded_and_thinned_verification'] = checked
        result['final_counterexample'] = checked['is_counterexample']
    else:
        result['acceptance_deferred'] = 'Explicit expansion exceeds the 4096-vertex memory guard; exact construction specification is retained for separate acceptance.'
    return result


def interpretation(graph, orders, primal):
    weights = list(map(Fraction, primal))
    support = [u for u, x in enumerate(weights) if x]
    selected = inherited(induced(graph, support), orders, support, [weights[u] for u in support])
    result = {'positive_support': selected, 'sink_restriction_used': False}
    if len(selected['graph']['sccs']) > 1:
        sinks = selected['graph']['sink_sccs']
        chosen = min(sinks, key=lambda part: min(support[u] for u in part))
        labels = sorted(support[u] for u in chosen)
        result['sink_restriction_used'] = True
        result['sink_selection_rule'] = 'Smallest original vertex label among sink SCCs.'
        result['selected_sink'] = inherited(induced(graph, labels), orders, labels,
                                           [weights[u] for u in labels])
    return result


def build(saved=None):
    started = perf_counter()
    result = {'status': 'incomplete', 'candidate_cover_problems': 0,
              'individual_ppl_solves': 0, 'candidate_parameters': [16, 7],
              'support_reoptimizations': 0, 'alternate_optima': 0, 'parameter_sweeps': 0,
              'scope': 'Exactly the original pair and one returned candidate optimum, followed by inherited positive support and the prescribed single sink if needed.',
              'limits': {'combined_phase_seconds': 60, 'graph_seconds': 10,
                         'cover_seconds_including_import': 40, 'interpretation_seconds': 10,
                         'explicit_expansion_vertex_memory_guard': 4096},
              'phase_seconds': {}}

    @contextmanager
    def phase(name, seconds):
        beginning = perf_counter()
        old = signal.getsignal(signal.SIGALRM)
        def expired(signum, frame):
            raise TimeoutError('Frozen majority diagnostic time limit reached in ' + name)
        if saved is None:
            signal.signal(signal.SIGALRM, expired)
            remaining = min(seconds, 60 - (beginning - started))
            if remaining <= 0:
                raise TimeoutError('Total diagnostic limit reached before ' + name)
            signal.setitimer(signal.ITIMER_REAL, remaining)
        try:
            yield
        finally:
            if saved is None:
                signal.setitimer(signal.ITIMER_REAL, 0)
                signal.signal(signal.SIGALRM, old)
            result['phase_seconds'][name] = round(perf_counter() - beginning, 6)

    try:
        with phase('graph', 10):
            control, control_orders = literal(16)
            candidate, candidate_orders = literal(7)
            expected_control = [[v for v in range(64) if u != v and next(
                (STATES[v][i] - STATES[u][i]) % 4 for i in range(3)
                if STATES[v][i] != STATES[u][i]) == 1] for u in range(64)]
            assert control == expected_control
            result['control'] = {'orders': control_orders, 'graph': facts(control),
                                 'ordinary_cover': uniform_control(control)}
            result['candidate'] = {'orders': candidate_orders, 'graph': facts(candidate)}
            assert all(result[name]['graph']['verification']['bfs_girth'] == 4
                       for name in ['control', 'candidate'])
            assert min(map(len, candidate)) == 13 and max(map(len, candidate)) == 20
            assert len(candidate[0]) == 18 and sum(map(len, candidate)) == 1032
            assert 32 in candidate[5] and 32 not in control[5]
            assert 32 not in candidate[0] and 0 not in candidate[32]
        if saved is None:
            print(json.dumps({'phase': 'graph_complete', 'candidate_degree_range': [13, 20]}), flush=True)
        with phase('cover', 40):
            if saved is None:
                from fractional_search import covering_certificate
                from sage.all import version
                result['sage_version'] = version()
                result['candidate_cover_problems'] = 1
                result['individual_ppl_solves'] = None  # Unknown until both exact solves return.
                cert = covering_certificate(candidate)
                result['individual_ppl_solves'] = 2
            else:
                cert = saved['candidate']['ordinary_cover']
                result['sage_version'] = saved['sage_version']
                result['candidate_cover_problems'] = saved['candidate_cover_problems']
                result['individual_ppl_solves'] = saved['individual_ppl_solves']
            check_certificate(candidate, cert)
            assert cert['demand'] == 1 and cert['lower_weight'] == 0
            assert Fraction(cert['optimum']) >= Fraction(16, 5)
            result['candidate']['ordinary_cover'] = cert
        if saved is None:
            print(json.dumps({'phase': 'cover_complete', 'tau': cert['optimum']}), flush=True)
        with phase('interpretation', 10):
            for name in ['control', 'candidate']:
                item = result[name]
                item['interpretation'] = interpretation(item['graph']['adjacency'], item['orders'],
                                                        item['ordinary_cover']['primal'])
            selections = [selection for name in ['control', 'candidate']
                          for label, selection in result[name]['interpretation'].items()
                          if label in ['positive_support', 'selected_sink']]
            result['counterexample'] = any(s.get('final_counterexample', False) for s in selections)
            result['status'] = ('acceptance_incomplete' if any('acceptance_deferred' in s for s in selections)
                                else 'complete')
    except Exception as exc:
        result['error'] = str(exc)
        result['error_type'] = type(exc).__name__
        if not isinstance(exc, TimeoutError):
            result['status'] = 'operational_failure'
    dependencies = ['direction_majority.py', 'direction_majority_bound.py', 'direction_fresh.py',
                    'direction_construction_proposal.md', 'verify.py', 'verify_weighted.py',
                    'weighted_verify.py', 'fractional_search.py', 'weighted_probe.py']
    result['source_sha256'] = {name: sha256((HERE / name).read_bytes()).hexdigest() for name in dependencies}
    result['total_seconds'] = round(perf_counter() - started, 6)
    result['total_seconds_scope'] = 'Measured build work before final serialization; the supervisor separately bounds the entire child launch at 60 seconds.'
    if saved is not None:
        result['phase_seconds'] = saved['phase_seconds']
        result['total_seconds'] = saved['total_seconds']
    return json.loads(json.dumps(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--run', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    path = HERE / 'direction_majority.json'
    if args.check:
        saved = json.loads(path.read_text())
        assert saved['status'] == 'complete'
        assert build(saved) == saved
        print(json.dumps({'verified': True, 'new_lp_calls': 0}))
    else:
        with path.open('x') as handle:
            handle.write(json.dumps({'status': 'started', 'automatic_restart': False,
                                     'source_sha256': {'direction_majority.py': sha256(Path(__file__).read_bytes()).hexdigest()}}) + '\n')
        result = build()
        path.write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps({'status': result['status'], 'counterexample': result.get('counterexample'),
                          'candidate_cover_problems': result['candidate_cover_problems'],
                          'phase_seconds': result['phase_seconds'], 'total_seconds': result['total_seconds']}))
