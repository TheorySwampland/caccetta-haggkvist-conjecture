"""Independent saved-square acceptance; standard library, no solver or generator import.

Rebuilds the non-cardinality core, checks saved DIMACS and SAT assignments,
derives and replays an input-unit refutation of control7, and calibrates the
full Boolean square on all loopless four-vertex graphs. Cardinality clauses
remain source/hash-bound; this does not independently regenerate their
general sequential-counter encoding. Running refuses an existing result.
"""

from collections import Counter, defaultdict, deque
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import platform
import signal
import time


ROOT = Path(__file__).resolve().parent
N = 22
CORE_START = 4752
CORE_END = 45947


def digest(data):
    return sha256(data).hexdigest()


def dimacs(data):
    header = None
    clauses, current = [], []
    for line in data.decode("ascii").splitlines():
        words = line.split()
        if not words or words[0] == "c":
            continue
        if words[0] == "p":
            assert header is None and not clauses and not current
            assert len(words) == 4 and words[1] == "cnf"
            header = tuple(map(int, words[2:]))
            continue
        assert header is not None
        for word in words:
            literal = int(word)
            if literal:
                assert 1 <= abs(literal) <= header[0]
                current.append(literal)
            else:
                assert len(set(current)) == len(current)
                assert not any(-literal in current for literal in current)
                clauses.append(tuple(current))
                current = []
    assert header is not None and not current
    assert len(clauses) == header[1]
    assert max(abs(v) for clause in clauses for v in clause) == header[0]
    return header[0], clauses


def labels_and_core():
    pairs = [(u, v) for u in range(N) for v in range(N) if u != v]
    a = {pair: i + 1 for i, pair in enumerate(pairs)}
    h = {pair: i + 463 for i, pair in enumerate(pairs)}
    triples = [(u, w, v) for u in range(N) for w in range(N)
               for v in range(N) if u != w and w != v and u != v]
    t = {triple: i + 925 for i, triple in enumerate(triples)}
    assert len(a) == len(h) == 462 and len(t) == 9240
    assert max(t.values()) == 10164
    core = []
    for (u, w, v), value in t.items():
        core.extend([(-value, a[u, w]), (-value, a[w, v]),
                     (value, -a[u, w], -a[w, v])])
    for (u, v), value in h.items():
        terms = [a[u, v]] + [t[u, w, v] for w in range(N) if w != u and w != v]
        core.append(tuple([-value] + terms))
        core.extend((-term, value) for term in terms)
    for u, v in combinations(range(N), 2):
        core.append((-h[u, v], -h[v, u]))
    for u, v, w in combinations(range(N), 3):
        core.extend([(-h[u, v], -h[v, w], -h[w, u]),
                     (-h[u, w], -h[w, v], -h[v, u])])
    assert len(core) == CORE_END - CORE_START
    fixed = [(value if (v - u) % N in (1, 2, 3) else -value,)
             for (u, v), value in a.items()]
    return a, h, t, core, fixed


def square(graph):
    # Full Boolean square: never discard a diagonal entry.
    return [sorted(set(row).union(*(set(graph[v]) for v in row))) for row in graph]


def girth(graph):
    n, best = len(graph), None
    for root in range(n):
        distances = {root: 0}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == root:
                    length = distances[u] + 1
                    best = length if best is None else min(best, length)
                elif v not in distances:
                    distances[v] = distances[u] + 1
                    queue.append(v)
    # A separate Boolean-relation computation also handles acyclic inputs.
    rows = [sum(1 << v for v in row) for row in graph]
    power = [1 << u for u in range(n)]
    matrix_girth = None
    for length in range(1, n + 1):
        following = []
        for reached in power:
            value = 0
            while reached:
                bit = reached & -reached
                reached -= bit
                value |= rows[bit.bit_length() - 1]
            following.append(value)
        power = following
        if any(row & (1 << u) for u, row in enumerate(power)):
            matrix_girth = length
            break
    assert best == matrix_girth
    return best


def calibration():
    pairs = [(u, v) for u in range(4) for v in range(4) if u != v]
    histogram, loop_cases = Counter(), 0
    for mask in range(1 << len(pairs)):
        graph = [[] for _ in range(4)]
        for bit, (u, v) in enumerate(pairs):
            if mask & (1 << bit):
                graph[u].append(v)
        child = square(graph)
        old_girth, new_girth = girth(graph), girth(child)
        assert new_girth == (None if old_girth is None else (old_girth + 1) // 2)
        histogram[str(old_girth)] += 1
        loop_cases += any(u in row for u, row in enumerate(child))
    cycles = []
    for n in (7, 8):
        graph = [[(u + 1) % n] for u in range(n)]
        child = square(graph)
        assert girth(graph) == n and girth(child) == 4
        assert child == [sorted(((u + 1) % n, (u + 2) % n)) for u in range(n)]
        cycles.append({"parent_order": n, "parent_girth": n, "child_girth": 4})
    assert sum(histogram.values()) == 4096 and loop_cases > 0
    return {"loopless_four_vertex_graphs": 4096, "parent_girth_histogram": dict(histogram),
            "square_loop_cases_retained": loop_cases, "odd_even_cycle": cycles}


def unit_refutation(clauses):
    occurrence = defaultdict(list)
    for index, clause in enumerate(clauses):
        for literal in clause:
            occurrence[literal].append(index)
    left = list(map(len, clauses))
    satisfied = [False] * len(clauses)
    pending = deque((clause[0], i) for i, clause in enumerate(clauses) if len(clause) == 1)
    initial_units = len(pending)
    truth, trace = set(), []
    conflict = next((i for i, clause in enumerate(clauses) if not clause), None)
    while pending and conflict is None:
        literal, reason = pending.popleft()
        if literal in truth:
            continue
        if -literal in truth:
            conflict = reason
            break
        assert all(v == literal or -v in truth for v in clauses[reason])
        truth.add(literal)
        trace.append([literal, reason])
        for index in occurrence[literal]:
            satisfied[index] = True
        for index in occurrence[-literal]:
            if satisfied[index]:
                continue
            left[index] -= 1
            if left[index] == 0:
                conflict = index
                break
            if left[index] == 1:
                unresolved = [v for v in clauses[index] if -v not in truth]
                assert len(unresolved) == 1 and unresolved[0] not in truth
                pending.append((unresolved[0], index))
    assert conflict is not None, "control7 needs an input-unit contradiction"
    # Replay each reason from the empty assignment, independently of counters.
    replay = set()
    for literal, reason in trace:
        assert literal not in replay and -literal not in replay
        assert literal in clauses[reason]
        assert all(v == literal or -v in replay for v in clauses[reason])
        replay.add(literal)
    assert all(-v in replay for v in clauses[conflict])
    return {"initial_unit_clauses": initial_units, "derived_unit_count": len(trace),
            "conflict_count": 1, "conflict_clause_index_zero_based": conflict,
            "conflict_clause": list(clauses[conflict]), "unit_trace": trace,
            "scope": "Input-unit refutation of fixed control7 only; no target exclusion"}


def uniform_certificate(graph, degree):
    x = [Fraction(1, degree)] * len(graph)
    assert all(sum(x[v] for v in row) == 1 for row in graph)
    assert all(sum(x[u] for u, row in enumerate(graph) if v in row) == 1
               for v in range(len(graph)))
    return {"primal": list(map(str, x)), "dual": list(map(str, x)),
            "exact_optimum": str(sum(x))}


def check_sat(record, variables, clauses, ids, model_data):
    a, h, t = ids
    model = json.loads(model_data)
    assert isinstance(model, list) and all(type(v) is int for v in model)
    truth = set(model)
    assert len(truth) == len(model) == variables
    assert {abs(v) for v in truth} == set(range(1, variables + 1))
    assert not any(-v in truth for v in truth)
    assert all(any(v in truth for v in clause) for clause in clauses)
    parent = [[v for v in range(N) if v != u and a[u, v] in truth] for u in range(N)]
    child = [[v for v in range(N) if v != u and h[u, v] in truth] for u in range(N)]
    assert child == square(parent)
    assert all((value in truth) == (w in parent[u] and v in parent[w])
               for (u, w, v), value in t.items())
    assert record["parent_adjacency"] == parent and record["child_adjacency"] == child
    assert all(len(row) == 3 for row in parent)
    minimum = record["domain"]["child_minimum_outdegree"]
    assert min(map(len, child)) >= minimum
    gp, gh = girth(parent), girth(child)
    assert gp >= 7 and gh >= 4 and gh == (gp + 1) // 2
    for name, graph, actual in (("parent", parent, gp), ("child", child, gh)):
        saved = record["verification"][name]
        assert saved["adjacency"] == graph
        assert saved["girth_bfs"] == saved["girth_boolean_matrix"] == actual
        assert saved["adjacency_sha256"] == digest(json.dumps(graph, separators=(",", ":")).encode())
        assert saved["outdegree"] == list(map(len, graph))
        assert saved["indegree"] == [sum(v in row for row in graph) for v in range(N)]
    assert record["verification"]["all_cnf_clauses_checked"] == len(clauses)
    assert record["verification"]["all_cnf_clauses_satisfied"] is True
    return {"parent_adjacency": parent, "child_adjacency": child,
            "parent_girth": gp, "child_girth": gh, "clauses_satisfied": len(clauses),
            "two_path_assignments_checked": len(t),
            "child_uniform_feasible_upper_bound": str(Fraction(N, minimum)),
            "target_optimality_claimed": False}


def accept():
    bindings = {}

    def read(name):
        data = (ROOT / name).read_bytes()
        bindings[name] = {"sha256": digest(data), "bytes": len(data)}
        return data

    generator_hash = digest(read("direction_square.py"))
    read("direction_square.md")
    read("direction_square_accept.py")
    a, h, t, core, fixed = labels_and_core()
    records, formulas, dimensions = {}, {}, {}
    for mode in ("target", "control6", "control7"):
        stem = "direction_square" + ("" if mode == "target" else "." + mode)
        record = json.loads(read(stem + ".json"))
        data = read(stem + ".cnf")
        variables, clauses = dimacs(data)
        degree = 6 if mode == "control6" else 7
        expected_vars = 14520 if degree == 6 else 14696
        expected_count = 50171 if mode == "control6" else 50567 if mode == "control7" else 50105
        assert record["mode"] == mode and record["source_sha256"] == generator_hash
        assert (variables, len(clauses)) == (expected_vars, expected_count)
        meta = record["formula"]
        assert (meta["variables"], meta["clauses"]) == (variables, len(clauses))
        assert meta["dimacs_bytes"] == len(data) and meta["dimacs_sha256"] == digest(data)
        assert Path(meta["path"]).name == stem + ".cnf"
        expected_categories = {
            "parent_exact_outdegree": 4752, "two_path_biconditional": 27720,
            "square_biconditional": 10164, "child_digon": 231, "child_triangle": 3080,
            "child_minimum_outdegree": 3762 if degree == 6 else 4158,
            "fixed_control_parent_arc": 0 if mode == "target" else 462,
        }
        assert meta["clause_category"] == expected_categories
        assert meta["parent_arc_variables"] == meta["child_arc_variables"] == 462
        assert meta["two_path_variables"] == 9240
        assert clauses[CORE_START:CORE_END] == core
        assert all(abs(v) <= 462 or abs(v) > 10164
                   for clause in clauses[:CORE_START] for v in clause)
        end = len(clauses) if mode == "target" else len(clauses) - 462
        assert all(463 <= abs(v) <= 924 or abs(v) > 10164
                   for clause in clauses[CORE_END:end] for v in clause)
        if mode != "target":
            assert clauses[-462:] == fixed
            assert record["control_passed"] is True
        domain = record["domain"]
        assert domain["n"] == N and domain["parent_exact_outdegree"] == 3
        assert domain["child_minimum_outdegree"] == degree
        assert domain["child_forbidden_cycles"] == [2, 3]
        for field in ("indegree_constraint", "connectivity_constraint", "seed", "anchor", "symmetry_normalization"):
            assert domain[field] is None
        assert record["solver_calls_started"] == record["limit"]["solver_calls"] == 1
        assert record["limit"]["worker_processes"] == 1
        assert record["limit"]["solver_wall_seconds"] == (120 if mode == "target" else 5)
        assert record["limit"]["automatic_restart"] is False
        assert record["proof_logging_enabled"] is record["unsat_proof_checked"] is False
        assert record["python_version"] == "3.13.2" and record["python_sat_version"] == "1.9.dev15"
        assert record["status"] in ("SAT", "UNSAT", "UNKNOWN"), "Input must be terminal"
        assert datetime.fromisoformat(record["started_utc"]) <= datetime.fromisoformat(record["finished_utc"])
        assert type(record["worker_returncode"]) is int
        assert record["parent_observed_worker_wall_seconds"] >= 0
        if record["status"] in ("SAT", "UNSAT"):
            assert record["worker_returncode"] == 0
        if record["status"] != "SAT":
            assert "full_model" not in record
            assert not (ROOT / (stem + ".model.json")).exists()
        records[mode], formulas[mode], dimensions[mode] = record, clauses, variables
    assert records["control6"]["status"] == "SAT"
    assert records["control7"]["status"] == "UNSAT"
    assert formulas["target"] == formulas["control7"][:-462]
    assert formulas["control6"][:CORE_END] == formulas["target"][:CORE_END]

    def saved_sat(mode):
        stem = "direction_square" + ("" if mode == "target" else "." + mode)
        data = read(stem + ".model.json")
        meta = records[mode]["full_model"]
        assert meta["sha256"] == digest(data) and meta["bytes"] == len(data)
        assert Path(meta["path"]).name == stem + ".model.json"
        return check_sat(records[mode], dimensions[mode], formulas[mode], (a, h, t), data)

    control = saved_sat("control6")
    expected_parent = [sorted((u + d) % N for d in (1, 2, 3)) for u in range(N)]
    expected_child = [sorted((u + d) % N for d in range(1, 7)) for u in range(N)]
    assert control["parent_adjacency"] == expected_parent and control["parent_girth"] == 8
    assert control["child_adjacency"] == expected_child and control["child_girth"] == 4
    control["exact_child_cover"] = uniform_certificate(expected_child, 6)
    assert control["exact_child_cover"]["exact_optimum"] == "11/3"
    refutation = unit_refutation(formulas["control7"])
    target = records["target"]
    target_check = {"saved_status": target["status"], "solver_calls_started": 1,
                    "worker_returncode": target["worker_returncode"],
                    "observed_worker_wall_seconds": target["parent_observed_worker_wall_seconds"],
                    "mathematical_exclusion_claimed": False}
    if target["status"] == "SAT":
        target_check.update(saved_sat("target"))
    elif target["status"] == "UNKNOWN":
        target_check["interpretation"] = "UNKNOWN: no verified target graph and no UNSAT conclusion"
        target_check["reason"] = target.get("reason")
        if "wall limit; worker killed" in target.get("reason", ""):
            assert target["worker_returncode"] == -9
            assert target["parent_observed_worker_wall_seconds"] >= 120
    else:
        target_check["interpretation"] = "Solver-reported UNSAT only; no independent target proof"
    return {"status": "ACCEPTED", "source_binding": bindings,
            "formula": {mode: {"variables": dimensions[mode], "clauses": len(formulas[mode]),
                               "noncardinality_clauses_reconstructed": len(core)} for mode in formulas},
            "target_equals_control7_without_fixed_parent_units": True,
            "cardinality_scope": "Saved bytes and reviewed source bound; general sequential-counter regeneration not performed",
            "control6": control, "control7_input_unit_refutation": refutation,
            "target": target_check, "closure_calibration": calibration(),
            "new_solver_calls": 0, "optimizer_calls": 0}


def main():
    output = ROOT / "direction_square_accept.json"
    if output.exists():
        raise FileExistsError(output)
    start = time.monotonic()

    def deadline(*_):
        raise TimeoutError("independent acceptance exceeded sixty seconds")

    signal.signal(signal.SIGALRM, deadline)
    signal.alarm(60)
    try:
        result = accept()
    finally:
        signal.alarm(0)
    result.update(elapsed_seconds=time.monotonic() - start,
                  python=platform.python_version(), limit_seconds=60)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "target_status": result["target"]["saved_status"],
                      "seconds": result["elapsed_seconds"],
                      "control7_units": result["control7_input_unit_refutation"]["derived_unit_count"]}))


if __name__ == "__main__":
    main()
