"""Independent tiny-case oracle for partial ownership and Hall pruning.

Trial graphs and complete bijections are enumerated directly. This does not
use the searcher's reverse-path construction or augmenting-path matching.
"""

from itertools import combinations, permutations, product
import json
from pathlib import Path
import time

from sat_search import sha256
from verify import bfs_shortest_cycle, boolean_matrix_girth


def girth(graph):
    cycle = bfs_shortest_cycle(graph)
    value = len(cycle) - 1 if cycle is not None else None
    assert boolean_matrix_girth(graph) == value
    return value


def allowed(value, target):
    return value is None or value >= target


def all_partials(n):
    for size in range(n + 1):
        for owners in combinations(range(n), size):
            for selected in permutations(range(n), size):
                partial = [-1] * n
                for owner, row in zip(owners, selected):
                    partial[owner] = row
                yield partial


def direct_domains(rows, partial, target):
    graph = [list(rows[i]) if i >= 0 else [] for i in partial]
    assert allowed(girth(graph), target)
    unused = set(range(len(rows))) - set(partial)
    result = {}
    for owner, row in enumerate(partial):
        if row >= 0:
            continue
        result[owner] = []
        for choice in sorted(unused):
            trial = [neighbors[:] for neighbors in graph]
            trial[owner] = list(rows[choice])
            if allowed(girth(trial), target):
                result[owner].append(choice)
    return result


def all_domain_matchings(domains):
    owners = sorted(domains)
    choices = sorted({row for values in domains.values() for row in values})
    return [dict(zip(owners, selected)) for selected in permutations(choices, len(owners))
            if all(row in domains[owner] for owner, row in zip(owners, selected))]


def audit():
    from partial_owner_search import safe_domains, matching_check, hall_certificate

    started = time.monotonic()
    source = Path(__file__).parent
    counts = {key: 0 for key in ('incidence_systems', 'partial_states', 'valid_target_states',
                                 'safe_domain_pairs', 'matching_failures',
                                 'nonempty_domain_matching_failures',
                                 'matching_passes_without_girth_completion',
                                 'hall_path_certificates_checked')}
    for n, systems in [(3, product([list(c) for size in range(1, 4)
                                    for c in combinations(range(3), size)], repeat=3)),
                       (4, [([1, 3], [0], [0], [2])])]:
        for rows in systems:
            rows = [list(row) for row in rows]
            counts['incidence_systems'] += 1
            full = [(assignment, girth([rows[i] for i in assignment]))
                    for assignment in permutations(range(n))]
            for partial in all_partials(n):
                counts['partial_states'] += 1
                present = girth([rows[i] if i >= 0 else [] for i in partial])
                for target in range(2, n + 2):
                    if not allowed(present, target):
                        continue
                    counts['valid_target_states'] += 1
                    expected = direct_domains(rows, partial, target)
                    actual = safe_domains(rows, partial, target)
                    assert actual == expected, (rows, partial, target, actual, expected)
                    counts['safe_domain_pairs'] += sum(map(len, expected.values()))
                    exact_matchings = all_domain_matchings(expected)
                    matched = matching_check(actual)
                    assert matched['perfect'] == bool(exact_matchings)
                    if matched['perfect']:
                        assert matched['matching'] in exact_matchings
                    else:
                        counts['matching_failures'] += 1
                        counts['nonempty_domain_matching_failures'] += all(expected.values())
                        owners = set(matched['hall_owners'])
                        neighbors = {row for u in owners for row in expected[u]}
                        assert neighbors == set(matched['hall_rows']) and len(neighbors) < len(owners)
                        # The searcher supplies path witnesses; the direct trial
                        # oracle independently established every forbidden pair.
                        certificate = hall_certificate(rows, partial, target, actual, matched)
                        assert certificate['partial_assignment'] == partial
                        assert certificate['target_girth'] == target
                        assert set(certificate['hall_owners']) == owners
                        assert set(certificate['hall_rows']) == neighbors
                        unused = set(range(n)) - set(partial)
                        assert set(certificate['unused_rows']) == unused
                        covered = set()
                        graph = [rows[i] if i >= 0 else [] for i in partial]
                        for item in certificate['forbidden_pair_witnesses']:
                            owner, row, path = item['owner'], item['row'], item['return_path']
                            assert (owner, row) not in covered
                            assert owner in owners and row in unused - neighbors
                            assert path[0] in rows[row] and path[-1] == owner
                            assert len(path) - 1 <= target - 2 and len(set(path)) == len(path)
                            assert all(v in graph[u] for u, v in zip(path, path[1:]))
                            covered.add((owner, row))
                        assert covered == {(u, i) for u in owners for i in unused - neighbors}
                        counts['hall_path_certificates_checked'] += 1
                    completion = any(allowed(value, target)
                                     and all(i < 0 or i == assignment[u]
                                             for u, i in enumerate(partial))
                                     for assignment, value in full)
                    assert not completion or matched['perfect']
                    counts['matching_passes_without_girth_completion'] += matched['perfect'] and not completion
    control_rows = [[1, 3], [0], [0], [2]]
    control_partial = [0, -1, 1, -1]
    expected = direct_domains(control_rows, control_partial, 3)
    assert expected == {1: [3], 3: [3]}
    assert not all_domain_matchings(expected)
    assert girth([control_rows[i] for i in [3, 1, 0, 2]]) == 3
    return {'status': 'pass', 'scope': 'Exhaustive small incidence/partial states and a strict control only; no large-family exclusion.',
            'counts': counts,
            'strict_control': {'rows': control_rows, 'partial': control_partial,
                               'target_girth': 3, 'safe_domains': expected,
                               'complete_valid_ownership': [3, 1, 0, 2]},
            'source_sha256': {name: sha256(source / name) for name in
                              ('partial_owner_check.py', 'partial_owner_search.py', 'verify.py')},
            'elapsed_seconds': round(time.monotonic() - started, 6)}


if __name__ == '__main__':
    result = audit()
    Path(__file__).with_name('partial_owner_check.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'source_sha256'}, indent=2))
