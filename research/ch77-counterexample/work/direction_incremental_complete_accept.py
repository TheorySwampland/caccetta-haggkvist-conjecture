"""Independent acceptance of the residual-cycle correction; no solver import.

Reconstructs the complete initial encoding and every private local-order block,
checks retained assignments against their original active input, and independently
verifies complete graphs and disappearance of every previously reported short
cycle. This is a transparent fork of the immutable original independent acceptor
whose SHA-256 is bound below. Existing output is never replaced. A reported
target UNSAT without a checked proof remains an unverified solver report.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import importlib.util
from itertools import combinations, product
import json
from pathlib import Path
import platform
import signal
import time


HERE = Path(__file__).resolve().parent
ARTIFACT = HERE / "direction_incremental_complete_artifact"
VERIFY = HERE / "verify.py"
ORIGINAL_ACCEPTOR_SHA256 = "937c49a4036e2f2d76be8e7a78ea74f9145c23de6ba432af540b64788b312d4f"
ORIGINAL_GENERATOR_SHA256 = "1e9eea9cd916d221b447e40a840b84247eee0ba08e5e418f80c7a2e4cd95035e"
ORIGINAL_INITIAL_RAW_SHA256 = {
    "control11": "8131b1052cf4b7460144fca9a8d60a10aeff5035a70476f911dc826450e4fc26",
    "control12": "e11e375be448c34d0a89e846da08051fe5c594ad38b1bb8597185d11836cd5fd",
    "target": "752ce0c2facccd1e039d378ad2b0f84027c83b04b0e6b0cb1d88d647d07e3b13",
}


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"nonstandard JSON constant: {value}")


def read_json(path):
    raw = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)


def read_cnf(path):
    raw = gzip.decompress(path.read_bytes())
    header, clauses, current = None, [], []
    for line in raw.decode("ascii").splitlines():
        words = line.split()
        if not words or words[0] == "c":
            continue
        if words[0] == "p":
            check(header is None and not clauses and not current, "misplaced CNF header")
            check(len(words) == 4 and words[1] == "cnf", "malformed CNF header")
            header = tuple(map(int, words[2:]))
            check(header[0] >= 0 and header[1] >= 0, "negative CNF dimension")
            continue
        check(header is not None, "CNF clause before header")
        for word in words:
            literal = int(word)
            if literal:
                check(abs(literal) <= header[0], "CNF literal outside header")
                current.append(literal)
            else:
                check(len(set(current)) == len(current), "duplicate CNF literal")
                check(not any(-v in current for v in current), "tautological CNF clause")
                clauses.append(tuple(current))
                current = []
    check(header is not None and not current, "incomplete DIMACS input")
    check(len(clauses) == header[1], "CNF clause count")
    return header[0], clauses


def neg(value):
    return not value if type(value) is bool else -value


def simplified_clause(*terms):
    literals = []
    for term in terms:
        if term is True:
            return None
        if term is False:
            continue
        check(type(term) is int and term != 0, "invalid Boolean term")
        if -term in literals:
            return None
        if term not in literals:
            literals.append(term)
    return tuple(literals)


def threshold_clauses(s, p, a, q):
    """Four implications equivalent to s = p OR (a AND q)."""
    clauses = [simplified_clause(neg(p), s),
               simplified_clause(neg(a), neg(q), s),
               simplified_clause(-s, p, a),
               simplified_clause(-s, p, q)]
    return [clause for clause in clauses if clause is not None]


def order_clauses(vertices, arc, order):
    clauses = []
    for u, v, w in combinations(vertices, 3):
        uv, uw, vw = order[u, v], order[u, w], order[v, w]
        clauses.extend([(-uv, -vw, uw), (uv, vw, -uw)])
    for u, v in combinations(vertices, 2):
        p = order[u, v]
        clauses.extend([(-arc[u][v], p), (-arc[v][u], -p)])
    return clauses


def model_truth(model, variables):
    check(type(model) is list and len(model) == variables, "incomplete signed model")
    truth = [False] * (variables + 1)
    seen = set()
    for literal in model:
        check(type(literal) is int and 1 <= abs(literal) <= variables, "invalid model literal")
        variable = abs(literal)
        check(variable not in seen, "repeated model variable")
        seen.add(variable)
        truth[variable] = literal > 0
    return truth


def clauses_satisfied(clauses, truth):
    for index, clause in enumerate(clauses):
        check(any(truth[abs(v)] == (v > 0) for v in clause),
              f"saved assignment falsifies input clause {index}")


def is_acyclic(rows):
    degree = [0] * len(rows)
    for row in rows:
        for v in row:
            degree[v] += 1
    queue = deque(v for v, value in enumerate(degree) if value == 0)
    removed = 0
    while queue:
        u = queue.popleft()
        removed += 1
        for v in rows[u]:
            degree[v] -= 1
            if degree[v] == 0:
                queue.append(v)
    return removed == len(rows)


def semantic_control():
    """All 729 oriented four-vertex graphs and all 64 local orders, without SAT."""
    vertices, pairs = list(range(4)), list(combinations(range(4), 2))
    arc, next_variable = [[0] * 4 for _ in range(4)], 0
    for u in vertices:
        for v in vertices:
            if u != v:
                next_variable += 1
                arc[u][v] = next_variable
    order = {pair: 13 + i for i, pair in enumerate(pairs)}
    clauses = order_clauses(vertices, arc, order)
    graph_count, assignments, acyclic_count, satisfying_pairs = 0, 0, 0, 0
    for state in product(range(3), repeat=6):
        rows = [[] for _ in vertices]
        truth = [False] * 19
        for value, (u, v) in zip(state, pairs):
            if value:
                a, b = (u, v) if value == 1 else (v, u)
                rows[a].append(b)
                truth[arc[a][b]] = True
        feasible = False
        for bits in range(64):
            for i, pair in enumerate(pairs):
                truth[order[pair]] = bool(bits >> i & 1)
            satisfied = all(any(truth[abs(v)] == (v > 0) for v in clause) for clause in clauses)
            feasible |= satisfied
            satisfying_pairs += satisfied
            assignments += 1
        acyclic = is_acyclic(rows)
        check(feasible == acyclic, "local-order truth table differs from graph acyclicity")
        acyclic_count += acyclic
        graph_count += 1
    # Independently truth-check the general threshold gate with four variable inputs.
    gate = threshold_clauses(1, 2, 3, 4)
    for s, p, a, q in product((False, True), repeat=4):
        truth = [False, s, p, a, q]
        satisfied = all(any(truth[abs(v)] == (v > 0) for v in clause) for clause in gate)
        check(satisfied == (s == (p or (a and q))), "threshold gate truth table")
    check(graph_count == 729 and assignments == 46656, "semantic domain count")
    check(acyclic_count == 543 and satisfying_pairs == 1536, "semantic comparison count")
    return {"oriented_graphs": graph_count, "order_assignments": assignments,
            "acyclic_graphs": acyclic_count, "satisfying_graph_order_pairs": satisfying_pairs,
            "threshold_gate_assignments": 16}


def unit_refutation(clauses):
    """Input-unit propagation, followed by a separate reason-by-reason replay."""
    occurrence = defaultdict(list)
    for index, clause in enumerate(clauses):
        for literal in clause:
            occurrence[literal].append(index)
    pending = deque((clause[0], index) for index, clause in enumerate(clauses) if len(clause) == 1)
    remaining, satisfied = list(map(len, clauses)), [False] * len(clauses)
    truth, trace = set(), []
    conflict = next((i for i, clause in enumerate(clauses) if not clause), None)
    while pending and conflict is None:
        literal, reason = pending.popleft()
        if literal in truth:
            continue
        if -literal in truth:
            conflict = reason
            break
        check(literal in clauses[reason] and all(v == literal or -v in truth for v in clauses[reason]),
              "invalid propagation reason")
        truth.add(literal)
        trace.append([literal, reason])
        for index in occurrence[literal]:
            satisfied[index] = True
        for index in occurrence[-literal]:
            if satisfied[index]:
                continue
            remaining[index] -= 1
            if remaining[index] == 0:
                conflict = index
                break
            if remaining[index] == 1:
                unresolved = [v for v in clauses[index] if -v not in truth]
                check(len(unresolved) == 1, "propagation occurrence mismatch")
                pending.append((unresolved[0], index))
    check(conflict is not None, "negative control lacks input-unit contradiction")
    replay = set()
    for literal, reason in trace:
        check(literal not in replay and -literal not in replay, "inconsistent unit trace")
        check(literal in clauses[reason] and all(v == literal or -v in replay for v in clauses[reason]),
              "unit trace reason failed replay")
        replay.add(literal)
    check(all(-v in replay for v in clauses[conflict]), "conflict failed replay")
    return {"unit_count": len(trace), "trace": trace, "conflict_clause_index": conflict,
            "conflict_clause": list(clauses[conflict]), "scope": "fixed C11 input only"}


def load_verifier():
    spec = importlib.util.spec_from_file_location("incremental_order_independent_verify", VERIFY)
    check(spec is not None and spec.loader is not None, "strict graph verifier unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def cycle_check(cycle, rows, maximum=11):
    check(type(cycle) is list and 2 <= len(cycle) <= maximum, "cycle witness length")
    check(len(set(cycle)) == len(cycle), "cycle witness is not simple")
    check(all(type(v) is int and 0 <= v < len(rows) for v in cycle), "cycle witness label")
    check(all(v in rows[u] for u, v in zip(cycle, cycle[1:] + cycle[:1])), "cycle witness missing arc")


def padded_set(rows, cycle):
    """Greedy maximum incidence with the current set; label breaks ties."""
    chosen = set(cycle)
    trace = []
    while len(chosen) < 11:
        scores = {v: sum((w in rows[v]) + (v in rows[w]) for w in chosen)
                  for v in range(len(rows)) if v not in chosen}
        check(scores, "cannot pad cycle to eleven vertices")
        vertex = min(scores, key=lambda v: (-scores[v], v))
        trace.append({"vertex": vertex, "incidence": scores[vertex]})
        chosen.add(vertex)
    return tuple(sorted(chosen)), trace


def selected_sets(rows, cycles, existing):
    candidates = {}
    for cycle_index, cycle in enumerate(cycles):
        if len(cycle) > 11:
            continue
        cycle_check(cycle, rows)
        vertices, trace = padded_set(rows, cycle)
        check(vertices not in existing, "active order block contains an actual returned cycle")
        if vertices in candidates:
            candidates[vertices]["originating_cycle_indices"].append(cycle_index)
            continue
        chosen = set(vertices)
        covered = [i for i, witness in enumerate(cycles) if set(witness).issubset(chosen)]
        induced_arcs = sum(v in chosen for u in chosen for v in rows[u])
        candidates[vertices] = {"vertices": list(vertices), "origin_cycle": cycle,
                                "origin_cycle_index": cycle_index,
                                "originating_cycle_indices": [cycle_index],
                                "padding_trace": trace, "covered_cycle_indices": covered,
                                "witnessed_cycle_coverage": len(covered),
                                "induced_arc_count": induced_arcs}
    ordered = sorted(candidates.values(),
                     key=lambda item: (-item["witnessed_cycle_coverage"], -item["induced_arc_count"],
                                       tuple(item["vertices"])))
    for index, item in enumerate(ordered, 1):
        item["selection_rank"], item["selected"] = index, index <= 8
    return {"rule": "greedy maximum two-way incidence, label tie; rank by witness coverage, induced arcs, vertex tuple",
            "candidates": ordered, "selected_vertex_sets": [item["vertices"] for item in ordered[:8]],
            "selected_count": min(len(ordered), 8)}


def expected_residual(cycles, selection, arc):
    selected = [set(vertices) for vertices in selection["selected_vertex_sets"]]
    indices = [i for i, cycle in enumerate(cycles)
               if len(cycle) <= 11 and all(not set(cycle).issubset(vertices) for vertices in selected)]
    witnesses = [cycles[i] for i in indices]
    clauses = [[-arc[u][v] for u, v in zip(cycle, cycle[1:] + cycle[:1])] for cycle in witnesses]
    check(len(indices) <= 77, "per-model residual-clause limit")
    return {"residual_cycle_indices": indices, "residual_cycles": witnesses,
            "residual_clauses": clauses, "residual_clause_count": len(clauses)}


def empty_residual():
    return {"residual_cycle_indices": [], "residual_cycles": [],
            "residual_clauses": [], "residual_clause_count": 0}


def expected_block(vertices, arc, variable_count, clause_count):
    order = {pair: variable_count + i + 1 for i, pair in enumerate(combinations(vertices, 2))}
    clauses = order_clauses(vertices, arc, order)
    check(len(order) == 55 and len(clauses) == 440, "eleven-state block dimension")
    return {"vertices": list(vertices), "order_pairs": [[u, v, value] for (u, v), value in order.items()],
            "variable_range": [variable_count + 1, variable_count + 55],
            "clause_range": [clause_count + 1, clause_count + 440],
            "transitivity_clause_count": 330, "edge_implication_clause_count": 110,
            "clauses": [list(clause) for clause in clauses]}


def check_block(saved, vertices, arc, variables, clause_count, *, control=False):
    check(list(vertices) == sorted(set(vertices)), "block vertices are not sorted and distinct")
    check(all(type(v) is int and 0 <= v < len(arc) for v in vertices), "block vertex outside graph")
    expected = expected_block(vertices, arc, variables, clause_count)
    cycles, indices = saved["residual_cycles"], saved["residual_cycle_indices"]
    check(type(cycles) is list and type(indices) is list and len(cycles) == len(indices) <= 77,
          "residual witness inventory")
    check(indices == sorted(set(indices)) and all(type(i) is int and i >= 0 for i in indices),
          "residual witness index")
    residual = []
    for cycle in cycles:
        check(type(cycle) is list and 4 <= len(cycle) <= 11 and len(set(cycle)) == len(cycle),
              "residual witness is not a simple forbidden-length cycle")
        check(all(type(v) is int and 0 <= v < len(arc) for v in cycle), "residual cycle label")
        residual.append([-arc[u][v] for u, v in zip(cycle, cycle[1:] + cycle[:1])])
    check(saved["order_clause_count"] == 440 and saved["residual_clause_count"] == len(residual),
          "order/residual clause accounting")
    check(saved["residual_clauses"] == residual, "direct-cycle clauses differ from residual witnesses")
    if control:
        check(not residual and not indices, "initial control has a residual supplement")
    expected["clauses"].extend(residual)
    expected["clause_range"][1] += len(residual)
    for key, value in expected.items():
        check(saved[key] == value, f"order block mismatch: {key}")
    return variables + 55, [tuple(clause) for clause in expected["clauses"]]


def reconstruct_initial(mode, encoding):
    n, r = {"control11": (11, 1), "control12": (12, 1), "target": (77, 7)}[mode]
    check(encoding["schema"] == "ch77-incremental-complete-v1", "encoding schema")
    check((encoding["mode"], encoding["n"], encoding["r"]) == (mode, n, r), "instance parameter")
    arc, variables = [[0] * n for _ in range(n)], 0
    for u in range(n):
        for v in range(n):
            if u != v:
                variables += 1
                arc[u][v] = variables
    check(encoding["arc"] == arc and encoding["arc_variable_range"] == [1, variables], "arc indexing")
    check(encoding["fixed_arcs_in_target"] is False and encoding["indegree_constraint"] is None,
          "unexpected target structural restriction")
    check(encoding["target_max_forbidden_cycle_length"] == 11, "forbidden-cycle parameter")
    clauses, expected_rows, categories = [], [], []
    for u in range(n):
        row = [arc[u][v] for v in range(n) if v != u]
        threshold, triples = {}, []
        start_clause, start_variable = len(clauses) + 1, variables + 1
        for i, a in enumerate(row, 1):
            for j in range(1, min(i, r + 1) + 1):
                variables += 1
                threshold[i, j] = variables
                triples.append([i, j, variables])
                p = threshold.get((i - 1, j), False)
                q = True if j == 1 else threshold.get((i - 1, j - 1), False)
                clauses.extend(threshold_clauses(variables, p, a, q))
        clauses.extend([(threshold[n - 1, r],), (-threshold[n - 1, r + 1],)])
        expected_rows.append({"owner": u, "row_literals": row, "threshold_variables": triples,
                              "variable_range": [start_variable, variables],
                              "clause_range": [start_clause, len(clauses)]})
    check(encoding["degree_rows"] == expected_rows, "complete threshold-row metadata")
    categories.append({"kind": "exact_degree", "clause_range": [1, len(clauses)]})
    start = len(clauses) + 1
    clauses.extend((-arc[u][v], -arc[v][u]) for u, v in combinations(range(n), 2))
    categories.append({"kind": "digon", "clause_range": [start, len(clauses)]})
    start = len(clauses) + 1
    for u, v, w in combinations(range(n), 3):
        clauses.extend([(-arc[u][v], -arc[v][w], -arc[w][u]),
                        (-arc[u][w], -arc[w][v], -arc[v][u])])
    categories.append({"kind": "triangle", "clause_range": [start, len(clauses)]})
    fixed = None if mode == "target" else [[(u + 1) % n] for u in range(n)]
    check(encoding["fixed_adjacency"] == fixed, "fixed adjacency control")
    initial_blocks = encoding["initial_blocks"]
    if fixed is None:
        check(not initial_blocks, "target has an initial planted order block")
    else:
        start = len(clauses) + 1
        clauses.extend((arc[u][v] if v in fixed[u] else -arc[u][v],)
                       for u in range(n) for v in range(n) if u != v)
        categories.append({"kind": "fixed_control_adjacency", "clause_range": [start, len(clauses)]})
        preblock = {"control11": (319, 1221), "control12": (384, 1514)}[mode]
        check((variables, len(clauses)) == preblock, "control preblock dimensions")
        sets = list(combinations(range(n), 11))
        check(len(initial_blocks) == len(sets), "complete fixed-control block domain")
        for index, (saved, vertices) in enumerate(zip(initial_blocks, sets)):
            check(saved["origin_cycle"] is None and saved["parent_round"] is None, "control block provenance")
            variables, added = check_block(saved, vertices, arc, variables, len(clauses), control=True)
            clauses.extend(added)
            categories.append({"kind": "initial_order_block", "block_index": index,
                               "clause_range": saved["clause_range"]})
    dimensions = {"target": (50512, 321552), "control11": (374, 1661), "control12": (1044, 6794)}
    check((variables, len(clauses)) == dimensions[mode], "independently derived initial dimensions")
    check((encoding["variable_count"], encoding["clause_count"]) == dimensions[mode], "saved initial dimensions")
    check(encoding["categories"] == categories, "initial clause-category ranges")
    return variables, clauses


def all_root_cycles(rows):
    """Minimize (length, path) among shortest root-return paths, then rotate."""
    cycles = set()
    for root in range(len(rows)):
        paths = {root: (root,)}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in rows[u]:
                if v not in paths:
                    paths[v] = paths[u] + (v,)
                    queue.append(v)
        candidates = [path for u, path in paths.items() if root in rows[u]]
        if candidates:
            shortest = min(candidates, key=lambda path: (len(path), path))
            position = shortest.index(min(shortest))
            cycles.add(shortest[position:] + shortest[:position])
    return [list(cycle) for cycle in sorted(cycles, key=lambda cycle: (len(cycle), cycle))]


def check_threshold_meaning(encoding, truth):
    for row in encoding["degree_rows"]:
        count, prefix = 0, [0]
        for literal in row["row_literals"]:
            count += truth[literal]
            prefix.append(count)
        check(count == encoding["r"], "model has wrong numerical row degree")
        for i, j, variable in row["threshold_variables"]:
            check(truth[variable] == (prefix[i] >= j), "threshold variable lacks its claimed numerical meaning")


def check_cnf_record(directory, record, variables, clauses):
    path = directory / record["path"]
    check(record["path"] in {"initial.cnf.gz", "final.cnf.gz"}, "unexpected CNF record path")
    compressed = path.read_bytes()
    raw = gzip.decompress(compressed)
    check((record["variables"], record["clauses"]) == (variables, len(clauses)), "archived CNF dimensions")
    check(record["raw_bytes"] == len(raw) and record["gzip_bytes"] == len(compressed), "archived CNF size")
    check(record["raw_sha256"] == sha256(raw).hexdigest(), "archived raw CNF digest")
    check(record["gzip_sha256"] == sha256(compressed).hexdigest(), "archived compressed CNF digest")


def read_events(path, incomplete):
    if not path.exists():
        return [], None
    raw, events, tail = path.read_bytes(), [], None
    lines = raw.splitlines(keepends=True)
    for index, line in enumerate(lines):
        try:
            event = json.loads(line, object_pairs_hook=unique_object, parse_constant=reject_constant)
        except (ValueError, AssertionError):
            check(incomplete and index == len(lines) - 1 and not line.endswith(b"\n"),
                  "malformed complete event record")
            tail = {"bytes": len(line), "sha256": sha256(line).hexdigest()}
            break
        check(type(event) is dict and type(event.get("monotonic_ns")) is int, "event record shape")
        if events:
            check(event["monotonic_ns"] >= events[-1]["monotonic_ns"], "event timestamps out of order")
        events.append(event)
    return events, tail


def check_events(directory, state, model_records, initial_variables, initial_clauses, initial_blocks,
                 clause_prefix, residual_prefix):
    events, tail = read_events(directory / "events.jsonl", state["status"] in {"INCOMPLETE", "ERROR"})
    starts = [event for event in events if event["event"] == "solve_start"]
    returns = [event for event in events if event["event"] == "solve_return"]
    maximum = 32 if state["mode"] == "target" else 1
    check([event["round"] for event in starts] == list(range(1, len(starts) + 1)), "solve-start sequence")
    check([event["round"] for event in returns] == list(range(1, len(returns) + 1)), "solve-return sequence")
    check(len(returns) <= len(starts) <= maximum and len(starts) - len(returns) <= 1, "solve-event limits")
    check(len(state["solve_returns"]) <= len(returns), "checkpoint invented a solve return")
    for record, event in zip(state["solve_returns"], returns):
        check(all(event.get(key) == value for key, value in record.items()), "checkpoint solve-return mismatch")
    for start in starts:
        dynamic = start["active_block_count"] - initial_blocks
        check(0 <= dynamic <= len(state["committed_blocks"]), "solve started with unknown blocks")
        check((start["active_variables"], start["active_clauses"]) ==
              (initial_variables + 55 * dynamic, clause_prefix[dynamic]), "solve-start prefix")
        check(start["active_residual_clause_count"] == residual_prefix[dynamic], "solve-start residual count")
    for returned in returns:
        check(returned["raw_status"] is None or type(returned["raw_status"]) is bool, "raw solver status")
        check(returned["returned_monotonic_ns"] <= returned["monotonic_ns"], "solver return timestamp")
        check(returned["returned_monotonic_ns"] >= starts[returned["round"] - 1]["monotonic_ns"],
              "solver returned before start")
        for key in ("solve_wall_seconds", "solve_cpu_seconds", "solver_accumulated_cpu_seconds"):
            check(returned[key] >= 0, "negative solve duration")
    for model in model_records:
        number = model["round"]
        check(number <= len(returns) and returns[number - 1]["raw_status"] is True, "model without SAT event")
        for key in ("active_variables", "active_clauses", "active_block_count", "active_residual_clause_count"):
            check(model[key] == starts[number - 1][key], "model/event active prefix")
        for key in ("raw_status", "solve_wall_seconds", "solve_cpu_seconds", "returned_monotonic_ns"):
            check(model[key] == returns[number - 1][key], "model/event solve record")
    if state.get("ready") is not None:
        ready = state["ready"]["ready_monotonic_ns"]
        check(all(event["monotonic_ns"] >= ready for event in events), "event precedes worker readiness")
    return {"event_count": len(events), "solve_starts": len(starts), "solve_returns": len(returns),
            "raw_solve_statuses": [event["raw_status"] for event in returns], "partial_event_tail": tail}


def check_instance(root, mode, frozen, verifier):
    directory = root / mode
    encoding = read_json(directory / "encoding.json")
    check(digest(directory / "encoding.json") == frozen["encoding_sha256"], "frozen encoding digest")
    initial_variables, initial = reconstruct_initial(mode, encoding)
    saved_variables, saved_initial = read_cnf(directory / "initial.cnf.gz")
    check(saved_variables == initial_variables and saved_initial == initial, "initial DIMACS reconstruction")
    del saved_initial
    check_cnf_record(directory, frozen["initial_original_cnf"], initial_variables, initial)
    state = read_json(directory / "checkpoint.json")
    check(state["schema"] == "ch77-incremental-complete-v1" and state["mode"] == mode, "checkpoint identity")
    result = {"mode": mode, "raw_status": state["status"], "raw_reason": state.get("reason"),
              "initial_variables": initial_variables, "initial_clauses": len(initial),
              "initial_order_blocks": len(encoding["initial_blocks"]),
              "complete_initial_encoding_rebuilt": True, "target_exclusion_certified": False}
    if mode == "control11":
        result["input_unit_refutation"] = unit_refutation(initial)
    if state["status"] == "PREPARED":
        check(not state["models"] and not state["solve_returns"] and not state["committed_blocks"] and
              not (directory / "final.json").exists(), "prepared instance contains execution claims")
        check(state["active_residual_clause_count"] == 0, "prepared residual count")
        result.update(execution_started=False, models=[], complete_graph_count=0, dynamic_blocks=0, residual_clauses=0)
        return result
    check(state["status"] in {"INCOMPLETE", "ERROR", "SOLVER_REPORTED_UNSAT", "CONTROL_SAT", "SAT_CANDIDATE"},
          "unfinished or unrecognized final checkpoint")
    final = read_json(directory / "final.json")
    wrapper = read_json(directory / "wrapper.json")
    check(wrapper["artifact"] == final, "wrapper/final inventory disagreement")
    check(wrapper["status"] == state["status"] and wrapper["mode"] == mode, "wrapper final status")
    check(final["checkpoint_sha256"] == digest(directory / "checkpoint.json"), "final checkpoint digest")
    names = state["committed_blocks"]
    check(names == [f"block-{i:04d}.json" for i in range(1, len(names) + 1)], "committed block filename sequence")
    check(len(names) <= (256 if mode == "target" else 0), "dynamic block limit")
    check(final["committed_blocks"] == names, "final block inventory")
    clauses, variables = list(initial), initial_variables
    clause_prefix, residual_prefix = [len(initial)], [0]
    blocks, sets = [], {tuple(block["vertices"]) for block in encoding["initial_blocks"]}
    for name in names:
        block = read_json(directory / name)
        vertices = tuple(block["vertices"])
        check(vertices not in sets, "repeated active eleven-set")
        variables, added = check_block(block, vertices, encoding["arc"], variables, len(clauses))
        clauses.extend(added)
        clause_prefix.append(len(clauses))
        residual_prefix.append(residual_prefix[-1] + block["residual_clause_count"])
        sets.add(vertices)
        blocks.append(block)
    check((state["active_variables"], state["active_clauses"]) == (variables, len(clauses)), "checkpoint final prefix")
    check(state["active_residual_clause_count"] == final["residual_clause_count"] == residual_prefix[-1] <= 2387,
          "final residual-clause count")
    saved_variables, saved_final = read_cnf(directory / "final.cnf.gz")
    check(saved_variables == variables and saved_final == clauses, "final CNF is not initial plus committed blocks")
    del saved_final
    check_cnf_record(directory, final["final_original_cnf"], variables, clauses)
    paths = sorted(directory.glob("model-*.json.gz"))
    check([path.name for path in paths] == [f"model-{i:04d}.json.gz" for i in range(1, len(paths) + 1)],
          "saved model filename sequence")
    check(len(paths) <= (32 if mode == "target" else 1), "complete model limit")
    check(state["models"] == [path.name for path in paths[:len(state["models"])]], "checkpoint model inventory")
    check(len(final["models"]) == len(paths), "final model inventory length")
    records, accepted, previous = [], [], None
    initial_block_count = len(encoding["initial_blocks"])
    for number, (path, inventory) in enumerate(zip(paths, final["models"]), 1):
        model = read_json(path)
        check(model["schema"] == "ch77-incremental-complete-v1" and model["mode"] == mode, "model identity")
        check(model["round"] == number and model["raw_status"] is True, "model round/status")
        check((model["n"], model["r"]) == (encoding["n"], encoding["r"]), "model parameters")
        dynamic = model["active_dynamic_block_count"]
        check(type(dynamic) is int and 0 <= dynamic <= len(blocks), "model dynamic prefix")
        active_variables, active_clauses = initial_variables + 55 * dynamic, clause_prefix[dynamic]
        check(model["active_residual_clause_count"] == residual_prefix[dynamic], "model active residual count")
        check((model["active_variables"], model["active_clauses"], model["active_block_count"]) ==
              (active_variables, active_clauses, initial_block_count + dynamic), "model active dimensions")
        check(all(block["parent_round"] < number for block in blocks[:dynamic]) and
              all(block["parent_round"] >= number for block in blocks[dynamic:]), "model block chronology")
        check(inventory == {"path": path.name, "gzip_sha256": digest(path), "round": number,
                            "active_clauses": active_clauses, "active_variables": active_variables,
                            "active_block_count": initial_block_count + dynamic,
                            "active_residual_clause_count": residual_prefix[dynamic],
                            "separation_status": model["separation_status"]}, "saved model inventory digest")
        truth = model_truth(model["model"], active_variables)
        clauses_satisfied(clauses[:active_clauses], truth)
        check_threshold_meaning(encoding, truth)
        rows = [[v for v in range(encoding["n"]) if v != u and truth[encoding["arc"][u][v]]]
                for u in range(encoding["n"])]
        if encoding["fixed_adjacency"] is not None:
            check(rows == encoding["fixed_adjacency"], "saved control model changed fixed graph")
        graph = verifier.verify_graph_data({"n": encoding["n"], "r": encoding["r"], "adjacency": rows},
                                          ch77=mode == "target")
        check(graph["algorithms_agree"] and graph["positive_degree_cycle_exists"] and
              graph["outdegree"]["exactly_r"] and graph["digon_count"] == 0 and graph["bfs_girth"] >= 4,
              "strict decoded graph acceptance failed")
        cycles = all_root_cycles(rows)
        check(cycles and min(map(len, cycles)) == graph["bfs_girth"], "all-root witness girth")
        for cycle in cycles:
            cycle_check(cycle, rows, maximum=encoding["n"])
        prior_short = [] if previous is None else [cycle for cycle in records[-1]["_independent_cycles"] if len(cycle) <= 11]
        surviving_prior = [cycle for cycle in prior_short
                           if all(v in rows[u] for u, v in zip(cycle, cycle[1:] + cycle[:1]))]
        check(not surviving_prior, "a previously reported short cycle survived the corrected complete batch")
        check(model["decode_status"] in {"PENDING", "COMPLETE"} and
              model["separation_status"] in {"PENDING", "COMPLETE"}, "model processing status")
        if model["decode_status"] == "COMPLETE":
            check(model["adjacency"] == rows, "stored adjacency differs from assignment")
            check(model["adjacency_sha256"] == graph["canonical_adjacency_sha256"], "stored graph digest")
            check(model["outdegree"] == [len(row) for row in rows] and model["arc_count"] == sum(map(len, rows)),
                  "stored outgoing degree count")
            check(model["indegree"] == [sum(v in row for row in rows) for v in range(len(rows))], "stored incoming degree")
            check(model["changed_row_count"] == (None if previous is None else sum(a != b for a, b in zip(previous, rows))),
                  "changed-row accounting")
        if model["separation_status"] == "COMPLETE":
            check(model["decode_status"] == "COMPLETE" and model["original_clauses_checked"] is True,
                  "completed separation lacks decoded graph or clause check")
            check(model["cycles"] == cycles, "saved shortest-per-root witness pool")
            check(model["girth_bfs"] == model["girth_boolean"] == graph["bfs_girth"], "saved girth claim")
        else:
            check(number == len(paths) and state["status"] in {"INCOMPLETE", "ERROR"}, "pending model followed by execution")
        existing = {tuple(block["vertices"]) for block in encoding["initial_blocks"] + blocks[:dynamic]}
        for vertices in existing:
            local = {v: i for i, v in enumerate(vertices)}
            sub = [[local[w] for w in rows[v] if w in local] for v in vertices]
            check(is_acyclic(sub), "saved graph violates an active induced-order block")
        chosen, supplement = None, None
        if "block_selection" in model:
            check(mode == "target" and model["separation_status"] == "COMPLETE" and graph["bfs_girth"] <= 11,
                  "unexpected block-selection stage")
            chosen = selected_sets(rows, cycles, existing)
            check(model["block_selection"] == chosen, "greedy padding or complete candidate ranking mismatch")
            check(chosen["selected_count"] > 0, "invalid relaxation supplied no new selected block")
            supplement = expected_residual(cycles, chosen, encoding["arc"])
            check(model["residual_supplement"] == supplement, "model residual supplement is not the exact uncovered-witness complement")
            covered = {i for proposal in chosen["candidates"][:chosen["selected_count"]]
                       for i in proposal["covered_cycle_indices"]}
            short = {i for i, cycle in enumerate(cycles) if len(cycle) <= 11}
            check(covered.isdisjoint(supplement["residual_cycle_indices"]) and
                  covered.union(supplement["residual_cycle_indices"]) == short,
                  "selected orders and direct clauses do not cover exactly all short witnesses")
        else:
            check("residual_supplement" not in model, "residual supplement without a block-selection stage")
        produced = [block for block in blocks if block["parent_round"] == number]
        check(len(produced) <= 8, "per-model committed block limit")
        if produced:
            check(chosen is not None, "committed block lacks saved selection")
            for batch_index, (block, proposal) in enumerate(zip(produced, chosen["candidates"])):
                check(all(block.get(key) == value for key, value in proposal.items()), "committed block differs from ranked proposal")
                cycle_check(block["origin_cycle"], rows)
                expected = supplement if batch_index == 0 else empty_residual()
                check(all(block.get(key) == value for key, value in expected.items()), "residual supplement is not attached to exactly the first batch block")
                for witness in block["residual_cycles"]:
                    cycle_check(witness, rows)
            check(len(produced) <= chosen["selected_count"], "committed an unselected block")
        if number < len(paths):
            check(chosen is not None and len(produced) == chosen["selected_count"], "next model preceded incomplete selected batch")
        model["_independent_selection"] = chosen
        model["_independent_residual"] = supplement
        model["_independent_cycles"] = cycles
        records.append(model)
        accepted.append({"path": path.name, "gzip_sha256": digest(path), "round": number,
                         "active_variables": active_variables, "active_clauses": active_clauses,
                         "active_dynamic_blocks": dynamic, "clauses_checked": active_clauses,
                         "active_residual_clauses": residual_prefix[dynamic],
                         "threshold_meanings_checked": True, "graph": graph,
                         "root_cycle_count": len(cycles), "generator_decode_status": model["decode_status"],
                         "generator_separation_status": model["separation_status"],
                         "selector_checked": chosen is not None, "committed_blocks_from_model": len(produced),
                         "selected_residual_clauses": None if supplement is None else supplement["residual_clause_count"],
                         "previous_short_cycle_checks": len(prior_short),
                         "surviving_previous_short_cycles": len(surviving_prior)})
        previous = rows
    check(all(type(block["parent_round"]) is int and 1 <= block["parent_round"] <= min(len(records), 31) for block in blocks),
          "block has no retained parent model")
    check([block["parent_round"] for block in blocks] == sorted(block["parent_round"] for block in blocks),
          "committed parent rounds out of order")
    orphans = sorted(path.name for path in directory.glob("block-*.json") if path.name not in names)
    check(final["uncommitted_block_files"] == orphans and len(orphans) <= 1, "uncommitted block inventory")
    orphan_records = []
    for name in orphans:
        check(name == f"block-{len(blocks) + 1:04d}.json", "uncommitted block index")
        check(state["status"] in {"INCOMPLETE", "ERROR"}, "uncommitted block in completed search")
        block = read_json(directory / name)
        check_block(block, tuple(block["vertices"]), encoding["arc"], variables, len(clauses))
        number = block["parent_round"]
        check(type(number) is int and 1 <= number <= len(records), "pending block parent")
        selected = records[number - 1]["_independent_selection"]
        committed_from_parent = sum(saved["parent_round"] == number for saved in blocks)
        check(selected is not None and committed_from_parent < selected["selected_count"], "pending block outside selected batch")
        proposal = selected["candidates"][committed_from_parent]
        check(all(block.get(key) == value for key, value in proposal.items()), "pending block selector mismatch")
        supplement = records[number - 1]["_independent_residual"] if committed_from_parent == 0 else empty_residual()
        check(all(block.get(key) == value for key, value in supplement.items()), "pending residual supplement mismatch")
        orphan_records.append({"path": name, "sha256": digest(directory / name),
                               "verified_original_block": True, "included_in_final_cnf": False})
    partial = sorted(path.name for path in directory.glob("*.part"))
    check(final["partial_files"] == partial, "partial-file inventory")
    check(not partial or state["status"] in {"INCOMPLETE", "ERROR"}, "partial files in completed search")
    event_result = check_events(directory, state, records, initial_variables, len(initial), initial_block_count,
                                clause_prefix, residual_prefix)
    if mode == "control11" and state["status"] == "SOLVER_REPORTED_UNSAT":
        check(not records and event_result["raw_solve_statuses"] == [False], "negative control raw status")
    if mode == "control12" and state["status"] == "CONTROL_SAT":
        check(len(records) == 1 and accepted[0]["graph"]["bfs_girth"] == 12 and
              records[0]["separation_status"] == "COMPLETE", "positive C12 control")
    if state["status"] == "SAT_CANDIDATE":
        check(mode == "target" and records and state["candidate_model"] == accepted[-1]["path"] and
              accepted[-1]["graph"]["is_ch77_counterexample"], "candidate fails strict CH77 verifier")
    if state["status"] == "SOLVER_REPORTED_UNSAT":
        check(event_result["raw_solve_statuses"] and event_result["raw_solve_statuses"][-1] is False,
              "UNSAT label lacks a false solver return")
    candidates = [record["path"] for record in accepted if mode == "target" and record["graph"]["is_ch77_counterexample"]]
    result.update(execution_started=True, final_variables=variables, final_clauses=len(clauses),
                  dynamic_blocks=len(blocks), residual_clauses=residual_prefix[-1],
                  complete_graph_count=len(accepted), models=accepted,
                  previous_short_cycle_checks=sum(item["previous_short_cycle_checks"] for item in accepted),
                  surviving_previous_short_cycles=0,
                  previous_short_cycle_scope="Consecutive model pairs; every preceding shortest-per-root witness of length at most eleven",
                  candidate_models=candidates, events=event_result, uncommitted_blocks=orphan_records,
                  partial_files=[{"path": name, "sha256": digest(directory / name)} for name in partial],
                  wrapper_status=wrapper["wrapper_status"], raw_worker_returncode=wrapper["raw_worker_returncode"],
                  measured_seconds_from_ready=wrapper.get("observed_seconds_from_ready"),
                  finalization_seconds=wrapper["finalization_wall_seconds"],
                  interpretation="Certified counterexample graph" if candidates else
                  "No counterexample certified; target cutoff or unproved UNSAT is not an exclusion")
    return result


def accept(root):
    manifest, frozen = read_json(root / "manifest.json"), read_json(root / "frozen.json")
    check(manifest["schema"] == frozen["schema"] == "ch77-incremental-complete-v1", "artifact schema")
    check(manifest["frozen_sha256"] == digest(root / "frozen.json"), "frozen manifest digest")
    check(frozen["source_sha256"] == digest(root / "frozen.source.py"), "frozen generator source digest")
    check(frozen["protocol_sha256"] == digest(root / "frozen.protocol.md"), "frozen protocol digest")
    check(frozen["source_sha256"] == digest(HERE / "direction_incremental_complete.py"), "current/frozen source disagreement")
    check(frozen["protocol_sha256"] == digest(HERE / "direction_incremental_complete.md"), "current/frozen protocol disagreement")
    check(digest(HERE / "direction_incremental_order_accept.py") == ORIGINAL_ACCEPTOR_SHA256,
          "immutable predecessor acceptor changed")
    check(frozen["predecessor_source_sha256"] == ORIGINAL_GENERATOR_SHA256 ==
          digest(HERE / "direction_incremental_order.py"), "immutable predecessor generator changed")
    check(frozen["selector_changed"] is False and frozen["initial_cnf_changed"] is False,
          "correction changed its declared comparison domain")
    check(frozen["expected_initial_raw_sha256"] == ORIGINAL_INITIAL_RAW_SHA256, "predecessor formula hash declaration")
    original = read_json(HERE / "direction_incremental_order_artifact" / "frozen.json")
    check(original["source_sha256"] == ORIGINAL_GENERATOR_SHA256, "predecessor artifact identity")
    for mode, expected_hash in ORIGINAL_INITIAL_RAW_SHA256.items():
        old = original["instances"][mode]["initial_original_cnf"]
        new = frozen["instances"][mode]["initial_original_cnf"]
        check(old["raw_sha256"] == new["raw_sha256"] == expected_hash, "initial original DIMACS changed")
        check(old["gzip_sha256"] == new["gzip_sha256"], "compressed initial CNF changed")
    diagnosis = frozen["correction_diagnosis"]
    diagnosis_path = HERE / "direction_incremental_order_diagnosis.json"
    check(Path(diagnosis["path"]).name == diagnosis_path.name and digest(diagnosis_path) == diagnosis["sha256"],
          "frozen correction-diagnosis digest")
    check((frozen["max_residual_clauses_per_graph"], frozen["maximum_residual_clauses_for_31_batches"]) == (77, 2387),
          "residual finite limit")
    check(frozen["python_version"] == "3.13.2" and frozen["python_sat_version"] == "1.9.dev15", "pinned execution version")
    check(frozen["solver_backend"] == "glucose42" and frozen["solver_incremental_mode"] is True and
          frozen["warm_start"] is False and frozen["assumptions"] == [], "solver configuration")
    check(frozen["no_seed_or_fixed_target_arc"] is True and manifest["unsat_proof_checked"] is False,
          "unplanted/proof scope flags")
    configurations = {
        "control11": {"n": 11, "r": 1, "interrupt_seconds": 2, "hard_seconds": 5},
        "control12": {"n": 12, "r": 1, "interrupt_seconds": 2, "hard_seconds": 5},
        "target": {"n": 77, "r": 7, "interrupt_seconds": 117, "hard_seconds": 120},
    }
    check(frozen["modes"] == configurations and set(frozen["instances"]) == set(configurations), "fixed mode domain")
    check((frozen["max_complete_target_graphs"], frozen["max_blocks_per_graph"],
           frozen["max_dynamic_target_blocks"], frozen["startup_seconds"]) == (32, 8, 256, 20), "frozen finite limits")
    runtime = []
    for record in frozen["runtime_source"]:
        path = Path(record["path"])
        available = path.is_file()
        if available:
            check(digest(path) == record["sha256"], "pinned runtime source hash")
        runtime.append({**record, "runtime_source_available": available,
                        "local_sha256_verified": available})
    check(len(runtime) == 2, "runtime-source inventory")
    verifier = load_verifier()
    result = {"source_sha256": digest(Path(__file__)), "strict_verifier_sha256": digest(VERIFY),
              "predecessor_acceptor_sha256": ORIGINAL_ACCEPTOR_SHA256,
              "predecessor_generator_sha256": ORIGINAL_GENERATOR_SHA256,
              "predecessor_frozen_sha256": digest(HERE / "direction_incremental_order_artifact" / "frozen.json"),
              "correction_diagnosis_sha256": diagnosis["sha256"], "initial_cnf_identity_verified": True,
              "analytic_review_sha256": digest(HERE / "direction_incremental_order_review.md"),
              "generator_source_sha256": frozen["source_sha256"], "protocol_sha256": frozen["protocol_sha256"],
              "manifest_sha256": digest(root / "manifest.json"), "frozen_sha256": digest(root / "frozen.json"),
              "runtime_sources": runtime, "semantic_control": semantic_control(), "instance": {}}
    for mode in configurations:
        result["instance"][mode] = check_instance(root, mode, frozen["instances"][mode], verifier)
        entry = result["instance"][mode]
        if entry["execution_started"]:
            wrapper = read_json(root / mode / "wrapper.json")
            state = read_json(root / mode / "checkpoint.json")
            check(manifest["instances"][mode] == wrapper, "manifest/wrapper execution record")
            check(wrapper["config"] == configurations[mode] and wrapper["startup_limit_seconds"] == 20,
                  "executed resource configuration")
            if "ready" in wrapper:
                check(wrapper["ready"] == state.get("ready") and state.get("solver_object_count") == 1,
                      "single solver readiness/checkpoint")
                check(wrapper["observed_seconds_from_ready"] >= 0, "negative wrapper duration")
            check(wrapper["finalization_wall_seconds"] >= 0, "negative finalization duration")
        else:
            check(mode not in manifest["instances"], "manifest invents an unstarted instance")
    control11, control12, target = (result["instance"][mode] for mode in configurations)
    if manifest["target_started"]:
        check(control11["raw_status"] == "SOLVER_REPORTED_UNSAT" and control12["raw_status"] == "CONTROL_SAT",
              "target started before passing both controls")
        check(target["execution_started"] and manifest["status"] == target["raw_status"], "manifest target terminal status")
    else:
        check(not target["execution_started"] and manifest["status"] in {"PREPARED", "CONTROL_FAILED"},
              "unstarted target lifecycle")
    candidates = target.get("candidate_models", [])
    check(manifest["global_residual_supplement_count"] == target["residual_clauses"], "global residual-clause accounting")
    result.update(research_verdict="CH77_COUNTEREXAMPLE" if candidates else "UNKNOWN",
                  candidate_models=candidates, target_exclusion_certified=False,
                  solver_calls_by_acceptor=0, generator_imported=False,
                  acceptance_scope="Exact archived initial/prefix semantics, every saved assignment and graph, finite controls, complete witness coverage, residual clauses and disappearance in the next graph. No general UNSAT proof is checked.",
                  artifact_sha256={str(path.relative_to(root)): digest(path)
                                   for path in sorted(root.rglob("*")) if path.is_file()})
    return result


def alarm_handler(signum, frame):
    raise TimeoutError("sixty-second independent acceptance limit")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", type=Path, default=ARTIFACT)
    parser.add_argument("--output", type=Path, default=HERE / "direction_incremental_complete_accept.json")
    args = parser.parse_args()
    check(not args.output.exists(), "refusing to overwrite existing acceptance result")
    check(platform.python_version() == "3.13.2", "requires pinned Python 3.13.2")
    started = time.monotonic()
    result = {"schema_version": 1, "started_utc": datetime.now(timezone.utc).isoformat(),
              "python": platform.python_version(), "limit_seconds": 60,
              "status": "INCOMPLETE_OR_FAILED", "artifact": str(args.artifact.resolve())}
    signal.signal(signal.SIGALRM, alarm_handler)
    signal.setitimer(signal.ITIMER_REAL, 60)
    try:
        result.update(accept(args.artifact.resolve()))
        result["status"] = "ACCEPTED"
    except Exception as error:
        result["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        result["elapsed_seconds"] = time.monotonic() - started
        result["finished_utc"] = datetime.now(timezone.utc).isoformat()
        with args.output.open("x") as output:
            json.dump(result, output, indent=2, sort_keys=True)
            output.write("\n")
    print(json.dumps({"status": result["status"], "research_verdict": result["research_verdict"],
                      "elapsed_seconds": result["elapsed_seconds"],
                      "target_models": result["instance"]["target"]["complete_graph_count"],
                      "target_blocks": result["instance"]["target"]["dynamic_blocks"],
                      "target_residual_clauses": result["instance"]["target"]["residual_clauses"],
                      "previous_short_cycle_checks": result["instance"]["target"].get("previous_short_cycle_checks", 0)}))


if __name__ == "__main__":
    main()
