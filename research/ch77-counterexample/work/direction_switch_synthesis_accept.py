"""Standalone acceptance of the one frozen reflection-synthesis batch.

Standard library only: reconstruct all semantic linear constraints, evaluate
saved assignments, and check literal graphs, exact similarity and certificates.
Raw protobuf bytes are hash-bound; logical checks use the complete JSON model
manifest and the text response. No generator, optimizer or solver is imported.
"""

from collections import Counter, deque
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import platform
import re
import signal
import time


ROOT = Path(__file__).resolve().parent
STEM = "direction_switch_synthesis"
N, D = 16, 12
LO, HI = -(1 << 63), (1 << 63) - 1
SOURCE_SHA = "e7710a3ca9915b36b3a84163bd4b0a2ab7e49ca985f0840838bcd692f9034937"
PROTOCOL_SHA = "8d37985a810b59690435e11e79634b8e268913840f71c231743130a25dc80f4c"
ORDER = [0, 1, 8, 9, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 15]
SUFFIX = {"model_text": ".model.pbtxt", "model_binary": ".model.pb",
          "model_manifest": ".model.json", "response_text": ".response.pbtxt",
          "response_binary": ".response.pb", "assignment": ".assignment.json"}


def digest(data):
    return sha256(data).hexdigest()


def fixed_parent():
    return [[v for v in range(N) if (ORDER[v] // 4 - ORDER[u] // 4) % 4 == 1]
            for u in range(N)]


def variables():
    arcs = [(u, v) for u in range(N) for v in range(N) if u != v]
    result = [{"name": f"{name}_{u}_{v}", "domain": [0, 1]}
              for name in ("A", "H") for u, v in arcs]
    result += [{"name": f"{name}_{j}_count_{k}", "domain": [0, 1]}
               for j in range(4, N) for name in ("B", "C") for k in (0, 2, 4)]
    result += [{"name": f"{name}_{u}", "domain": [1 if name == "x" else 0, D]}
               for name in ("x", "y", "z") for u in range(N)]
    result += [{"name": f"{name}_{u}_{v}", "domain": [0, D]}
               for name in ("Ax", "Ay", "Hz") for u, v in arcs]
    assert len(result) == 1320
    return result


def valid_domain(domain):
    assert domain and len(domain) % 2 == 0
    assert all(type(v) is int for v in domain)
    assert all(domain[i] <= domain[i + 1] for i in range(0, len(domain), 2))
    assert all(domain[i - 1] < domain[i] for i in range(2, len(domain), 2))


def inside(value, domain):
    return any(domain[i] <= value <= domain[i + 1] for i in range(0, len(domain), 2))


def canonical(constraint):
    assert set(constraint) == {"enforcement_literal", "linear"}
    linear = constraint["linear"]
    assert set(linear) == {"vars", "coeffs", "domain"}
    assert len(linear["vars"]) == len(linear["coeffs"])
    valid_domain(linear["domain"])
    coefficients = Counter()
    for index, value in zip(linear["vars"], linear["coeffs"]):
        assert type(index) is int and 0 <= index < 1320 and type(value) is int
        coefficients[index] += value
    terms = tuple(sorted((i, c) for i, c in coefficients.items() if c))
    domain = tuple(linear["domain"])
    # Sign normalization is needed only for zero equalities in this model.
    if terms and terms[0][1] < 0:
        assert domain == (0, 0)
        terms = tuple((i, -c) for i, c in terms)
    enforcement = tuple(sorted(constraint["enforcement_literal"]))
    assert all(type(v) is int and 0 <= (v if v >= 0 else -v - 1) < 552
               for v in enforcement)
    return enforcement, terms, domain


def expected_constraints(mode, names):
    index = {name: i for i, name in enumerate(names)}
    result, category = [], Counter()
    arcs = [(u, v) for u in range(N) for v in range(N) if u != v]

    def add(terms, lower, upper, label, enforce=None):
        pairs = list(terms.items())
        enforcement = [] if enforce is None else [index[enforce[0]] if enforce[1] else -index[enforce[0]] - 1]
        result.append(canonical({"enforcement_literal": enforcement,
                                 "linear": {"vars": [index[k] for k, _ in pairs],
                                            "coeffs": [v for _, v in pairs], "domain": [lower, upper]}}))
        category[label] += 1

    for u, v in arcs:
        if u < 4 and v < 4:
            add({f"A_{u}_{v}": 1}, 0, 0, "parent_independent_X")
            add({f"H_{u}_{v}": 1}, 0, 0, "child_independent_X")
        elif u >= 4 and v >= 4:
            add({f"H_{u}_{v}": 1, f"A_{u}_{v}": -1}, 0, 0, "outside_block_unchanged")
    for u, v in combinations(range(N), 2):
        add({f"A_{u}_{v}": 1, f"A_{v}_{u}": 1}, LO, 1, "parent_digon")
    for u, v, w in combinations(range(N), 3):
        for cycle in ((u, v, w), (u, w, v)):
            add({f"A_{cycle[i]}_{cycle[(i + 1) % 3]}": 1 for i in range(3)}, LO, 2, "parent_triangle")
    for j in range(4, N):
        for direction in ("B", "C"):
            pairs = [(i, j) if direction == "B" else (j, i) for i in range(4)]
            selectors = [f"{direction}_{j}_count_{k}" for k in (0, 2, 4)]
            add(dict.fromkeys(selectors, 1), 1, 1, "incidence_count_selector")
            for k, selector in zip((0, 2, 4), selectors):
                add({f"A_{u}_{v}": 1 for u, v in pairs}, k, k,
                    "incidence_count_selector", (selector, True))
            for u, v in pairs:
                add({f"H_{u}_{v}": 1, f"A_{u}_{v}": 1}, 1, 1,
                    "exact_reflection", (selectors[1], True))
                add({f"H_{u}_{v}": 1, f"A_{u}_{v}": -1}, 0, 0,
                    "exact_reflection", (selectors[1], False))
    for name in ("Ax", "Ay", "Hz"):
        for u, v in arcs:
            weight = f"x_{v}" if name == "Ax" else f"y_{u}" if name == "Ay" else f"z_{v}"
            arc = f"{'H' if name == 'Hz' else 'A'}_{u}_{v}"
            term = f"{name}_{u}_{v}"
            add({term: 1, weight: -1}, 0, 0, "exact_binary_integer_product", (arc, True))
            add({term: 1}, 0, 0, "exact_binary_integer_product", (arc, False))
    for u in range(N):
        add({f"Ax_{u}_{v}": 1 for v in range(N) if v != u}, D, D, "parent_tight_primal")
    for v in range(N):
        add({f"Ay_{u}_{v}": 1 for u in range(N) if u != v}, D, D, "parent_tight_dual")
    add({f"x_{u}": 1 for u in range(N)}, 48, 48, "parent_primal_mass")
    add({f"y_{u}": 1 for u in range(N)}, 48, 48, "parent_dual_mass")
    for u in range(N):
        add({f"Hz_{u}_{v}": 1 for v in range(N) if v != u}, D, HI, "child_primal_cover")
    add({f"z_{u}": 1 for u in range(N)}, LO, 48 if mode == "control4" else 47, "child_primal_mass")
    if mode != "target":
        graph = fixed_parent()
        for u, v in arcs:
            value = int(v in graph[u])
            add({f"A_{u}_{v}": 1}, value, value, "fixed_control_parent")
    return Counter(result), dict(category)


def evaluate(manifest, assignment):
    values = assignment["value_by_index"]
    assert assignment["name_by_index"] == [v["name"] for v in manifest["variables"]]
    assert len(values) == 1320 and all(type(v) is int for v in values)
    assert all(inside(value, variable["domain"]) for value, variable in zip(values, manifest["variables"]))
    active = 0
    for constraint in manifest["constraints"]:
        enforced = all(values[lit] == 1 if lit >= 0 else values[-lit - 1] == 0
                       for lit in constraint["enforcement_literal"])
        if enforced:
            linear = constraint["linear"]
            total = sum(values[i] * c for i, c in zip(linear["vars"], linear["coeffs"]))
            assert inside(total, linear["domain"])
            active += 1
    return dict(zip(assignment["name_by_index"], values)), active


def matrix(graph):
    n = len(graph)
    assert all(row == sorted(set(row)) and all(type(v) is int and 0 <= v < n for v in row) for row in graph)
    return [[int(v in graph[u]) for v in range(n)] for u in range(n)]


def multiply(a, b):
    columns = list(zip(*b))
    return [[sum(x * y for x, y in zip(row, column)) for column in columns] for row in a]


def reflection(graph):
    a = matrix(graph)
    assert len(a) == N and not any(a[i][j] for i in range(4) for j in range(4))
    m = [[(1 - 2 * int(i == j)) if i < 4 and j < 4 else 2 * int(i == j)
          for j in range(N)] for i in range(N)]
    assert multiply(m, m) == [[4 * int(i == j) for j in range(N)] for i in range(N)]
    scaled = multiply(multiply(m, a), m)
    assert all(v % 4 == 0 and v // 4 in (0, 1) for row in scaled for v in row)
    h = [[v // 4 for v in row] for row in scaled]
    literal = [row[:] for row in a]
    for j in range(4, N):
        for pairs in ([(i, j) for i in range(4)], [(j, i) for i in range(4)]):
            count = sum(a[u][v] for u, v in pairs)
            assert count in (0, 2, 4)
            for u, v in pairs:
                literal[u][v] = 1 - a[u][v] if count == 2 else a[u][v]
    assert literal == h
    traces_a, traces_h = [], []
    pa = ph = [[int(i == j) for j in range(N)] for i in range(N)]
    for _ in range(N):
        pa, ph = multiply(pa, a), multiply(ph, h)
        traces_a.append(sum(pa[i][i] for i in range(N)))
        traces_h.append(sum(ph[i][i] for i in range(N)))
    assert traces_a == traces_h
    return [[v for v in range(N) if h[u][v]] for u in range(N)], {
        "scaled_reflection_matrix": m, "M_squared_equals_4I": True,
        "MAM_equals_4H_entries_checked": N * N, "literal_reflection_agrees": True,
        "trace_A_powers_1_to_16": traces_a, "trace_H_powers_1_to_16": traces_h}


def graph_check(graph):
    n = len(graph)
    adjacency = matrix(graph)
    assert all(row and u not in row for u, row in enumerate(graph))
    shortest = None
    for root in range(n):
        paths, queue = {root: [root]}, deque([root])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == root and (shortest is None or len(paths[u]) < len(shortest)):
                    shortest = paths[u]
                elif v not in paths:
                    paths[v] = paths[u] + [v]
                    queue.append(v)
    assert shortest is not None
    power = [[int(i == j) for j in range(n)] for i in range(n)]
    for length in range(1, n + 1):
        power = [[int(value > 0) for value in row] for row in multiply(power, adjacency)]
        if any(power[i][i] for i in range(n)):
            break
    assert length == len(shortest) and length >= 4
    assert all(shortest[(i + 1) % length] in graph[shortest[i]] for i in range(length))
    induced_cycle = [[j for j, v in enumerate(shortest) if v in graph[u]] for u in shortest]
    assert induced_cycle == [[(i + 1) % length] for i in range(length)]
    return {"adjacency": graph, "adjacency_sha256": digest(json.dumps(graph, separators=(",", ":")).encode()),
            "outdegree": list(map(len, graph)), "indegree": [sum(row[v] for row in adjacency) for v in range(n)],
            "girth": length, "shortest_cycle": shortest,
            "induced_cycle_control": {"labels": shortest, "adjacency": induced_cycle,
                                      "exact_cover": str(length), "gap": "1"}}


def witness(mode, record, manifest, assignment):
    values, active = evaluate(manifest, assignment)
    a, h = ([[v for v in range(N) if v != u and values[f"{name}_{u}_{v}"]] for u in range(N)]
            for name in ("A", "H"))
    reflected, similarity = reflection(a)
    assert h == reflected
    checked = {name: graph_check(graph) for name, graph in (("A", a), ("H", h))}
    assert checked["A"]["girth"] == checked["H"]["girth"]
    p, q, z = ([values[f"{name}_{u}"] for u in range(N)] for name in ("x", "y", "z"))
    assert all(1 <= v <= D for v in p) and all(0 <= v <= D for v in q + z)
    assert sum(p) == sum(q) == 48 and sum(z) <= (48 if mode == "control4" else 47)
    assert all(sum(p[v] for v in row) == D for row in a)
    assert all(sum(q[u] for u in range(N) if v in a[u]) == D for v in range(N))
    loads = [sum(z[v] for v in row) for row in h]
    assert min(loads) >= D
    saved = record["verification"]
    assert saved["checked_variable_domains"] == 1320
    assert saved["checked_original_constraints"] == len(manifest["constraints"])
    assert saved["active_linear_constraints"] == active and saved["literal_reflection_verified"] is True
    for name, graph in (("A", a), ("H", h)):
        old = saved["graphs"][name]
        for key in ("adjacency", "adjacency_sha256", "outdegree", "indegree", "girth"):
            assert old[key] == checked[name][key]
        assert old["boolean_girth"] == checked[name]["girth"]
        cycle = old["shortest_cycle"]
        assert len(cycle) == len(set(cycle)) == checked[name]["girth"]
        assert all(cycle[(i + 1) % len(cycle)] in graph[u] for i, u in enumerate(cycle))
    certificate = saved["certificate"]
    assert certificate["denominator"] == D and certificate["parent_exact_optimum"] == "4"
    for key, vector in (("parent_primal", p), ("parent_dual", q), ("child_primal", z)):
        assert certificate[key + "_integer"] == vector
        assert certificate[key] == [str(F(v, D)) for v in vector]
    assert certificate["child_row_load_integer"] == loads
    assert certificate["child_cover_upper_bound"] == str(F(sum(z), D))
    assert certificate["child_optimality_claimed"] is False
    assert certificate["strict_full_graph_gain"] == (sum(z) < 48)
    if mode == "control4":
        assert a == fixed_parent() and sum(z) == 48
    return {"variables_checked": 1320, "constraints_checked": len(manifest["constraints"]),
            "active_linear_constraints": active, "graphs": checked, "similarity": similarity,
            "certificate": certificate, "full_graph_gain_lower_bound": str(4 - F(sum(z), D)),
            "parent_counterexample_cover": 4 <= checked["A"]["girth"] - 1,
            "child_counterexample_cover": F(sum(z), D) <= checked["H"]["girth"] - 1,
            "scope": "Parent optimum certified; child supplied cover is an upper bound, with no optimizer or expansion here"}


def accept():
    bindings = {}

    def read(name):
        data = (ROOT / name).read_bytes()
        bindings[name] = {"sha256": digest(data), "bytes": len(data)}
        return data

    assert digest(read(STEM + ".py")) == SOURCE_SHA
    assert digest(read(STEM + ".md")) == PROTOCOL_SHA
    read(STEM + "_accept.py")
    records, manifests, raw = {}, {}, {}
    expected_variables = variables()
    names = [v["name"] for v in expected_variables]
    for mode in ("control4", "control_gain", "target"):
        prefix = STEM + "_" + mode
        record = json.loads(read(prefix + ".json"))
        records[mode] = record
        assert record["mode"] == mode
        assert record["source_sha256"] == SOURCE_SHA and record["protocol_sha256"] == PROTOCOL_SHA
        assert record["versions"]["python"] == "3.13.2" and record["versions"]["ortools"] == "9.15.6755"
        assert record["status"] in ("OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN"), "Require terminal valid status"
        assert datetime.fromisoformat(record["finished_utc"]) >= datetime.fromisoformat(record["started_utc"])
        assert record["solver_calls_started"] == 1 and type(record["worker_returncode"]) is int
        assert record["independent_infeasibility_proof"] is False
        limit = record["limits"]
        internal, external = (120, 122) if mode == "target" else (5, 7)
        cap = 48 if mode == "control4" else 47
        assert limit["internal_seconds"] == internal and limit["external_seconds"] == external
        assert limit["mass_cap"] == cap and limit["startup_seconds"] == 20
        assert limit["workers"] == limit["maximum_solver_calls"] == 1 and limit["random_seed"] == 0
        assert limit["restart"] is limit["proof_logging"] is False and limit["objective"] is None
        ready = record["solver_ready"]
        assert ready["event"] == "ready" and type(ready["ready_monotonic_ns"]) is int
        parameters = dict(line.split(":", 1) for line in ready["parameters_pbtxt"].splitlines())
        assert {k: v.strip() for k, v in parameters.items()} == {
            "random_seed": "0", "max_time_in_seconds": str(internal),
            "log_search_progress": "false", "num_search_workers": "1"}
        elapsed = record["parent_observed_seconds_from_ready"]
        assert elapsed >= 0 and record["resource"]["parent_total_wall_seconds"] >= elapsed
        if record["worker_returncode"] == 0:
            assert 0 <= record["solve_wall_seconds"] <= external
            assert elapsed >= record["solve_wall_seconds"]
        else:
            assert record["status"] == "UNKNOWN"
            if record.get("reason", "").startswith("External wall deadline"):
                assert record["worker_returncode"] == -9 and elapsed >= external
        domain = record["domain"]
        assert domain["n"] == N and domain["X"] == list(range(4)) and domain["denominator"] == D
        assert domain["parent_forbidden_cycle_lengths"] == [1, 2, 3]
        assert domain["incidence_counts"] == [0, 2, 4] and domain["child"] == "exact SAS reflection"
        assert domain["parent_primal_integer_sum"] == domain["parent_dual_integer_sum"] == 48
        assert domain["parent_primal_positive"] is domain["parent_all_primal_and_dual_loads_tight"] is True
        assert domain["child_primal_integer_mass_cap"] == cap
        assert domain["target_adjacency_free"] == (mode == "target") and domain["invertibility_required"] is False
        for key in ("parent_outdegree_constraint", "indegree_constraint", "connectivity_constraint", "graph_seed",
                    "graph_hint", "symmetry_normalization", "prescribed_cycle", "transported_primal_positivity"):
            assert domain[key] is None
        assert domain["control_relabel_new_to_old"] == (None if mode == "target" else ORDER)
        artifacts = record["artifacts"]
        assert {"model_text", "model_binary", "model_manifest"} <= set(artifacts) <= set(SUFFIX)
        payload = {}
        for key, ending in SUFFIX.items():
            name = prefix + ending
            if key not in artifacts:
                assert not (ROOT / name).exists()
                continue
            data = read(name)
            assert Path(artifacts[key]["path"]).name == name
            assert artifacts[key]["sha256"] == digest(data) and artifacts[key]["bytes"] == len(data)
            payload[key] = data
        for key, label in (("model_text", "text"), ("model_binary", "binary"), ("model_manifest", "manifest")):
            assert record["model"][label + "_sha256"] == digest(payload[key])
            assert record["model"][label + "_bytes"] == len(payload[key])
        assert not re.search(r"^\s*(objective|floating_point_objective|solution_hint|search_strategy)\s*[{:]",
                             payload["model_text"].decode(), re.MULTILINE)
        manifest = json.loads(payload["model_manifest"])
        assert set(manifest) == {"variables", "constraints"} and manifest["variables"] == expected_variables
        expected, categories = expected_constraints(mode, names)
        assert Counter(map(canonical, manifest["constraints"])) == expected
        assert record["model"]["category"] == categories
        assert record["model"]["all_constraints_linear"] is True
        assert record["model"]["variables"] == 1320
        assert record["model"]["constraints"] == len(manifest["constraints"]) == (3175 if mode == "target" else 3415)
        feasible = record["status"] in ("FEASIBLE", "OPTIMAL")
        assert ("assignment" in payload) == feasible
        assert ("response_text" in payload) == ("response_binary" in payload)
        if record["worker_returncode"] == 0:
            assert "response_text" in payload
        if "response_text" in payload:
            response = payload["response_text"].decode()
            statuses = re.findall(r"^status:\s*(\w+)\s*$", response, re.MULTILINE)
            assert len(statuses) <= 1 and (statuses[0] if statuses else "UNKNOWN") == record["status"]
            solution = [int(v) for v in re.findall(r"^solution:\s*(-?\d+)\s*$", response, re.MULTILINE)]
            if feasible:
                assert solution == json.loads(payload["assignment"])["value_by_index"]
            else:
                assert not solution
        if not feasible:
            assert "verification" not in record
        if mode != "target":
            assert record["control_passed"] is True and record["accepted_controls"] == {}
        manifests[mode], raw[mode] = manifest, payload
    assert records["control4"]["status"] in ("FEASIBLE", "OPTIMAL")
    assert records["control_gain"]["status"] == "INFEASIBLE"
    assert manifests["target"]["constraints"] == manifests["control_gain"]["constraints"][:-240]
    c4, cg = manifests["control4"]["constraints"], manifests["control_gain"]["constraints"]
    assert [i for i in range(3415) if c4[i] != cg[i]] == [3174]
    for mode in ("control4", "control_gain"):
        ref = records["target"]["accepted_controls"][mode]
        name = STEM + "_" + mode + ".json"
        assert Path(ref["path"]).name == name and ref["sha256"] == bindings[name]["sha256"]

    parent = fixed_parent()
    child, similarity = reflection(parent)
    control_graphs = {"A": graph_check(parent), "H": graph_check(child)}
    permutation = [2, 3, 0, 1] + list(range(4, N))
    assert matrix(child) == [[int(permutation[v] in parent[permutation[u]]) for v in range(N)] for u in range(N)]
    for graph in (parent, child):
        assert all(len(row) == 4 for row in graph)
        assert all(sum(v in row for row in graph) == 4 for v in range(N))
        assert all(sum(F(1, 4) for _ in row) == 1 for row in graph)
    assert control_graphs["A"]["girth"] == control_graphs["H"]["girth"] == 4
    control = witness("control4", records["control4"], manifests["control4"], json.loads(raw["control4"]["assignment"]))
    target = records["target"]
    target_result = {"status": target["status"], "worker_returncode": target["worker_returncode"],
                     "observed_seconds_from_ready": target["parent_observed_seconds_from_ready"],
                     "solve_wall_seconds": target.get("solve_wall_seconds"),
                     "mathematical_target_exclusion_claimed": False}
    if target["status"] in ("OPTIMAL", "FEASIBLE"):
        target_result["witness"] = witness("target", target, manifests["target"], json.loads(raw["target"]["assignment"]))
        target_result["scope"] = "Feasible assignment; satisfaction status does not optimize the child's cover"
    elif target["status"] == "UNKNOWN":
        target_result["scope"] = "UNKNOWN with no assignment or candidate; neither SAT nor an infeasibility conclusion"
    else:
        target_result["scope"] = "Solver-reported INFEASIBLE without an independent target proof"
    return {"status": "ACCEPTED", "source_binding": bindings,
            "semantic_constraint_reconstruction": {mode: len(value["constraints"]) for mode, value in manifests.items()},
            "target_is_control_gain_without_240_parent_pins": True,
            "control4_differs_only_in_child_mass_cap": True,
            "control4": control,
            "control_gain_certificate": {"graphs": control_graphs, "similarity": similarity,
                "uniform_primal": ["1/4"] * N, "uniform_dual": ["1/4"] * N,
                "exact_parent_and_child_cover": "4", "child_integer_mass_lower_bound": 48,
                "fixed_cap": 47, "sum_child_row_demands": 192, "each_column_multiplicity": 4,
                "proof": "Summing Hz>=12 gives4*sum(z)>=192, contradicting sum(z)<=47",
                "scope": "Independent infeasibility certificate for the fixed control only"},
            "target": target_result, "new_solver_calls": 0, "optimizer_calls": 0,
            "raw_protobuf_scope": "All raw hashes checked; complete logical model reconstructed from manifest; response solution checked against full assignment"}


def main():
    output = ROOT / (STEM + "_accept.json")
    if output.exists():
        raise FileExistsError(output)
    start = time.monotonic()

    def deadline(*_):
        raise TimeoutError("reflection acceptance exceeded sixty seconds")

    signal.signal(signal.SIGALRM, deadline)
    signal.alarm(60)
    try:
        result = accept()
    finally:
        signal.alarm(0)
    result.update(elapsed_seconds=time.monotonic() - start, python=platform.python_version(), limit_seconds=60)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "target": result["target"]["status"],
                      "seconds": result["elapsed_seconds"], "optimizer_calls": 0}))


if __name__ == "__main__":
    main()
