"""One independent preparation check for the fixed 24-point tiling selector.

Graph obstructions are reconstructed from actual vertex cycles, without
importing the selector or its permutation-product routines. The cardinality
block is reproduced with the audited PySAT equals/seqcounter API; that part is
a reproducibility check, not an independently implemented cardinality encoder.
No SAT solver or graph search is called by this checker.
"""

from __future__ import annotations

from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.card import CardEnc, EncType
import pysat


HERE = Path(__file__).resolve().parent
UNIT = HERE.parent
PREPARATION = HERE / 'direction_tiling_selector.prepare.json'
FORMULA = HERE / 'direction_tiling_selector.cnf'
OUTPUT = HERE / 'direction_tiling_independent.json'


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_dimacs(path):
    """Read all clauses, allowing whitespace wrapping but only one header."""
    header = None
    clauses, pending = [], []
    for raw in path.read_text(encoding='ascii').splitlines():
        line = raw.strip()
        if not line or line.startswith('c'):
            continue
        if line.startswith('p'):
            fields = line.split()
            require(header is None and fields[:2] == ['p', 'cnf'] and len(fields) == 4,
                    'Invalid or repeated DIMACS header')
            header = tuple(map(int, fields[2:]))
            continue
        require(header is not None, 'Clause precedes DIMACS header')
        for literal in map(int, line.split()):
            if literal:
                require(abs(literal) <= header[0], 'DIMACS variable exceeds header')
                pending.append(literal)
            else:
                clauses.append(tuple(pending))
                pending = []
    require(header is not None and not pending, 'Missing header or unterminated clause')
    require(len(clauses) == header[1], 'DIMACS clause count differs from header')
    return header[0], clauses


def floyd_girth(adjacency):
    """Shortest positive closed walk, using Floyd--Warshall with infinite diagonal."""
    size, infinity = len(adjacency), len(adjacency) + 1
    distance = [[infinity] * size for _ in range(size)]
    for source, row in enumerate(adjacency):
        for target in row:
            distance[source][target] = 1
    for middle in range(size):
        for source in range(size):
            left = distance[source][middle]
            if left == infinity:
                continue
            for target in range(size):
                candidate = left + distance[middle][target]
                if candidate < distance[source][target]:
                    distance[source][target] = candidate
    answer = min(distance[vertex][vertex] for vertex in range(size))
    return None if answer == infinity else answer


def check_regular_record(record, adjacency, degree):
    size = len(adjacency)
    graph = record['graph']
    require(graph['n'] == size and graph['r'] == degree, 'Control size or degree differs')
    require([sorted(row) for row in graph['adjacency']] == adjacency,
            'Saved control adjacency differs from independent construction')
    require(all(len(row) == degree and len(set(row)) == degree for row in adjacency),
            'Control does not have the prescribed simple outdegree')
    incoming = [sum(vertex in row for row in adjacency) for vertex in range(size)]
    require(incoming == [degree] * size, 'Control indegrees differ')
    girth = floyd_girth(adjacency)
    require(girth == 4, 'Independent control girth is not four')
    saved = record['verification']
    require(saved['bfs_girth'] == girth == saved['boolean_matrix_girth'],
            'Saved control girth differs from Floyd--Warshall')
    certificate = record['uniform_cover']
    weight, total = Fraction(1, degree), Fraction(size, degree)
    require(list(map(Fraction, certificate['primal'])) == [weight] * size,
            'Saved primal weights differ')
    require(list(map(Fraction, certificate['dual'])) == [weight] * size,
            'Saved dual weights differ')
    require(list(map(Fraction, certificate['primal_row_mass'])) == [Fraction(1)] * size,
            'Saved primal row masses differ')
    require(list(map(Fraction, certificate['dual_column_mass'])) == [Fraction(1)] * size,
            'Saved dual column masses differ')
    require(all(Fraction(certificate[key]) == total for key in
                ('primal_value', 'dual_value', 'ordinary_cover_optimum')),
            'Saved optimal cover value differs')
    return {'n': size, 'degree': degree, 'floyd_girth': girth,
            'ordinary_cover_optimum': str(total), 'uniform_primal_dual_verified': True}


def main():
    require(not OUTPUT.exists(), 'Independent result exists; no automatic repeat is allowed')
    started = perf_counter()
    preparation_hash = digest(PREPARATION)
    preparation = json.loads(PREPARATION.read_text())
    source_hashes = {
        'work/' + name: digest(HERE / name)
        for name in ('direction_tiling_independent.py', 'direction_tiling_selector.py',
                     'direction_tiling_protocol.md', 'direction_tiling_support.md',
                     'direction_vuza144.md')
    }
    for relative, expected in preparation['source_sha256'].items():
        require(digest(UNIT / relative) == expected, 'A preparation source hash differs')
    require(preparation['target_solver_calls'] == 0, 'Preparation contains a target solver call')
    require(digest(FORMULA) == preparation['dimacs_sha256'], 'Prepared formula hash differs')

    # Construct every arc's available colors directly from q-p+K. No selector
    # projection code, product order or stored obstruction witness is reused.
    modulus = 144
    tile = [0, 16, 32, 36, 52, 68]
    support = sorted([4 * c for c in (0, 2, 12, 14, 24, 26)]
                     + [a + 4 * c for a in (1, 2, 3)
                        for c in (0, 3, 6, 18, 21, 24)])
    require(len(support) == len(set(support)) == 24, 'Support size differs')
    representations = {residue: [] for residue in range(modulus)}
    for index, vertex in enumerate(support):
        for element in tile:
            representations[(vertex + element) % modulus].append((index, element))
    require(all(len(value) == 1 for value in representations.values()), 'Factors do not tile exactly')
    labels_for_arc = [[tuple((target - source + element) % modulus for element in tile)
                       for target in support] for source in support]
    projection = [[None] * 24 for _ in range(modulus)]
    for source in range(24):
        seen = set()
        for target in range(24):
            for label in labels_for_arc[source][target]:
                require(label not in seen, 'An arc label has two images at one source')
                seen.add(label)
                projection[label][source] = target
        require(seen == set(range(modulus)), 'A source misses a label image')
    require(all(sorted(row) == list(range(24)) for row in projection),
            'A reconstructed transition is not a permutation')
    require(preparation['group_order'] == modulus and preparation['tile'] == tile
            and preparation['support'] == support and preparation['projection'] == projection,
            'Prepared tiling or projection differs')

    raw = {1: set(), 2: set(), 3: set()}

    def record(labels):
        key = tuple(sorted(set(labels)))
        raw[len(key)].add(key)

    # A loop, a digon and either orientation on three distinct vertices are
    # exactly all simple directed cycles of length at most three. Repeated
    # colors collapse into singleton or pair restrictions automatically.
    for source in range(24):
        for label in labels_for_arc[source][source]:
            record((label,))
    for source, target in combinations(range(24), 2):
        for labels in product(labels_for_arc[source][target], labels_for_arc[target][source]):
            record(labels)
    triangle_color_choices = 0
    for first, second, third in combinations(range(24), 3):
        for middle, last in ((second, third), (third, second)):
            for labels in product(labels_for_arc[first][middle],
                                  labels_for_arc[middle][last],
                                  labels_for_arc[last][first]):
                record(labels)
                triangle_color_choices += 1
        require(perf_counter() - started < 27, 'Independent semantic check exceeded its internal guard')
    translates = [{(label - element) % modulus for element in tile} for label in range(modulus)]
    packing_collision_pairs = 0
    for first, second in combinations(range(modulus), 2):
        if translates[first].intersection(translates[second]):
            record((first, second))
            packing_collision_pairs += 1
    bad_single = {entry[0] for entry in raw[1]}
    bad_pair = {entry for entry in raw[2] if not bad_single.intersection(entry)}
    bad_triple = {entry for entry in raw[3]
                  if not bad_single.intersection(entry)
                  and all(pair not in bad_pair for pair in combinations(entry, 2))}
    independent = raw[1] | bad_pair | bad_triple
    variable_count, clauses = read_dimacs(FORMULA)
    semantic_count = preparation['semantic_counts']['semantic_clauses']
    semantic, cardinality = clauses[:semantic_count], clauses[semantic_count:]
    require(all(1 <= len(clause) <= 3 and all(-modulus <= value < 0 for value in clause)
                and len(set(clause)) == len(clause) for clause in semantic),
            'A semantic clause has invalid shape')
    retained = [tuple(sorted(-value - 1 for value in clause)) for clause in semantic]
    require(len(retained) == len(set(retained)), 'Duplicate retained semantic clause')
    require(set(retained) == independent, 'Vertex-cycle semantic clauses differ from prepared CNF')
    if 'semantic_clauses' in preparation:
        require(preparation['semantic_clauses'] == [list(clause) for clause in semantic],
                'Saved semantic block differs from DIMACS')
    require(semantic_count == len(independent), 'Semantic count differs')
    for key, value in (('single_forbidden', len(bad_single)),
                       ('single_surviving', modulus - len(bad_single)),
                       ('pair_forbidden', len(bad_pair))):
        require(preparation['semantic_counts'][key] == value, 'Semantic component count differs')

    expected_cardinality = CardEnc.equals(lits=list(range(1, modulus + 1)), bound=7,
                                          top_id=modulus, encoding=EncType.seqcounter)
    require(preparation['cardinality'] == {
        'kind': 'equals', 'bound': 7, 'encoding': 'seqcounter',
        'label_variables': list(range(1, modulus + 1))}, 'Cardinality specification differs')
    require(cardinality == [tuple(clause) for clause in expected_cardinality.clauses],
            'Cardinality block differs from audited exact-seven encoding')
    require(variable_count == preparation['variables'] == expected_cardinality.nv,
            'Auxiliary variable range differs')
    require(len(clauses) == preparation['clause_count']
            and len(cardinality) == preparation['semantic_counts']['cardinality_clauses'],
            'Prepared formula component count differs')
    require(preparation['pysat_version'] == pysat.__version__, 'PySAT version differs')

    control_labels = [vertex for vertex in support if vertex % 4 == 1]
    require(len(control_labels) == 6, 'Fixed control label count differs')
    require(not any(set(entry).issubset(control_labels) for entry in independent),
            'Semantic CNF rejects the positive control')
    control_steps = set().union(*(translates[label] for label in control_labels))
    require(len(control_steps) == 36 and control_steps == set(range(1, modulus, 4)),
            'Fixed control translates do not partition residue class one')
    control_adjacency = [[target for target, value in enumerate(support)
                          if (value - source) % modulus in control_steps] for source in support]
    control = check_regular_record(preparation['control'], control_adjacency, 6)
    require(preparation['control']['graph']['selected_labels'] == control_labels,
            'Saved positive-control labels differ')
    row_support_counts = [sum((point - source) % modulus in control_steps for point in support)
                          for source in range(modulus)]
    require(row_support_counts == [6] * modulus, 'Ambient control row masses differ')
    ambient = preparation['control']['ambient_cover']
    require(ambient['order'] == modulus and ambient['degree'] == 36
            and ambient['steps'] == sorted(control_steps)
            and ambient['row_support_count'] == row_support_counts,
            'Saved ambient control differs')
    require(Fraction(ambient['support_weight']) == Fraction(1, 6)
            and Fraction(ambient['uniform_dual_weight']) == Fraction(1, 36)
            and Fraction(ambient['primal_value']) == Fraction(ambient['dual_value']) == 4,
            'Saved ambient exact primal-dual certificate differs')
    reference_adjacency = [sorted((source + step) % 24 for step in range(1, 8))
                           for source in range(24)]
    reference = check_regular_record(preparation['reference'], reference_adjacency, 7)

    require(digest(PREPARATION) == preparation_hash, 'Preparation changed during independent check')
    require(all(digest(UNIT / relative) == expected for relative, expected in source_hashes.items()),
            'A checker source changed during its execution')
    result = {
        'schema_version': 1, 'verified_preparation': True,
        'preparation_sha256': preparation_hash, 'dimacs_sha256': digest(FORMULA),
        'source_sha256': source_hashes, 'target_solver_calls': 0,
        'automatic_restart': False, 'tiling_representations': modulus,
        'verified_permutations': modulus, 'triangle_color_choices': triangle_color_choices,
        'packing_collision_pairs': packing_collision_pairs,
        'raw_obstruction_count_by_size': {str(size): len(entries) for size, entries in raw.items()},
        'minimal_obstruction_count_by_size': {
            '1': len(bad_single), '2': len(bad_pair), '3': len(bad_triple)},
        'semantic_clause_count': len(independent), 'cardinality_clause_count': len(cardinality),
        'variable_count': variable_count,
        'semantic_method': 'Available labels q-p+K on every actual vertex loop, digon and oriented triangle; inclusion minimization after all repeated-color cases',
        'cardinality_method': 'Reproduce the source-reviewed PySAT CardEnc.equals bound 7 seqcounter block with primary variables 1..144 and top_id 144; this block check shares the library',
        'pysat_version': pysat.__version__, 'control': control, 'reference': reference,
        'seconds': round(perf_counter() - started, 6),
    }
    with OUTPUT.open('x', encoding='utf-8') as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write('\n')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
