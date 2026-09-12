"""Independent exact acceptance of one bounded cover-half-suffix discovery archive.

Standard library only. No worker import, solver call, or expanded graph creation.
Root owns the sole invocation after source review and freeze.
Transparent source derivative of the frozen half-integral acceptor; accepted prefix reused by hash.
"""

import argparse
from collections import Counter, deque
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import gcd, isfinite, lcm
from pathlib import Path
import platform
import re
import signal
import sys
import time


HERE = Path(__file__).resolve().parent
N = 10
LIMIT = Fraction(10, 3)
MAX_ROUNDS = 64
MAX_BYTES = 32 * 1024 * 1024
ARCS = [(u, v) for u in range(N) for v in range(N) if u != v]
ARC_VAR = {arc: index + 1 for index, arc in enumerate(ARCS)}
PACKING_OWNERS = 4
PACKING_TRIPLES = [(a, b, v) for a, b in combinations(range(N), 2)
                   for v in range(N) if v not in (a, b)]
PACKING_VAR = {triple: index + 91 for index, triple in enumerate(PACKING_TRIPLES)}
OWNER_PAIRS = list(combinations(range(N), 2))
OWNER_TRIPLES = list(combinations(range(N), 3))
PAIR_VAR = {pair: index + 451 for index, pair in enumerate(OWNER_PAIRS)}
TRIPLE_DESTINATIONS = [(*owners, v) for owners in OWNER_TRIPLES
                       for v in range(N) if v not in owners]
TRIPLE_VAR = {entry: index + 496 for index, entry in enumerate(TRIPLE_DESTINATIONS)}
TRIPLE_ANY_VAR = {owners: index + 1336 for index, owners in enumerate(OWNER_TRIPLES)}
HALF_PATTERNS = [(high, low) for size in range(3)
                 for high in combinations(range(N), size)
                 for low in combinations([u for u in range(N) if u not in high], 7 - 2 * size)]
HALF_MASKS = [(sum(1 << u for u in high), sum(1 << u for u in low))
              for high, low in HALF_PATTERNS]
BASE_VARIABLES = 1455
BASE_CLAUSES = 9370
PREDECESSOR_ACCEPTOR_SHA = "05eb08bca9caf551731aaae4107b27f4c0a3e8f4389560d9d43c9466ad1e5916"
START_ROUND, MAX_NEW_ROUNDS = 54, 10
PREDECESSOR_DIRECTORY = HERE / "direction_cover_half_artifact"
PREDECESSOR_ACCEPTANCE = HERE / "direction_cover_half_accept.json"
PREDECESSOR_ACCEPTANCE_SHA = "65191e73d14440b2fbc2d182030d56c4613dd684dea0be75eb135dfa980d3c93"
PREDECESSOR_TERMINAL_SHA = "e26c42f4c24da4a226d9af00a1d7d05d4c6144e2dfe8a3269038afd582ff05ca"
PREDECESSOR_WORKER_SHA = "4f9ed68429bfd12f95c7b022069245a07101c663b584ba6f08b7f7fdba7b195b"
OLD_COUNTS = {"sat_calls_started": 54, "lp_calls_started": 108,
              "completed_pairs": 54, "cuts_completed": 54}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same(actual, expected, message):
    require(actual == expected, message)


def integer(value, message, minimum=None):
    require(type(value) is int, message)
    if minimum is not None:
        require(value >= minimum, message)
    return value


def rational(value):
    require(type(value) is str and len(value) <= 10000, "rational must be a bounded string")
    result = Fraction(value)
    same(str(result), value, "noncanonical rational")
    return result


def vector(values, size):
    require(type(values) is list and len(values) == size, "rational vector dimension")
    return [rational(value) for value in values]


def duplicate_free(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(), object_pairs_hook=duplicate_free,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def local_file(directory, name):
    require(type(name) is str and name == Path(name).name and name not in {"", ".", ".."},
            "artifact must be a flat local filename")
    path = directory / name
    require(path.is_file() and not path.is_symlink(), "artifact missing or symlinked: " + name)
    return path


def file_binding(directory, record):
    recorded_path = Path(record["path"])
    if recorded_path.is_absolute():
        same(recorded_path.parent.resolve(), directory, "artifact binding outside archive")
    path = local_file(directory, recorded_path.name)
    same(path.stat().st_size, integer(record["bytes"], "binding byte count", 0), "binding size")
    same(digest(path), record["sha256"], "binding hash: " + path.name)
    return path


def adjacency(rows, size, sinkless=True):
    require(type(rows) is list and len(rows) == size, "adjacency dimension")
    for u, row in enumerate(rows):
        require(type(row) is list, "adjacency row type")
        require(all(type(v) is int and 0 <= v < size for v in row), "adjacency vertex")
        same(row, sorted(set(row)), "adjacency row must be sorted and simple")
        require(u not in row, "self-loop")
        require(row or not sinkless, "sink")
    return rows


def bfs_girth(rows):
    answer = None
    for source in range(len(rows)):
        distance = {source: 0}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v in rows[u]:
                if v == source:
                    length = distance[u] + 1
                    answer = length if answer is None else min(answer, length)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return answer


def power_girth(rows):
    size = len(rows)
    edges = [[v in rows[u] for v in range(size)] for u in range(size)]
    power = [row[:] for row in edges]
    for length in range(1, size + 1):
        if any(power[u][u] for u in range(size)):
            return length
        power = [[any(power[u][h] and edges[h][v] for h in range(size))
                  for v in range(size)] for u in range(size)]
    return None


def girth(rows):
    first, second = bfs_girth(rows), power_girth(rows)
    same(first, second, "BFS/Boolean girth disagreement")
    return first


def cycle_check(rows, cycle, expected):
    require(type(cycle) is list and len(cycle) == expected, "shortest cycle vertex count")
    require(len(set(cycle)) == expected and
            all(type(v) is int and 0 <= v < len(rows) for v in cycle), "cycle vertices")
    require(all(cycle[(i + 1) % expected] in rows[u] for i, u in enumerate(cycle)),
            "cycle has missing arc")


def ceil_fraction(value):
    return -(-value.numerator // value.denominator)


def cover_certificate(rows, record):
    x, y = vector(record["primal"], len(rows)), vector(record["dual"], len(rows))
    require(min(x + y) >= 0, "negative primal or dual")
    primal_loads = [sum((x[v] for v in row), Fraction()) for row in rows]
    dual_loads = [sum((y[u] for u, row in enumerate(rows) if v in row), Fraction())
                  for v in range(len(rows))]
    require(min(primal_loads) >= 1 and max(dual_loads) <= 1, "cover LP infeasibility")
    mass = sum(x, Fraction())
    same(sum(y, Fraction()), mass, "primal-dual gap")
    for key in ("primal_objective", "dual_objective"):
        same(rational(record[key]), mass, "LP objective")
    if "optimum" in record:
        same(rational(record["optimum"]), mass, "LP optimum")
    same(vector(record["primal_row_loads"], len(rows)), primal_loads, "primal loads")
    same(vector(record["dual_column_loads"], len(rows)), dual_loads, "dual loads")
    return x, y, mass


def positive_support(rows, x):
    labels = [u for u, value in enumerate(x) if value > 0]
    require(labels, "empty positive support")
    index = {u: i for i, u in enumerate(labels)}
    induced = [[index[v] for v in rows[u] if v in index] for u in labels]
    weights = [x[u] for u in labels]
    adjacency(induced, len(labels))
    require(all(sum((weights[v] for v in row), Fraction()) >= 1 for row in induced),
            "transferred support cover infeasible")
    actual_girth = girth(induced)
    require(actual_girth is not None, "feasible finite support lacks cycle")
    mass = sum(weights, Fraction())
    denominator = lcm(*(value.denominator for value in weights))
    original_multiplicities = [int(denominator * value) for value in weights]
    weight_gcd = gcd(*original_multiplicities)
    multiplicities = [value // weight_gcd for value in original_multiplicities]
    order = sum(multiplicities)
    degree = min(sum(multiplicities[v] for v in row) for row in induced)
    require(all(m > 0 for m in multiplicities) and 1 <= degree < order and
            weight_gcd * degree >= denominator,
            "invalid compact expansion parameter")
    # Positive clone classes preserve actual girth: project any return and lift a shortest cycle.
    ceiling = (order + degree - 1) // degree
    return {"labels": labels, "adjacency": induced, "weights": list(map(str, weights)),
            "mass": str(mass), "girth": actual_girth, "least_denominator": denominator,
            "weight_gcd": weight_gcd,
            "multiplicities": multiplicities, "expanded_order": order,
            "expanded_minimum_outdegree": degree, "expanded_CH_ceiling": ceiling,
            "mass_threshold_counterexample": actual_girth > ceil_fraction(mass),
            "compact_counterexample": actual_girth > ceiling,
            "expanded_graph_materialized": False, "support_cover_optimality_claimed": False}


def conjunction_definition(a, b, v):
    q = PACKING_VAR[a, b, v]
    return [[-q, ARC_VAR[a, v]], [-q, ARC_VAR[b, v]],
            [q, -ARC_VAR[a, v], -ARC_VAR[b, v]]]


def pair_definition(a, b):
    inputs = [PACKING_VAR[a, b, v] for v in range(N) if v not in (a, b)]
    output = PAIR_VAR[a, b]
    return [[-output] + inputs] + [[-value, output] for value in inputs]


def triple_definition(a, b, c, v):
    q, arc, output = PACKING_VAR[a, b, v], ARC_VAR[c, v], TRIPLE_VAR[a, b, c, v]
    return [[-output, q], [-output, arc], [output, -q, -arc]]


def triple_any_definition(a, b, c):
    inputs = [TRIPLE_VAR[a, b, c, v] for v in range(N) if v not in (a, b, c)]
    output = TRIPLE_ANY_VAR[a, b, c]
    return [[-output] + inputs] + [[-value, output] for value in inputs]


def base_clauses():
    clauses = [[ARC_VAR[u, v] for v in range(N) if v != u] for u in range(N)]
    clauses.extend([-ARC_VAR[u, v], -ARC_VAR[v, u]] for u, v in combinations(range(N), 2))
    for u, v, w in combinations(range(N), 3):
        clauses.append([-ARC_VAR[u, v], -ARC_VAR[v, w], -ARC_VAR[w, u]])
        clauses.append([-ARC_VAR[u, w], -ARC_VAR[w, v], -ARC_VAR[v, u]])
    same(len(clauses), 295, "hard graph clause count")
    for entry in PACKING_TRIPLES:
        clauses.extend(conjunction_definition(*entry))
    for owners in OWNER_PAIRS:
        clauses.extend(pair_definition(*owners))
    for entry in TRIPLE_DESTINATIONS:
        clauses.extend(triple_definition(*entry))
    for owners in OWNER_TRIPLES:
        clauses.extend(triple_any_definition(*owners))
    same(len(clauses), 5260, "all auxiliary definitions")
    for owners in combinations(range(N), PACKING_OWNERS):
        clauses.append([PAIR_VAR[pair] for pair in combinations(owners, 2)])
    same(len(clauses), 5470, "start of half-integral clauses")
    half_lengths = Counter()
    for high, low in HALF_PATTERNS:
        union = sorted(high + low)
        clause = [PAIR_VAR[pair] for pair in combinations(union, 2)
                  if any(u in high for u in pair)]
        clause.extend(TRIPLE_ANY_VAR[owners] for owners in combinations(low, 3))
        half_lengths[len(clause)] += 1
        clauses.append(clause)
    same(half_lengths, Counter({35: 120, 15: 1260, 8: 2520}), "half-integral pattern counts")
    same(len(clauses), BASE_CLAUSES, "complete half-integral base clause count")
    same(sum(map(len, clauses)), 57585, "complete base literal count")
    return clauses


def packing_condition(rows):
    neighborhoods = [set(row) for row in rows]
    return all(any(neighborhoods[a] & neighborhoods[b] for a, b in combinations(owners, 2))
               for owners in combinations(range(N), PACKING_OWNERS))


def half_condition(rows):
    # Direct incoming loads, independent of q/R/t/T and of their Boolean clauses.
    # A canonical dual has numerator two on high owners and one on low owners.
    incoming = [sum(1 << u for u, row in enumerate(rows) if v in row) for v in range(N)]
    return all(any(2 * (column & high).bit_count() + (column & low).bit_count() > 2
                   for column in incoming) for high, low in HALF_MASKS)


def initial_assignment(rows):
    neighborhoods = [set(row) for row in rows]
    values = {ARC_VAR[u, v]: v in neighborhoods[u] for u, v in ARCS}
    for a, b, v in PACKING_TRIPLES:
        values[PACKING_VAR[a, b, v]] = v in neighborhoods[a] and v in neighborhoods[b]
    for a, b in OWNER_PAIRS:
        values[PAIR_VAR[a, b]] = bool(neighborhoods[a] & neighborhoods[b])
    for a, b, c, v in TRIPLE_DESTINATIONS:
        values[TRIPLE_VAR[a, b, c, v]] = all(v in neighborhoods[u] for u in (a, b, c))
    for a, b, c in OWNER_TRIPLES:
        values[TRIPLE_ANY_VAR[a, b, c]] = bool(neighborhoods[a] & neighborhoods[b] & neighborhoods[c])
    same(sorted(values), list(range(1, BASE_VARIABLES + 1)), "all initial variable IDs")
    return [index if values[index] else -index for index in range(1, BASE_VARIABLES + 1)]


def definition_truth_checks():
    checked = Counter()
    for a, b, v in PACKING_TRIPLES:
        left, right, conjunction = ARC_VAR[a, v], ARC_VAR[b, v], PACKING_VAR[a, b, v]
        clauses = conjunction_definition(a, b, v)
        for mask in range(8):
            x, y, q = (bool(mask & (1 << bit)) for bit in range(3))
            assignment = {left if x else -left, right if y else -right, conjunction if q else -conjunction}
            same(satisfies(clauses, assignment), q == (x and y), "q equivalence truth table")
            checked["q_assignments"] += 1
    for a, b in OWNER_PAIRS:
        inputs = [PACKING_VAR[a, b, v] for v in range(N) if v not in (a, b)]
        output = PAIR_VAR[a, b]
        for mask in range(512):
            values = inputs + [output]
            assignment = {value if mask & (1 << bit) else -value for bit, value in enumerate(values)}
            same(satisfies(pair_definition(a, b), assignment),
                 bool(mask & 256) == bool(mask & 255), "R equivalence truth table")
            checked["R_assignments"] += 1
    for a, b, c, v in TRIPLE_DESTINATIONS:
        inputs = [ARC_VAR[u, v] for u in (a, b, c)]
        output, q = TRIPLE_VAR[a, b, c, v], PACKING_VAR[a, b, v]
        for mask in range(16):
            truth = [bool(mask & (1 << bit)) for bit in range(4)]
            assignment = {value if truth[bit] else -value for bit, value in enumerate(inputs + [output])}
            assignment.add(q if truth[0] and truth[1] else -q)
            same(satisfies(triple_definition(a, b, c, v), assignment),
                 truth[3] == all(truth[:3]), "t equivalence with independently derived q")
            checked["t_assignments"] += 1
    for a, b, c in OWNER_TRIPLES:
        inputs = [TRIPLE_VAR[a, b, c, v] for v in range(N) if v not in (a, b, c)]
        output = TRIPLE_ANY_VAR[a, b, c]
        for mask in range(256):
            values = inputs + [output]
            assignment = {value if mask & (1 << bit) else -value for bit, value in enumerate(values)}
            same(satisfies(triple_any_definition(a, b, c), assignment),
                 bool(mask & 128) == bool(mask & 127), "T equivalence truth table")
            checked["T_assignments"] += 1
    same(checked, Counter(q_assignments=2880, R_assignments=23040,
                          t_assignments=13440, T_assignments=30720), "all auxiliary truth counts")
    return dict(checked)


def read_dimacs(path):
    header, clauses = None, []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("c"):
            continue
        words = line.split()
        if words[0] == "p":
            require(header is None and len(words) == 4 and words[1] == "cnf", "DIMACS header")
            header = int(words[2]), int(words[3])
        else:
            require(header is not None, "DIMACS clause before header")
            literals = list(map(int, words))
            require(literals[-1] == 0 and all(0 < abs(v) <= header[0] for v in literals[:-1]),
                    "DIMACS literal")
            clauses.append(literals[:-1])
    require(header is not None and len(clauses) == header[1], "DIMACS clause count")
    return header[0], clauses


def satisfies(clauses, assignment):
    return all(any(literal in assignment for literal in clause) for clause in clauses)


def validate_assignment(values, variables, clauses, rows):
    require(type(values) is list and all(type(v) is int and v for v in values), "SAT assignment type")
    same(sorted(abs(v) for v in values), list(range(1, variables + 1)), "SAT assignment coverage")
    model = set(values)
    require(satisfies(clauses, model), "SAT model falsifies reconstructed full CNF")
    decoded = [[v for v in range(N) if v != u and ARC_VAR[u, v] in model] for u in range(N)]
    same(decoded, rows, "SAT assignment/adjacency disagreement")
    require(all(value in model for value in initial_assignment(rows)),
            "arc/q/R/t/T assignment differs from direct graph semantics")
    require(packing_condition(rows), "four pairwise disjoint outgoing neighborhoods")
    require(half_condition(rows), "canonical half-integral dual is feasible for target graph")


def bad_masks(weights, denominator):
    size = len(weights)
    sums = [sum(weights[b] for b in range(size) if mask & (1 << b))
            for mask in range(1 << size)]
    return [mask for mask, total in enumerate(sums) if total <= denominator and
            all(total + weights[b] > denominator for b in range(size) if not mask & (1 << b))]


def truth_table(weights, denominator, variables, selector, clauses):
    require(len(weights) == len(variables) <= 9, "PB truth-table dimension")
    positions = {v: b for b, v in enumerate(variables)}
    bit_clauses = []
    for clause in clauses:
        require(clause and clause[0] == -selector and all(v in positions for v in clause[1:]),
                "PB clause must guard only its declared positive arcs")
        bit_clauses.append(sum(1 << positions[v] for v in clause[1:]))
    for mask in range(1 << len(weights)):
        expected = sum(weights[b] for b in range(len(weights)) if mask & (1 << b)) > denominator
        same(all(mask & clause for clause in bit_clauses), expected, "guarded PB exact truth table")
    # At selector false every checked clause is true through its first literal.


def cut_certificate(record, y, cut_index, rows):
    denominator = lcm(*(value.denominator for value in y))
    coefficients = [int(denominator * value) for value in y]
    mass = sum(y, Fraction())
    require(mass >= LIMIT, "dual cut below selected strict threshold")
    same(record["D"], denominator, "cut denominator")
    same(record["a"], coefficients, "cut integer coefficients")
    same(rational(record["dual_mass"]), mass, "cut dual mass")
    selectors = list(range(1456 + 10 * cut_index, 1466 + 10 * cut_index))
    same(record["selectors"], selectors, "fresh cut selector allocation")
    same(len(record["columns"]), N, "cut column count")
    delta = [selectors]
    for j, column in enumerate(record["columns"]):
        owners = [u for u in range(N) if u != j and coefficients[u] > 0]
        variables = [ARC_VAR[u, j] for u in owners]
        weights = [coefficients[u] for u in owners]
        masks = bad_masks(weights, denominator)
        same(column["column"], j, "cut column label")
        same(column["selector"], selectors[j], "column selector")
        same(column["owners"], owners, "column owner ordering")
        same(column["arc_variables"], variables, "column arc variable ordering")
        same(column["weights"], weights, "column weights")
        same(column["maximal_bad_masks"], masks, "maximal false PB assignments")
        clauses = [[-selectors[j]] + [v for b, v in enumerate(variables) if not mask & (1 << b)]
                   for mask in masks]
        truth_table(weights, denominator, variables, selectors[j], clauses)
        delta.extend(clauses)
    same(record["clauses"], delta, "reconstructed cut CNF delta")
    require(not cut_passes(rows, coefficients, denominator), "rejected graph passes its own dual cut")
    return delta, coefficients, denominator


def cut_passes(rows, coefficients, denominator):
    return any(sum(coefficients[u] for u, row in enumerate(rows) if v in row) > denominator
               for v in range(N))


def finite_time(value, name):
    require(type(value) in (int, float) and isfinite(value) and value >= 0, name)
    return value


def absolute_binding(record):
    path = Path(record["path"])
    require(path.is_absolute() and path.is_file(), "bound absolute file unavailable")
    same(path.stat().st_size, integer(record["bytes"], "absolute binding size", 0), "bound file size")
    same(digest(path), record["sha256"], "bound source/tool bytes changed: " + str(path))
    return path


def archive_check(directory):
    terminal = load(local_file(directory, "terminal.json"))
    same(terminal["schema"], "ch77-cover-half-suffix-supervisor-v1", "terminal schema")
    same(terminal["mathematical_acceptance_claim"], False, "supervisor mathematical claim")
    paths = sorted(path for path in directory.iterdir() if path.name != "terminal.json")
    require(all(path.is_file() and not path.is_symlink() for path in paths), "non-file archive entry")
    hashes = {path.name: digest(path) for path in paths}
    sizes = {path.name: path.stat().st_size for path in paths}
    same(terminal["artifact_sha256"], hashes, "complete terminal hash inventory")
    same(terminal["artifact_size_bytes"], sizes, "complete terminal size inventory")
    partial = sorted(name for name in hashes if name.endswith((".tmp", ".part")))
    same(sorted(terminal["partial_files"]), partial, "partial-file inventory")
    bindings = load(local_file(directory, "bindings.json"))
    same(bindings["schema"], "ch77-cover-half-suffix-freeze-v1", "freeze schema")
    same(bindings["baseline_commit"], "37ed02df1fe255fcfb99d1a0b629af9c9403cf1b", "frozen baseline")
    same(bindings["parameters"], {"n": N, "threshold": "10/3", "start_round": START_ROUND,
                                "max_new_rounds": MAX_NEW_ROUNDS, "max_total_rounds": MAX_ROUNDS,
                                "packing_owner_count": PACKING_OWNERS, "half_integral_dual": True,
                                "worker_wall_seconds": 60, "artifact_byte_cap": MAX_BYTES},
         "frozen parameter scope")
    required_sources = {HERE / name for name in (
        "direction_cover_half_suffix.py", "direction_cover_half_suffix_run.py", "direction_cover_half_suffix.md",
        "direction_cover_half_suffix_accept.py", "direction_cover_half_suffix_accept.md", "direction_cover_half.py",
        "direction_cover_half_accept.py", "direction_cover_half_result.md", "direction_kernel_global_run.py")}
    source_paths = [absolute_binding(item) for item in bindings["sources"]]
    same(set(source_paths), required_sources, "frozen source scope")
    same(len(source_paths), len(required_sources), "duplicate frozen source")
    same(digest(HERE / "direction_cover_half_accept.py"), PREDECESSOR_ACCEPTOR_SHA,
         "frozen predecessor acceptor changed")
    expected_inputs = {PREDECESSOR_ACCEPTANCE, PREDECESSOR_DIRECTORY / "terminal.json",
                       PREDECESSOR_DIRECTORY / "manifest.json"}
    expected_inputs.update(PREDECESSOR_DIRECTORY / f"round_{k:03d}.json" for k in range(START_ROUND))
    input_paths = [absolute_binding(item) for item in bindings["inputs"]]
    same(set(input_paths), expected_inputs, "exact accepted-prefix input scope")
    same(len(input_paths), 57, "duplicate or missing accepted-prefix input")
    same(digest(PREDECESSOR_ACCEPTANCE), PREDECESSOR_ACCEPTANCE_SHA, "predecessor acceptance identity")
    same(digest(PREDECESSOR_DIRECTORY / "terminal.json"), PREDECESSOR_TERMINAL_SHA,
         "predecessor terminal identity")
    tool_paths = [absolute_binding(item) for item in bindings["tools"]]
    same(set(map(str, tool_paths)), {"/usr/local/bin/sage", "/var/tmp/sage-10.9-current/local/bin/python3",
                                    "/opt/homebrew/bin/cadical"}, "frozen tool scope")
    same(len(tool_paths), 3, "duplicate frozen tool")
    supervisor = load(local_file(directory, "supervisor.json"))
    same(supervisor["schema"], terminal["schema"], "supervisor schema")
    same(supervisor["frozen"], bindings, "supervisor frozen source binding")
    same(supervisor["python_version"], "3.13.2", "supervisor Python version")
    same(supervisor["restarts"], 0, "supervisor restart count")
    same(digest(Path(supervisor["executable"])), supervisor["executable_sha256"], "supervisor runtime hash")
    start = finite_time(supervisor["started_monotonic"], "supervisor start")
    deadline = finite_time(supervisor["deadline_monotonic"], "supervisor deadline")
    same(deadline, start + 60, "supervisor work deadline")
    same(terminal["started_monotonic"], start, "terminal start")
    same(terminal["deadline_monotonic"], deadline, "terminal deadline")
    lifecycle = finite_time(terminal["worker_lifecycle_wall_seconds"], "worker lifecycle")
    same(supervisor["argv"], ["/usr/local/bin/sage", "-python", str(HERE / "direction_cover_half_suffix.py"),
                              "--artifact-dir", str(directory), "--supervisor-start-monotonic", str(start),
                              "--protocol", str(HERE / "direction_cover_half_suffix.md"),
                              "--bindings", str(directory / "bindings.json")], "worker launch arguments")
    same(supervisor["environment_overrides"], {
        "DOT_SAGE": "/private/tmp/ch77-kernel-sage", "UV_CACHE_DIR": "/private/tmp/ch77-uv-cache",
        "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache", "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1"}, "worker environment limits")
    process = terminal["process"]
    require(not process["process_group_exists"], "worker process group cleanup incomplete")
    if process["return_code"] is not None:
        require(process["leader_reaped"], "worker leader not reaped")
    require(terminal["status"] in {"WORKER_EXITED", "DEADLINE", "ARTIFACT_CAP", "SUPERVISOR_ERROR",
                                    "EXTERNAL_INTERRUPT", "NOT_LAUNCHED"}, "terminal lifecycle status")
    if terminal["status"] == "DEADLINE":
        require(terminal["deadline_fired"], "deadline reason/flag mismatch")
    if terminal["status"] == "ARTIFACT_CAP":
        require(terminal["byte_cap_fired"], "artifact reason/flag mismatch")
    hashes["terminal.json"] = digest(directory / "terminal.json")
    return {"terminal": terminal, "supervisor": supervisor, "bindings": bindings,
            "hashes": hashes, "sizes": sizes, "partial_files": partial,
            "resource": {"supervisor_status": terminal["status"], "worker_return_code": process["return_code"],
                         "worker_lifecycle_seconds": lifecycle,
                         "lifecycle_deadline_overshoot_seconds": max(0, lifecycle - 60),
                         "artifact_bytes_before_terminal": sum(sizes.values()),
                         "artifact_byte_cap_exceeded": sum(sizes.values()) >= MAX_BYTES,
                         "deadline_fired": terminal["deadline_fired"], "byte_cap_fired": terminal["byte_cap_fired"],
                         "supervisor_error": terminal["supervisor_error"]}}


def inherited_prefix(archive):
    # Read only the 57 frozen certificate inputs, never an old CNF, log or control file.
    inputs = {Path(item["path"]): item for item in archive["bindings"]["inputs"]}
    accepted = load(PREDECESSOR_ACCEPTANCE)
    same(accepted["schema"], "ch77-cover-half-acceptance-v1", "inherited acceptance schema")
    same(accepted["status"], "CHECKED_SAVED_EVIDENCE", "inherited acceptance verdict")
    same(accepted["acceptor_sha256"], PREDECESSOR_ACCEPTOR_SHA, "inherited checker identity")
    same(accepted["counts_from_saved_rounds"], OLD_COUNTS, "inherited exact prefix counts")
    for key in ("complete_cnfs", "SAT_models", "complete_saved_graphs", "feasible_primals",
                "feasible_duals", "equal_primal_dual_pairs", "sound_dual_cuts"):
        same(accepted["independently_checked"][key], START_ROUND, "inherited checked " + key)
    same(accepted["independently_checked"]["auxiliary_definition_assignment_total"], 70080,
         "inherited auxiliary proof count")
    same(accepted["independently_checked"]["new_solver_or_optimizer_calls"], 0, "inherited solver-free acceptance")
    same(accepted["control"]["complete_base_graph_assignments_checked"], 2, "inherited control scope")
    same(accepted["control"]["solver_calls"], 0, "inherited control SAT scope")
    same(accepted["control"]["LP_calls"], 0, "inherited control LP scope")
    same(accepted["compact_counterexample_verified"], False, "predecessor must not already meet objective")
    same(accepted["global_exclusion_verified"], False, "predecessor exclusion scope")
    same(accepted["worker_reported_result"], None, "predecessor had no normal worker finish")
    terminal = load(PREDECESSOR_DIRECTORY / "terminal.json")
    same(terminal["schema"], "ch77-cover-half-supervisor-v1", "inherited supervisor schema")
    same(terminal["status"], "ARTIFACT_CAP", "inherited stop")
    same(terminal["process"]["return_code"], -15, "inherited native worker stop")
    require(terminal["process"]["leader_reaped"] and not terminal["process"]["process_group_exists"],
            "inherited process cleanup")
    expected_inventory = dict(terminal["artifact_sha256"])
    expected_inventory["terminal.json"] = PREDECESSOR_TERMINAL_SHA
    same(accepted["artifact_sha256"], expected_inventory, "inherited complete inventory binding")
    for path, item in inputs.items():
        if path == PREDECESSOR_ACCEPTANCE or path.name == "terminal.json":
            continue
        same(path.parent, PREDECESSOR_DIRECTORY, "inherited artifact location")
        same(item["sha256"], expected_inventory[path.name], "inherited input/accepted inventory hash")
        same(item["bytes"], terminal["artifact_size_bytes"][path.name], "inherited input/terminal byte count")
    manifest = load(PREDECESSOR_DIRECTORY / "manifest.json")
    same(manifest["schema"], "ch77-cover-half-worker-v1", "inherited manifest schema")
    same(manifest["freeze"], accepted["source_bindings"], "inherited worker/acceptor frozen metadata")
    old_sources = {Path(item["path"]).name: item for item in accepted["source_bindings"]["sources"]}
    same(old_sources["direction_cover_half.py"]["sha256"], PREDECESSOR_WORKER_SHA, "inherited worker hash")
    same(old_sources["direction_cover_half_accept.py"]["sha256"], PREDECESSOR_ACCEPTOR_SHA,
         "inherited acceptance source binding")
    same(manifest["source"]["sha256"], PREDECESSOR_WORKER_SHA, "inherited manifest source hash")
    same(manifest["base_variables"], BASE_VARIABLES, "inherited initial variables")
    expected_maps = {
        "arc_variables": [[u, v, ARC_VAR[u, v]] for u, v in ARCS],
        "q_variables": [[a, b, v, PACKING_VAR[a, b, v]] for a, b, v in PACKING_TRIPLES],
        "R_variables": [[a, b, PAIR_VAR[a, b]] for a, b in OWNER_PAIRS],
        "t_variables": [[a, b, c, v, TRIPLE_VAR[a, b, c, v]] for a, b, c, v in TRIPLE_DESTINATIONS],
        "T_variables": [[a, b, c, TRIPLE_ANY_VAR[a, b, c]] for a, b, c in OWNER_TRIPLES]}
    for key, value in expected_maps.items():
        same(manifest[key], value, "unchanged inherited variable map " + key)
    clauses = base_clauses()
    same(manifest["base_clauses"], clauses, "unchanged inherited base formula")
    same(len(accepted["rounds"]), START_ROUND + 1, "inherited prefix plus incomplete publication")
    cuts = []
    for k in range(START_ROUND):
        outcome = accepted["rounds"][k]
        same(outcome["round"], k, "inherited accepted round index")
        same(outcome["worker_stage"], "cut_complete", "inherited committed round stage")
        for key in ("graph_checked", "primal_certificate_checked", "dual_certificate_checked",
                    "matching_pair_checked", "cut_checked"):
            same(outcome[key], True, "inherited accepted certificate " + key)
        same(outcome["solver_status"], "SATISFIABLE", "inherited SAT verdict")
        require(not any(outcome["candidate"].values()), "inherited stopping predicate")
        record = load(PREDECESSOR_DIRECTORY / f"round_{k:03d}.json")
        same(record["round"], k, "inherited raw round index")
        same(record["stage"], "cut_complete", "inherited raw committed stage")
        same(record["lp"]["optimum"], outcome["full_cover_optimum"], "inherited objective metadata identity")
        cut = record["cut"]
        same(cut["selectors"], list(range(BASE_VARIABLES + 1 + 10 * k, BASE_VARIABLES + 11 + 10 * k)),
             "inherited selector interval")
        # The literal delta and its soundness were checked by the hash-bound predecessor.
        # No old graph, LP feasibility, column truth table or model is replayed here.
        clauses.extend(cut["clauses"])
        cuts.append((cut["a"], cut["D"]))
    unfinished = accepted["rounds"][START_ROUND]
    same(unfinished["round"], START_ROUND, "inherited incomplete index")
    same(unfinished["worker_stage"], "cnf_writing", "inherited incomplete stage")
    for key in ("graph_checked", "primal_certificate_checked", "dual_certificate_checked",
                "matching_pair_checked", "cut_checked"):
        same(unfinished[key], False, "uncommitted predecessor publication promoted")
    require("incomplete_scope" in unfinished, "inherited incomplete scope absent")
    prefix = {"start_round": START_ROUND, "accepted_rounds": START_ROUND, "counts": OLD_COUNTS,
              "acceptance": inputs[PREDECESSOR_ACCEPTANCE],
              "terminal": inputs[PREDECESSOR_DIRECTORY / "terminal.json"],
              "manifest": inputs[PREDECESSOR_DIRECTORY / "manifest.json"],
              "round_records": [inputs[PREDECESSOR_DIRECTORY / f"round_{k:03d}.json"]
                                for k in range(START_ROUND)],
              "reused_control": {"acceptance_status": accepted["status"], "certificate": accepted["control"],
                                 "encoding_control_sha256": expected_inventory["encoding_control.json"]}}
    return {"clauses": clauses, "cuts": cuts, "manifest_fields": prefix,
            "summary": {"status": "ACCEPTED_PREDECESSOR", "acceptance_sha256": PREDECESSOR_ACCEPTANCE_SHA,
                        "terminal_sha256": PREDECESSOR_TERMINAL_SHA,
                        "acceptor_sha256": PREDECESSOR_ACCEPTOR_SHA, "counts": OLD_COUNTS,
                        "control": prefix["reused_control"], "old_mathematical_checks_replayed": 0,
                        "old_unbound_CNF_read": False,
                        "reconstructed_first_variables": BASE_VARIABLES + 10 * START_ROUND,
                        "reconstructed_first_clauses": len(clauses)}}


def manifest_check(directory, archive, inherited):
    path = directory / "manifest.json"
    if not path.exists():
        return None
    record = load(path)
    same(record["schema"], "ch77-cover-half-suffix-worker-v1", "worker manifest schema")
    same(record["freeze"], archive["bindings"], "worker frozen bindings")
    same(file_binding(directory, record["bindings_file"]).name, "bindings.json", "worker bindings file")
    same(absolute_binding(record["source"]), HERE / "direction_cover_half_suffix.py", "worker source")
    same(absolute_binding(record["protocol"]), HERE / "direction_cover_half_suffix.md", "worker protocol")
    same(record["supervisor_start_monotonic"], archive["supervisor"]["started_monotonic"], "worker start binding")
    same(record["arc_variables"], [[u, v, ARC_VAR[u, v]] for u, v in ARCS], "global arc variable map")
    same(record["q_variables"], [[a, b, v, PACKING_VAR[a, b, v]] for a, b, v in PACKING_TRIPLES],
         "complete q variable map")
    same(record["R_variables"], [[a, b, PAIR_VAR[a, b]] for a, b in OWNER_PAIRS], "complete R variable map")
    same(record["t_variables"], [[a, b, c, v, TRIPLE_VAR[a, b, c, v]]
                                 for a, b, c, v in TRIPLE_DESTINATIONS], "complete t variable map")
    same(record["T_variables"], [[a, b, c, TRIPLE_ANY_VAR[a, b, c]]
                                 for a, b, c in OWNER_TRIPLES], "complete T variable map")
    same(record["base_variables"], BASE_VARIABLES, "manifest complete base variable count")
    same(record["base_clauses"], base_clauses(), "manifest base CNF")
    if "initial_prefix" in record:
        for key, value in inherited["manifest_fields"].items():
            same(record["initial_prefix"][key], value, "manifest accepted-prefix " + key)
        require(type(record["initial_prefix"]["scope"]) is str, "inherited scope metadata")
    else:
        require("executable" not in record["runtime"], "runtime completed before prefix initialization")
    same(record["allocation_scope"], "Additional 60 supervised seconds and 33554432 bytes for global rounds54..63",
         "worker new resource allocation scope")
    same(record["counter_scope"], "Top-level counters count this suffix only; cumulative_counts includes the accepted prefix",
         "worker local count scope")
    same(record["limits_owner"], "supervisor", "resource ownership")
    runtime = record["runtime"]
    require(type(runtime["python"]) is str, "worker Python version")
    if "executable" in runtime:
        executable = absolute_binding(runtime["executable"])
        same(executable.resolve(), Path("/var/tmp/sage-10.9-current/local/bin/python3").resolve(),
             "worker runtime executable")
        same(absolute_binding(runtime["cadical"]), Path("/opt/homebrew/bin/cadical"), "worker SAT executable")
        require(type(runtime["sage_version"]) is str and type(runtime["sage_date"]) is str, "Sage version metadata")
    return record


def control_check(record):
    same(record["status"], "PASSED", "encoding control status")
    require("and_template" not in record, "old fixture suite must not be replayed")
    same(record["base_variables"], BASE_VARIABLES, "control variable count")
    same(record["base_clauses"], BASE_CLAUSES, "control clause count")
    same(len(record["graphs"]), 2, "selected graph control count")
    clauses = base_clauses()
    specifications = [("padded_C7_step12", 7, [1, 2], False), ("C10_step123", 10, [1, 2, 3], True)]
    for case, (name, size, steps, expected) in zip(record["graphs"], specifications):
        rows = [sorted((u + step) % size for step in steps) for u in range(size)]
        rows.extend([rows[0][:] for _ in range(N - size)])
        same(case["name"], name, "graph control name")
        actual_rows, actual_girth = saved_graph(case["graph"], N)
        same(actual_rows, rows, "literal initial graph control")
        same(actual_girth, 4, "control actual girth")
        assignment = initial_assignment(rows)
        same(case["assignment"], assignment, "complete 1455-literal control assignment")
        signed = set(assignment)
        failed = [index for index, clause in enumerate(clauses) if not satisfies([clause], signed)]
        same(case["violated_clause_indices"], failed, "every violated control clause")
        same(case["expected_satisfied"], expected, "control expected verdict")
        same(not failed, expected, "control full base verdict")
        require(packing_condition(rows), "both controls must satisfy unit-four packing")
        same(half_condition(rows), expected, "control direct half-integral column loads")
        require(all(index >= 5470 for index in failed), "control failed outside half-integral suffix")
        if expected:
            certificate = case["direct_certificate"]
            x, y = vector(certificate["primal"], N), vector(certificate["dual"], N)
            same(x, [Fraction(1, 3)] * N, "positive control uniform primal")
            same(y, x, "positive control uniform dual")
            same([sum((x[v] for v in row), Fraction()) for row in rows],
                 [Fraction(1)] * N, "positive control outgoing loads")
            same([sum((y[u] for u, row in enumerate(rows) if v in row), Fraction()) for v in range(N)],
                 [Fraction(1)] * N, "positive control incoming loads")
            same(sum(x, Fraction()), LIMIT, "positive control exact boundary optimum")
            same(rational(certificate["optimum"]), LIMIT, "positive control objective")
        else:
            require("direct_certificate" not in case, "unselected negative control LP certificate")
    return {"complete_base_graph_assignments_checked": 2, "base_clauses_per_assignment": BASE_CLAUSES,
            "direct_rational_control_certificates": 1, "old_fixture_suites_replayed": 0,
            "solver_calls": 0, "LP_calls": 0, "control_cover_gate_claimed": False}


def saved_graph(record, size):
    rows = adjacency(record["adjacency"], size)
    actual = girth(rows)
    require(actual is not None and actual >= 4, "saved graph violates hard girth domain")
    same(record["girth"], actual, "reported graph girth")
    same(record["adjacency_sha256"], sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest(),
         "canonical adjacency hash")
    cycle_check(rows, record["shortest_cycle"], actual)
    return rows, actual


def check_single_lp(rows, lp, kind):
    status = lp.get(kind + "_status")
    require(status in {None, "RUNNING", "EXACT_CERTIFICATE"}, "LP stage status")
    if status != "EXACT_CERTIFICATE":
        require(kind not in lp, "LP vector without completed certificate")
        return None
    values = vector(lp[kind], N)
    require(min(values) >= 0, "negative LP vector")
    if kind == "primal":
        loads = [sum((values[v] for v in row), Fraction()) for row in rows]
        require(min(loads) >= 1, "infeasible saved primal")
        load_key = "primal_row_loads"
    else:
        loads = [sum((values[u] for u, row in enumerate(rows) if v in row), Fraction()) for v in range(N)]
        require(max(loads) <= 1, "infeasible saved dual")
        load_key = "dual_column_loads"
    same(sum(values, Fraction()), rational(lp[kind + "_objective"]), "single LP objective")
    same(loads, vector(lp[load_key], N), "single LP loads")
    finite_time(lp[kind + "_seconds"], "LP duration")
    return values


def saved_support(record, independent):
    rows, actual = saved_graph(record, len(independent["labels"]))
    for key in ("labels", "adjacency", "weights", "mass", "girth"):
        same(record[key], independent[key], "induced positive support " + key)
    same(record["optimality_claimed"], False, "support optimum is not certified")
    expected = {"denominator": independent["least_denominator"], "weight_gcd": independent["weight_gcd"],
                "integer_weights": independent["multiplicities"], "expanded_order": independent["expanded_order"],
                "minimum_outdegree": independent["expanded_minimum_outdegree"],
                "ratio": str(Fraction(independent["expanded_order"], independent["expanded_minimum_outdegree"])),
                "ceiling": independent["expanded_CH_ceiling"], "counterexample": independent["compact_counterexample"]}
    same(record["primitive_expansion"], expected, "exact primitive compact expansion")


def sat_check(directory, record, index, variables, clauses, archive):
    same(record["command"], ["/opt/homebrew/bin/cadical", str(directory / f"round_{index:03d}.cnf")],
         "fresh solver command")
    started = finite_time(record["started_monotonic"], "SAT start")
    require(started >= archive["supervisor"]["started_monotonic"], "SAT before supervisor")
    if "pid" in record:
        integer(record["pid"], "SAT pid", 1)
    if "returncode" not in record:
        return None
    ended = finite_time(record["finished_monotonic"], "SAT finish")
    require(ended >= started, "negative SAT interval")
    same(record["seconds"], ended - started, "SAT elapsed time")
    stdout = file_binding(directory, record["stdout"])
    stderr = file_binding(directory, record["stderr"])
    same(stdout.name, f"round_{index:03d}.sat.stdout", "SAT stdout binding")
    same(stderr.name, f"round_{index:03d}.sat.stderr", "SAT stderr binding")
    if "status" not in record:
        return None
    statuses, signed = [], []
    for line in stdout.read_text().splitlines():
        if line.startswith("s "):
            statuses.append(line[2:].strip())
        if line.startswith("v "):
            signed.extend(value for value in map(int, line[2:].split()) if value)
    same(statuses, [record["status"]], "raw SAT status binding")
    same(sorted(signed, key=abs), record["assignment"], "raw SAT assignment binding")
    if record["status"] == "SATISFIABLE":
        same(record["returncode"], 10, "SAT exit code")
        decoded = [[v for v in range(N) if v != u and ARC_VAR[u, v] in signed] for u in range(N)]
        validate_assignment(record["assignment"], variables, clauses, decoded)
        adjacency(decoded, N)
        require(girth(decoded) >= 4, "SAT model violates hard graph semantics")
        return decoded
    require(not signed and record["assignment"] == [], "non-SAT return includes assignment")
    if record["status"] == "UNSATISFIABLE":
        same(record["returncode"], 20, "UNSAT exit code")
    else:
        same(record["status"], "UNKNOWN", "solver return status")
    return None


def accept(directory):
    archive = archive_check(directory)
    inherited = inherited_prefix(archive)
    manifest = manifest_check(directory, archive, inherited)
    require(not (directory / "encoding_control.json").exists(), "suffix must not replay old controls")
    records = sorted(directory.glob("round_*.json"))
    require(len(records) <= MAX_NEW_ROUNDS, "new round cap")
    same([path.name for path in records], [f"round_{START_ROUND + i:03d}.json" for i in range(len(records))],
         "round files must be a contiguous prefix")
    if records:
        require(manifest is not None and "executable" in manifest["runtime"] and "initial_prefix" in manifest,
                "target work before runtime/prefix")
    fixed_names = {"bindings.json", "supervisor.json", "stdout.log", "stderr.log", "manifest.json",
                   "progress.json", "result.json", "candidate.json", "terminal.json"}
    for name in archive["hashes"]:
        plain = name[:-4] if name.endswith(".tmp") else name
        match = re.fullmatch(r"round_(\d{3})\.(?:json|cnf|sat\.stdout|sat\.stderr)", plain)
        require(plain in fixed_names or (match and START_ROUND <= int(match[1]) < MAX_ROUNDS),
                "unexpected or out-of-suffix archive file: " + name)
    stages = ["cnf_writing", "cnf_ready", "sat_running", "sat_returned", "sat_complete", "graph_saved",
              "primal_running", "primal_complete", "dual_running", "dual_complete", "pair_complete", "cut_complete"]
    clauses, cuts = inherited["clauses"], inherited["cuts"]
    outcomes, mathematical_pairs = [], 0
    observed = {"sat_calls_started": 0, "lp_calls_started": 0, "completed_pairs": 0, "cuts_completed": 0}
    complete_graphs, primal_certificates, dual_certificates, model_count, cnf_count = 0, 0, 0, 0, 0
    pids, last_sat_finish = set(), None
    for local_index, path in enumerate(records):
        k = START_ROUND + local_index
        record = load(path)
        same(integer(record["round"], "round index", 0), k, "round order")
        require(record["stage"] in stages, "round stage")
        same(len(cuts), k, "future round before accepted or newly checked prior cut")
        outcome = {"round": k, "worker_stage": record["stage"], "graph_checked": False,
                   "primal_certificate_checked": False, "dual_certificate_checked": False,
                   "matching_pair_checked": False, "cut_checked": False}
        variables = BASE_VARIABLES + 10 * k
        if "cnf" in record:
            cnf_path = file_binding(directory, record["cnf"])
            same(cnf_path.name, f"round_{k:03d}.cnf", "round CNF filename")
            nv, actual_clauses = read_dimacs(cnf_path)
            same(nv, variables, "cumulative CNF variable count")
            same(actual_clauses, clauses, "base plus every prior cut, with no extra constraint")
            same(record["cnf"]["variables"], variables, "CNF variable metadata")
            same(record["cnf"]["clauses"], len(clauses), "CNF clause metadata")
            cnf_count += 1
        else:
            same(record["stage"], "cnf_writing", "missing committed CNF")
            require(not any(key in record for key in ("sat", "graph", "lp", "support", "cut")),
                    "downstream evidence without bound CNF")
            outcome["incomplete_scope"] = "CNF publication incomplete; any unbound bytes are not a formula certificate"
        decoded = None
        if "sat" in record:
            require("cnf" in record, "solver call without bound CNF")
            observed["sat_calls_started"] += 1
            sat = record["sat"]
            if last_sat_finish is not None:
                require(sat["started_monotonic"] >= last_sat_finish, "overlapping solver rounds")
            if "pid" in sat:
                require(sat["pid"] not in pids, "reused live solver pid")
                pids.add(sat["pid"])
            decoded = sat_check(directory, sat, k, variables, clauses, archive)
            last_sat_finish = sat.get("finished_monotonic")
            outcome["solver_status"] = sat.get("status", "UNPARSED_OR_INTERRUPTED")
            if decoded is not None:
                model_count += 1
            if sat.get("status") == "UNSATISFIABLE":
                outcome["solver_infeasibility_verified"] = False
        rows = None
        if "graph" in record:
            require(decoded is not None, "saved graph lacks complete checked SAT assignment")
            rows, actual = saved_graph(record["graph"], N)
            same(rows, decoded, "complete graph/SAT assignment equality")
            require(all(cut_passes(rows, a, d) for a, d in cuts), "future graph violates prior dual OR-column cut")
            require(packing_condition(rows), "saved graph has four pairwise disjoint outgoing neighborhoods")
            require(half_condition(rows), "saved graph has a canonical rejecting half-integral dual")
            complete_graphs += 1
            outcome.update(graph_checked=True, graph_girth=actual, graph_arc_count=sum(map(len, rows)))
        if "lp" in record:
            require(rows is not None, "LP evidence without complete graph")
            lp = record["lp"]
            observed["lp_calls_started"] += sum(kind + "_status" in lp for kind in ("primal", "dual"))
            x = check_single_lp(rows, lp, "primal")
            y = check_single_lp(rows, lp, "dual")
            if y is not None:
                require(x is not None, "dual oracle preceded primal certificate")
                dual_certificates += 1
                outcome["dual_certificate_checked"] = True
            if x is not None:
                primal_certificates += 1
                outcome["primal_certificate_checked"] = True
                support = positive_support(rows, x)
                outcome["positive_support"] = support
                if "support" in record:
                    saved_support(record["support"], support)
            if x is not None and y is not None:
                x, y, mass = cover_certificate(rows, lp)
                mathematical_pairs += 1
                outcome.update(matching_pair_checked=True, full_cover_optimum=str(mass))
            if "optimum" in lp:
                require(outcome["matching_pair_checked"], "saved optimum without matching certificates")
            if "candidate" in record:
                require(x is not None and y is not None and "support" in record and "optimum" in lp,
                        "committed pair missing certificate, optimum or support")
                observed["completed_pairs"] += 1
                expected_flags = {"full_cover_gain": mass < LIMIT,
                                  "full_cover_counterexample": actual > ceil_fraction(mass),
                                  "support_cover_counterexample": support["mass_threshold_counterexample"],
                                  "support_counterexample": support["compact_counterexample"]}
                same(record["candidate"], expected_flags, "candidate predicates")
                outcome["candidate"] = expected_flags
                if "cut" in record:
                    require(not any(expected_flags.values()), "worker continued after a selected stopping predicate")
                    delta, a, denominator = cut_certificate(record["cut"], y, k, rows)
                    clauses.extend(delta)
                    cuts.append((a, denominator))
                    observed["cuts_completed"] += 1
                    outcome["cut_checked"] = True
        require(not any(key in record for key in ("support", "candidate", "cut")) or "lp" in record,
                "cover object without LP evidence")
        if "support" in record:
            require("optimum" in record["lp"] and outcome["matching_pair_checked"],
                    "saved support without exact matched pair")
        if "candidate" in record or "cut" in record:
            require("candidate" in outcome, "candidate/cut without committed exact pair")
        rank = stages.index(record["stage"])
        required_fields = [(1, "cnf"), (2, "sat"), (5, "graph"), (6, "lp"), (10, "support"), (11, "cut")]
        for minimum, key in required_fields:
            require(rank < minimum or key in record, "stage claims unavailable " + key)
        if rank >= 3:
            require("returncode" in record["sat"], "stage claims unsaved solver return")
        if rank >= 4:
            require("status" in record["sat"], "stage claims unparsed solver status")
        if rank >= 7:
            require(outcome["primal_certificate_checked"], "stage claims unfinished primal")
        if rank >= 9:
            require(outcome["matching_pair_checked"], "stage claims unfinished pair")
        if rank >= 10:
            require("candidate" in outcome, "stage claims uncommitted pair")
        if "error" in record:
            outcome["worker_error"] = record["error"]
        outcomes.append(outcome)
    progress = None
    progress_round_lag = False
    if (directory / "progress.json").exists():
        progress = load(directory / "progress.json")
        finite_time(progress["elapsed_seconds"], "progress elapsed time")
        differences = []
        progress_counts = {}
        for key, value in observed.items():
            saved = integer(progress[key], "progress count", 0)
            progress_counts[key] = saved
            require(saved <= value, "progress count exceeds saved round evidence")
            differences.append(value - saved)
        same(progress["cumulative_counts"], {key: OLD_COUNTS[key] + value
                                            for key, value in progress_counts.items()},
             "progress local/cumulative count distinction")
        require(sum(differences) <= 1, "progress differs by more than one atomic checkpoint event")
        expected_round = START_ROUND + len(records) - 1 if records else None
        if progress["round"] != expected_round:
            previous_round = expected_round - 1 if len(records) > 1 else None
            require(records and progress["round"] == previous_round and
                    outcomes[-1]["worker_stage"] == "cnf_writing" and not any(differences),
                    "progress round differs from permitted first-checkpoint lag")
            progress_round_lag = True
    result = None
    if (directory / "result.json").exists():
        result = load(directory / "result.json")
        require(progress is not None and progress["stage"] == "worker_finished", "worker result before final progress")
        for key, value in observed.items():
            same(integer(result[key], "result count", 0), value, "finished count differs from saved evidence")
        same(result["cumulative_counts"], {key: OLD_COUNTS[key] + value for key, value in observed.items()},
             "finished local/cumulative count distinction")
        same(result["global_exclusion_certified"], False, "worker global exclusion claim")
        same(result["proof_logging"], False, "unexpected solver proof claim")
        finite_time(result["elapsed_seconds"], "worker finish time")
        excluded = {"result.json", "terminal.json", "supervisor.json", "stdout.log", "stderr.log"}
        expected_files = set(archive["hashes"]) - excluded
        same(set(result["artifact_inventory"]), expected_files, "worker final artifact inventory scope")
        for name, binding in result["artifact_inventory"].items():
            same(file_binding(directory, binding).name, name, "worker inventory filename")
        status = result["status"]
        require(status in {"CANDIDATE", "ROUND_LIMIT", "solver_UNSAT_UNVERIFIED", "solver_UNKNOWN", "ERROR"},
                "worker terminal status")
        if status == "ROUND_LIMIT":
            same(observed["cuts_completed"], MAX_NEW_ROUNDS, "suffix limit without ten completed new cuts")
        if status in {"solver_UNSAT_UNVERIFIED", "solver_UNKNOWN"}:
            expected_status = "UNSATISFIABLE" if status == "solver_UNSAT_UNVERIFIED" else "UNKNOWN"
            same(outcomes[-1].get("solver_status"), expected_status, "worker final solver status")
        if status == "CANDIDATE":
            require(outcomes and any(outcomes[-1].get("candidate", {}).values()), "candidate without verified gate")
        if status == "ERROR":
            require(result["error"] is not None, "error finish without error information")
    if (directory / "candidate.json").exists():
        candidate = load(directory / "candidate.json")
        k = integer(candidate["round"], "candidate round", 0)
        require(START_ROUND <= k < START_ROUND + len(records), "candidate references absent new round")
        local_index = k - START_ROUND
        record = load(records[local_index])
        for target, source in (("reason", "candidate"), ("full_graph", "graph"),
                               ("full_certificate", "lp"), ("positive_support", "support")):
            same(candidate[target], record[source], "candidate export/round certificate binding")
        require(any(outcomes[local_index]["candidate"].values()), "unqualified candidate export")
    elif result is not None and result["status"] == "CANDIDATE":
        raise ValueError("candidate finish missing export")
    require(observed["sat_calls_started"] <= MAX_NEW_ROUNDS and
            observed["lp_calls_started"] <= 2 * MAX_NEW_ROUNDS, "new invocation cap")
    compact = [row["positive_support"] for row in outcomes
               if row.get("positive_support", {}).get("compact_counterexample")]
    return {"schema": "ch77-cover-half-suffix-acceptance-v1", "status": "CHECKED_SAVED_EVIDENCE",
            "python_version": platform.python_version(), "acceptor_sha256": digest(Path(__file__).resolve()),
            "predecessor_acceptor_sha256": PREDECESSOR_ACCEPTOR_SHA,
            "predecessor_imported_or_executed": False,
            "source_bindings": archive["bindings"], "artifact_sha256": archive["hashes"],
            "inherited_acceptance": inherited["summary"], "rounds": outcomes, "worker_reported_result": result,
            "worker_prefix_initialization_committed": manifest is not None and "initial_prefix" in manifest,
            "counts_from_saved_rounds": observed,
            "cumulative_counts": {key: OLD_COUNTS[key] + value for key, value in observed.items()},
            "independently_checked": {"complete_cnfs": cnf_count, "SAT_models": model_count,
                "old_auxiliary_truth_checks_replayed": 0,
                "old_cut_truth_checks_replayed": 0,
                "old_graph_or_LP_checks_replayed": 0,
                "old_control_suites_replayed": 0,
                "packing_owner_sets_per_graph": 210,
                "half_integral_patterns_per_graph": len(HALF_PATTERNS),
                "complete_saved_graphs": complete_graphs, "feasible_primals": primal_certificates,
                "feasible_duals": dual_certificates, "equal_primal_dual_pairs": mathematical_pairs,
                "sound_dual_cuts": observed["cuts_completed"], "new_solver_or_optimizer_calls": 0},
            "compact_counterexample_certificates": compact,
            "compact_counterexample_verified": bool(compact), "global_exclusion_verified": False,
            "solver_UNSAT_proof_checked": False, "partial_files": archive["partial_files"],
            "progress_round_lag_at_atomic_checkpoint": progress_round_lag,
            "resource": archive["resource"],
            "allocation_scope": "One new 60-second/32-MiB suffix allocation, not an unchanged cumulative resource budget.",
            "scope": "Accepted predecessor mathematics is reused by hash; only new suffix evidence is mathematically checked. "
                     "UNSAT without proof and all unfinished work remain unverified. "
                     "Cuts preserve the strict full-cover gate; opportunistic support checks do not broaden exhaustion scope."}


def main():
    signal.signal(signal.SIGALRM, lambda sig, frame: (_ for _ in ()).throw(TimeoutError("120-second acceptance limit")))
    signal.setitimer(signal.ITIMER_REAL, 120)
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact_directory", nargs="?", type=Path, default=HERE / "direction_cover_half_suffix_artifact")
    parser.add_argument("--output", type=Path, default=HERE / "direction_cover_half_suffix_accept.json")
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use uv Python 3.13.2")
    directory, output = args.artifact_directory.resolve(), args.output.resolve()
    require(not output.exists() and output.parent != directory, "output exists or would mutate input archive")
    result = accept(directory)
    result["acceptance_seconds_before_serialization"] = time.monotonic() - started
    # Alarm remains active during exclusive output creation and serialization.
    with output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    signal.setitimer(signal.ITIMER_REAL, 0)
    print(json.dumps({"status": result["status"], "checked": result["independently_checked"],
                      "compact_counterexample_verified": result["compact_counterexample_verified"],
                      "global_exclusion_verified": False, "output": str(output)}))


if __name__ == "__main__":
    main()
