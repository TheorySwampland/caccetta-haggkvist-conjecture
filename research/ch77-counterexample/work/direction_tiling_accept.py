"""Accept the optional SAT tiling graph with ``uv run python work/direction_tiling_accept.py --run``.

Pure Python verifies the graph and rational rank before any Sage launch. Only
a singular adjacency triggers one ordinary-cover problem (two exact PPL solves).
The supervisor reserves all output and bounds the whole process group at 45 s.
"""

import argparse
from contextlib import contextmanager
from fractions import Fraction
from hashlib import sha256
import json
from math import gcd, lcm
import os
from pathlib import Path
import secrets
import signal
import subprocess
import sys
from time import monotonic

import verify
import verify_weighted
from weighted_verify import check_certificate

HERE = Path(__file__).resolve().parent
INPUT = HERE / 'direction_tiling_launch.candidate.json'
LAUNCH_RUN = HERE / 'direction_tiling_launch.run.json'
OUTPUT = HERE / 'direction_tiling_accept.json'
RUN = HERE / 'direction_tiling_accept.run.json'
LOG = HERE / 'direction_tiling_accept.log'
SAGE = '/usr/local/bin/sage'
LIMIT, COVER_LIMIT, INTERPRET_LIMIT, EXPANSION_LIMIT = 45, 40, 10, 4096


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(), object_pairs_hook=verify._unique_object,
                      parse_constant=verify._reject_constant)


def write_json(path, data, mode='w'):
    with path.open(mode) as handle:
        handle.write(json.dumps(data, indent=2, sort_keys=True) + '\n')


def source_hashes():
    names = ['direction_tiling_accept.py', 'direction_tiling_selector.py', 'direction_tiling_launch.py',
             'direction_tiling_protocol.md', 'verify.py', 'verify_weighted.py',
             'weighted_verify.py', 'fractional_search.py', 'weighted_probe.py']
    return {name: digest(HERE / name) for name in names}


def components(graph):
    """SCCs from exact reachability; the accepted base has at most 24 vertices."""
    reach = []
    for source in range(len(graph)):
        seen, pending = {source}, [source]
        while pending:
            for target in graph[pending.pop()]:
                if target not in seen:
                    seen.add(target)
                    pending.append(target)
        reach.append(seen)
    remaining, result = set(range(len(graph))), []
    while remaining:
        source = min(remaining)
        part = sorted(v for v in remaining if v in reach[source] and source in reach[v])
        result.append(part)
        remaining.difference_update(part)
    return result


def graph_facts(graph, degree):
    checked = verify.verify_graph_data({'n': len(graph), 'r': degree, 'adjacency': graph})
    require(checked['algorithms_agree'] and checked['positive_degree_cycle_exists'],
            'Independent girth algorithms disagree or find no positive-degree cycle.')
    parts = components(graph)
    sinks = [part for part in parts if all(v in part for u in part for v in graph[u])]
    return {'adjacency': graph, 'verification': checked, 'sccs': parts, 'sink_sccs': sinks}


def rational_rank(graph):
    n = len(graph)
    matrix = [[Fraction(int(j in graph[i])) for j in range(n)] for i in range(n)]
    pivots, determinant, swaps = [], Fraction(1), 0
    for column in range(n):
        row = next((i for i in range(len(pivots), n) if matrix[i][column]), None)
        if row is None:
            continue
        pivot = len(pivots)
        if row != pivot:
            matrix[row], matrix[pivot] = matrix[pivot], matrix[row]
            swaps += 1
        value = matrix[pivot][column]
        determinant *= value
        matrix[pivot] = [x / value for x in matrix[pivot]]
        for i in range(n):
            if i != pivot and matrix[i][column]:
                factor = matrix[i][column]
                matrix[i] = [x - factor * y for x, y in zip(matrix[i], matrix[pivot])]
        pivots.append(column)
    rank = len(pivots)
    result = {'field': 'Q', 'method': 'Fraction Gauss-Jordan elimination',
              'rank': rank, 'pivot_columns': pivots,
              'determinant': str((-1) ** swaps * determinant if rank == n else 0)}
    if rank < n:
        free = next(j for j in range(n) if j not in pivots)
        vector = [Fraction(int(j == free)) for j in range(n)]
        for i, column in enumerate(pivots):
            vector[column] = -matrix[i][free]
        require(any(vector) and all(sum(vector[j] for j in row) == 0 for row in graph),
                'Rational null-vector verification failed.')
        result['nonzero_null_vector'] = list(map(str, vector))
    return result


def original_graph():
    run, data = read_json(LAUNCH_RUN), read_json(INPUT)
    require(run['status'] == 'sat_independently_verified', 'Launcher has no verified SAT graph.')
    require(run['artifact_sha256'][INPUT.name] == digest(INPUT), 'Candidate bytes changed.')
    for name, expected in run['source_sha256'].items():
        require(digest(HERE.parent / name) == expected, 'Selector source changed: ' + name)
    k = [0, 16, 32, 36, 52, 68]
    c0, c1 = [0, 2, 12, 14, 24, 26], [0, 3, 6, 18, 21, 24]
    support = sorted([4 * c for c in c0] + [a + 4 * c for a in (1, 2, 3) for c in c1])
    require(len({(p + q) % 144 for p in support for q in k}) == 144,
            'The frozen factors do not tile the ambient group.')
    require(type(data['support_elements']) is list and
            all(type(p) is int for p in data['support_elements']) and
            data['support_elements'] == support, 'The graph is not on the frozen support.')
    n, degree, graph = verify.validate_graph_data(data)
    require((n, degree) == (24, 7), 'The graph is not the fixed 24-vertex degree-seven instance.')
    labels = data['selected_labels']
    require(type(labels) is list and len(labels) == 7 and
            all(type(t) is int and 0 <= t < 144 for t in labels) and
            labels == sorted(set(labels)), 'Expected seven distinct sorted labels in Z144.')
    blocks = [{(t - q) % 144 for q in k} for t in labels]
    connection = set().union(*blocks)
    require(len(connection) == 42 and 0 not in connection, 'Packing collision or ambient loop.')
    expected = [[v for v in range(24) if (support[v] - support[u]) % 144 in connection]
                for u in range(24)]
    require([sorted(row) for row in graph] == expected, 'Adjacency disagrees with selected translates.')
    graph = expected
    require(all(len(row) == 7 for row in graph) and
            all(sum(v in row for row in graph) == 7 for v in range(24)),
            'Exact incoming/outgoing degree seven failed.')
    rows = [sum((z + b) % 144 in support for b in connection) for z in range(144)]
    require(rows == [7] * 144, 'An ambient row fails the inherited exact cover.')
    ambient = {'n': 144, 'r': 42, 'connection_set': sorted(connection),
               'primal': ['1/7' if z in support else '0' for z in range(144)],
               'dual': ['1/42'] * 144, 'row_masses': ['1'] * 144,
               'dual_column_masses': ['1'] * 144, 'optimum': '24/7'}
    return graph, support, labels, ambient


def induced(graph, vertices):
    index = {old: new for new, old in enumerate(vertices)}
    return [[index[v] for v in graph[u] if v in index] for u in vertices]


def inherited(graph, vertices, original_labels, all_weights):
    base = induced(graph, vertices)
    weights = [all_weights[u] for u in vertices]
    require(weights and all(x > 0 for x in weights), 'Inherited support is not positive.')
    rows = [sum(weights[v] for v in row) for row in base]
    require(all(x >= 1 for x in rows), 'An inherited outgoing demand is below one.')
    facts = graph_facts(base, 1)
    mass, girth = sum(weights), facts['verification']['bfs_girth']
    denominator = lcm(*(x.denominator for x in weights))
    integers = [int(x * denominator) for x in weights]
    divisor = gcd(denominator, *integers)
    demand, integers = denominator // divisor, [x // divisor for x in integers]
    n = sum(integers)
    require(gcd(demand, *integers) == 1 and Fraction(n, demand) == mass and n > demand,
            'Primitive expansion normalization failed.')
    result = {'original_vertex_indices': vertices,
              'original_vertex_labels': [original_labels[u] for u in vertices],
              'graph': facts, 'inherited_weights': list(map(str, weights)),
              'row_masses': list(map(str, rows)), 'mass': str(mass),
              'induced_ordinary_optimum_claimed': False,
              'base_rational_gap': str(mass - (girth - 1)),
              'base_integer_slack': n - demand * (girth - 1),
              'base_mass_and_girth_qualify': mass <= girth - 1,
              'primitive_expansion_specification': {'adjacency': base, 'weights': integers,
                                                     'r': demand, 'target_n': n},
              'final_counterexample': None, 'acceptance_pending': True}
    if n > EXPANSION_LIMIT:
        result['acceptance_deferred'] = 'Explicit expansion exceeds 4096 vertices; exact specification retained pending full acceptance.'
    return result


def accept_expansion(result):
    if 'acceptance_deferred' in result:
        return
    # Run even when the base gap is positive: deterministic thinning can raise girth.
    checked = verify_weighted.verify_weighted_data(result['primitive_expansion_specification'])
    require(checked['valid_construction'] and checked['satisfies_declared_model'],
            'Expansion/thinning failed independent acceptance.')
    final_girth = checked['graph_verification']['bfs_girth']
    mass = Fraction(result['mass'])
    n = result['primitive_expansion_specification']['target_n']
    demand = result['primitive_expansion_specification']['r']
    result.update({'expanded_and_thinned_verification': checked,
                   'final_rational_gap': str(mass - (final_girth - 1)),
                   'final_integer_slack': n - demand * (final_girth - 1),
                   'final_counterexample': checked['is_counterexample'], 'acceptance_pending': False})


def checkpoint(result):
    print(json.dumps({'tiling_accept_checkpoint': result}, separators=(',', ':')), flush=True)


@contextmanager
def phase(result, name, seconds, deadline):
    started = monotonic()
    remaining = min(seconds, deadline - started)
    if remaining <= 0:
        raise TimeoutError('Global acceptance deadline reached before ' + name)
    previous = signal.getsignal(signal.SIGALRM)
    def expired(signum, frame):
        raise TimeoutError('Acceptance time limit reached in ' + name)
    signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, remaining)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
        result['phase_seconds'][name] = round(monotonic() - started, 6)


def internal_gate():
    token = os.environ.get('CH77_TILING_ACCEPT_TOKEN', '')
    reservation = read_json(RUN)
    require(token and sha256(token.encode()).hexdigest() == reservation['token_sha256'],
            'Internal modes require the reserved supervisor execution.')
    require(source_hashes() == reservation['source_sha256'] and
            digest(INPUT) == reservation['input_sha256'] and
            digest(LAUNCH_RUN) == reservation['launcher_run_sha256'],
            'An acceptance input or source changed after reservation.')


def worker(deadline):
    internal_gate()
    started = monotonic()
    result = {'schema_version': 1, 'status': 'started', 'counterexample': False,
              'candidate_cover_problems': 0, 'individual_ppl_solves': 0,
              'support_reoptimizations': 0, 'alternate_optima': 0, 'phase_seconds': {},
              'input_file': INPUT.name, 'input_sha256': digest(INPUT),
              'launcher_run_sha256': digest(LAUNCH_RUN), 'source_sha256': source_hashes(),
              'limits': {'external_seconds': LIMIT, 'cover_seconds_including_sage_startup': COVER_LIMIT,
                         'interpretation_seconds_within_external_limit': INTERPRET_LIMIT,
                         'explicit_expansion_vertex_guard': EXPANSION_LIMIT}}
    try:
        with phase(result, 'full_graph', LIMIT, deadline):
            graph, labels, selected, ambient = original_graph()
            facts = graph_facts(graph, 7)
            require(facts['verification']['bfs_girth'] >= 4, 'Returned SAT graph has a forbidden short cycle.')
            uniform = {'demand': 1, 'lower_weight': 0, 'optimum': '24/7',
                       'primal': ['1/7'] * 24, 'dual': ['1/7'] * 24}
            require(check_certificate(graph, uniform) == '24/7', 'Uniform certificate failed.')
            result['full_graph'] = {'support_elements': labels, 'selected_labels': selected,
                                    'graph': facts, 'ordinary_cover': uniform, 'ambient_cover': ambient,
                                    'rational_gap': str(Fraction(24, 7) - (facts['verification']['bfs_girth'] - 1)),
                                    'primitive_integer_slack': 24 - 7 * (facts['verification']['bfs_girth'] - 1)}
            result['counterexample'] = facts['verification']['is_counterexample']
            checkpoint(result)  # Preserve actual full-graph acceptance before rank or LP.
            rank = rational_rank(graph)
            result['rational_adjacency'] = rank
            result['uniform_optimum_unique'] = rank['rank'] == 24
        checkpoint(result)
        certificate = uniform
        if rank['rank'] < 24:
            with phase(result, 'cover', COVER_LIMIT, deadline):
                result['candidate_cover_problems'] = 1
                result['individual_ppl_solves'] = None  # Unknown if interrupted between the two solves.
                checkpoint(result)
                command = [SAGE, '-python', str(Path(__file__).resolve()), '--cover']
                result['cover_command'] = command
                completed = subprocess.run(command, input=json.dumps(graph), text=True,
                                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                           timeout=min(COVER_LIMIT, max(0.001, deadline - monotonic())),
                                           check=False)
                result['cover_returncode'] = completed.returncode
                result['cover_stdout'] = completed.stdout
                result['cover_stderr'] = completed.stderr
                require(completed.returncode == 0, 'The sole exact covering process failed.')
                records = [json.loads(line)['tiling_cover'] for line in completed.stdout.splitlines()
                           if line.startswith('{"tiling_cover":')]
                require(len(records) == 1, 'Expected one exact covering certificate.')
                certificate = records[0]['certificate']
                result['sage_version'] = records[0]['sage_version']
                result['individual_ppl_solves'] = 2
                require(certificate['demand'] == 1 and certificate['lower_weight'] == 0,
                        'The covering model changed its original demands.')
                require(check_certificate(graph, certificate) == '24/7', 'Exact cover differs from certified optimum.')
                weights = list(map(Fraction, certificate['primal']))
                require(all(sum(weights[v] for v in row) == 1 for row in graph),
                        'An optimal cover failed an original row equality.')
                result['returned_original_cover'] = certificate
            checkpoint(result)
        with phase(result, 'interpretation', INTERPRET_LIMIT, deadline):
            weights = list(map(Fraction, certificate['primal']))
            vertices = [u for u, weight in enumerate(weights) if weight > 0]
            support = inherited(graph, vertices, labels, weights)
            interpretation = {'positive_support': support, 'sink_restriction_used': False}
            result['interpretation'] = interpretation
            if len(support['graph']['sccs']) > 1:
                chosen = min(support['graph']['sink_sccs'],
                             key=lambda part: min(labels[vertices[u]] for u in part))
                sink = sorted(vertices[u] for u in chosen)
                interpretation.update({'sink_restriction_used': True,
                                       'sink_selection_rule': 'Minimum original group label among sink SCCs.',
                                       'selected_sink': inherited(graph, sink, labels, weights)})
            parts = [value for key, value in interpretation.items() if key in ('positive_support', 'selected_sink')]
            checkpoint(result)  # Preserve both prescribed exact specifications before either expansion.
            for part in parts:
                accept_expansion(part)
                result['counterexample'] |= bool(part['final_counterexample'])
                checkpoint(result)
            result['status'] = 'acceptance_incomplete' if any('acceptance_deferred' in p for p in parts) else 'complete'
    except (TimeoutError, subprocess.TimeoutExpired) as exc:
        result.update({'status': 'acceptance_timeout', 'error': str(exc), 'error_type': type(exc).__name__})
    except Exception as exc:
        result.update({'status': 'operational_failure', 'error': str(exc), 'error_type': type(exc).__name__})
    result['worker_seconds'] = round(monotonic() - started, 6)
    checkpoint(result)


def cover():
    internal_gate()
    graph = json.load(sys.stdin)
    verify.validate_graph_data({'n': 24, 'r': 7, 'adjacency': graph})
    from fractional_search import covering_certificate
    from sage.all import version
    certificate = covering_certificate(graph)  # Exactly one original 24-row problem; two PPL solves.
    print(json.dumps({'tiling_cover': {'certificate': certificate, 'sage_version': version()}}), flush=True)


def supervisor():
    require(INPUT.is_file() and LAUNCH_RUN.is_file(), 'No returned SAT graph is available for acceptance.')
    if any(path.exists() for path in (RUN, OUTPUT, LOG)):
        raise FileExistsError('An acceptance artifact exists; this phase cannot automatically restart.')
    token = secrets.token_hex(24)
    record = {'status': 'reserved', 'automatic_restart': False, 'external_seconds_limit': LIMIT,
              'token_sha256': sha256(token.encode()).hexdigest(), 'source_sha256': source_hashes(),
              'input_sha256': digest(INPUT), 'launcher_run_sha256': digest(LAUNCH_RUN)}
    write_json(RUN, record, 'x')
    write_json(OUTPUT, {'status': 'reserved', 'automatic_restart': False}, 'x')
    environment = os.environ.copy()
    environment.update({'CH77_TILING_ACCEPT_TOKEN': token, 'DOT_SAGE': '/private/tmp/ch77-tiling-accept-sage',
                        'UV_CACHE_DIR': '/private/tmp/ch77-uv-cache', 'PYTHONPYCACHEPREFIX': '/private/tmp/ch77-pycache',
                        'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'})
    started = monotonic()
    command = [sys.executable, str(Path(__file__).resolve()), '--worker', '--deadline', str(started + LIMIT)]
    record.update({'command': command, 'status': 'started'})
    process = None
    try:
        with LOG.open('xb') as log:
            process = subprocess.Popen(command, cwd=HERE.parent, env=environment,
                                       stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            record['process_pid'] = process.pid
            # Keep the reservation bytes stable while internal children read their gate.
            try:
                process.wait(timeout=max(0.001, LIMIT - (monotonic() - started)))
                record['external_timeout'] = False
            except subprocess.TimeoutExpired:
                record['external_timeout'] = True
            finally:
                # Also clean any Sage descendant after a normal worker exit.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
            record['returncode'] = process.returncode
    except Exception as exc:
        record.update({'status': 'launch_or_supervision_failure', 'error': str(exc)})
    result = {'status': 'no_completed_checkpoint', 'counterexample': False}
    if LOG.exists():
        for line in LOG.read_text(errors='replace').splitlines():
            try:
                item = json.loads(line)
            except (ValueError, TypeError):
                continue
            if isinstance(item, dict) and 'tiling_accept_checkpoint' in item:
                result = item['tiling_accept_checkpoint']
        record['log_sha256'] = digest(LOG)
    if record.get('external_timeout'):
        result['status'] = 'external_timeout'
    elif record.get('returncode') != 0:
        result['status'] = 'worker_failure'
    elif result['status'] == 'started':
        result['status'] = 'incomplete'
    result['supervisor_record'] = RUN.name
    write_json(OUTPUT, result)
    record.update({'status': result['status'], 'counterexample': result.get('counterexample', False),
                   'wall_seconds': round(monotonic() - started, 6), 'result_sha256': digest(OUTPUT)})
    write_json(RUN, record)
    print(json.dumps({'status': record['status'], 'counterexample': record['counterexample'],
                      'result': OUTPUT.name, 'wall_seconds': record['wall_seconds']}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--run', action='store_true')
    mode.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    mode.add_argument('--cover', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--deadline', type=float, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.run:
        supervisor()
    elif args.cover:
        cover()
    else:
        require(args.deadline is not None, 'Worker deadline is required.')
        worker(args.deadline)
