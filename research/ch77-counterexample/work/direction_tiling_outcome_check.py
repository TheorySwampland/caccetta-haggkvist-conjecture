"""One externally bounded independent check of the saved tiling SAT outcome.

Only the fixed saved graph is interpreted. No solver, LP, model generation,
alternate labels, graph classification or support search is performed.
"""

from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import secrets
import signal
import subprocess
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
OUTPUT = HERE / 'direction_tiling_outcome_check.json'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def load(name):
    return json.loads((HERE / name).read_text())


def bareiss_determinant(matrix):
    """Integer fraction-free elimination, distinct from the acceptance RREF."""
    a = [row[:] for row in matrix]
    size, previous, sign = len(a), 1, 1
    for column in range(size - 1):
        pivot_row = next((row for row in range(column, size) if a[row][column]), None)
        if pivot_row is None:
            return 0
        if pivot_row != column:
            a[column], a[pivot_row] = a[pivot_row], a[column]
            sign = -sign
        pivot = a[column][column]
        for row in range(column + 1, size):
            for target in range(column + 1, size):
                numerator = a[row][target] * pivot - a[row][column] * a[column][target]
                value, remainder = divmod(numerator, previous)
                require(remainder == 0, 'Bareiss division was not exact')
                a[row][target] = value
            a[row][column] = 0
        previous = pivot
    return sign * a[-1][-1]


def floyd_girth(graph):
    size, infinity = len(graph), len(graph) + 1
    distances = [[infinity] * size for _ in graph]
    for source, row in enumerate(graph):
        for target in row:
            distances[source][target] = 1
    for middle in range(size):
        for source in range(size):
            for target in range(size):
                distances[source][target] = min(distances[source][target],
                                                distances[source][middle] + distances[middle][target])
    girth = min(distances[vertex][vertex] for vertex in range(size))
    return None if girth == infinity else girth


def reachability_components(graph):
    size = len(graph)
    reach = [[target == source or target in graph[source] for target in range(size)]
             for source in range(size)]
    for middle in range(size):
        for source in range(size):
            if reach[source][middle]:
                reach[source] = [a or b for a, b in zip(reach[source], reach[middle])]
    remaining, parts = set(range(size)), []
    while remaining:
        source = min(remaining)
        part = sorted(target for target in remaining if reach[source][target] and reach[target][source])
        parts.append(part)
        remaining.difference_update(part)
    return parts


def check():
    started = perf_counter()
    token = os.environ.get('CH77_TILING_OUTCOME_TOKEN', '')
    reservation = load(OUTPUT.name)
    require(token and sha256(token.encode()).hexdigest() == reservation['token_sha256'],
            'Worker requires its one reserved external supervisor')
    require(reservation['source_sha256'] == digest(__file__), 'Outcome checker source changed')
    names = ('direction_tiling_selector.prepare.json', 'direction_tiling_independent.json',
             'direction_tiling_selector.run.json', 'direction_tiling_launch.run.json',
             'direction_tiling_launch.candidate.json', 'direction_tiling_launch.acceptance.json',
             'direction_tiling_accept.json', 'direction_tiling_accept.run.json')
    records = {name: load(name) for name in names}
    input_hashes = {name: digest(HERE / name) for name in names}
    preparation, independent, original, launched, candidate, immediate, accepted, supervisor = [records[name] for name in names]
    checked_bindings = 0
    for name, record in records.items():
        source_base = HERE if name.startswith('direction_tiling_accept.') else HERE.parent
        for relative, expected in record.get('source_sha256', {}).items():
            require(digest(source_base / relative) == expected, 'Source binding differs: ' + relative)
            checked_bindings += 1
        for relative, expected in record.get('artifact_sha256', {}).items():
            require(digest(HERE / relative) == expected, 'Artifact binding differs: ' + relative)
            checked_bindings += 1
    require(preparation['dimacs_sha256'] == digest(HERE / 'direction_tiling_selector.cnf'), 'CNF changed')
    for record in (independent, original, launched):
        require(record['preparation_sha256'] == input_hashes[names[0]], 'Preparation binding differs')
    for record in (original, launched):
        require(record['independent_review_sha256'] == input_hashes[names[1]], 'Independent review binding differs')
        require(record['solver_binary_sha256'] == digest('/opt/homebrew/bin/cadical'), 'Solver binary differs')
        require(record['proof_checker_binary_sha256'] == digest('/Users/Reiko/.local/bin/drat-trim'), 'Checker binary differs')
    require(launched['original_launch_sha256'] == input_hashes[names[2]], 'Original launch binding differs')
    for record in (accepted, supervisor):
        require(record['input_sha256'] == input_hashes[names[4]], 'Acceptance input binding differs')
        require(record['launcher_run_sha256'] == input_hashes[names[3]], 'Acceptance launch binding differs')
    require(supervisor['result_sha256'] == input_hashes[names[6]], 'Acceptance output binding differs')
    require(supervisor['log_sha256'] == digest(HERE / 'direction_tiling_accept.log'), 'Acceptance log binding differs')
    require(original['status'] == 'operational_failure' and original['target_solver_calls'] == 1
            and original['solver']['returncode'] == 1, 'First invocation history differs')
    require((HERE / 'direction_tiling_selector.solver.stdout').read_bytes() == b''
            and (HERE / 'direction_tiling_selector.drat').read_bytes() == b''
            and (HERE / 'direction_tiling_selector.solver.stderr').read_text()
            == "cadical: error: DRAT proof file '/dev/fd/3' not writable\n", 'First failure evidence differs')
    require(launched['status'] == 'sat_independently_verified' and launched['target_solver_calls'] == 1
            and launched['process_invocations_total'] == 2 and launched['solver']['returncode'] == 10
            and not launched['solver']['external_timeout'], 'Corrected SAT invocation history differs')
    require(not launched['exclusion_certified'] and 'proof_check' not in launched,
            'SAT outcome incorrectly claims a checked refutation')

    # Parse the complete DIMACS and the saved model without selector helpers.
    text = (HERE / 'direction_tiling_launch.solver.stdout').read_text()
    require({line.strip() for line in text.splitlines() if line.startswith('s ')} == {'s SATISFIABLE'},
            'Saved SAT status differs')
    values = {}
    for line in text.splitlines():
        if line.startswith('v '):
            for literal in map(int, line.split()[1:]):
                if literal:
                    require(abs(literal) not in values or values[abs(literal)] == (literal > 0),
                            'Saved model contains contradictory literals')
                    values[abs(literal)] = literal > 0
    clauses, pending, header = [], [], None
    for line in (HERE / 'direction_tiling_selector.cnf').read_text().splitlines():
        if line.startswith('c') or not line.strip():
            continue
        if line.startswith('p '):
            require(header is None, 'Repeated CNF header')
            fields = line.split()
            require(fields[:2] == ['p', 'cnf'] and len(fields) == 4, 'Invalid CNF header')
            header = tuple(map(int, fields[2:]))
            continue
        for literal in map(int, line.split()):
            if literal:
                pending.append(literal)
            else:
                clauses.append(pending)
                pending = []
    require(not pending and header == (preparation['variables'], preparation['clause_count']), 'CNF header differs')
    require(len(clauses) == header[1] and set(values) == set(range(1, header[0] + 1)),
            'Incomplete CNF or model')
    require(all(any(values[abs(literal)] == (literal > 0) for literal in clause) for clause in clauses),
            'The saved model falsifies a CNF clause')
    selected = [label for label in range(144) if values[label + 1]]
    require(selected == [10, 21, 23, 70, 82, 93, 95] == candidate['selected_labels'] == launched['selected_labels'],
            'The saved selected labels differ')

    tile = [0, 16, 32, 36, 52, 68]
    support = sorted([4 * c for c in (0, 2, 12, 14, 24, 26)]
                     + [residue + 4 * c for residue in (1, 2, 3)
                        for c in (0, 3, 6, 18, 21, 24)])
    require(len({(p + k) % 144 for p in support for k in tile}) == 144, 'Fixed tiling is not exact')
    blocks = [{(label - element) % 144 for element in tile} for label in selected]
    require(all(not a.intersection(b) for a, b in combinations(blocks, 2)), 'Selected tile translates collide')
    connection = set().union(*blocks)
    require(len(connection) == 42 and 0 not in connection, 'Connection set size or loop condition differs')
    graph = [[target for target, q in enumerate(support) if (q - p) % 144 in connection] for p in support]
    require(candidate['support_elements'] == support and candidate['n'] == 24 and candidate['r'] == 7
            and candidate['adjacency'] == graph, 'Saved graph differs from direct translated-tile arcs')
    require(all(len(row) == 7 and len(set(row)) == 7 and source not in row for source, row in enumerate(graph)),
            'A graph row violates exact simple loopless degree seven')
    require([sum(target in row for row in graph) for target in range(24)] == [7] * 24, 'Indegree differs')
    permutations = {}
    for label in selected:
        permutation = []
        for p in support:
            possible = [target for target, q in enumerate(support) if (p + label - q) % 144 in tile]
            require(len(possible) == 1, 'A selected projection has nonunique image')
            permutation.append(possible[0])
        require(sorted(permutation) == list(range(24)), 'A selected map is not a permutation')
        permutations[label] = permutation
    require([[value for value in sorted(permutations[t][source] for t in selected)] for source in range(24)] == graph,
            'Direct head formula and translated connection graph disagree')
    noncommuting = None
    for first, second in combinations(selected, 2):
        for source in range(24):
            left = permutations[first][permutations[second][source]]
            right = permutations[second][permutations[first][source]]
            if left != right:
                noncommuting = {'first_label': first, 'second_label': second, 'source_index': source,
                                'source_element': support[source], 'first_after_second_index': left,
                                'second_after_first_index': right, 'first_after_second_element': support[left],
                                'second_after_first_element': support[right]}
                break
        if noncommuting is not None:
            break
    girth = floyd_girth(graph)
    parts = reachability_components(graph)
    require(girth == 4 and parts == [list(range(24))], 'Independent girth or strong component differs')
    determinant = bareiss_determinant([[int(target in row) for target in range(24)] for row in graph])
    require(determinant == -123039 and int(accepted['rational_adjacency']['determinant']) == determinant
            and accepted['rational_adjacency']['rank'] == 24 and accepted['uniform_optimum_unique'],
            'Fraction-free determinant or full-rank uniqueness differs')
    cover = accepted['full_graph']['ordinary_cover']
    primal, dual = list(map(Fraction, cover['primal'])), list(map(Fraction, cover['dual']))
    require(primal == dual == [Fraction(1, 7)] * 24 and sum(primal) == sum(dual) == Fraction(24, 7),
            'Exact supported primal/dual vectors differ')
    require(all(sum(primal[target] for target in row) == 1 for row in graph)
            and all(sum(dual[source] for source in range(24) if target in graph[source]) == 1 for target in range(24)),
            'A supported primal or dual constraint fails')
    ambient = accepted['full_graph']['ambient_cover']
    ambient_primal, ambient_dual = list(map(Fraction, ambient['primal'])), list(map(Fraction, ambient['dual']))
    require(ambient['connection_set'] == sorted(connection) and ambient['n'] == 144 and ambient['r'] == 42,
            'Ambient graph specification differs')
    require(ambient_primal == [Fraction(1, 7) if p in support else Fraction(0) for p in range(144)]
            and ambient_dual == [Fraction(1, 42)] * 144, 'Ambient exact vectors differ')
    require(list(map(Fraction, ambient['row_masses'])) == [Fraction(1)] * 144
            and list(map(Fraction, ambient['dual_column_masses'])) == [Fraction(1)] * 144
            and Fraction(ambient['optimum']) == Fraction(cover['optimum']) == Fraction(24, 7),
            'Saved ambient row masses or ordinary optima differ')
    require(all(sum(ambient_primal[(p + step) % 144] for step in connection) == 1 for p in range(144))
            and all(sum(ambient_dual[(p - step) % 144] for step in connection) == 1 for p in range(144))
            and sum(ambient_primal) == sum(ambient_dual) == Fraction(24, 7), 'Ambient primal/dual certificate fails')
    require(accepted['status'] == supervisor['status'] == 'complete' and supervisor['returncode'] == 0
            and not supervisor['external_timeout'], 'Acceptance was not complete')
    require(all(accepted[key] == 0 for key in ('candidate_cover_problems', 'individual_ppl_solves',
                                              'alternate_optima', 'support_reoptimizations')), 'Unexpected LP/support search')
    interpretation = accepted['interpretation']
    positive = interpretation['positive_support']
    require(not interpretation['sink_restriction_used'] and 'selected_sink' not in interpretation,
            'Unexpected sink restriction')
    require(positive['original_vertex_indices'] == list(range(24)) and positive['original_vertex_labels'] == support
            and list(map(Fraction, positive['inherited_weights'])) == primal, 'Positive support differs')
    require(list(map(Fraction, positive['row_masses'])) == [Fraction(1)] * 24
            and Fraction(positive['mass']) == Fraction(24, 7), 'Inherited support masses differ')
    specification = positive['primitive_expansion_specification']
    require(specification == {'adjacency': graph, 'weights': [1] * 24, 'r': 7, 'target_n': 24},
            'Primitive expansion differs from one vertex per positive weight')
    final = positive['expanded_and_thinned_verification']
    require(final['weights'] == final['capped_weights'] == [1] * 24
            and final['weighted_outdegrees'] == final['capped_weighted_outdegrees'] == [7] * 24,
            'Capping or expanded degrees differ')
    expected_final = {'n': 24, 'r': 7, 'adjacency': [row[:7] for row in graph]}
    require(final['graph'] == expected_final and final['expanded_n'] == final['target_n'] == 24
            and final['padding']['added_vertex_count'] == 0, 'Final expansion, thinning or padding differs')
    graph_json = json.dumps(expected_final, indent=2, sort_keys=True) + '\n'
    require(sha256(graph_json.encode()).hexdigest() == final['graph_json_sha256'], 'Final exact graph hash differs')
    adjacency_hash = sha256(json.dumps(graph, separators=(',', ':')).encode()).hexdigest()
    for facts in (accepted['full_graph']['graph'], positive['graph']):
        require(facts['adjacency'] == graph and facts['sccs'] == parts and facts['sink_sccs'] == parts,
                'Saved graph or component facts differ')
    checks = [immediate['verification'], accepted['full_graph']['graph']['verification'], positive['graph']['verification']]
    checks += [final[key] for key in ('base_verification', 'expanded_verification', 'thinned_verification', 'graph_verification')]
    for checked in checks:
        require(checked['bfs_girth'] == checked['boolean_matrix_girth'] == girth
                and checked['canonical_adjacency_sha256'] == adjacency_hash, 'Saved verification differs')
    require(Fraction(positive['final_rational_gap']) == Fraction(positive['base_rational_gap']) == Fraction(3, 7)
            and positive['final_integer_slack'] == positive['base_integer_slack'] == 3
            and not positive['final_counterexample'] and not positive['acceptance_pending']
            and not final['is_counterexample'] and not accepted['counterexample'] and not launched['counterexample'],
            'Final CH interpretation differs')
    require(all(digest(HERE / name) == expected for name, expected in input_hashes.items()), 'A checked input changed')
    return {'status': 'verified', 'verified_outcome': True, 'input_sha256': input_hashes,
            'source_sha256': {Path(__file__).name: digest(__file__)}, 'checked_embedded_bindings': checked_bindings,
            'cnf_clauses_checked': len(clauses), 'complete_sat_assignment_variables': len(values),
            'selected_labels': selected, 'selected_permutations_noncommute': noncommuting is not None,
            'noncommuting_witness': noncommuting,
            'noncommutativity_scope': 'Only the selected edge coloring; no noncirculancy or nontransitivity claim',
            'n': 24, 'degree': 7, 'girth_method': 'Floyd-Warshall with positive closed-walk diagonal',
            'girth': girth, 'strong_components': parts, 'determinant_method': 'Integer Bareiss elimination',
            'determinant': determinant, 'rational_rank': 24, 'uniform_optimum_unique': True,
            'ordinary_cover_optimum': '24/7', 'ambient_cover_optimum': '24/7',
            'positive_support_order': 24, 'final_n': 24, 'final_r': 7, 'final_girth': 4,
            'rational_gap': '3/7', 'primitive_integer_slack': 3, 'counterexample': False,
            'target_solver_calls_by_this_checker': 0, 'lp_calls_by_this_checker': 0,
            'original_and_corrected_process_invocations': 2, 'automatic_restart': False,
            'worker_seconds': round(perf_counter() - started, 6)}


def main():
    token = secrets.token_hex(24)
    reservation = {'status': 'reserved', 'verified_outcome': False, 'external_seconds_limit': 30,
                   'automatic_restart': False, 'source_sha256': digest(__file__),
                   'token_sha256': sha256(token.encode()).hexdigest()}
    with OUTPUT.open('x') as handle:
        json.dump(reservation, handle, indent=2, sort_keys=True)
        handle.write('\n')
    started = perf_counter()
    environment = os.environ.copy()
    environment['CH77_TILING_OUTCOME_TOKEN'] = token
    process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), '--worker'],
                               cwd=HERE.parent, env=environment, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        stdout, stderr = process.communicate(timeout=30)
        if process.returncode == 0:
            result = json.loads(stdout)
        else:
            result = {'status': 'worker_failure', 'verified_outcome': False, 'stdout': stdout, 'stderr': stderr}
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        stdout, stderr = process.communicate()
        result = {'status': 'external_timeout', 'verified_outcome': False, 'stdout': stdout, 'stderr': stderr}
    result.update({'external_seconds_limit': 30, 'returncode': process.returncode,
                   'wall_seconds': round(perf_counter() - started, 6), 'automatic_restart': False})
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, indent=2, sort_keys=True))
    if not result.get('verified_outcome'):
        raise SystemExit(1)


if __name__ == '__main__':
    if sys.argv[1:] == ['--worker']:
        print(json.dumps(check(), sort_keys=True))
    else:
        require(not sys.argv[1:], 'Expected no arguments')
        main()
