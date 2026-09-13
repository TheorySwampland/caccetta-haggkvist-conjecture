"""Independent acceptance of one thirteen-vertex SMS packing diagnostic.

Standard library only; no native solver, Sage, generator import or historical replay.
Root owns the sole execution after complete static review and source freeze.
Transparent derivative of frozen direction_sms_packing_accept.py; no predecessor import or control replay.
"""

import argparse
import ast
from collections import deque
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
N = 13
LIMIT = Fraction(4)
MAX_ROUNDS = 64
MAX_BYTES = 32 * 1024 * 1024
ARCS = [(u, v) for u in range(N) for v in range(N) if u != v]
ARC_VAR = {arc: index + 1 for index, arc in enumerate(ARCS)}


BASE_VARIABLES = 1092
OWNER_PAIRS = list(combinations(range(N), 2))
COMMON_HEADS = [(a, b, v) for a, b in OWNER_PAIRS for v in range(N) if v not in (a, b)]
Q_VAR = {triple: 157 + index for index, triple in enumerate(COMMON_HEADS)}
R_VAR = {pair: 1015 + index for index, pair in enumerate(OWNER_PAIRS)}
OLD_CONTROL_SHA = "e58d0ac436cbe219b4c43581b5e02ad5280bc55e8b22bc11cf7b5375a68574c6"
OLD_WORKER_SHA = "b0c8fb293cfcd9e588a9007555f84736757d778db2d7b4575257111a3f91a7ea"
OLD_ACCEPTOR_SHA = "cd527f9076369dd1f57d622cf39b570ac51c80979aacb0b5640e3dc527b1060e"
NATIVE_SHA = "3c1b16413fe8e244122852f74ba0f8ccce3162340ae4ee7d54492a7d2fa64b66"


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


def support_sink_components(support):
    """Derive sink components and feasible restricted covers without any prior theorem."""
    rows = support["adjacency"]
    size = len(rows)
    weights = vector(support["weights"], size)
    adjacency(rows, size)
    require(min(weights) > 0, "component input must be positive support")
    reach = []
    for source in range(size):
        seen, queue = {source}, deque([source])
        while queue:
            for head in rows[queue.popleft()]:
                if head not in seen:
                    seen.add(head)
                    queue.append(head)
        reach.append(seen)
    remaining, components = set(range(size)), []
    while remaining:
        root = min(remaining)
        members = sorted(v for v in range(size) if v in reach[root] and root in reach[v])
        member_set = set(members)
        require(member_set <= remaining, "SCC classes overlap")
        for vertex in members:
            same({v for v in range(size) if v in reach[vertex] and vertex in reach[v]},
                 member_set, "mutual-reachability partition disagreement")
        components.append(members)
        remaining.difference_update(member_set)
    same(sorted(v for component in components for v in component), list(range(size)),
         "complete SCC partition")
    partition, sinks = [], []
    for members in components:
        member_set = set(members)
        is_sink = all(head in member_set for vertex in members for head in rows[vertex])
        labels = [support["labels"][v] for v in members]
        partition.append({"support_indices": members, "original_labels": labels, "is_sink": is_sink})
        if not is_sink:
            continue
        index = {old: new for new, old in enumerate(members)}
        induced = [[index[v] for v in rows[u] if v in index] for u in members]
        restricted = [weights[v] for v in members]
        adjacency(induced, len(members))
        row_masses = [sum((restricted[v] for v in row), Fraction()) for row in induced]
        require(min(row_masses) >= 1, "sink component restricted cover infeasible")
        component_girth = girth(induced)
        require(component_girth is not None and component_girth >= support["girth"] >= 5,
                "sink component girth disagrees with induced-support bound")
        mass = sum(restricted, Fraction())
        require(mass <= rational(support["mass"]), "component mass exceeds positive-support mass")
        sinks.append({"support_indices": members, "original_labels": labels,
                      "adjacency": induced, "order": len(members), "girth": component_girth,
                      "weights": list(map(str, restricted)), "cover_mass": str(mass),
                      "primal_row_loads": list(map(str, row_masses)), "feasible_cover_checked": True,
                      "cover_optimality_claimed": False, "mass_below_nine_halves": mass < Fraction(9, 2)})
    require(sinks, "finite support has no sink SCC")
    return {"partition": partition, "component_count": len(components),
            "sink_components": sinks, "sink_component_count": len(sinks),
            "support_mass_below_nine_halves": rational(support["mass"]) < Fraction(9, 2),
            "all_sink_orders_at_least_eleven": all(item["order"] >= 11 for item in sinks),
            "prior_small_order_bound_used_as_acceptance_axiom": False,
            "scope": "Direct reachability, induced adjacency, two exact girth algorithms, and restricted "
                     "feasible covers only. Order and mass flags are observations; no support optimum "
                     "or previous small-order theorem is assumed."}


def base_clauses():
    clauses = [[ARC_VAR[u, v] for v in range(N) if v != u] for u in range(N)]
    for length in (2, 3, 4):
        for vertices in combinations(range(N), length):
            root = vertices[0]
            for tail in permutations(vertices[1:]):
                cycle = (root,) + tail
                clauses.append([-ARC_VAR[cycle[i], cycle[(i + 1) % length]]
                                for i in range(length)])
    same(len(clauses), 4953, "complete sinkless/girth-five initial clause count")
    same(sum(map(len, clauses)), 19188, "original hard graph literal count")
    for a, b, v in COMMON_HEADS:
        clauses.extend(q_definition(a, b, v))
    for a, b in OWNER_PAIRS:
        clauses.extend(r_definition(a, b))
    same(len(clauses), 8463, "first packing clause index")
    clauses.extend([R_VAR[a, b] for a, b in combinations(owners, 2)]
                   for owners in combinations(range(N), 5))
    same(len(clauses), 9750, "complete five-owner packing clause count")
    same(sum(map(len, clauses)), 40716, "complete five-owner packing literal count")
    return clauses


def q_definition(a, b, v):
    q, left, right = Q_VAR[a, b, v], ARC_VAR[a, v], ARC_VAR[b, v]
    return [[-q, left], [-q, right], [q, -left, -right]]


def r_definition(a, b):
    terms = [Q_VAR[a, b, v] for v in range(N) if v not in (a, b)]
    shared = R_VAR[a, b]
    return [[-shared] + terms] + [[-term, shared] for term in terms]


def definition_truth_checks():
    counts = {"q_assignments": 0, "R_assignments": 0}
    for a, b, v in COMMON_HEADS:
        variables = [ARC_VAR[a, v], ARC_VAR[b, v], Q_VAR[a, b, v]]
        clauses = q_definition(a, b, v)
        for mask in range(8):
            values = [bool(mask & (1 << bit)) for bit in range(3)]
            assignment = {variable if truth else -variable for variable, truth in zip(variables, values)}
            same(satisfies(clauses, assignment), values[2] == (values[0] and values[1]),
                 "each common-head conjunction is exact under every local assignment")
            counts["q_assignments"] += 1
    for a, b in OWNER_PAIRS:
        terms = [Q_VAR[a, b, v] for v in range(N) if v not in (a, b)]
        variables = terms + [R_VAR[a, b]]
        clauses = r_definition(a, b)
        for mask in range(1 << len(variables)):
            values = [bool(mask & (1 << bit)) for bit in range(len(variables))]
            assignment = {variable if truth else -variable for variable, truth in zip(variables, values)}
            same(satisfies(clauses, assignment), values[-1] == any(values[:-1]),
                 "each row-intersection disjunction is exact under every local assignment")
            counts["R_assignments"] += 1
    same(counts, {"q_assignments": 6864, "R_assignments": 319488}, "complete new auxiliary truth domain")
    return counts


def initial_assignment(rows):
    values = [0] * BASE_VARIABLES
    for (u, v), variable in ARC_VAR.items():
        values[variable - 1] = variable if v in rows[u] else -variable
    for (a, b, v), variable in Q_VAR.items():
        values[variable - 1] = variable if v in rows[a] and v in rows[b] else -variable
    for (a, b), variable in R_VAR.items():
        values[variable - 1] = variable if any(v in rows[a] and v in rows[b] for v in range(N)) else -variable
    same([abs(v) for v in values], list(range(1, BASE_VARIABLES + 1)), "complete derived initial assignment")
    return values


def packing_condition(rows):
    # Every five owner rows must overlap in at least one destination. A feasible
    # primal then cannot cover five disjoint nonempty rows with total mass <=4.
    conditions = [any(set(rows[a]).intersection(rows[b]) for a, b in combinations(owners, 2))
                  for owners in combinations(range(N), 5)]
    same(len(conditions), 1287, "complete five-owner semantic domain")
    return all(conditions)


def literal_control_check(record):
    same(record["schema"], "ch77-sms-thirteen-controls-v1", "literal control schema")
    same(record["solver_calls"], 0, "literal controls use no native solver")
    same(record["lp_calls"], 0, "literal controls use no LP")
    same(record["controls_are_target_seeds"], False, "controls must not seed target adjacency")
    same(len(record["controls"]), 2, "selected new literal control count")
    specifications = [
        ("C13_step123", [sorted(((u + 1) % N, (u + 2) % N, (u + 3) % N)) for u in range(N)],
         [Fraction(1, 3)] * N, True),
        ("padded_C5", [[(u + 1) % 5] for u in range(5)] + [[1] for _ in range(N - 5)],
         [Fraction(1)] * 5 + [Fraction(0)] * (N - 5), False)]
    clauses = base_clauses()
    summaries = []
    for case, (name, expected_rows, weights, expected_pass) in zip(record["controls"], specifications):
        same(case["name"], name, "literal control identity")
        rows, actual = saved_graph(case["graph"], N)
        same(rows, expected_rows, "literal control complete adjacency")
        same(actual, 5, "literal control actual girth")
        x, y = vector(case["primal"], N), vector(case["dual"], N)
        same(x, weights, "literal primal vector")
        same(y, weights, "literal dual vector")
        primal_loads = [sum((x[v] for v in row), Fraction()) for row in rows]
        dual_loads = [sum((y[u] for u, row in enumerate(rows) if v in row), Fraction()) for v in range(N)]
        require(min(x + y) >= 0 and min(primal_loads) >= 1 and max(dual_loads) <= 1,
                "literal exact primal/dual feasibility")
        same(sum(x, Fraction()), sum(y, Fraction()), "literal exact objective equality")
        same(rational(case["optimum"]), sum(x, Fraction()), "literal optimal cover")
        same(vector(case["primal_row_loads"], N), primal_loads, "literal outgoing primal loads")
        same(vector(case["dual_column_loads"], N), dual_loads, "literal incoming dual loads")
        assignment = initial_assignment(rows)
        same(case["assignment"], assignment, "literal complete arc/auxiliary assignment")
        signed = set(assignment)
        failed = [index for index, clause in enumerate(clauses) if not satisfies([clause], signed)]
        same(case["violated_clause_indices"], failed, "all literal violated clauses")
        same(case["initialization_passed"], expected_pass, "literal expected initialization verdict")
        same(not failed, expected_pass, "literal full initial CNF verdict")
        same(packing_condition(rows), expected_pass, "independent five-owner semantic control")
        require(all(index >= 8463 for index in failed), "negative control failed outside packing clauses")
        require(sum(x, Fraction()) > LIMIT, "literal control must not be a fabricated positive target")
        summaries.append({"name": name, "girth": actual, "exact_full_cover": str(sum(x, Fraction())),
                          "initialization_passed": expected_pass, "violated_clause_count": len(failed)})
    return {"controls": summaries, "full_assignments_checked": 2, "variables_per_assignment": BASE_VARIABLES,
            "clauses_per_assignment": len(clauses), "packing_owner_sets_per_graph": 1287,
            "solver_or_optimizer_calls": 0, "controls_are_target_seeds": False}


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
    require(set(initial_assignment(rows)) <= model, "SAT auxiliary values disagree with actual outgoing intersections")
    require(packing_condition(rows), "SAT graph has five pairwise disjoint nonempty outgoing rows")


def bad_masks(weights, denominator):
    size = len(weights)
    sums = [sum(weights[b] for b in range(size) if mask & (1 << b))
            for mask in range(1 << size)]
    return [mask for mask, total in enumerate(sums) if total <= denominator and
            all(total + weights[b] > denominator for b in range(size) if not mask & (1 << b))]


def truth_table(weights, denominator, variables, selector, clauses):
    require(len(weights) == len(variables) <= N - 1, "PB truth-table dimension")
    positions = {v: b for b, v in enumerate(variables)}
    require(len(positions) == len(variables), "PB variables must be distinct")
    full = (1 << len(weights)) - 1
    forbidden = bytearray(full + 1)
    for clause in clauses:
        require(clause and clause[0] == -selector and all(v in positions for v in clause[1:]),
                "PB clause must guard only its declared positive arcs")
        require(len(set(clause[1:])) == len(clause) - 1, "PB clause repeats a positive arc")
        clause_mask = sum(1 << positions[v] for v in clause[1:])
        forbidden[full ^ clause_mask] = 1
    # A positive clause is false on exactly the submasks of its complement.
    # The Boolean downward closure below forms the union of these false sets.
    # It evaluates every assignment without a clauses-times-assignments loop.
    for bit in range(len(weights)):
        stride = 1 << bit
        for start in range(0, full + 1, 2 * stride):
            for mask in range(start, start + stride):
                forbidden[mask] |= forbidden[mask + stride]
    for mask in range(1 << len(weights)):
        expected = sum(weights[b] for b in range(len(weights)) if mask & (1 << b)) > denominator
        same(not forbidden[mask], expected, "guarded PB exact truth table")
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
    selectors = list(range(BASE_VARIABLES + 1 + N * cut_index, BASE_VARIABLES + N + 1 + N * cut_index))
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
    same(terminal["schema"], "ch77-sms-thirteen-supervisor-v1", "terminal schema")
    same(supervisor["schema"], terminal["schema"], "supervisor schema")
    mode = supervisor["mode"]
    same(mode, "target", "selected target-only SMS packing mode")
    same(terminal["mode"], mode, "terminal mode")
    same(freeze["schema"], "ch77-sms-thirteen-freeze-v1", "freeze schema")
    same(freeze["baseline_commit"], "291c46c781a46599b82acd8ab3e46ce7cf527d86", "selected baseline")
    limits = {"target": {"wall_seconds": 60.0, "byte_cap": MAX_BYTES}}
    same(freeze["limits"], limits, "separate selected allocations")
    same(freeze["target"], {"n": N, "girth_min": 5, "cover_max": "4", "max_rounds": MAX_ROUNDS},
         "inclusive full-cover target")
    entries = freeze["sources"] + freeze["tools"] + freeze["inputs"]
    paths = [absolute_binding(item) for item in entries]
    same(len(paths), len(set(paths)), "duplicate frozen binding")
    source_paths = {Path(item["path"]) for item in freeze["sources"]}
    same(source_paths, {HERE / name for name in (
        "direction_sms_thirteen.py", "direction_sms_thirteen_run.py", "direction_sms_thirteen_accept.py", "direction_sms_thirteen.md",
        "direction_sms_build.md", "direction_sms_build.json", "direction_kernel_global_run.py")},
         "exact seven-source bundle")
    binary = Path(freeze["sms_binary"])
    same({Path(item["path"]) for item in freeze["tools"]},
         {binary, Path("/usr/local/bin/sage"), Path("/var/tmp/sage-10.9-current/local/bin/python3"),
          binary.parent.parent / "lib/libboost_graph.dylib",
          binary.parent.parent / "lib/libboost_program_options.dylib"},
         "native/runtime tool bindings")
    same(len(freeze["inputs"]), 1, "accepted-control input scope")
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
    expected_argv = ["/usr/local/bin/sage", "-python", str(HERE / "direction_sms_thirteen.py"),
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
    item = archive["freeze"]["inputs"][0]
    same(item["sha256"], OLD_CONTROL_SHA, "selected immutable control receipt")
    record = load(absolute_binding(item))
    same(record["schema"], "ch77-sms-acceptance-v1", "accepted historical control schema")
    same(record["mode"], "control", "accepted control mode")
    same(record["status"], "CHECKED_SAVED_EVIDENCE", "accepted control verdict")
    same(record["control_passed"], True, "target requires passed complete control")
    same(record["worker_sha256"], OLD_WORKER_SHA, "accepted original worker identity")
    same(record["acceptor_sha256"], OLD_ACCEPTOR_SHA, "accepted original checker identity")
    same(record["binary_sha256"], NATIVE_SHA, "accepted native identity")
    same(digest(archive["binary"]), NATIVE_SHA, "unchanged accepted native bytes")
    old = record["source_bindings"]
    same(old["schema"], "ch77-sms-freeze-v1", "historical freeze schema")
    same(old["inputs"], [], "historical control has no inherited mathematical inputs")
    same(old["tools"], archive["freeze"]["tools"], "unchanged historical runtime bindings")
    same(old["sms_binary"], archive["freeze"]["sms_binary"], "unchanged native location")
    historical_paths = [absolute_binding(entry) for entry in old["sources"] + old["tools"]]
    same(len(historical_paths), len(set(historical_paths)), "duplicate historical binding")
    same({Path(entry["path"]) for entry in old["sources"]}, {HERE / name for name in (
        "direction_sms_worker.py", "direction_sms_run.py", "direction_sms_accept.py", "direction_sms.md",
        "direction_sms_build.md", "direction_sms_build.json", "direction_kernel_global_run.py")},
         "exact historical seven-source bundle")
    same(digest(HERE / "direction_sms_worker.py"), OLD_WORKER_SHA, "unchanged historical worker")
    same(digest(HERE / "direction_sms_accept.py"), OLD_ACCEPTOR_SHA, "unchanged historical acceptor")
    same(record["counts_from_saved_rounds"], {"sat_calls_started": 1, "lp_calls_started": 0,
         "completed_pairs": 0, "cuts_completed": 0}, "inherited native-control counts")
    same(record["control"]["labeled_graphs_checked"], 4096, "inherited complete control domain")
    same(record["control"]["permutations_per_graph"], 24, "inherited permutation domain")
    same(record["control"]["derived_orbit_count"], 218, "inherited orbit partition")
    same(record["control"]["native_representatives"], 218, "inherited native representatives")
    return {"status": "ACCEPTED_CONTROL_REUSED", "binding": item,
            "worker_sha256": OLD_WORKER_SHA, "acceptor_sha256": OLD_ACCEPTOR_SHA,
            "binary_sha256": NATIVE_SHA, "source_bindings": old,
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


def manifest_check(directory, archive, inherited):
    path = directory / "manifest.json"
    if not path.exists():
        return None
    record = load(path)
    mode = archive["mode"]
    size, variables = N, BASE_VARIABLES
    same(record["schema"], "ch77-sms-thirteen-worker-v1", "worker schema")
    same(record["mode"], mode, "worker mode")
    same(record["freeze"], archive["freeze"], "worker frozen metadata")
    same(file_binding(directory, record["bindings_file"]).name, "bindings.json", "worker bindings filename")
    same(absolute_binding(record["source"]), HERE / "direction_sms_thirteen.py", "worker source binding")
    same(absolute_binding(record["binary"]), archive["binary"], "worker native binary binding")
    same(record["n"], size, "worker graph order")
    same(record["base_variables"], variables, "worker base variables")
    same(record["arc_variables"], [[u, v, index] for (u, v), index in arc_index(size).items()],
         "row-major off-diagonal arc map")
    clauses = base_clauses()
    same(record["base_clauses"], clauses, "independent initial clauses")
    same(record["base_literal_count"], 40716, "base literal count")
    same(record["packing_owner_count"], 5, "selected packing owner count")
    same(record["q_variables"], [[a, b, v, Q_VAR[a, b, v]] for a, b, v in COMMON_HEADS],
         "lexicographic common-head conjunction variables")
    same(record["R_variables"], [[a, b, R_VAR[a, b]] for a, b in OWNER_PAIRS],
         "lexicographic pair-intersection variables")
    same(record["limits"], archive["freeze"]["limits"][mode], "worker selected limits")
    same(record["supervisor_start_monotonic"], archive["supervisor"]["started_monotonic"], "worker clock origin")
    same(record["runtime"]["python"], "3.14.3", "worker Python runtime")
    same(absolute_binding(record["runtime"]["executable"]).resolve(),
         Path("/var/tmp/sage-10.9-current/local/bin/python3").resolve(), "worker exact runtime")
    if "control_acceptance" in record:
        same(record["control_acceptance"], archive["freeze"]["inputs"][0], "worker accepted-control binding")
    if "inherited_control" in record:
        same(record["inherited_control"], {
            "replayed": False, "control_passed": True, "worker_sha256": OLD_WORKER_SHA,
            "acceptor_sha256": OLD_ACCEPTOR_SHA, "binary_sha256": NATIVE_SHA,
            "source_bindings": inherited["source_bindings"]}, "worker historical-control provenance")
    if "literal_controls" in record:
        same(file_binding(directory, record["literal_controls"]).name, "controls.json",
             "new literal-control binding")
    if "base_cnf" in record:
        same(record["base_cnf"]["variables"], variables, "base header variables")
        same(record["base_cnf"]["clauses"], len(clauses), "base header clause count")
        base = file_binding(directory, record["base_cnf"])
        same(base.name, "base.cnf", "retained base filename")
        same(base.read_bytes(), formula_bytes(variables, clauses), "retained exact base CNF")
        require(all(key in record for key in ("control_acceptance", "inherited_control", "literal_controls")),
                "target base before accepted historical and new literal controls")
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
    inherited = inherited_control(archive)
    manifest = manifest_check(directory, archive, inherited)
    definition_checks = definition_truth_checks()
    literal_controls = None
    if (directory / "controls.json").exists():
        literal_controls = literal_control_check(load(directory / "controls.json"))
    records = sorted(path for path in directory.glob("round_*.json")
                     if re.fullmatch(r"round_\d{3}\.json", path.name))
    maximum = MAX_ROUNDS
    require(len(records) <= maximum, "selected round cap")
    same([path.name for path in records], [f"round_{k:03d}.json" for k in range(len(records))],
         "saved rounds must be a contiguous prefix")
    if records:
        require(manifest is not None and "base_cnf" in manifest, "native work before committed base")
        require(literal_controls is not None, "native work before complete new literal controls")
    fixed = {"bindings.json", "supervisor.json", "stdout.log", "stderr.log", "manifest.json",
             "base.cnf", "controls.json", "progress.json", "result.json", "candidate.json", "terminal.json"}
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
               "historical_suites_replayed": 0, "solver_or_optimizer_calls": 0,
               "new_auxiliary_truth_assignments": definition_checks,
               "target_five_owner_sets_checked": 0, "positive_support_sink_SCC_extractions": 0}
    clauses, cuts = base_clauses(), []
    outcomes, compact, removal_lags = [], [], []
    last_finish = None
    for k, path in enumerate(records):
        record = load(path)
        same(record["round"], k, "round index")
        same(record["mode"], mode, "round mode")
        require(record["stage"] in stages, "round stage")
        same(len(cuts), k, "next query before committed prior cut")
        variables = BASE_VARIABLES + N * k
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
            if parsed is not None and sat.get("returncode") == 10:
                checked["SAT_models"] += 1
        if rank >= 2:
            require("sat" in record, "native stage without native invocation")
        if rank >= 3:
            require("returncode" in record["sat"], "returned stage without native return")
        if rank >= 4:
            require(parsed is not None and "status" in record["sat"], "model stage without saved complete parsing")
        if rank >= 5:
            same(record["cnf"]["transient_removed"], True, "released stage without committed removal")
        rows, x, y, mass, support = None, None, None, None, None
        if "graph" in record:
            require(parsed is not None and record["sat"].get("returncode") == 10,
                    "saved graph without checked native SAT model")
            rows, actual = saved_graph(record["graph"], N)
            same(rows, parsed["graphs"][0], "saved graph/native model identity")
            require(packing_condition(rows), "saved graph violates a semantic five-owner condition")
            checked["target_five_owner_sets_checked"] += 1287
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
                outcome["positive_support_structure"] = support_sink_components(support)
                checked["positive_support_sink_SCC_extractions"] += 1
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
                same(binding["variables"], variables + N, "cut delta maximum variable")
                same(binding["clauses"], len(delta), "cut delta clause count")
                same(delta_path.read_bytes(), formula_bytes(variables + N, delta), "exact saved cut delta")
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
        same(result["schema"], "ch77-sms-thirteen-worker-result-v1", "worker result schema")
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
        require(status in {"CANDIDATE", "ROUND_LIMIT", "solver_UNSAT_UNVERIFIED",
                           "solver_UNKNOWN", "ERROR"}, "worker result status")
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
    require(counts["sat_calls_started"] <= maximum and counts["lp_calls_started"] <= 2 * MAX_ROUNDS,
            "selected native/LP call caps")
    return {"schema": "ch77-sms-thirteen-acceptance-v1", "mode": mode, "status": "CHECKED_SAVED_EVIDENCE",
            "python_version": platform.python_version(), "acceptor_sha256": digest(Path(__file__).resolve()),
            "worker_sha256": digest(HERE / "direction_sms_thirteen.py"), "binary_sha256": digest(archive["binary"]),
            "source_bindings": archive["freeze"], "artifact_sha256": archive["hashes"],
            "literal_controls_checked": literal_controls is not None, "literal_controls": literal_controls,
            "inherited_control": inherited,
            "rounds": outcomes, "worker_reported_result": result, "counts_from_saved_rounds": counts,
            "independently_checked": checked, "transient_removal_checkpoint_lags": removal_lags,
            "progress_round_checkpoint_lag": progress_lag, "resource": archive["resource"],
            "compact_counterexample_certificates": compact, "compact_counterexample_verified": bool(compact),
            "expanded_graph_materialized": False, "target_canonical_minimality_independently_proved": False,
            "target_orbit_distinctness_independently_proved": False, "solver_UNSAT_proof_checked": False,
            "global_exclusion_verified": False,
            "scope": "Complete saved evidence only. Every checked symmetry witness preserves all strip minima; "
                     "the historical four-vertex orbit control is reused by accepted hash without replay. "
                     "New auxiliary truth tables and every complete literal control are checked directly. "
                     "Every matched pair also has directly derived positive-support sink components with feasible "
                     "restricted covers; no previous small-order bound or support optimum is assumed. Target UNSAT and "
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
    print(json.dumps({"status": result["status"], "mode": result["mode"],
                      "literal_controls_checked": result["literal_controls_checked"],
                      "counts": result["counts_from_saved_rounds"],
                      "compact_counterexample_verified": result["compact_counterexample_verified"],
                      "output": str(output)}))


if __name__ == "__main__":
    main()
