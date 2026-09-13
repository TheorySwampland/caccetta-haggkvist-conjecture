"""Independent rational acceptance of one global adjacency/cover lift.

The parent reconstructs the complete model and checks saved evidence without
generator imports. Only a decoded fixed graph can trigger a separate, bounded
Sage child producing at most three exact PPL certificates; the parent checks
those certificates independently with Fraction arithmetic.
"""

import argparse
from collections import deque
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations
import json
from math import gcd, isfinite, lcm
import os
from pathlib import Path
import platform
import signal
import subprocess
import sys
import time
import traceback


HERE = Path(__file__).resolve().parent
N = 13
BUDGET = Fraction(22, 5)
ACCEPT_SECONDS = 120.0
CERTIFICATE_SECONDS = 60.0
MAX_BYTES = 33554432
SAGE = Path("/usr/local/bin/sage")
SAGE_PYTHON = Path("/var/tmp/sage-10.9-current/local/bin/python3")
SAGE_SHA = "9efabd3eb4d5955d119ce0d8b2c5e96d098479f126d46ccb2d3740413a9db1dc"
SAGE_PYTHON_SHA = "8613b82ac3d429b4ee02d03200da80a1a863b903b71cd54e9bbe65ae6bff3f78"
ENVIRONMENT = {"DOT_SAGE": "/private/tmp/ch77-kernel-sage", "UV_CACHE_DIR": "/private/tmp/ch77-uv-cache",
               "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache", "OMP_NUM_THREADS": "1",
               "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"}
ARCS = [(u, v) for u in range(N) for v in range(N) if u != v]
BASELINE = "2dbf1082ed90d60d0c4cc52fdc378c690680bbf5"
TARGET = {"n": N, "girth_min": 5, "cover_max": str(BUDGET)}
LIMITS = {"wall_seconds": 60.0, "byte_cap": MAX_BYTES, "solver_seconds": 45.0}
OPTIONS = {"time_limit": 45.0, "mip_rel_gap": 0.0, "threads": 1, "parallel": False, "disp": True}
INPUT_HASHES = {"direction_sms_proof_accept.json": "2daa31e77a92f78cbc4a6079ac6205639e18168da8c7781615f23433d0c6cf58",
                "sms-thirteen-check.json": "04d806f28ce1467ebeb82c69a34efb0c90c5ef498c473c24acc4bb1f8a0ffb91"}
SUPERVISING_CHILD = False
PARENT_SIGNALS = []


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
    number = Fraction(value)
    same(str(number), value, "noncanonical rational")
    return number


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


def binding(path):
    return {"path": str(path.resolve()), "sha256": digest(path), "bytes": path.stat().st_size}


def absolute_binding(saved):
    path = Path(saved["path"])
    require(path.is_absolute() and path.is_file(), "bound file unavailable")
    same(path.stat().st_size, integer(saved["bytes"], "bound size", 0), "bound file size changed")
    same(digest(path), saved["sha256"], "bound file bytes changed")
    return path


def json_new(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def json_checkpoint(path, value):
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("w") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")
    temporary.replace(path)


def finite_time(value, name):
    require(type(value) in (int, float) and isfinite(value) and value >= 0, name)
    return value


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


def expected_model(budget):
    """Independent exact specification; no numerical or model-library objects."""
    edges = {arc: index for index, arc in enumerate(ARCS)}
    weights = list(range(156, 169))
    products = {arc: 169 + index for index, arc in enumerate(ARCS)}
    variables = [{"name": f"E_{u}_{v}", "kind": "binary", "lower": "0", "upper": "1"}
                 for u, v in ARCS]
    variables += [{"name": f"x_{v}", "kind": "continuous", "lower": "0", "upper": "1"}
                  for v in range(N)]
    variables += [{"name": f"z_{u}_{v}", "kind": "continuous", "lower": "0", "upper": "1"}
                  for u, v in ARCS]
    rows = []

    def row(kind, terms, lower=None, upper=None):
        rows.append({"kind": kind, "terms": [[i, c] for i, c in terms],
                     "lower": None if lower is None else str(Fraction(lower)),
                     "upper": None if upper is None else str(Fraction(upper))})

    for u, v in ARCS:
        e, x, z = edges[u, v], weights[v], products[u, v]
        row("product_below_weight", [(z, 1), (x, -1)], upper=0)
        row("product_below_edge", [(z, 1), (e, -1)], upper=0)
        row("product_lower", [(z, 1), (e, -1), (x, -1)], lower=-1)
    for owner in range(N):
        row("weighted_row_equality", [(products[owner, head], 1)
                                     for head in range(N) if head != owner], 1, 1)
    for v in range(N - 1):
        row("weight_order", [(weights[v], 1), (weights[v + 1], -1)], lower=0)
    cycles = [(vertices[0],) + tail for length in (2, 3, 4)
              for vertices in combinations(range(N), length) for tail in permutations(vertices[1:])]
    same(len(cycles), 4940, "complete simple directed short-cycle domain")
    for cycle in cycles:
        length = len(cycle)
        row(f"cycle_{length}", [(edges[cycle[j], cycle[(j + 1) % length]], 1)
                                for j in range(length)], upper=length - 1)
    for cycle in cycles:
        length = len(cycle)
        terms = [(products[cycle[j], cycle[(j + 1) % length]], 1) for j in range(length)]
        terms += [(weights[v], -1) for v in cycle if v != max(cycle)]
        row(f"weighted_cycle_{length}", terms, upper=0)
    row("total_weight_budget", [(v, 1) for v in weights], upper=budget)
    row("small_order_lift", [(weights[v], 2 if v < 10 else 9) for v in range(N)], lower=9)
    row("acyclic_four_tail", [(weights[v], 1) for v in range(4, N)], lower=1)
    same(len(variables), 325, "full variable domain")
    same(len(rows), 10376, "full row domain")
    return {"order": N, "girth_required": 5, "budget": str(budget),
            "row_normalization": "equality_optimizer_preserving_over_free_graphs_and_supports",
            "fixed_control_graph": None, "all_adjacency_choices_free": True,
            "sorted_weights": "nonincreasing", "variables": variables, "constraints": rows,
            "edges": [[u, v, i] for (u, v), i in edges.items()], "weights": weights,
            "products": [[u, v, i] for (u, v), i in products.items()],
            "objective": [[v, 1] for v in weights]}


def canonical_row(row):
    require(set(row) == {"kind", "terms", "lower", "upper"}, "model row fields")
    coefficients = {}
    for term in row["terms"]:
        require(type(term) is list and len(term) == 2, "model term shape")
        index, coefficient = term
        require(type(index) is int and 0 <= index < 325 and type(coefficient) is int,
                "model integer term")
        require(index not in coefficients, "model row repeats a variable")
        coefficients[index] = coefficient
    for side in ("lower", "upper"):
        if row[side] is not None:
            rational(row[side])
    return {**row, "terms": sorted([[index, coefficient] for index, coefficient in coefficients.items()
                                   if coefficient])}


def model_check(saved, budget):
    expected = expected_model(budget)
    same(set(saved), set(expected), "complete model schema")
    for key in expected.keys() - {"constraints"}:
        same(saved[key], expected[key], "independent model metadata/map: " + key)
    same([canonical_row(row) for row in saved["constraints"]],
         [canonical_row(row) for row in expected["constraints"]], "complete independent rational rows")
    return expected


def exact_assignment(model, graph, weights):
    values = [Fraction()] * 325
    for u, v, index in model["edges"]:
        values[index] = Fraction(v in graph[u])
    for vertex, index in enumerate(model["weights"]):
        values[index] = weights[vertex]
    for u, v, index in model["products"]:
        values[index] = weights[v] if v in graph[u] else Fraction()
    return values


def evaluate_model(model, values, relaxed=False):
    require(len(values) == 325 and all(type(v) is Fraction for v in values), "exact model assignment")
    failed_variables, failed_rows, failed_kinds = [], [], {}
    for index, (variable, value) in enumerate(zip(model["variables"], values)):
        if not (rational(variable["lower"]) <= value <= rational(variable["upper"])) or (
                not relaxed and variable["kind"] == "binary" and value not in (0, 1)):
            failed_variables.append(index)
    for index, row in enumerate(model["constraints"]):
        value = sum((coefficient * values[v] for v, coefficient in row["terms"]), Fraction())
        if (row["lower"] is not None and value < rational(row["lower"])) or (
                row["upper"] is not None and value > rational(row["upper"])):
            failed_rows.append(index)
            failed_kinds[row["kind"]] = failed_kinds.get(row["kind"], 0) + 1
    return {"feasible": not failed_variables and not failed_rows,
            "variables_checked": 325, "rows_checked": len(model["constraints"]),
            "integrality_relaxed": relaxed, "failed_variable_indices": failed_variables,
            "failed_row_indices": failed_rows, "failed_row_kinds": failed_kinds,
            "objective": str(sum((values[v] * c for v, c in model["objective"]), Fraction()))}


def fixed_weight_rows(model, graph):
    """Substitute fixed E and exact z=E*x into independently built model rows."""
    constants, heads = {}, {}
    for u, v, index in model["edges"]:
        constants[index] = int(v in graph[u])
    for vertex, index in enumerate(model["weights"]):
        heads[index] = vertex
    for u, v, index in model["products"]:
        if v in graph[u]:
            heads[index] = v
        else:
            constants[index] = 0
    result = []
    for row in model["constraints"]:
        constant, coefficients = 0, [0] * N
        for index, coefficient in row["terms"]:
            if index in constants:
                constant += coefficient * constants[index]
            else:
                coefficients[heads[index]] += coefficient
        lower = None if row["lower"] is None else rational(row["lower"]) - constant
        upper = None if row["upper"] is None else rational(row["upper"]) - constant
        if not any(coefficients):
            require((lower is None or lower <= 0) and (upper is None or upper >= 0),
                    "fixed graph contradicts constant model row")
            continue
        result.append({"coefficients": coefficients, "lower": None if lower is None else str(lower),
                       "upper": None if upper is None else str(upper)})
    return result


def certificate_child(request_path, directory):
    """Produce fixed-graph LP certificates; no mathematical verdict is trusted here."""
    same(request_path.parent, directory, "certificate request directory")
    same(request_path.name, "request.json", "certificate request filename")
    require(directory.is_dir() and {path.name for path in directory.iterdir()} <= {
            "request.json", "stdout.log", "stderr.log"}, "refusing preexisting certificate records")
    require(platform.python_version() == "3.14.3", "certificate child Python version")
    same(digest(Path(sys.executable)), SAGE_PYTHON_SHA, "certificate child executable bytes")
    request = load(request_path)
    same(request["source_sha256"], digest(Path(__file__).resolve()), "certificate child source changed")
    same(request["schema"], "ch77-cover-lift-certificate-request-v1", "certificate request schema")
    graph = adjacency(request["graph"], N)
    state = {"schema": "ch77-cover-lift-certificate-progress-v1", "source_sha256": request["source_sha256"],
             "request_sha256": digest(request_path), "lp_calls_started": 0, "lp_calls_completed": 0,
             "stage": "sage_import", "certificates": {}, "errors": {},
             "runtime": {"python_version": platform.python_version(), "executable": binding(Path(sys.executable))}}
    progress = directory / "progress.json"

    def save(stage):
        state["stage"] = stage
        state["prepared_monotonic"] = time.monotonic()
        json_checkpoint(progress, state)

    save("sage_import")
    try:
        from sage.all import MixedIntegerLinearProgram, QQ
        from sage.env import SAGE_VERSION, SAGE_DATE
        state["runtime"].update(sage_version=SAGE_VERSION, sage_date=SAGE_DATE)
        same(SAGE_VERSION, "10.9", "certificate Sage version")
        same(SAGE_DATE, "2026-05-04", "certificate Sage date")
        for kind in ("ordered", "primal", "dual"):
            save(kind + "_model")
            try:
                program = MixedIntegerLinearProgram(maximization=kind == "dual", solver="PPL")
                weight = program.new_variable(nonnegative=True)
                program.set_objective(sum(weight[v] for v in range(N)))
                if kind == "ordered":
                    for v in range(N):
                        program.add_constraint(weight[v], max=1)
                    for row in request["ordered_rows"]:
                        value = sum(coefficient * weight[v] for v, coefficient in enumerate(row["coefficients"])
                                    if coefficient)
                        lower = None if row["lower"] is None else QQ(row["lower"])
                        upper = None if row["upper"] is None else QQ(row["upper"])
                        program.add_constraint(value, min=lower, max=upper)
                elif kind == "primal":
                    for row in graph:
                        program.add_constraint(sum(weight[v] for v in row), min=1)
                else:
                    for head in range(N):
                        owners = [owner for owner in range(N) if head in graph[owner]]
                        if owners:
                            program.add_constraint(sum(weight[owner] for owner in owners), max=1)
                state["lp_calls_started"] += 1
                save(kind + "_solve")
                started = time.monotonic()
                objective = Fraction(str(program.solve()))
                state["lp_calls_completed"] += 1
                values = [Fraction(str(program.get_values(weight[v]))) for v in range(N)]
                certificate = {"kind": kind, "weights": list(map(str, values)),
                               "objective": str(objective), "solve_seconds": time.monotonic() - started}
                state["certificates"][kind] = certificate
                save(kind + "_complete")
            except Exception as error:
                state["errors"][kind] = {"type": type(error).__name__, "message": str(error),
                                          "scope": "No exact infeasibility or optimality certificate is inferred."}
                save(kind + "_uncertified")
        save("finished")
        json_checkpoint(directory / "result.json", state)
    except Exception as error:
        state["errors"]["child"] = {"type": type(error).__name__, "message": str(error)}
        save("error")
        json_checkpoint(directory / "result.json", state)


def group_exists(pgid):
    try:
        os.killpg(pgid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def stop_child(process, reason, events):
    def send(sig):
        event = {"signal": signal.Signals(sig).name, "reason": reason, "monotonic": time.monotonic()}
        try:
            os.killpg(process.pid, sig)
            event["status"] = "SENT"
        except ProcessLookupError:
            event["status"] = "GROUP_ABSENT"
        events.append(event)

    if process.poll() is None or group_exists(process.pid):
        send(signal.SIGTERM)
        deadline = time.monotonic() + 1
        while time.monotonic() < deadline and (process.poll() is None or group_exists(process.pid)):
            time.sleep(0.02)
        if process.poll() is None or group_exists(process.pid):
            send(signal.SIGKILL)
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline and (process.poll() is None or group_exists(process.pid)):
        time.sleep(0.02)
    code = process.poll()
    if code is not None:
        code = process.wait(timeout=0)
    return {"return_code": code, "leader_reaped": code is not None,
            "process_group_exists": group_exists(process.pid)}


def observed_bytes(directory):
    total = 0
    for path in directory.iterdir():
        try:
            if path.is_file():
                total += path.stat().st_size
        except FileNotFoundError:
            pass
    return total


def produce_certificates(graph, model, directory):
    """One conditional child invocation, including startup in its external deadline."""
    global SUPERVISING_CHILD
    require(not directory.exists(), "certificate directory already exists")
    directory.mkdir()
    source = Path(__file__).resolve()
    same(digest(SAGE), SAGE_SHA, "Sage launcher changed")
    same(digest(SAGE_PYTHON), SAGE_PYTHON_SHA, "Sage Python changed")
    request = {"schema": "ch77-cover-lift-certificate-request-v1", "source_sha256": digest(source),
               "graph": graph, "ordered_rows": fixed_weight_rows(model, graph),
               "maximum_lp_calls": 3, "wall_seconds": CERTIFICATE_SECONDS}
    request_path = directory / "request.json"
    json_new(request_path, request)
    command = [str(SAGE), "-python", str(source), "--certificate-child", str(request_path),
               "--certificate-directory", str(directory)]
    environment = os.environ.copy()
    environment.update(ENVIRONMENT)
    started = time.monotonic()
    deadline = started + CERTIFICATE_SECONDS
    process, events, maximum = None, [], 0
    reason, error = "NOT_LAUNCHED", None
    terminal_process = {"return_code": None, "leader_reaped": False, "process_group_exists": False}
    # Parent signals become stop requests throughout launch and cleanup, so an
    # alarm cannot unwind a half-completed process-group reap.
    SUPERVISING_CHILD = True
    try:
        with (directory / "stdout.log").open("xb") as stdout, (directory / "stderr.log").open("xb") as stderr:
            process = subprocess.Popen(command, cwd=HERE.parent, env=environment, stdin=subprocess.DEVNULL,
                                       stdout=stdout, stderr=stderr, start_new_session=True)
            while True:
                if PARENT_SIGNALS:
                    reason, error = "PARENT_INTERRUPTED", "Parent signal requested stop: " + str(PARENT_SIGNALS)
                    break
                if time.monotonic() >= deadline:
                    reason = "DEADLINE"
                    break
                maximum = max(maximum, observed_bytes(directory))
                if maximum >= MAX_BYTES:
                    reason = "ARTIFACT_CAP"
                    break
                if process.poll() is not None:
                    reason = "WORKER_EXITED"
                    break
                time.sleep(min(0.02, max(0, deadline - time.monotonic())))
    except BaseException:
        reason, error = "PARENT_INTERRUPTED", traceback.format_exc()
    finally:
        try:
            if process is not None:
                terminal_process = stop_child(process, reason, events)
        finally:
            SUPERVISING_CHILD = False
        if PARENT_SIGNALS:
            reason, error = "PARENT_INTERRUPTED", "Parent signal requested stop: " + str(PARENT_SIGNALS)
    terminal = {"schema": "ch77-cover-lift-certificate-terminal-v1", "status": reason,
                "command": command, "environment": ENVIRONMENT, "started_monotonic": started,
                "deadline_monotonic": deadline, "lifecycle_seconds": time.monotonic() - started,
                "maximum_observed_bytes": maximum, "byte_cap": MAX_BYTES,
                "process": terminal_process, "signals": events, "error": error,
                "source_sha256": digest(source), "request_sha256": digest(request_path),
                "artifact_sha256": {path.name: digest(path) for path in sorted(directory.iterdir()) if path.is_file()},
                "artifact_size_bytes": {path.name: path.stat().st_size for path in sorted(directory.iterdir())
                                        if path.is_file()}}
    json_new(directory / "terminal.json", terminal)
    require(not terminal_process["process_group_exists"] and (process is None or terminal_process["leader_reaped"]),
            "certificate child cleanup incomplete")
    if error is not None:
        raise RuntimeError("certificate supervisor interrupted after cleanup: " + error)
    return terminal


def local_binding(directory, saved):
    path = Path(saved["path"])
    same(path.parent.resolve(), directory, "artifact binding escapes archive")
    require(not path.is_symlink(), "symlinked artifact binding")
    return absolute_binding(saved)


def evaluation_adapter(model, values, relaxed):
    detailed = evaluate_model(model, values, relaxed)
    bounds = [i for i, (value, variable) in enumerate(zip(values, model["variables"]))
              if not rational(variable["lower"]) <= value <= rational(variable["upper"])]
    integers = [i for i, (value, variable) in enumerate(zip(values, model["variables"]))
                if not relaxed and variable["kind"] == "binary" and value not in (0, 1)]
    saved_shape = {"integrality_relaxed": relaxed, "violated_variable_bounds": bounds,
                   "violated_integrality": integers,
                   "violated_constraint_indices": detailed["failed_row_indices"],
                   "feasible": detailed["feasible"]}
    return saved_shape, detailed


def controls_check(directory, record, target, auxiliary):
    same(record["schema"], "ch77-cover-lift-controls-v1", "controls schema")
    same(record["solver_calls"], 0, "literal controls use no solver")
    same(record["lp_calls"], 0, "literal controls use no LP")
    same(record["controls_are_target_seeds"], False, "controls are not search starts")
    specifications = [
        ("C13_step123", "model.json", target,
         [sorted((u + step) % N for step in (1, 2, 3)) for u in range(N)],
         [Fraction(1, 3)] * N, [Fraction(1, 3)] * N),
        ("nonuniform_C5_substitution_padded13", "control_model.json", auxiliary,
         [[1], [2], [4, 5, 6, 7, 8], [0], [3, 5], [3, 6], [3, 7], [3, 8], [3, 4],
          [0], [0], [0], [0]],
         [Fraction(1)] * 3 + [Fraction(4, 5)] + [Fraction(1, 5)] * 5 + [Fraction()] * 4,
         [Fraction(1), Fraction(1), Fraction(4, 5), Fraction(1)] + [Fraction(1, 5)] * 5 + [Fraction()] * 4)]
    same(len(record["literal_controls"]), 2, "literal graph control count")
    literals = []
    for case, (name, filename, model, graph, primal, dual) in zip(record["literal_controls"], specifications):
        same(case["name"], name, "literal graph identity")
        same(local_binding(directory, case["model"]).name, filename, "literal model binding")
        same(case["adjacency"], graph, "complete literal graph")
        adjacency(graph, N)
        actual_girth = girth(graph)
        same(actual_girth, 5, "literal control actual girth")
        same(vector(case["primal"], N), primal, "literal primal")
        same(vector(case["dual"], N), dual, "literal dual")
        loads = [sum((primal[v] for v in row), Fraction()) for row in graph]
        incoming = [sum((dual[u] for u in range(N) if v in graph[u]), Fraction()) for v in range(N)]
        require(min(primal + dual) >= 0 and loads == [1] * N and max(incoming) <= 1,
                "literal exact primal/dual feasibility")
        same(sum(primal, Fraction()), sum(dual, Fraction()), "literal primal/dual objective equality")
        same(vector(case["primal_row_loads"], N), loads, "literal primal loads")
        same(vector(case["dual_column_loads"], N), incoming, "literal dual loads")
        same(rational(case["exact_full_cover"]), sum(primal, Fraction()), "literal cover optimum")
        values = exact_assignment(model, graph, primal)
        same(vector(case["assignment"], 325), values, "complete literal model assignment")
        saved_shape, detailed = evaluation_adapter(model, values, False)
        same(case["evaluation"], saved_shape, "literal full-row evaluation")
        require(detailed["feasible"], "literal model infeasible")
        literals.append({"name": name, "girth": actual_girth, "exact_full_cover": str(sum(primal)),
                         "evaluation": detailed})
    same(len(record["relaxation_controls"]), 2, "relaxation control count")
    relaxations = []
    for case, (name, weight, expected) in zip(record["relaxation_controls"],
            (("LP_relaxation_117_47", Fraction(9, 47), True),
             ("old_uniform_13_12", Fraction(1, 12), False))):
        same(case["name"], name, "relaxation control identity")
        same(local_binding(directory, case["model"]).name, "model.json", "relaxation model binding")
        values = [Fraction(1, 12)] * 325
        for index in target["weights"]:
            values[index] = weight
        same(vector(case["assignment"], 325), values, "complete rational relaxation witness")
        saved_shape, detailed = evaluation_adapter(target, values, True)
        same(case["evaluation"], saved_shape, "relaxation full-row evaluation")
        same(detailed["feasible"], expected, "relaxation witness verdict")
        same(rational(case["total_weight"]), N * weight, "relaxation objective")
        relaxations.append({"name": name, "evaluation": detailed})
    return {"literal_controls": literals, "relaxation_controls": relaxations,
            "model_rows_per_assignment": 10376, "complete_assignments": 4,
            "literal_solver_or_LP_calls": 0, "historical_mathematical_suites_replayed": 0}


def archive_check(directory):
    require(directory.is_dir(), "worker archive unavailable")
    files = sorted(directory.iterdir())
    require(all(path.is_file() and not path.is_symlink() for path in files), "archive must be flat regular files")
    freeze, supervisor, terminal = (load(directory / name) for name in
                                    ("bindings.json", "supervisor.json", "terminal.json"))
    same(freeze["schema"], "ch77-cover-lift-freeze-v1", "freeze schema")
    same(freeze["baseline_commit"], BASELINE, "selected baseline")
    same(freeze["target"], TARGET, "selected target")
    same(freeze["limits"], LIMITS, "selected resource allocation")
    entries = freeze["sources"] + freeze["tools"] + freeze["inputs"]
    paths = [absolute_binding(item) for item in entries]
    require(len(set(paths)) == len(paths), "duplicate frozen binding")
    sources = {HERE / name for name in ("direction_cover_lift.py", "direction_cover_lift_run.py",
        "direction_cover_lift_accept.py", "direction_cover_lift_run.md", "direction_cover_lift.md",
        "direction_kernel_global_run.py", "direction_joint_tight.md", "direction_sms_proof_result.md")}
    require(sources <= {Path(item["path"]) for item in freeze["sources"]}, "required source bundle")
    optimize = SAGE_PYTHON.parent.parent / "lib/python3.14/site-packages/scipy/optimize"
    tools = {SAGE, SAGE_PYTHON, optimize / "_milp.py", optimize / "_highspy/_highs_wrapper.py",
             optimize / "_highspy/_core.cpython-314-darwin.so",
             optimize / "_highspy/_highs_options.cpython-314-darwin.so"}
    same({Path(item["path"]) for item in freeze["tools"]}, tools, "required runtime tool bundle")
    inputs = {HERE / "direction_sms_proof_accept.json", HERE.parent / "output/sms-thirteen-check.json"}
    require(inputs <= {Path(item["path"]) for item in freeze["inputs"]}, "required accepted premise inputs")
    for path in inputs:
        same(digest(path), INPUT_HASHES[path.name], "pinned historical input bytes")
    premise = load(HERE / "direction_sms_proof_accept.json")
    same(premise["status"], "CHECKED_SAVED_EVIDENCE", "accepted small-order premise receipt")
    same(premise["verified_fixed_cnf"], True, "premise fixed formula lacks verified proof")
    same(supervisor["schema"], "ch77-cover-lift-supervisor-v1", "supervisor schema")
    same(terminal["schema"], supervisor["schema"], "terminal schema")
    # The supervisor reserializes the original freeze. Bind both its raw input
    # bytes and the archived semantic copy without requiring identical spacing.
    original_freeze = HERE / "direction_cover_lift_freeze.json"
    same(digest(original_freeze), supervisor["freeze_sha256"], "actual original freeze bytes")
    same(load(original_freeze), freeze, "original and archived semantic freeze")
    same(supervisor["python_version"], "3.13.2", "supervisor Python version")
    same(digest(Path(supervisor["executable"])), supervisor["executable_sha256"], "supervisor runtime bytes")
    same(supervisor["restarts"], 0, "no supervisor restart")
    same(supervisor["environment"], ENVIRONMENT, "single-thread worker environment")
    for key in ("wall_seconds", "byte_cap", "solver_seconds"):
        same(supervisor[key], LIMITS[key], "supervisor allocation: " + key)
    start = finite_time(supervisor["started_monotonic"], "supervisor start")
    same(supervisor["deadline_monotonic"], start + 60, "fixed external deadline")
    same(terminal["started_monotonic"], start, "terminal clock origin")
    same(terminal["deadline_monotonic"], start + 60, "terminal deadline")
    command = [str(SAGE), "-python", str(HERE / "direction_cover_lift.py"), "--out", str(directory),
               "--bindings", str(directory / "bindings.json"), "--supervisor-start-monotonic", str(start),
               "--wall-seconds", "60.0", "--byte-cap", str(MAX_BYTES), "--solver-seconds", "45.0"]
    same(supervisor["argv"], command, "worker exact command")
    require(terminal["status"] in {"WORKER_EXITED", "DEADLINE", "ARTIFACT_CAP", "SUPERVISOR_ERROR",
            "EXTERNAL_INTERRUPT", "NOT_LAUNCHED"}, "terminal status")
    require(not terminal["process"]["process_group_exists"], "worker descendant group remains alive")
    if terminal["process"]["return_code"] is not None:
        require(terminal["process"]["leader_reaped"], "worker leader not reaped")
    same(terminal["mathematical_acceptance_claim"], False, "supervisor mathematical claim")
    hashes = {path.name: digest(path) for path in files if path.name != "terminal.json"}
    sizes = {path.name: path.stat().st_size for path in files if path.name != "terminal.json"}
    same(terminal["artifact_sha256"], hashes, "complete terminal hash inventory")
    same(terminal["artifact_size_bytes"], sizes, "complete terminal byte inventory")
    hashes["terminal.json"] = digest(directory / "terminal.json")
    allowed = {"bindings.json", "supervisor.json", "stdout.log", "stderr.log", "terminal.json", "manifest.json",
               "progress.json", "model.json", "control_model.json", "controls.json", "raw.json",
               "incumbent.json", "result.json"}
    require(all(name in allowed or (name.endswith(".tmp") and name[:-4] in allowed) for name in hashes),
            "unexpected worker artifact")
    return {"freeze": freeze, "supervisor": supervisor, "terminal": terminal, "hashes": hashes,
            "artifact_bytes_including_terminal": sum(path.stat().st_size for path in files),
            "historical_mathematical_suites_replayed": 0}


def saved_worker_check(directory, archive):
    manifest = load(directory / "manifest.json") if (directory / "manifest.json").exists() else None
    progress = load(directory / "progress.json") if (directory / "progress.json").exists() else None
    result = load(directory / "result.json") if (directory / "result.json").exists() else None
    target = auxiliary = controls = raw = None
    if (directory / "model.json").exists():
        target = model_check(load(directory / "model.json"), BUDGET)
    if (directory / "control_model.json").exists():
        auxiliary = model_check(load(directory / "control_model.json"), Fraction(5))
    if (directory / "controls.json").exists():
        require(target is not None and auxiliary is not None, "literal controls lack complete models")
        controls = controls_check(directory, load(directory / "controls.json"), target, auxiliary)
    if manifest is not None:
        same(manifest["schema"], "ch77-cover-lift-worker-v1", "worker schema")
        same(absolute_binding(manifest["source"]), HERE / "direction_cover_lift.py", "worker source")
        same(local_binding(directory, manifest["bindings_file"]).name, "bindings.json", "worker freeze copy")
        same(manifest["target"], TARGET, "worker target")
        same(manifest["limits"], LIMITS, "worker limits")
        same(manifest["solver_options"], OPTIONS, "worker solver options")
        require(type(manifest["solver_options"]["parallel"]) is bool, "parallel option must be Boolean")
        same(manifest["supervisor_start_monotonic"], archive["supervisor"]["started_monotonic"], "worker clock origin")
        same(manifest["exact_incumbent_acceptance_in_worker"], False, "numeric worker must not claim exact acceptance")
        same(manifest["runtime"]["python"], "3.14.3", "worker Python version")
        same(absolute_binding(manifest["runtime"]["executable"]).resolve(), SAGE_PYTHON.resolve(), "worker executable")
        if "freeze" in manifest:
            same(manifest["freeze"], archive["freeze"], "worker full frozen bindings")
        for key, name in (("model", "model.json"), ("control_model", "control_model.json"),
                          ("controls", "controls.json"), ("raw", "raw.json"), ("incumbent", "incumbent.json")):
            if key in manifest:
                same(local_binding(directory, manifest[key]).name, name, "worker artifact pointer")
        if "variables" in manifest:
            same(manifest["variables"], 325, "worker variable count")
            same(manifest["constraints"], 10376, "worker row count")
        if "solver_modules" in manifest["runtime"]:
            runtime = manifest["runtime"]
            same(runtime["sage_version"], "10.9", "worker Sage version")
            same(runtime["sage_date"], "2026-05-04", "worker Sage date")
            for key in ("numpy_version", "scipy_version"):
                require(type(runtime[key]) is str and runtime[key], "recorded numeric runtime version")
            expected_modules = {Path(item["path"]).resolve() for item in archive["freeze"]["tools"]
                                if Path(item["path"]) not in (SAGE, SAGE_PYTHON)}
            same({absolute_binding(item).resolve() for item in runtime["solver_modules"]}, expected_modules,
                 "actual imported numeric solver modules")
        if "sparse_matrix" in manifest:
            require(target is not None, "sparse matrix metadata without model")
            same(manifest["sparse_matrix"], {"format": "csc", "shape": [10376, 325],
                 "nonzero_entries": sum(len(row["terms"]) for row in target["constraints"])},
                 "independent sparse matrix dimensions and nonzero count")
    if (directory / "raw.json").exists():
        require(manifest is not None and target is not None and controls is not None,
                "returned numeric result before complete model and selected controls")
        raw = load(directory / "raw.json")
        same(local_binding(directory, raw["model"]).name, "model.json", "numeric result model binding")
        same(raw["options"], OPTIONS, "actual numeric options")
        require(type(raw["options"]["parallel"]) is bool, "raw parallel option type")
        start = finite_time(raw["started_monotonic"], "solver start")
        end = finite_time(raw["finished_monotonic"], "solver finish")
        require(start >= archive["supervisor"]["started_monotonic"] and end >= start, "solver timing order")
        same(raw["solver_seconds"], end - start, "solver elapsed interval")
        same(manifest["solver_started_monotonic"], start, "manifest solver start")
        same(raw["global_optimality_certified"], False, "numeric optimum is not a certificate")
        same(raw["infeasibility_certified"], False, "numeric infeasibility is not a certificate")
        require(type(raw["status"]) is int and type(raw["message"]) is str and type(raw["success"]) is bool,
                "raw SciPy status schema")
        for key in ("fun", "mip_node_count", "mip_dual_bound", "mip_gap"):
            value = raw[key]
            require(value is None or type(value) in (int, float) or value in ("inf", "-inf", "nan"),
                    "raw numeric field schema")
        if raw["x"] is not None:
            require(type(raw["x"]) is list and len(raw["x"]) == 325, "full raw assignment dimension")
    records = {"progress": progress, "result": result}
    counters = {}
    for name, record in records.items():
        if record is None:
            continue
        started = integer(record["solver_calls_started"], "saved solver-start count", 0)
        returned = integer(record["solver_calls_returned"], "saved solver-return count", 0)
        require(returned <= started <= 1, "only one target MILP call is selected")
        same(record["lp_calls_started"], 0, "worker must not invoke exact LP")
        finite_time(record["elapsed_seconds"], "worker record elapsed time")
        if returned:
            require(raw is not None, "returned count lacks complete raw record")
        if started:
            require(manifest is not None and "solver_started_monotonic" in manifest,
                    "started count lacks committed invocation metadata")
        counters[name] = {key: record[key] for key in
                          ("solver_calls_started", "solver_calls_returned", "lp_calls_started")}
    if result is not None:
        same(result["schema"], "ch77-cover-lift-worker-result-v1", "worker result schema")
        require(result["status"] in {"SOLVER_RETURNED", "ERROR"}, "worker result status")
        for key in ("global_optimality_certified", "infeasibility_certified", "counterexample_certified"):
            same(result[key], False, "numeric worker certificate claim")
        require(progress is not None and progress["stage"] == "worker_finished", "result without terminal progress")
        same(counters["progress"], counters["result"], "terminal worker counters")
        if result["status"] == "SOLVER_RETURNED":
            require(raw is not None and result["solver_calls_returned"] == 1, "normal result lacks complete return")
        else:
            require(result["error"] is not None, "worker error lacks diagnostic")
        excluded = {"result.json", "terminal.json", "supervisor.json", "stdout.log", "stderr.log"}
        same(set(result["artifact_inventory"]), set(archive["hashes"]) - excluded, "finished worker inventory scope")
        for name, saved in result["artifact_inventory"].items():
            same(local_binding(directory, saved).name, name, "worker inventory identity")
    return {"model": target, "controls": controls, "manifest": manifest, "progress": progress,
            "result": result, "raw": raw, "reported_counters": counters,
            "raw_return_independently_present": raw is not None,
            "counter_scope": "Atomic saved instrumentation; an unwritten return is not promoted to evidence."}


def incumbent_check(directory, worker):
    raw = worker["raw"]
    outcome = {"status": "NO_RETURNED_VECTOR", "graph_and_cover_certified_from_floats": False}
    if raw is None or raw["x"] is None:
        require(not (directory / "incumbent.json").exists(), "incumbent file without complete raw vector")
        return None, outcome
    values = raw["x"]
    if not all(type(value) in (int, float) and isfinite(value) for value in values):
        outcome["status"] = "NONFINITE_RETURNED_VECTOR"
        require(not (directory / "incumbent.json").exists(), "saved incumbent uses nonfinite values")
        return None, outcome
    if not all(min(abs(values[i]), abs(values[i] - 1)) <= 1e-6 for _, _, i in worker["model"]["edges"]):
        outcome["status"] = "NONINTEGRAL_RETURNED_ADJACENCY"
        require(not (directory / "incumbent.json").exists(), "saved incumbent violates adjacency tolerance")
        return None, outcome
    graph = [[v for u, v, i in worker["model"]["edges"] if u == owner and values[i] > 0.5]
             for owner in range(N)]
    if (directory / "incumbent.json").exists():
        saved = load(directory / "incumbent.json")
        same(saved["adjacency"], graph, "worker decoded adjacency")
        same(local_binding(directory, saved["raw"]).name, "raw.json", "incumbent raw binding")
        same(saved["adjacency_tolerance"], 1e-6, "incumbent rounding tolerance")
        same(saved["numeric_cover"], [values[i] for i in worker["model"]["weights"]], "numeric cover identity")
        same(saved["graph_and_cover_certified"], False, "floating incumbent must not claim exact certification")
    adjacency(graph, N, sinkless=False)
    outcome.update(status="ADJACENCY_DECODED", adjacency=graph,
                   adjacency_sha256=sha256(json.dumps(graph, separators=(",", ":")).encode()).hexdigest(),
                   outdegree=list(map(len, graph)),
                   indegree=[sum(v in row for row in graph) for v in range(N)],
                   saved_incumbent_file_present=(directory / "incumbent.json").exists())
    actual = girth(graph)
    outcome["girth_bfs_and_boolean"] = actual
    if not all(graph) or actual is None or actual < 5:
        outcome["status"] = "DECODED_GRAPH_OUTSIDE_HARD_DOMAIN"
        return None, outcome
    outcome["status"] = "EXACT_GRAPH_VALID_COVER_UNCERTIFIED"
    return graph, outcome


def check_generated_certificates(directory, terminal, graph, model):
    same(load(directory / "terminal.json"), terminal, "certificate terminal publication")
    paths = sorted(path for path in directory.iterdir() if path.name != "terminal.json")
    require(all(path.is_file() and not path.is_symlink() for path in paths), "certificate archive file scope")
    same({path.name: digest(path) for path in paths}, terminal["artifact_sha256"], "certificate archive hashes")
    same({path.name: path.stat().st_size for path in paths}, terminal["artifact_size_bytes"], "certificate archive sizes")
    request = load(directory / "request.json")
    same(request["graph"], graph, "fixed certificate graph identity")
    same(request["ordered_rows"], fixed_weight_rows(model, graph), "fixed certificate exact model rows")
    same(digest(directory / "request.json"), terminal["request_sha256"], "fixed certificate request bytes")
    record_path = directory / "result.json" if (directory / "result.json").exists() else directory / "progress.json"
    if not record_path.exists():
        return {"status": "NO_ATOMIC_CERTIFICATE_RECORD", "LP_calls_reported": None,
                "exact_model_feasible": False, "complete_graph_cover_certified": False,
                "compact_counterexample_verified": False, "certificates_checked": {}}
    record = load(record_path)
    same(record["schema"], "ch77-cover-lift-certificate-progress-v1", "certificate child record schema")
    same(record["source_sha256"], digest(Path(__file__).resolve()), "certificate source identity")
    same(record["request_sha256"], terminal["request_sha256"], "certificate input identity")
    same(record["runtime"]["python_version"], "3.14.3", "certificate child Python")
    same(absolute_binding(record["runtime"]["executable"]).resolve(), SAGE_PYTHON.resolve(), "certificate runtime")
    if "sage_version" in record["runtime"]:
        same(record["runtime"]["sage_version"], "10.9", "certificate child Sage")
        same(record["runtime"]["sage_date"], "2026-05-04", "certificate child Sage date")
    started = integer(record["lp_calls_started"], "certificate LP starts", 0)
    completed = integer(record["lp_calls_completed"], "certificate LP returns", 0)
    require(completed <= started <= 3, "fixed-graph LP allocation")
    require(set(record["certificates"]) <= {"ordered", "primal", "dual"}, "unexpected certificate kind")
    require(len(record["certificates"]) <= completed, "certificate without a saved LP return")
    certificates, vectors = {}, {}
    for kind, saved in record["certificates"].items():
        same(saved["kind"], kind, "certificate kind")
        values = vector(saved["weights"], N)
        require(min(values) >= 0, "negative exact certificate weight")
        mass = sum(values, Fraction())
        same(rational(saved["objective"]), mass, "exact certificate objective")
        finite_time(saved["solve_seconds"], "exact LP duration")
        certificate = {"weights": list(map(str, values)), "mass": str(mass)}
        if kind == "ordered":
            evaluation = evaluate_model(model, exact_assignment(model, graph, values))
            require(evaluation["feasible"], "exact ordered cover falsifies reconstructed parent model")
            certificate["full_model_evaluation"] = evaluation
        elif kind == "primal":
            loads = [sum((values[v] for v in row), Fraction()) for row in graph]
            require(min(loads) >= 1, "ordinary full-cover primal infeasible")
            certificate["row_loads"] = list(map(str, loads))
        else:
            loads = [sum((values[u] for u in range(N) if v in graph[u]), Fraction()) for v in range(N)]
            require(max(loads) <= 1, "ordinary full-cover dual infeasible")
            certificate["column_loads"] = list(map(str, loads))
        certificates[kind], vectors[kind] = certificate, values
    full_optimum = None
    if "primal" in vectors and "dual" in vectors:
        same(sum(vectors["primal"], Fraction()), sum(vectors["dual"], Fraction()), "ordinary primal/dual gap")
        full_optimum = str(sum(vectors["primal"], Fraction()))
    supports = {}
    for kind in ("ordered", "primal"):
        if kind in vectors:
            support = positive_support(graph, vectors[kind])
            require(support["girth"] >= 5, "positive support lost hard girth")
            supports[kind] = {"positive_support": support, "structure": support_sink_components(support),
                              "full_cover_mass": str(sum(vectors[kind], Fraction()))}
    return {"status": "CHECKED_COMPLETED_RATIONAL_CERTIFICATES", "source_record": binding(record_path),
            "LP_calls_reported": {"started": started, "completed": completed}, "child_stage": record["stage"],
            "child_errors": record["errors"], "certificates_checked": certificates,
            "full_cover_optimum": full_optimum, "exact_model_feasible": "ordered" in vectors,
            "complete_graph_cover_certified": full_optimum is not None,
            "supports": supports,
            "compact_counterexample_verified": any(item["positive_support"]["compact_counterexample"]
                                                   for item in supports.values()),
            "cover_at_most_four_verified": any(sum(vectors[kind], Fraction()) <= 4
                                              for kind in ("ordered", "primal") if kind in vectors),
            "counter_scope": "Atomic child instrumentation; unsaved LP completions and failed solves are unresolved."}


def accept(directory, certificate_directory):
    archive = archive_check(directory)
    worker = saved_worker_check(directory, archive)
    graph, decoded = incumbent_check(directory, worker)
    child = None
    exact = {"status": "NO_VALID_INTEGRAL_INCUMBENT", "LP_calls_reported": {"started": 0, "completed": 0},
             "exact_model_feasible": False, "complete_graph_cover_certified": False,
             "compact_counterexample_verified": False, "certificates_checked": {}}
    if graph is not None:
        child = produce_certificates(graph, worker["model"], certificate_directory)
        exact = check_generated_certificates(certificate_directory, child, graph, worker["model"])
    # All original artifacts remain read-only, including the numerical vector.
    for name, expected in archive["hashes"].items():
        same(digest(directory / name), expected, "worker artifact changed during acceptance")
    return {"schema": "ch77-cover-lift-acceptance-v1", "status": "CHECKED_SAVED_EVIDENCE",
            "acceptor_sha256": digest(Path(__file__).resolve()), "python_version": platform.python_version(),
            "source_bindings": archive["freeze"], "artifact_sha256": archive["hashes"],
            "resource": {"worker_terminal": archive["terminal"],
                         "worker_artifact_bytes_including_terminal": archive["artifact_bytes_including_terminal"],
                         "acceptance_alarm_seconds": ACCEPT_SECONDS,
                         "conditional_certificate_seconds": CERTIFICATE_SECONDS},
            "model_reconstructed": worker["model"] is not None, "controls": worker["controls"],
            "reported_worker_counters": worker["reported_counters"], "worker_result": worker["result"],
            "raw_numeric_result": worker["raw"], "decoded_incumbent": decoded,
            "highs_console_banner_lines": [line for line in (directory / "stdout.log").read_text().splitlines()
                                           if line.startswith("Running HiGHS ")],
            "certificate_child_invocations": int(child is not None), "certificate_terminal": child,
            "exact_certification": exact, "historical_mathematical_suites_replayed": 0,
            "new_graph_search_calls_in_acceptance": 0, "global_optimality_certified": False,
            "infeasibility_certified": False, "expanded_graph_materialized": False,
            "counterexample_certified": False,
            "scope": "Complete saved model/control evidence and directly checked graph/rational certificates only. "
                     "A conditional fixed-graph Sage child supplies at most three LP certificates; all its returned "
                     "weights are checked independently. Numeric statuses and missing exact certificates prove no "
                     "exclusion. A compact counterexample flag still requires full ordinary graph export and "
                     "independent graph acceptance. No historical mathematical suite is replayed."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact_directory", type=Path, nargs="?")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--certificate-directory", type=Path, required=True)
    parser.add_argument("--certificate-child", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.certificate_child is not None:
        require(args.artifact_directory is None and args.output is None, "child invocation argument scope")
        certificate_child(args.certificate_child.resolve(), args.certificate_directory.resolve())
        return
    started = time.monotonic()
    def parent_signal(number, frame):
        if SUPERVISING_CHILD:
            PARENT_SIGNALS.append({"signal": signal.Signals(number).name, "monotonic": time.monotonic()})
            return
        if number == signal.SIGALRM:
            raise TimeoutError("120-second acceptance limit")
        raise KeyboardInterrupt("Acceptance interrupted")

    signal.signal(signal.SIGALRM, parent_signal)
    signal.setitimer(signal.ITIMER_REAL, ACCEPT_SECONDS)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, parent_signal)
    require(platform.python_version() == "3.13.2", "Use uv Python 3.13.2")
    require(args.artifact_directory is not None and args.output is not None, "parent requires archive and output")
    directory, output = args.artifact_directory.resolve(), args.output.resolve()
    certificates = args.certificate_directory.resolve()
    require(not output.exists() and not certificates.exists(), "refusing existing receipt or certificate directory")
    require(not output.is_relative_to(directory) and not certificates.is_relative_to(directory),
            "acceptance outputs must be outside original archive")
    require(not output.is_relative_to(certificates) and not directory.is_relative_to(certificates),
            "certificate archive must be separate from receipt and input")
    result = accept(directory, certificates)
    result["seconds_before_serialization"] = time.monotonic() - started
    json_new(output, result)
    signal.setitimer(signal.ITIMER_REAL, 0)
    print(json.dumps({"status": result["status"], "model_reconstructed": result["model_reconstructed"],
                      "certificate_child_invocations": result["certificate_child_invocations"],
                      "exact_model_feasible": result["exact_certification"]["exact_model_feasible"],
                      "compact_counterexample_verified": result["exact_certification"]["compact_counterexample_verified"],
                      "output_sha256": digest(output)}))


if __name__ == "__main__":
    main()
