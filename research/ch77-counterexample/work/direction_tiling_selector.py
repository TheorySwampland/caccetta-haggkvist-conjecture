"""One fixed degree-seven selector on the 24-point Z/144Z tiling support.

Preparation and execution are separate, exclusive operations. The independent
review JSON must bind the preparation before the one bounded solver invocation.
No import executes a graph construction, model construction, or solver.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import signal
import subprocess
import time

from pysat.card import CardEnc, EncType
import pysat

from verify import verify_graph_data


HERE = Path(__file__).resolve().parent
STEM = HERE / 'direction_tiling_selector'
PROTOCOL = HERE / 'direction_tiling_protocol.md'
REVIEW = HERE / 'direction_tiling_independent.json'
SOLVER = Path('/opt/homebrew/bin/cadical')
CHECKER = Path('/Users/Reiko/.local/bin/drat-trim')
N, DEGREE = 144, 7
K = (0, 16, 32, 36, 52, 68)
C0 = (0, 2, 12, 14, 24, 26)
C1 = (0, 3, 6, 18, 21, 24)
P = tuple(sorted([4 * c for c in C0] + [a + 4 * c for a in (1, 2, 3) for c in C1]))


def artifact(suffix):
    return Path(str(STEM) + suffix)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, data):
    with Path(path).open('x', encoding='utf-8') as handle:
        json.dump(data, handle, indent=2, sort_keys=True)
        handle.write('\n')


def source_hashes():
    paths = (Path(__file__).resolve(), PROTOCOL, HERE / 'verify.py',
             HERE.parent / 'pyproject.toml', HERE.parent / 'uv.lock')
    return {str(path.relative_to(HERE.parent)): digest(path) for path in paths}


def build():
    """Construct a complete, symmetry-free exactly-seven-label CNF.

    Only inclusion-minimal unary, binary, and ternary semantic clauses are
    retained. A witness word is applied from left to right along its walk.
    Cyclic rotation preserves the existence of a fixed point, so two orders
    suffice for triples of distinct labels, even for noncommuting maps.
    """
    decomposition = {}
    for index, p in enumerate(P):
        for k in K:
            residue = (p + k) % N
            if residue in decomposition:
                raise ValueError('The prescribed factors do not tile uniquely')
            decomposition[residue] = (index, k)
    if len(P) != 24 or set(decomposition) != set(range(N)):
        raise ValueError('The prescribed tiling has incorrect size')
    projection = [tuple(decomposition[(p + t) % N][0] for p in P) for t in range(N)]
    if any(sorted(row) != list(range(24)) for row in projection):
        raise ValueError('A label transition is not a permutation')
    difference = {(a - b) % N for a in K for b in K}
    semantic, obstructions = [], []
    counts = Counter()

    def fixed_walk(word):
        for start in range(24):
            current = start
            walk = [start]
            for label in word:
                current = projection[label][current]
                walk.append(current)
            if current == start:
                return {'word': list(word), 'walk': walk}
        return None

    def forbid(labels, kind, witness):
        semantic.append(tuple(-(t + 1) for t in labels))
        obstructions.append({'labels': list(labels), 'kind': kind, 'witness': witness})
        counts[kind] += 1

    bad_single = set()
    for t in range(N):
        counts['single_considered'] += 1
        for length in (1, 2, 3):
            witness = fixed_walk((t,) * length)
            if witness is not None:
                forbid((t,), f'single_closed_walk_{length}', witness)
                bad_single.add(t)
                break
    good = [t for t in range(N) if t not in bad_single]
    bad_pair = set()
    for t, u in combinations(good, 2):
        counts['pair_considered'] += 1
        if (t - u) % N in difference:
            a, b = next((a, b) for a in K for b in K if (a - b) % N == (t - u) % N)
            forbid((t, u), 'pair_packing_collision', {'tile_elements': [a, b], 'common_translate_element': (t - a) % N})
            bad_pair.add((t, u))
            continue
        for word in ((t, u), (t, t, u), (t, u, u)):
            witness = fixed_walk(word)
            if witness is not None:
                forbid((t, u), f'pair_closed_walk_{len(word)}', witness)
                bad_pair.add((t, u))
                break
    for t, u, v in combinations(good, 3):
        if (t, u) in bad_pair or (t, v) in bad_pair or (u, v) in bad_pair:
            counts['triple_skipped_by_pair'] += 1
            continue
        counts['triple_considered'] += 1
        for word in ((t, u, v), (t, v, u)):
            witness = fixed_walk(word)
            if witness is not None:
                forbid((t, u, v), 'triple_closed_walk_3', witness)
                break
    cardinality = CardEnc.equals(lits=list(range(1, N + 1)), bound=DEGREE,
                                 top_id=N, encoding=EncType.seqcounter)
    clauses = semantic + [tuple(clause) for clause in cardinality.clauses]
    counts.update({'single_forbidden': len(bad_single), 'single_surviving': len(good),
                   'pair_forbidden': len(bad_pair), 'semantic_clauses': len(semantic),
                   'cardinality_clauses': len(cardinality.clauses), 'all_clauses': len(clauses)})
    return {'group_order': N, 'support': list(P), 'tile': list(K),
            'projection': [list(row) for row in projection], 'clauses': clauses,
            'variables': cardinality.nv, 'semantic_clauses': semantic,
            'semantic_counts': dict(sorted(counts.items())), 'obstructions': obstructions,
            'cardinality': {'kind': 'equals', 'bound': DEGREE, 'encoding': 'seqcounter',
                            'label_variables': list(range(1, N + 1))}}


def dimacs_lines(data):
    yield f"p cnf {data['variables']} {len(data['clauses'])}\n"
    for clause in data['clauses']:
        yield ' '.join(map(str, clause)) + ' 0\n'


def uniform_certificate(graph):
    """Exact ordinary covering primal/dual certificates for a regular graph."""
    n, r, adjacency = graph['n'], graph['r'], graph['adjacency']
    indegrees = [0] * n
    for row in adjacency:
        for target in row:
            indegrees[target] += 1
    row_mass = [Fraction(len(row), r) for row in adjacency]
    column_mass = [Fraction(degree, r) for degree in indegrees]
    if row_mass != [Fraction(1)] * n or column_mass != [Fraction(1)] * n:
        raise ValueError('Uniform primal and dual are not exact certificates')
    return {'primal': [str(Fraction(1, r))] * n, 'dual': [str(Fraction(1, r))] * n,
            'primal_row_mass': list(map(str, row_mass)), 'dual_column_mass': list(map(str, column_mass)),
            'primal_value': str(Fraction(n, r)), 'dual_value': str(Fraction(n, r)),
            'ordinary_cover_optimum': str(Fraction(n, r)), 'indegree': indegrees,
            'optimality_certified': True}


def verify_regular(graph):
    verified = verify_graph_data(graph)
    if not verified['valid_graph'] or not verified['outdegree']['exactly_r']:
        raise ValueError('The graph is invalid or lacks the prescribed exact degree')
    if not verified['algorithms_agree'] or not verified['positive_degree_cycle_exists']:
        raise ValueError('The two complete girth checks disagree or find no cycle')
    reachable = []
    for root in range(graph['n']):
        seen, todo = {root}, [root]
        while todo:
            for target in graph['adjacency'][todo.pop()]:
                if target not in seen:
                    seen.add(target)
                    todo.append(target)
        reachable.append(seen)
    remaining, components = set(range(graph['n'])), []
    while remaining:
        root = min(remaining)
        component = sorted(v for v in remaining if v in reachable[root] and root in reachable[v])
        components.append(component)
        remaining.difference_update(component)
    girth = verified['bfs_girth']
    return {'graph': graph, 'verification': verified, 'uniform_cover': uniform_certificate(graph),
            'strongly_connected_components': components,
            'cover_gap': str(Fraction(graph['n'], graph['r']) - (girth - 1)),
            'primitive_integer_slack': graph['n'] - graph['r'] * (girth - 1)}


def decode(data, selected, *, expected_degree=DEGREE):
    selected = sorted(selected)
    if len(selected) != expected_degree or len(set(selected)) != expected_degree or any(type(t) is not int or not 0 <= t < N for t in selected):
        raise ValueError('Selected labels have incorrect cardinality or range')
    translates = [{(t - k) % N for k in K} for t in selected]
    if any(a & b for a, b in combinations(translates, 2)):
        raise ValueError('Selected tile translates collide')
    graph = {'n': 24, 'r': expected_degree, 'support_elements': list(P),
             'selected_labels': selected,
             'adjacency': [sorted(data['projection'][t][p] for t in selected) for p in range(24)]}
    result = verify_regular(graph)
    if result['verification']['bfs_girth'] < 4:
        raise ValueError('Selected support has a forbidden loop, digon, or triangle')
    steps = sorted(set().union(*translates))
    row_counts = [sum((z + b) % N in P for b in steps) for z in range(N)]
    if len(steps) != expected_degree * len(K) or row_counts != [expected_degree] * N:
        raise ValueError('The ambient exact tiling cover certificate fails')
    result['ambient_cover'] = {'order': N, 'degree': len(steps), 'steps': steps,
                               'support_weight': str(Fraction(1, expected_degree)),
                               'row_support_count': row_counts,
                               'primal_value': str(Fraction(24, expected_degree)),
                               'uniform_dual_weight': str(Fraction(1, len(steps))),
                               'dual_value': str(Fraction(N, len(steps))),
                               'optimality_certified': True}
    return result


def prepare():
    reserved = artifact('.prepare.reserved.json')
    cnf_path, prepare_path = artifact('.cnf'), artifact('.prepare.json')
    if any(path.exists() for path in (reserved, cnf_path, prepare_path, artifact('.run.reserved.json'), artifact('.run.json'))):
        raise RuntimeError('A preparation or run artifact exists; no automatic repeat is allowed')
    hashes = source_hashes()
    write_json(reserved, {'operation': 'prepare', 'source_sha256': hashes, 'automatic_restart': False})
    started = time.monotonic()
    data = build()
    control_labels = [p for p in P if p % 4 == 1]
    control = decode(data, control_labels, expected_degree=6)
    if control['verification']['bfs_girth'] != 4 or control['ambient_cover']['steps'] != list(range(1, N, 4)):
        raise ValueError('Fixed six-label calibration differs from the prescribed C4 blowup')
    if any(all((-literal - 1) in control_labels for literal in clause) for clause in data['semantic_clauses']):
        raise ValueError('A semantic clause rejects the fixed positive calibration')
    reference = verify_regular({'n': 24, 'r': 7,
                                'adjacency': [[(v + step) % 24 for step in range(1, 8)] for v in range(24)]})
    if reference['verification']['bfs_girth'] != 4:
        raise ValueError('The fixed same-order, same-degree reference has unexpected girth')
    with cnf_path.open('x', encoding='ascii') as handle:
        handle.writelines(dimacs_lines(data))
    if source_hashes() != hashes:
        raise RuntimeError('A preparation source changed during construction')
    result = {key: data[key] for key in ('group_order', 'support', 'tile', 'projection',
                                        'variables', 'semantic_counts', 'semantic_clauses', 'cardinality')}
    result.update({'schema_version': 1, 'target_solver_calls': 0, 'verified_preparation': False,
                   'source_sha256': hashes, 'pysat_version': pysat.__version__,
                   'dimacs_sha256': digest(cnf_path), 'clause_count': len(data['clauses']),
                   'semantic_clause_count': len(data['semantic_clauses']),
                   'cardinality_clause_count': len(data['clauses']) - len(data['semantic_clauses']),
                   'control': control, 'reference': reference,
                   'seconds': round(time.monotonic() - started, 6), 'automatic_restart': False})
    write_json(prepare_path, result)
    return {'status': 'prepared_for_independent_review', 'seconds': result['seconds'],
            'variables': result['variables'], 'clause_count': result['clause_count'],
            'semantic_counts': result['semantic_counts'], 'preparation_sha256': digest(prepare_path)}


def bounded_process(command, stdout_path, stderr_path, seconds, *, pass_fds=()):
    started = time.monotonic()
    with stdout_path.open('xb') as stdout, stderr_path.open('xb') as stderr:
        process = subprocess.Popen(command, stdout=stdout, stderr=stderr,
                                   start_new_session=True, pass_fds=pass_fds)
        timed_out = False
        try:
            process.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait(timeout=2)
    return {'command': command, 'returncode': process.returncode, 'external_timeout': timed_out,
            'external_seconds_limit': seconds, 'seconds': round(time.monotonic() - started, 6)}


def parse_witness(text, variables):
    values = {}
    for line in text.splitlines():
        if not line.startswith('v '):
            continue
        for token in line.split()[1:]:
            literal = int(token)
            if literal == 0:
                continue
            variable, value = abs(literal), literal > 0
            if not 1 <= variable <= variables or (variable in values and values[variable] != value):
                raise ValueError('Invalid or contradictory witness literal')
            values[variable] = value
    if set(values) != set(range(1, variables + 1)):
        raise ValueError('Incomplete solver witness')
    return values


def run():
    prepare_path, cnf_path = artifact('.prepare.json'), artifact('.cnf')
    suffixes = ('.run.reserved.json', '.run.json', '.drat', '.solver.stdout', '.solver.stderr',
                '.proof.stdout', '.proof.stderr', '.candidate.json', '.acceptance.json')
    if any(artifact(suffix).exists() for suffix in suffixes):
        raise RuntimeError('A run artifact exists; this one-call diagnostic cannot restart')
    preparation = json.loads(prepare_path.read_text())
    review = json.loads(REVIEW.read_text())
    if review.get('verified_preparation') is not True or review.get('preparation_sha256') != digest(prepare_path):
        raise ValueError('The independent review does not certify this preparation')
    if preparation['source_sha256'] != source_hashes() or preparation['dimacs_sha256'] != digest(cnf_path):
        raise ValueError('A reviewed source or formula has changed')
    if preparation.get('target_solver_calls') != 0:
        raise ValueError('Preparation must record zero target solver calls')
    if not SOLVER.is_file() or not CHECKER.is_file():
        raise FileNotFoundError('Both prescribed solver and proof checker are required')
    result = {'schema_version': 1, 'status': 'reserved', 'target_solver_calls': 0,
              'automatic_restart': False, 'counterexample': False, 'exclusion_certified': False,
              'source_sha256': source_hashes(), 'preparation_sha256': digest(prepare_path),
              'independent_review_sha256': digest(REVIEW), 'solver_binary_sha256': digest(SOLVER),
              'proof_checker_binary_sha256': digest(CHECKER), 'artifact_sha256': {cnf_path.name: digest(cnf_path)}}
    write_json(artifact('.run.reserved.json'), result)
    try:
        proof_path = artifact('.drat')
        # Exclusive creation owns the proof inode before the solver starts.
        # Passing the open descriptor avoids asking the solver to overwrite a path.
        with proof_path.open('xb') as proof:
            command = [str(SOLVER), '-q', '-t', '10', str(cnf_path), f'/dev/fd/{proof.fileno()}']
            result['target_solver_calls'] = 1
            result['solver'] = bounded_process(command, artifact('.solver.stdout'), artifact('.solver.stderr'),
                                               12, pass_fds=(proof.fileno(),))
        result['solver']['internal_seconds_limit'] = 10
        result['solver']['proof_artifact'] = proof_path.name
        result['status'] = 'unknown'
        stdout = artifact('.solver.stdout').read_text(errors='replace')
        solver = result['solver']
        status_lines = {line.strip() for line in stdout.splitlines() if line.startswith('s ')}
        if not solver['external_timeout'] and solver['returncode'] == 10 and status_lines == {'s SATISFIABLE'}:
            values = parse_witness(stdout, preparation['variables'])
            # Check every retained clause, including cardinality auxiliaries.
            with cnf_path.open() as handle:
                for line in handle:
                    if line.startswith(('p', 'c')):
                        continue
                    literals = list(map(int, line.split()))
                    if not literals or literals[-1] != 0 or not any(values[abs(lit)] == (lit > 0) for lit in literals[:-1]):
                        raise ValueError('Solver witness fails a retained DIMACS clause')
            accepted = decode(preparation, [t for t in range(N) if values[t + 1]])
            write_json(artifact('.candidate.json'), accepted['graph'])
            write_json(artifact('.acceptance.json'), accepted)
            result.update({'status': 'sat_independently_verified',
                           'selected_labels': accepted['graph']['selected_labels'],
                           'actual_girth': accepted['verification']['bfs_girth'],
                           'ordinary_cover_optimum': accepted['uniform_cover']['ordinary_cover_optimum'],
                           'counterexample': accepted['verification']['is_counterexample']})
        elif not solver['external_timeout'] and solver['returncode'] == 20 and status_lines == {'s UNSATISFIABLE'}:
            command = [str(CHECKER), str(cnf_path), str(proof_path), '-t', '15']
            result['proof_check'] = bounded_process(command, artifact('.proof.stdout'), artifact('.proof.stderr'), 17)
            result['proof_check']['internal_seconds_limit'] = 15
            check_log = artifact('.proof.stdout').read_text(errors='replace') + artifact('.proof.stderr').read_text(errors='replace')
            checked = result['proof_check']
            certified = not checked['external_timeout'] and checked['returncode'] == 0 and 's VERIFIED' in {line.strip() for line in check_log.splitlines()}
            result.update({'status': 'unsat_proof_checked' if certified else 'unsat_proof_not_verified',
                           'exclusion_certified': certified})
        elif not solver['external_timeout'] and solver['returncode'] != 0:
            result.update({'status': 'operational_failure', 'failure': 'Unexpected solver return code or inconsistent status line'})
    except Exception as error:
        result.update({'status': 'operational_failure',
                       'failure': {'type': type(error).__name__, 'message': str(error)}})
    finally:
        for suffix in suffixes:
            path = artifact(suffix)
            if path.is_file() and suffix != '.run.json':
                result['artifact_sha256'][path.name] = digest(path)
        write_json(artifact('.run.json'), result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('prepare', 'run'))
    args = parser.parse_args()
    result = prepare() if args.mode == 'prepare' else run()
    print(json.dumps(result, indent=2, sort_keys=True))
