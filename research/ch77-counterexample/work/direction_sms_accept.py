"""Independent acceptance of one SMS canonical-generation diagnostic.

Standard library only; no native solver, Sage, generator import or historical replay.
Root owns the sole execution after complete static review and source freeze.
Exact graph/cover helpers are adapted transparently from direction_cover_dual_accept.py.
"""

import argparse
import ast
from collections import Counter, deque
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations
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
LIMIT = Fraction(4)
MAX_ROUNDS = 16
MAX_BYTES = 32 * 1024 * 1024
ARCS = [(u, v) for u in range(N) for v in range(N) if u != v]
ARC_VAR = {arc: index + 1 for index, arc in enumerate(ARCS)}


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


def base_clauses():
    clauses = [[ARC_VAR[u, v] for v in range(N) if v != u] for u in range(N)]
    for length in (2, 3, 4):
        for vertices in combinations(range(N), length):
            root = vertices[0]
            for tail in permutations(vertices[1:]):
                cycle = (root,) + tail
                clauses.append([-ARC_VAR[cycle[i], cycle[(i + 1) % length]]
                                for i in range(length)])
    same(len(clauses), 1555, "complete sinkless/girth-five initial clause count")
    return clauses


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
    common = gcd(denominator, *coefficients)
    denominator //= common
    coefficients = [value // common for value in coefficients]
    mass = sum(y, Fraction())
    require(mass > LIMIT, "dual cut must reject strictly above the inclusive threshold")
    same(record["normalization_gcd"], common, "integer cut normalization")
    same(record["D"], denominator, "cut denominator")
    same(record["a"], coefficients, "cut integer coefficients")
    same(rational(record["dual_mass"]), mass, "cut dual mass")
    selectors = list(range(91 + 10 * cut_index, 101 + 10 * cut_index))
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


def strip_arcs(size):
    return [(u, v) for i in range(size - 1)
            for u, v in ([(i, j) for j in range(i + 1, size)] +
                         [(j, i) for j in range(i + 1, size)])]


def arc_index(size):
    return {(u, v): index + 1 for index, (u, v) in enumerate(
        (u, v) for u in range(size) for v in range(size) if u != v)}


def strip_word(rows, permutation=None):
    size = len(rows)
    if permutation is None:
        permutation = tuple(range(size))
    word = 0
    for u, v in strip_arcs(size):
        word = 2 * word + int(permutation[v] in rows[permutation[u]])
    return word


def symmetry_witness(record, size):
    require(type(record) is list and len(record) == 2, "symmetry witness pair")
    saved_clause, permutation = record
    require(type(permutation) is list and len(permutation) == size and
            all(type(v) is int for v in permutation) and sorted(permutation) == list(range(size)),
            "symmetry permutation must map new positions bijectively to old vertices")
    require(type(saved_clause) is list, "symmetry clause must be a list")
    clause = []
    for literal in saved_clause:
        require(type(literal) is list and len(literal) == 3, "signed arc triple")
        sign, u, v = literal
        require(type(sign) is int and sign in (-1, 1) and type(u) is int and type(v) is int and
                0 <= u < size and 0 <= v < size and u != v, "invalid symmetry signed arc")
        clause.append((sign, u, v))
    moving = [(u, v) for u, v in strip_arcs(size)
              if (permutation[u], permutation[v]) != (u, v)]
    k = len(clause) - 2
    require(0 <= k < len(moving), "symmetry prefix length outside moving strip")
    for index in range(k):
        u, v = moving[index]
        require(clause[index] in ((-1, u, v), (1, permutation[u], permutation[v])),
                "symmetry prefix literal does not match its exact strip position")
    u, v = moving[k]
    same(clause[k:], [(-1, u, v), (1, permutation[u], permutation[v])],
         "symmetry witness must end with the exact strict-comparison pair")
    # A false prefix literal forbids x_s=0, x_pi(s)=1. A false final pair
    # gives x_k=1, x_pi(k)=0. Thus any falsifying graph is lexicographically
    # larger than its relabeling, so every strip-minimal graph satisfies this clause.
    variables = arc_index(size)
    return [sign * variables[u, v] for sign, u, v in clause]


def witness_file(path, size, completed):
    try:
        record = load(path)
    except (ValueError, UnicodeError) as error:
        require(not completed, "completed native invocation has malformed or truncated witness JSON")
        return None, {"complete_json": False, "records_checked": 0,
                      "scope": "Unfinished witness JSON retained without a certificate claim",
                      "parse_error": type(error).__name__}
    require(type(record) is dict and set(record) == {"sym_clauses"} and
            type(record["sym_clauses"]) is list, "complete witness JSON schema")
    clauses = [symmetry_witness(item, size) for item in record["sym_clauses"]]
    return clauses, {"complete_json": True, "records_checked": len(clauses),
                     "canonical_preservation_verified": True,
                     "final_target_minimality_proved": False}


def native_output(path, size, variables, code, all_graphs=False):
    graphs, models, added_counts = [], [], []
    minimality_block = False
    for line in path.read_text().splitlines():
        if line.startswith("["):
            try:
                pairs = ast.literal_eval(line)
            except (ValueError, SyntaxError) as error:
                raise ValueError("malformed native graph line") from error
            require(type(pairs) is list and all(type(pair) is tuple and len(pair) == 2 and
                    all(type(v) is int and 0 <= v < size for v in pair) and pair[0] != pair[1]
                    for pair in pairs), "native graph edge-list schema")
            same(pairs, sorted(set(pairs)), "native edge list order or duplicate arc")
            rows = [[v for u, v in pairs if u == root] for root in range(size)]
            adjacency(rows, size, sinkless=False)
            graphs.append(rows)
        elif line.startswith("SMS_MODEL "):
            value = json.loads(line[len("SMS_MODEL "):], object_pairs_hook=duplicate_free)
            require(type(value) is list and len(value) == variables and
                    all(type(v) is int and abs(v) == i + 1 for i, v in enumerate(value)),
                    "native full signed model must report every original variable in order")
            models.append(value)
        if line.strip() == "Statistics for MinimalityChecker:":
            minimality_block = True
        elif line.startswith("Statistics for "):
            minimality_block = False
        elif minimality_block:
            match = re.fullmatch(r"\s*Added clauses:\s*(\d+)\s*", line)
            if match:
                added_counts.append(int(match[1]))
    require(len(added_counts) <= 1, "duplicate native minimality statistics")
    if code in (10, 20):
        same(len(added_counts), 1, "completed native invocation lacks minimality clause count")
    if all_graphs:
        same(models, [], "all-graphs control must not emit a single-result model")
        if code == 20:
            require(graphs, "completed enumeration produced no graphs")
    elif code == 10:
        same(len(models), 1, "SAT result requires exactly one full model")
        same(len(graphs), 1, "SAT result requires exactly one decoded graph")
    elif code == 20:
        require(not models and not graphs, "UNSAT native output contains a solution")
    return {"graphs": graphs, "models": models,
            "minimality_added_clauses": added_counts[0] if added_counts else None}


def four_vertex_control(graphs, witness_clauses, raw_witnesses):
    size = 4
    arcs = list(arc_index(size))
    relabelings = list(permutations(range(size)))
    orbits = Counter()
    representatives = {}
    for mask in range(1 << len(arcs)):
        rows = [[v for bit, (u, v) in enumerate(arcs) if u == root and mask & (1 << bit)]
                for root in range(size)]
        canonical = min(strip_word(rows, permutation) for permutation in relabelings)
        orbits[canonical] += 1
        if strip_word(rows) == canonical:
            representatives[canonical] = rows
    same(set(representatives), set(orbits), "each orbit has its displayed canonical representative")
    same(sum(orbits.values()), 4096, "complete labeled loopless four-vertex domain")
    same(len(orbits), 218, "independently derived four-vertex orbit count")
    native_words = []
    for rows in graphs:
        word = strip_word(rows)
        same(word, min(strip_word(rows, permutation) for permutation in relabelings),
             "native control graph is not actually strip-minimal")
        native_words.append(word)
    same(len(native_words), len(set(native_words)), "duplicate native orbit representative")
    same(set(native_words), set(orbits), "native representatives do not cover exactly all orbits")
    for rows in representatives.values():
        assignment = {index if v in rows[u] else -index for (u, v), index in arc_index(size).items()}
        require(satisfies(witness_clauses, assignment), "a symmetry witness excludes a canonical control graph")
    # The inclusive threshold is checked directly on C4, without a fabricated girth-five graph.
    cycle = [[1], [2], [3], [0]]
    same(girth(cycle), 4, "C4 boundary control actual girth")
    unit = [Fraction(1)] * 4
    same([sum(unit[v] for v in row) for row in cycle], unit, "C4 uniform primal")
    same([sum(unit[u] for u, row in enumerate(cycle) if v in row) for v in range(4)],
         unit, "C4 uniform dual")
    require(sum(unit) <= LIMIT and not sum(unit) > LIMIT, "inclusive cover boundary must pass, not reject")
    require(raw_witnesses, "selected malformed-witness controls need a real native witness")
    mutations = []
    for kind in ("duplicate_permutation", "zero_sign", "missing_final_literal", "loop_arc"):
        mutated = json.loads(json.dumps(raw_witnesses[0]))
        if kind == "duplicate_permutation":
            mutated[1][0] = mutated[1][1]
        elif kind == "zero_sign":
            mutated[0][0][0] = 0
        elif kind == "missing_final_literal":
            mutated[0].pop()
        else:
            mutated[0][0][2] = mutated[0][0][1]
        try:
            symmetry_witness(mutated, size)
        except ValueError:
            mutations.append(kind)
        else:
            raise ValueError("malformed witness control was accepted: " + kind)
    return {"labeled_graphs_checked": 4096, "permutations_per_graph": len(relabelings),
            "derived_orbit_count": len(orbits), "native_representatives": len(graphs),
            "orbit_size_histogram": dict(sorted(Counter(orbits.values()).items())),
            "canonical_graph_witness_checks": len(orbits) * len(witness_clauses),
            "malformed_witnesses_rejected": mutations,
            "C4_boundary": {"girth": 4, "full_cover_optimum": "4",
                            "inclusive_cover_gate_passes": True, "girth_five_target_passes": False},
            "historical_suites_replayed": 0, "solver_or_optimizer_calls": 0}


def finite_time(value, name):
    require(type(value) in (int, float) and isfinite(value) and value >= 0, name)
    return value


def absolute_binding(record):
    path = Path(record["path"])
    require(path.is_absolute() and path.is_file(), "bound absolute file unavailable")
    same(path.stat().st_size, integer(record["bytes"], "absolute binding bytes", 0), "bound file size")
    same(digest(path), record["sha256"], "bound source, tool or input bytes changed")
    return path


def archive_check(directory):
    terminal = load(local_file(directory, "terminal.json"))
    supervisor = load(local_file(directory, "supervisor.json"))
    freeze = load(local_file(directory, "bindings.json"))
    same(terminal["schema"], "ch77-sms-supervisor-v1", "terminal schema")
    same(supervisor["schema"], terminal["schema"], "supervisor schema")
    mode = supervisor["mode"]
    require(mode in ("control", "target"), "selected SMS mode")
    same(terminal["mode"], mode, "terminal mode")
    same(freeze["schema"], "ch77-sms-freeze-v1", "freeze schema")
    same(freeze["baseline_commit"], "e4615c217c6399e9f9c0d66c2b4edcb7f8a8b839", "selected baseline")
    limits = {"control": {"wall_seconds": 30.0, "byte_cap": 8388608},
              "target": {"wall_seconds": 60.0, "byte_cap": MAX_BYTES}}
    same(freeze["limits"], limits, "separate selected allocations")
    same(freeze["target"], {"n": N, "girth_min": 5, "cover_max": "4", "max_rounds": MAX_ROUNDS},
         "inclusive full-cover target")
    entries = freeze["sources"] + freeze["tools"] + freeze["inputs"]
    paths = [absolute_binding(item) for item in entries]
    same(len(paths), len(set(paths)), "duplicate frozen binding")
    source_paths = {Path(item["path"]) for item in freeze["sources"]}
    same(source_paths, {HERE / name for name in (
        "direction_sms_worker.py", "direction_sms_run.py", "direction_sms_accept.py", "direction_sms.md",
        "direction_sms_build.md", "direction_sms_build.json", "direction_kernel_global_run.py")},
         "exact seven-source bundle")
    binary = Path(freeze["sms_binary"])
    same({Path(item["path"]) for item in freeze["tools"]},
         {binary, Path("/usr/local/bin/sage"), Path("/var/tmp/sage-10.9-current/local/bin/python3"),
          binary.parent.parent / "lib/libboost_graph.dylib",
          binary.parent.parent / "lib/libboost_program_options.dylib"},
         "native/runtime tool bindings")
    same(len(freeze["inputs"]), 0 if mode == "control" else 1, "accepted-control input scope")
    build = load(HERE / "direction_sms_build.json")
    same(build["schema"], "ch77-directed-sms-isolated-build-v1", "native build metadata schema")
    same(absolute_binding(build["executable"]), binary, "native build executable identity")
    linked = {Path(item["path"]): item for item in build["static_inspection"]["linked_artifact"]}
    for name in ("libboost_graph.dylib", "libboost_program_options.dylib"):
        library = binary.parent.parent / "lib" / name
        same(absolute_binding(linked[library]), library, "loaded private library/build receipt identity")
    require(build["scope"]["sms_or_cadical_solver_executions"] == 0 and
            build["scope"]["graph_or_model_or_canonicalization_executions"] == 0,
            "build must not include hidden mathematical execution")
    same(supervisor["python_version"], "3.13.2", "supervisor runtime version")
    same(digest(Path(supervisor["executable"])), supervisor["executable_sha256"], "supervisor runtime bytes")
    same(supervisor["restarts"], 0, "supervisor restarts")
    start = finite_time(supervisor["started_monotonic"], "supervisor start")
    deadline = finite_time(supervisor["deadline_monotonic"], "supervisor deadline")
    same(deadline, start + limits[mode]["wall_seconds"], "fixed work deadline")
    same(terminal["started_monotonic"], start, "terminal start")
    same(terminal["deadline_monotonic"], deadline, "terminal deadline")
    same(supervisor["wall_seconds"], limits[mode]["wall_seconds"], "supervisor wall allowance")
    same(supervisor["byte_cap"], limits[mode]["byte_cap"], "supervisor byte allowance")
    same(supervisor["environment"], {
        "DOT_SAGE": "/private/tmp/ch77-kernel-sage", "UV_CACHE_DIR": "/private/tmp/ch77-uv-cache",
        "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache", "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1"}, "worker environment")
    expected_argv = ["/usr/local/bin/sage", "-python", str(HERE / "direction_sms_worker.py"),
                     "--mode", mode, "--binary", str(binary), "--out", str(directory),
                     "--wall-seconds", str(limits[mode]["wall_seconds"]),
                     "--byte-cap", str(limits[mode]["byte_cap"]),
                     "--supervisor-start-monotonic", str(start),
                     "--bindings", str(directory / "bindings.json")]
    if mode == "target":
        expected_argv += ["--control-acceptance", freeze["inputs"][0]["path"]]
    same(supervisor["argv"], expected_argv, "exact worker invocation")
    process = terminal["process"]
    require(not process["process_group_exists"], "native process group remains alive")
    if process["return_code"] is not None:
        require(process["leader_reaped"], "worker leader not reaped")
    require(terminal["status"] in {"WORKER_EXITED", "DEADLINE", "ARTIFACT_CAP", "SUPERVISOR_ERROR",
                                    "EXTERNAL_INTERRUPT", "NOT_LAUNCHED"}, "supervisor terminal status")
    same(terminal["mathematical_acceptance_claim"], False, "supervisor cannot claim mathematical acceptance")
    paths = sorted(path for path in directory.iterdir() if path.name != "terminal.json")
    require(all(path.is_file() and not path.is_symlink() for path in paths), "archive must contain flat regular files")
    hashes = {path.name: digest(path) for path in paths}
    sizes = {path.name: path.stat().st_size for path in paths}
    same(terminal["artifact_sha256"], hashes, "complete terminal hash inventory")
    same(terminal["artifact_size_bytes"], sizes, "complete terminal byte inventory")
    hashes["terminal.json"] = digest(directory / "terminal.json")
    lifecycle = finite_time(terminal["worker_lifecycle_wall_seconds"], "worker lifecycle")
    return {"mode": mode, "freeze": freeze, "binary": binary, "terminal": terminal,
            "supervisor": supervisor, "hashes": hashes, "sizes": sizes,
            "resource": {"supervisor_status": terminal["status"], "worker_return_code": process["return_code"],
                         "worker_lifecycle_seconds": lifecycle,
                         "work_allowance_seconds": limits[mode]["wall_seconds"],
                         "lifecycle_overshoot_seconds": max(0, lifecycle - limits[mode]["wall_seconds"]),
                         "artifact_bytes_before_terminal": sum(sizes.values()),
                         "byte_cap": limits[mode]["byte_cap"],
                         "maximum_observed_bytes": terminal["maximum_observed_bytes"],
                         "cap_observation": terminal["cap_observation"],
                         "supervisor_error": terminal["supervisor_error"]}}


def inherited_control(archive):
    require(archive["mode"] == "target", "control inheritance only belongs to target mode")
    item = archive["freeze"]["inputs"][0]
    record = load(absolute_binding(item))
    same(record["schema"], "ch77-sms-acceptance-v1", "accepted control schema")
    same(record["mode"], "control", "accepted control mode")
    same(record["status"], "CHECKED_SAVED_EVIDENCE", "accepted control verdict")
    same(record["control_passed"], True, "target requires passed complete control")
    same(record["worker_sha256"], digest(HERE / "direction_sms_worker.py"), "control/target worker identity")
    same(record["binary_sha256"], digest(archive["binary"]), "control/target binary identity")
    same(record["acceptor_sha256"], digest(Path(__file__).resolve()), "control/target independent checker identity")
    for key in ("sources", "tools", "limits", "target", "baseline_commit", "sms_binary"):
        same(record["source_bindings"][key], archive["freeze"][key], "control/target frozen " + key)
    same(record["control"]["labeled_graphs_checked"], 4096, "inherited complete control domain")
    same(record["control"]["permutations_per_graph"], 24, "inherited permutation domain")
    same(record["control"]["derived_orbit_count"], 218, "inherited orbit partition")
    return {"status": "ACCEPTED_CONTROL_REUSED", "binding": item,
            "historical_mathematical_checks_replayed": 0}


def formula_bytes(variables, clauses):
    return (f"p cnf {variables} {len(clauses)}\n" +
            "".join(" ".join(map(str, row)) + " 0\n" for row in clauses)).encode()


def saved_graph(record, size):
    rows = adjacency(record["adjacency"], size)
    actual = girth(rows)
    require(actual is not None and actual >= 5, "saved graph violates hard girth domain")
    same(record["girth"], actual, "reported graph girth")
    same(record["outdegree"], list(map(len, rows)), "reported outdegrees")
    same(record["indegree"], [sum(v in row for row in rows) for v in range(size)], "reported indegrees")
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


def manifest_check(directory, archive):
    path = directory / "manifest.json"
    if not path.exists():
        return None
    record = load(path)
    mode = archive["mode"]
    size, variables = (4, 12) if mode == "control" else (N, 90)
    same(record["schema"], "ch77-sms-worker-v1", "worker schema")
    same(record["mode"], mode, "worker mode")
    same(record["freeze"], archive["freeze"], "worker frozen metadata")
    same(file_binding(directory, record["bindings_file"]).name, "bindings.json", "worker bindings filename")
    same(absolute_binding(record["source"]), HERE / "direction_sms_worker.py", "worker source binding")
    same(absolute_binding(record["binary"]), archive["binary"], "worker native binary binding")
    same(record["n"], size, "worker graph order")
    same(record["base_variables"], variables, "worker base variables")
    same(record["arc_variables"], [[u, v, index] for (u, v), index in arc_index(size).items()],
         "row-major off-diagonal arc map")
    clauses = [] if mode == "control" else base_clauses()
    same(record["base_clauses"], clauses, "independent initial clauses")
    same(record["limits"], archive["freeze"]["limits"][mode], "worker selected limits")
    same(record["supervisor_start_monotonic"], archive["supervisor"]["started_monotonic"], "worker clock origin")
    same(record["runtime"]["python"], "3.14.3", "worker Python runtime")
    same(absolute_binding(record["runtime"]["executable"]).resolve(),
         Path("/var/tmp/sage-10.9-current/local/bin/python3").resolve(), "worker exact runtime")
    if "control_acceptance" in record:
        require(mode == "target", "control cannot inherit itself")
        same(record["control_acceptance"], archive["freeze"]["inputs"][0], "worker accepted-control binding")
    if "base_cnf" in record:
        same(record["base_cnf"]["variables"], variables, "base header variables")
        same(record["base_cnf"]["clauses"], len(clauses), "base header clause count")
        base = file_binding(directory, record["base_cnf"])
        same(base.name, "base.cnf", "retained base filename")
        same(base.read_bytes(), formula_bytes(variables, clauses), "retained exact base CNF")
        if mode == "target":
            require("control_acceptance" in record, "target base before accepted-control commitment")
            same(record["runtime"]["sage_version"], "10.9", "worker Sage version")
            same(record["runtime"]["sage_date"], "2026-05-04", "worker Sage release date")
    return record


def round_formula(directory, record, variables, clauses, index):
    expected = formula_bytes(variables, clauses)
    saved = record["cnf"]
    same(Path(saved["path"]), directory / f"round_{index:03d}.input.cnf", "transient formula path")
    same(saved["variables"], variables, "queried formula variables")
    same(saved["clauses"], len(clauses), "queried formula clause count")
    same(saved["bytes"], len(expected), "reconstructed query byte count")
    same(saved["sha256"], sha256(expected).hexdigest(), "reconstructed exact query SHA-256")
    same(saved["storage"], "reconstruct_from_base_and_prior_deltas", "declared reconstruction authority")
    require(type(saved["transient_removed"]) is bool, "transient publication flag")
    path = Path(saved["path"])
    if path.exists():
        require(not saved["transient_removed"], "removed transient still exists")
        same(file_binding(directory, saved).read_bytes(), expected, "retained transient exact bytes")
        return False
    require(record["stage"] in {"model_checked", "input_released", "primal_running", "primal_complete",
                                 "dual_running", "dual_complete", "pair_complete", "cut_complete"},
            "query disappeared before saved complete native parsing")
    # Unlink precedes its atomic flag update. A model_checked tail may therefore
    # have a missing transient with transient_removed still false.
    require(saved["transient_removed"] or record["stage"] == "model_checked",
            "unexpected uncommitted transient-removal stage")
    return not saved["transient_removed"]


def native_check(directory, record, index, variables, clauses, archive):
    mode = archive["mode"]
    size = 4 if mode == "control" else N
    witness_path = directory / f"round_{index:03d}.witness.json"
    command = [str(archive["binary"]), "--vertices", str(size), "--directed", "--dimacs",
               str(directory / f"round_{index:03d}.input.cnf"), "--cutoff", "0",
               "--sym-break-clauses", str(witness_path)]
    if mode == "control":
        command.append("--all-graphs")
    same(record["command"], command, "exact native query contract")
    start = finite_time(record["started_monotonic"], "native start")
    require(start >= archive["supervisor"]["started_monotonic"], "native call before allocation")
    if "pid" in record:
        integer(record["pid"], "native process identifier", 1)
    code = record.get("returncode")
    if code is not None:
        integer(code, "native raw return code")
        end = finite_time(record["finished_monotonic"], "native finish")
        require(end >= start, "native time order")
        same(record["seconds"], end - start, "native elapsed interval")
        stdout = file_binding(directory, record["stdout"])
        stderr = file_binding(directory, record["stderr"])
        same(stdout.name, f"round_{index:03d}.stdout", "native stdout binding")
        same(stderr.name, f"round_{index:03d}.stderr", "native stderr binding")
    symmetry, witness_summary = None, {"complete_json": False, "records_checked": 0}
    if "witness" in record:
        same(file_binding(directory, record["witness"]), witness_path, "native witness binding")
    if witness_path.exists():
        symmetry, witness_summary = witness_file(witness_path, size, completed=code in (10, 20))
    else:
        require(code not in (10, 20), "completed native result has no witness log")
    if code not in (0, 10, 20):
        require("status" not in record and "assignment" not in record,
                "abnormal or unfinished native return claims parsed completion")
        return None, symmetry, witness_summary
    parsed = native_output(stdout, size, variables, code, all_graphs=mode == "control")
    if symmetry is not None and parsed["minimality_added_clauses"] is not None:
        same(parsed["minimality_added_clauses"], len(symmetry), "native statistics/witness record count")
    if "status" in record:
        same(record["status"], {0: "UNKNOWN", 10: "SATISFIABLE", 20: "UNSATISFIABLE"}[code],
             "native status/raw return")
        require(symmetry is not None, "committed native parsing without complete witness JSON")
        same(record["witness_records"], len(symmetry), "worker witness count")
        same(record["native_graphs"], parsed["graphs"], "worker/native graph list")
        if mode == "target" and code == 10:
            same(record["assignment"], parsed["models"][0], "worker/native full model")
            same(record["original_clauses_checked"], len(clauses), "worker original clause count")
            same(record["symmetry_clauses_checked"], len(symmetry), "worker symmetry clause count")
        else:
            same(record["assignment"], [], "non-single-SAT result assignment")
            same(record["original_clauses_checked"], 0, "non-single-SAT original checks")
            same(record["symmetry_clauses_checked"], 0, "non-single-SAT symmetry checks")
    if mode == "target" and code == 10:
        require(symmetry is not None, "SAT model lacks certified complete symmetry clauses")
        validate_assignment(parsed["models"][0], variables, clauses + symmetry, parsed["graphs"][0])
    return parsed, symmetry, witness_summary


def accept(directory):
    archive = archive_check(directory)
    mode = archive["mode"]
    inherited = inherited_control(archive) if mode == "target" else None
    manifest = manifest_check(directory, archive)
    records = sorted(path for path in directory.glob("round_*.json")
                     if re.fullmatch(r"round_\d{3}\.json", path.name))
    maximum = 1 if mode == "control" else MAX_ROUNDS
    require(len(records) <= maximum, "selected round cap")
    same([path.name for path in records], [f"round_{k:03d}.json" for k in range(len(records))],
         "saved rounds must be a contiguous prefix")
    if records:
        require(manifest is not None and "base_cnf" in manifest, "native work before committed base")
    fixed = {"bindings.json", "supervisor.json", "stdout.log", "stderr.log", "manifest.json",
             "base.cnf", "progress.json", "result.json", "candidate.json", "terminal.json"}
    for name in archive["hashes"]:
        plain = name[:-4] if name.endswith(".tmp") else name
        match = re.fullmatch(r"round_(\d{3})\.(?:json|input\.cnf|cut\.cnf|stdout|stderr|witness\.json)", plain)
        require(plain in fixed or (match and int(match[1]) < maximum), "unexpected archive artifact: " + name)
    stages = ["cnf_writing", "cnf_ready", "sat_running", "sat_returned", "model_checked", "input_released",
              "primal_running", "primal_complete", "dual_running", "dual_complete", "pair_complete", "cut_complete"]
    counts = {"sat_calls_started": 0, "lp_calls_started": 0, "completed_pairs": 0, "cuts_completed": 0}
    checked = {"complete_cnfs": 0, "SAT_models": 0, "complete_saved_graphs": 0,
               "feasible_primals": 0, "feasible_duals": 0, "equal_primal_dual_pairs": 0,
               "sound_dual_cuts": 0, "symmetry_witnesses": 0, "weighted_column_assignments": 0,
               "historical_suites_replayed": 0, "solver_or_optimizer_calls": 0}
    clauses, cuts = ([] if mode == "control" else base_clauses()), []
    outcomes, control, compact, removal_lags = [], None, [], []
    last_finish = None
    for k, path in enumerate(records):
        record = load(path)
        same(record["round"], k, "round index")
        same(record["mode"], mode, "round mode")
        require(record["stage"] in stages, "round stage")
        same(len(cuts), k if mode == "target" else 0, "next query before committed prior cut")
        variables = 12 if mode == "control" else 90 + 10 * k
        rank = stages.index(record["stage"])
        outcome = {"round": k, "worker_stage": record["stage"], "graph_checked": False,
                   "primal_certificate_checked": False, "dual_certificate_checked": False,
                   "matching_pair_checked": False, "cut_checked": False}
        if "cnf" in record:
            if round_formula(directory, record, variables, clauses, k):
                removal_lags.append(k)
            checked["complete_cnfs"] += 1
        else:
            require(rank == 0 and not any(key in record for key in ("sat", "graph", "lp", "support", "candidate", "cut")),
                    "downstream evidence without committed query formula")
            outcome["incomplete_scope"] = "CNF publication incomplete; unbound bytes are not an accepted query"
        parsed, symmetry, witness_summary = None, None, None
        if "sat" in record:
            require("cnf" in record, "native query without bound formula")
            counts["sat_calls_started"] += 1
            sat = record["sat"]
            if last_finish is not None:
                require(sat["started_monotonic"] >= last_finish, "overlapping native queries")
            parsed, symmetry, witness_summary = native_check(directory, sat, k, variables, clauses, archive)
            last_finish = sat.get("finished_monotonic")
            outcome["native_return_code"] = sat.get("returncode")
            outcome["solver_status"] = sat.get("status", "UNPARSED_OR_INTERRUPTED")
            outcome["symmetry"] = witness_summary
            checked["symmetry_witnesses"] += witness_summary["records_checked"]
            if mode == "target" and parsed is not None and sat.get("returncode") == 10:
                checked["SAT_models"] += 1
            if mode == "control" and parsed is not None and sat.get("returncode") == 20:
                require(symmetry is not None, "enumerated control lacks complete symmetry witnesses")
                raw = load(directory / f"round_{k:03d}.witness.json")["sym_clauses"]
                control = four_vertex_control(parsed["graphs"], symmetry, raw)
        if rank >= 2:
            require("sat" in record, "native stage without native invocation")
        if rank >= 3:
            require("returncode" in record["sat"], "returned stage without native return")
        if rank >= 4:
            require(parsed is not None and "status" in record["sat"], "model stage without saved complete parsing")
        if rank >= 5:
            same(record["cnf"]["transient_removed"], True, "released stage without committed removal")
        if mode == "control":
            require(not any(key in record for key in ("graph", "lp", "support", "candidate", "cut")),
                    "unselected target work in control")
            require(rank <= 5, "control continued into target stages")
            outcomes.append(outcome)
            continue
        rows, x, y, mass, support = None, None, None, None, None
        if "graph" in record:
            require(parsed is not None and record["sat"].get("returncode") == 10,
                    "saved graph without checked native SAT model")
            rows, actual = saved_graph(record["graph"], N)
            same(rows, parsed["graphs"][0], "saved graph/native model identity")
            require(all(cut_passes(rows, a, denominator) for a, denominator in cuts),
                    "new graph violates a previous exact dual cut")
            checked["complete_saved_graphs"] += 1
            outcome.update(graph_checked=True, graph_girth=actual, graph_arc_count=sum(map(len, rows)))
        if "lp" in record:
            require(rows is not None, "LP certificate before a complete graph")
            lp = record["lp"]
            counts["lp_calls_started"] += sum(kind + "_status" in lp for kind in ("primal", "dual"))
            x = check_single_lp(rows, lp, "primal")
            y = check_single_lp(rows, lp, "dual")
            if y is not None:
                require(x is not None, "completed dual preceded completed primal")
                outcome["dual_certificate_checked"] = True
                checked["feasible_duals"] += 1
            if x is not None:
                outcome["primal_certificate_checked"] = True
                checked["feasible_primals"] += 1
                support = positive_support(rows, x)
                require(support["girth"] >= 5, "induced positive support lost the base girth bound")
                if sum(x, Fraction()) <= LIMIT:
                    require(support["expanded_order"] <= 4 * support["expanded_minimum_outdegree"] and
                            support["compact_counterexample"], "inclusive primal gate failed exact expansion implication")
                outcome["positive_support"] = support
                outcome["feasible_primal_passes_closed_cover_gate"] = sum(x, Fraction()) <= LIMIT
                if support["compact_counterexample"]:
                    compact.append({"round": k, "certificate": support})
            if x is not None and y is not None:
                x, y, mass = cover_certificate(rows, lp)
                outcome.update(matching_pair_checked=True, full_cover_optimum=str(mass))
                checked["equal_primal_dual_pairs"] += 1
            if "optimum" in lp:
                require(mass is not None, "saved optimum lacks matching exact certificates")
        if "support" in record:
            require(support is not None and mass is not None, "saved support precedes matched pair")
            saved_support(record["support"], support)
        if "candidate" in record:
            require(mass is not None and "support" in record and "optimum" in record["lp"],
                    "candidate predicates precede committed exact pair")
            expected = {"closed_cover_gate": mass <= LIMIT, "compact_counterexample": support["compact_counterexample"]}
            same(record["candidate"], expected, "inclusive and opportunistic candidate predicates")
            outcome["candidate"] = expected
            counts["completed_pairs"] += 1
        if "cut" in record:
            require(y is not None and "candidate" in outcome and not any(outcome["candidate"].values()),
                    "learned cut lacks rejecting pair or follows a candidate")
            delta, a, denominator = cut_certificate(record["cut"], y, k, rows)
            checked["sound_dual_cuts"] += 1
            checked["weighted_column_assignments"] += sum(1 << len(column["owners"])
                                                          for column in record["cut"]["columns"])
            outcome["cut_checked"] = True
            if "delta_cnf" in record["cut"]:
                binding = record["cut"]["delta_cnf"]
                delta_path = file_binding(directory, binding)
                same(delta_path.name, f"round_{k:03d}.cut.cnf", "cut delta filename")
                same(binding["variables"], variables + 10, "cut delta maximum variable")
                same(binding["clauses"], len(delta), "cut delta clause count")
                same(delta_path.read_bytes(), formula_bytes(variables + 10, delta), "exact saved cut delta")
            if rank == 11:
                require("delta_cnf" in record["cut"], "committed cut lacks retained delta")
                clauses.extend(delta)
                cuts.append((a, denominator))
                counts["cuts_completed"] += 1
            else:
                outcome["cut_publication_scope"] = "Mathematical cut checked; not a committed transition"
        for minimum, key in ((6, "lp"), (10, "candidate"), (11, "cut")):
            require(rank < minimum or key in record, "stage claims missing " + key)
        if rank >= 7:
            require(x is not None, "primal-complete stage lacks exact primal")
        if rank >= 9:
            require(mass is not None, "dual-complete stage lacks equal certificates")
        if "error" in record:
            outcome["worker_error"] = record["error"]
        outcomes.append(outcome)
    progress = load(directory / "progress.json") if (directory / "progress.json").exists() else None
    progress_lag = False
    if progress is not None:
        same(progress["mode"], mode, "progress mode")
        finite_time(progress["elapsed_seconds"], "progress elapsed time")
        differences = []
        for key, value in counts.items():
            saved = integer(progress[key], "progress count", 0)
            require(saved <= value, "progress count exceeds saved evidence")
            differences.append(value - saved)
        require(sum(differences) <= 1, "progress exceeds one atomic-event lag")
        expected_round = len(records) - 1 if records else None
        if progress["round"] != expected_round:
            previous = expected_round - 1 if expected_round is not None and expected_round > 0 else None
            require(records and progress["round"] == previous and outcomes[-1]["worker_stage"] == "cnf_writing"
                    and not any(differences), "unexpected progress-round lag")
            progress_lag = True
    result = load(directory / "result.json") if (directory / "result.json").exists() else None
    if result is not None:
        same(result["schema"], "ch77-sms-worker-result-v1", "worker result schema")
        same(result["mode"], mode, "worker result mode")
        require(progress is not None and progress["stage"] == "worker_finished", "result before final progress")
        for key, value in counts.items():
            same(result[key], value, "finished count differs from saved evidence")
        same(result["global_exclusion_certified"], False, "worker exclusion claim")
        finite_time(result["elapsed_seconds"], "worker finish time")
        excluded = {"result.json", "terminal.json", "supervisor.json", "stdout.log", "stderr.log"}
        same(set(result["artifact_inventory"]), set(archive["hashes"]) - excluded, "finished artifact scope")
        for name, binding in result["artifact_inventory"].items():
            same(file_binding(directory, binding).name, name, "worker final artifact binding")
        status = result["status"]
        require(status in {"CONTROL_RETURNED", "CANDIDATE", "ROUND_LIMIT", "solver_UNSAT_UNVERIFIED",
                           "solver_UNKNOWN", "ERROR"}, "worker result status")
        if status == "CONTROL_RETURNED":
            require(mode == "control" and control is not None, "completed control lacks independent orbit proof")
        if status == "ROUND_LIMIT":
            require(mode == "target" and counts["cuts_completed"] == MAX_ROUNDS, "round cap without complete prefix")
        if status in {"solver_UNSAT_UNVERIFIED", "solver_UNKNOWN"}:
            require(mode == "target" and outcomes, "target solver finish without a query")
            same(outcomes[-1]["native_return_code"], 20 if status == "solver_UNSAT_UNVERIFIED" else 0,
                 "worker/native final status")
        if status == "CANDIDATE":
            require(mode == "target" and outcomes and any(outcomes[-1].get("candidate", {}).values()),
                    "candidate finish without an exact witness")
        if status == "ERROR":
            require(result["error"] is not None, "error finish lacks diagnostic")
    if (directory / "candidate.json").exists():
        candidate = load(directory / "candidate.json")
        k = integer(candidate["round"], "exported candidate index", 0)
        require(mode == "target" and k < len(records), "candidate refers to an absent target round")
        record = load(records[k])
        for target, source in (("reason", "candidate"), ("graph", "graph"),
                               ("full_certificate", "lp"), ("positive_support", "support")):
            same(candidate[target], record[source], "candidate export/round identity")
        require(any(outcomes[k]["candidate"].values()), "candidate export fails exact predicates")
    elif result is not None and result["status"] == "CANDIDATE":
        raise ValueError("candidate finish lacks export")
    require(counts["sat_calls_started"] <= maximum and counts["lp_calls_started"] <= (0 if mode == "control" else 32),
            "selected native/LP call caps")
    control_passed = control is not None and result is not None and result["status"] == "CONTROL_RETURNED"
    return {"schema": "ch77-sms-acceptance-v1", "mode": mode, "status": "CHECKED_SAVED_EVIDENCE",
            "python_version": platform.python_version(), "acceptor_sha256": digest(Path(__file__).resolve()),
            "worker_sha256": digest(HERE / "direction_sms_worker.py"), "binary_sha256": digest(archive["binary"]),
            "source_bindings": archive["freeze"], "artifact_sha256": archive["hashes"],
            "control_passed": control_passed, "control": control, "inherited_control": inherited,
            "rounds": outcomes, "worker_reported_result": result, "counts_from_saved_rounds": counts,
            "independently_checked": checked, "transient_removal_checkpoint_lags": removal_lags,
            "progress_round_checkpoint_lag": progress_lag, "resource": archive["resource"],
            "compact_counterexample_certificates": compact, "compact_counterexample_verified": bool(compact),
            "expanded_graph_materialized": False, "target_canonical_minimality_independently_proved": False,
            "target_orbit_distinctness_independently_proved": False, "solver_UNSAT_proof_checked": False,
            "global_exclusion_verified": False,
            "scope": "Complete saved evidence only. Every checked symmetry witness preserves all strip minima; "
                     "only the four-vertex control proves complete canonical orbit coverage. Target UNSAT and "
                     "all unfinished work remain unverified as exclusions. For a compact witness, final complete "
                     "graph export and independent validation remain required."}


def main():
    signal.signal(signal.SIGALRM, lambda sig, frame: (_ for _ in ()).throw(TimeoutError("120-second acceptance limit")))
    signal.setitimer(signal.ITIMER_REAL, 120)
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact_directory", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use uv Python 3.13.2")
    directory, output = args.artifact_directory.resolve(), args.output.resolve()
    require(not output.exists() and output.parent != directory, "output exists or would mutate the input archive")
    result = accept(directory)
    result["acceptance_seconds_before_serialization"] = time.monotonic() - started
    with output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    signal.setitimer(signal.ITIMER_REAL, 0)
    print(json.dumps({"status": result["status"], "mode": result["mode"], "control_passed": result["control_passed"],
                      "counts": result["counts_from_saved_rounds"],
                      "compact_counterexample_verified": result["compact_counterexample_verified"],
                      "output": str(output)}))


if __name__ == "__main__":
    main()
