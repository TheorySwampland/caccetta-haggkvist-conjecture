"""One coverage correction to the frozen incremental CH77 diagnostic.

Preparation and solving require explicit, mutually exclusive CLI flags.
Use Python 3.13.2 and python-sat==1.9.dev15 through uv. No existing artifact
directory is accepted. The target uses one Glucose 4.2.1 object throughout.
The sole search change adds clauses for reported cycles left uncovered by
the unchanged batch of at most eight induced-order blocks.
"""

import argparse
from collections import deque
from datetime import datetime, timezone
import gzip
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import platform
import resource
import selectors
import subprocess
import sys
import threading
import time
import traceback

import pysat
import pysat.solvers
import pysolvers
from pysat.solvers import Solver


SCHEMA = "ch77-incremental-complete-v1"
BACKEND = "glucose42"
PYTHON_SAT = "1.9.dev15"
MAX_GRAPH = 32
MAX_BLOCK_PER_GRAPH = 8
MAX_BLOCK = 256
STARTUP_SECONDS = 20
PREDECESSOR_SOURCE_SHA256 = "1e9eea9cd916d221b447e40a840b84247eee0ba08e5e418f80c7a2e4cd95035e"
DIAGNOSIS_SHA256 = "e4b9ff20d3a06fe9031019983b341d6a2513d1f3d914456b56f94672979947f2"
EXPECTED_INITIAL_SHA256 = {
    "control11": "8131b1052cf4b7460144fca9a8d60a10aeff5035a70476f911dc826450e4fc26",
    "control12": "e11e375be448c34d0a89e846da08051fe5c594ad38b1bb8597185d11836cd5fd",
    "target": "752ce0c2facccd1e039d378ad2b0f84027c83b04b0e6b0cb1d88d647d07e3b13",
}
MODES = {
    "control11": {"n": 11, "r": 1, "interrupt_seconds": 2, "hard_seconds": 5},
    "control12": {"n": 12, "r": 1, "interrupt_seconds": 2, "hard_seconds": 5},
    "target": {"n": 77, "r": 7, "interrupt_seconds": 117, "hard_seconds": 120},
}


def utc():
    return datetime.now(timezone.utc).isoformat()


def compact(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode()


def digest(data):
    return sha256(data).hexdigest()


def write_atomic(path, data):
    temporary = path.with_name(path.name + ".part")
    with temporary.open("wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def write_json(path, value):
    write_atomic(path, json.dumps(value, indent=2, ensure_ascii=False).encode() + b"\n")


def read_json(path):
    return json.loads(path.read_text())


def write_gzip_json(path, value):
    write_atomic(path, gzip.compress(compact(value) + b"\n", compresslevel=6, mtime=0))


def event(directory, name, **fields):
    record = {"event": name, "utc": utc(), "monotonic_ns": time.monotonic_ns(), **fields}
    with (directory / "events.jsonl").open("ab") as stream:
        stream.write(compact(record) + b"\n")
        stream.flush()
        os.fsync(stream.fileno())


def negative(literal):
    if type(literal) is bool:
        return not literal
    return -literal


def simplified_clause(literals):
    """Drop false constants/repeats; omit true or tautological clauses."""
    clause = []
    seen = set()
    for literal in literals:
        if literal is True:
            return None
        if literal is False:
            continue
        if -literal in seen:
            return None
        if literal not in seen:
            seen.add(literal)
            clause.append(literal)
    return clause


def order_block(vertices, arcs, variable_count, clause_count, origin_cycle=None, parent_round=None):
    vertices = sorted(vertices)
    if len(vertices) != 11 or len(set(vertices)) != 11:
        raise ValueError("Every order block must have eleven distinct vertices")
    order = {}
    start = variable_count + 1
    pairs = []
    for u, v in combinations(vertices, 2):
        variable_count += 1
        order[u, v] = variable_count
        pairs.append([u, v, variable_count])
    clauses = []
    for u, v, w in combinations(vertices, 3):
        clauses.append([-order[u, v], -order[v, w], order[u, w]])
        clauses.append([order[u, v], order[v, w], -order[u, w]])
    for u, v in combinations(vertices, 2):
        clauses.append([-arcs[u][v], order[u, v]])
        clauses.append([-arcs[v][u], -order[u, v]])
    return {
        "vertices": vertices,
        "origin_cycle": origin_cycle,
        "parent_round": parent_round,
        "order_pairs": pairs,
        "variable_range": [start, variable_count],
        "clause_range": [clause_count + 1, clause_count + len(clauses)],
        "transitivity_clause_count": 330,
        "edge_implication_clause_count": 110,
        "order_clause_count": 440,
        "residual_cycles": [],
        "residual_cycle_indices": [],
        "residual_clauses": [],
        "residual_clause_count": 0,
        "clauses": clauses,
    }


def build_initial(mode):
    """Pure deterministic formula generation; this function never solves."""
    config = MODES[mode]
    n, r = config["n"], config["r"]
    arcs = [[0] * n for _ in range(n)]
    variable_count = 0
    for u in range(n):
        for v in range(n):
            if u != v:
                variable_count += 1
                arcs[u][v] = variable_count
    clauses = []
    categories = []
    degree_rows = []
    degree_start = len(clauses) + 1
    for u in range(n):
        row = [arcs[u][v] for v in range(n) if v != u]
        start_clause, start_variable = len(clauses) + 1, variable_count + 1
        threshold = {}
        triples = []

        def prior(i, j):
            if j == 0:
                return True
            if j > i:
                return False
            return threshold[i, j]

        for i, a in enumerate(row, 1):
            for j in range(1, min(i, r + 1) + 1):
                variable_count += 1
                s = variable_count
                threshold[i, j] = s
                triples.append([i, j, s])
                p, q = prior(i - 1, j), prior(i - 1, j - 1)
                templates = (
                    [negative(p), s],
                    [-a, negative(q), s],
                    [-s, p, a],
                    [-s, p, q],
                )
                for template in templates:
                    clause = simplified_clause(template)
                    if clause is not None:
                        clauses.append(clause)
        clauses.extend([[threshold[len(row), r]], [-threshold[len(row), r + 1]]])
        degree_rows.append({
            "owner": u, "row_literals": row, "threshold_variables": triples,
            "variable_range": [start_variable, variable_count],
            "clause_range": [start_clause, len(clauses)],
        })
    categories.append({"kind": "exact_degree", "clause_range": [degree_start, len(clauses)]})
    first = len(clauses) + 1
    for u, v in combinations(range(n), 2):
        clauses.append([-arcs[u][v], -arcs[v][u]])
    categories.append({"kind": "digon", "clause_range": [first, len(clauses)]})
    first = len(clauses) + 1
    for u, v, w in combinations(range(n), 3):
        clauses.append([-arcs[u][v], -arcs[v][w], -arcs[w][u]])
        clauses.append([-arcs[u][w], -arcs[w][v], -arcs[v][u]])
    categories.append({"kind": "triangle", "clause_range": [first, len(clauses)]})
    fixed_adjacency = None
    initial_blocks = []
    if mode != "target":
        fixed_adjacency = [[(u + 1) % n] for u in range(n)]
        first = len(clauses) + 1
        for u in range(n):
            for v in range(n):
                if u != v:
                    clauses.append([arcs[u][v] if v == (u + 1) % n else -arcs[u][v]])
        categories.append({"kind": "fixed_control_adjacency", "clause_range": [first, len(clauses)]})
        for vertices in combinations(range(n), 11):
            block = order_block(vertices, arcs, variable_count, len(clauses))
            variable_count = block["variable_range"][1]
            clauses.extend(block["clauses"])
            initial_blocks.append(block)
            categories.append({"kind": "initial_order_block", "block_index": len(initial_blocks) - 1,
                               "clause_range": block["clause_range"]})
    encoding = {
        "schema": SCHEMA, "mode": mode, "n": n, "r": r,
        "arc": arcs, "arc_variable_range": [1, n * (n - 1)],
        "variable_count": variable_count, "clause_count": len(clauses),
        "categories": categories, "degree_rows": degree_rows,
        "degree_encoding": "full equivalence s[i,j] iff s[i-1,j] or (a[i] and s[i-1,j-1]); j<=r+1",
        "initial_blocks": initial_blocks, "fixed_adjacency": fixed_adjacency,
        "fixed_arcs_in_target": False, "indegree_constraint": None,
        "target_max_forbidden_cycle_length": 11,
    }
    return encoding, clauses


def dimacs(variables, clauses):
    return (f"p cnf {variables} {len(clauses)}\n" +
            "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses)).encode()


def save_cnf(path, variables, clauses):
    raw = dimacs(variables, clauses)
    compressed = gzip.compress(raw, compresslevel=6, mtime=0)
    write_atomic(path, compressed)
    return {"path": path.name, "variables": variables, "clauses": len(clauses),
            "raw_bytes": len(raw), "raw_sha256": digest(raw),
            "gzip_bytes": len(compressed), "gzip_sha256": digest(compressed)}


def read_cnf(path):
    raw = gzip.decompress(path.read_bytes())
    lines = raw.decode().splitlines()
    head = lines[0].split()
    if head[:2] != ["p", "cnf"]:
        raise ValueError("Invalid original DIMACS header")
    variables, count = map(int, head[2:])
    clauses = []
    for line in lines[1:]:
        values = list(map(int, line.split()))
        if not values or values[-1] != 0 or 0 in values[:-1]:
            raise ValueError("Expected one terminated clause per DIMACS line")
        clauses.append(values[:-1])
    if count != len(clauses):
        raise ValueError("Original DIMACS clause count mismatch")
    return variables, clauses


def canonical_cycle(cycle):
    position = cycle.index(min(cycle))
    return cycle[position:] + cycle[:position]


def bfs_cycles(adjacency):
    """One actual shortest cycle through each root, then canonical deduplication."""
    witnessed = set()
    for root in range(len(adjacency)):
        distance = {root: 0}
        predecessor = {}
        queue = deque([root])
        found = None
        while queue and found is None:
            u = queue.popleft()
            for v in adjacency[u]:
                if v == root:
                    path = [u]
                    while path[-1] != root:
                        path.append(predecessor[path[-1]])
                    found = canonical_cycle(list(reversed(path)))
                    break
                if v not in distance:
                    distance[v] = distance[u] + 1
                    predecessor[v] = u
                    queue.append(v)
        if found is not None:
            witnessed.add(tuple(found))
    return [list(cycle) for cycle in sorted(witnessed, key=lambda value: (len(value), value))]


def boolean_girth(adjacency):
    """Boolean matrix multiplication by row bitset union, independent of BFS."""
    n = len(adjacency)
    matrix = [sum(1 << v for v in row) for row in adjacency]
    power = [1 << u for u in range(n)]
    for length in range(1, n + 1):
        product = []
        for row in power:
            accumulated = 0
            while row:
                bit = row & -row
                accumulated |= matrix[bit.bit_length() - 1]
                row ^= bit
            product.append(accumulated)
        power = product
        if any(row & (1 << u) for u, row in enumerate(power)):
            return length
    return None


def select_blocks(adjacency, cycles, known_sets):
    """One frozen greedy padding and batch-ranking rule, with no search scan."""
    proposals = {}
    n = len(adjacency)
    for cycle_index, cycle in enumerate(cycles):
        if len(cycle) > 11:
            continue
        vertices = set(cycle)
        trace = []
        while len(vertices) < 11:
            scores = {
                v: sum(w in vertices for w in adjacency[v]) + sum(v in adjacency[w] for w in vertices)
                for v in range(n) if v not in vertices
            }
            vertex = min(scores, key=lambda v: (-scores[v], v))
            trace.append({"vertex": vertex, "incidence": scores[vertex]})
            vertices.add(vertex)
        key = tuple(sorted(vertices))
        if key in known_sets:
            raise ValueError("An active original order block contains a returned cycle")
        if key in proposals:
            proposals[key]["originating_cycle_indices"].append(cycle_index)
            continue
        covered = [index for index, witnessed in enumerate(cycles) if set(witnessed) <= vertices]
        proposals[key] = {
            "vertices": list(key), "origin_cycle": cycle, "origin_cycle_index": cycle_index,
            "originating_cycle_indices": [cycle_index], "padding_trace": trace,
            "covered_cycle_indices": covered, "witnessed_cycle_coverage": len(covered),
            "induced_arc_count": sum(v in vertices for u in vertices for v in adjacency[u]),
        }
    ranked = sorted(proposals.values(), key=lambda value: (-value["witnessed_cycle_coverage"],
                                                         -value["induced_arc_count"], value["vertices"]))
    for rank, proposal in enumerate(ranked, 1):
        proposal["selection_rank"] = rank
        proposal["selected"] = rank <= MAX_BLOCK_PER_GRAPH
    return {"rule": "greedy maximum two-way incidence, label tie; rank by witness coverage, induced arcs, vertex tuple",
            "candidates": ranked, "selected_vertex_sets": [value["vertices"] for value in ranked[:MAX_BLOCK_PER_GRAPH]],
            "selected_count": min(len(ranked), MAX_BLOCK_PER_GRAPH)}


def validate_assignment(model, variables, clauses):
    if len(model) != variables or {abs(value) for value in model} != set(range(1, variables + 1)):
        raise ValueError("Solver did not supply one assignment for every active variable")
    truth = set(model)
    if any(not any(literal in truth for literal in clause) for clause in clauses):
        raise ValueError("Returned model violates an original clause")


def residual_supplement(cycles, selection, arcs):
    """Cover each reported short witness outside every selected order block."""
    selected_sets = [set(vertices) for vertices in selection["selected_vertex_sets"]]
    indices = [index for index, cycle in enumerate(cycles)
               if len(cycle) <= 11 and not any(set(cycle) <= vertices for vertices in selected_sets)]
    residual_cycles = [cycles[index] for index in indices]
    residual_clauses = [[-arcs[u][cycle[(j + 1) % len(cycle)]] for j, u in enumerate(cycle)]
                       for cycle in residual_cycles]
    return {"residual_cycle_indices": indices, "residual_cycles": residual_cycles,
            "residual_clauses": residual_clauses, "residual_clause_count": len(residual_clauses)}


def decode_graph(model, encoding):
    truth = set(model)
    n, r = encoding["n"], encoding["r"]
    adjacency = [[v for v in range(n) if v != u and encoding["arc"][u][v] in truth] for u in range(n)]
    if any(len(row) != r for row in adjacency):
        raise ValueError("Decoded graph does not have the declared exact outdegree")
    if encoding["fixed_adjacency"] is not None and adjacency != encoding["fixed_adjacency"]:
        raise ValueError("Control adjacency was not retained")
    return adjacency


def self_resource():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return {"user_cpu_seconds": usage.ru_utime, "system_cpu_seconds": usage.ru_stime,
            "maximum_rss_native": usage.ru_maxrss,
            "rss_unit": "bytes" if sys.platform == "darwin" else "KiB"}


def checkpoint(directory, state):
    state["checkpoint_utc"] = utc()
    state["worker_resource"] = self_resource()
    write_json(directory / "checkpoint.json", state)


def worker(directory):
    encoding = read_json(directory / "encoding.json")
    config = MODES[encoding["mode"]]
    variables, clauses = read_cnf(directory / "initial.cnf.gz")
    state = read_json(directory / "checkpoint.json")
    initial_block_count = len(encoding["initial_blocks"])
    known_sets = {tuple(block["vertices"]) for block in encoding["initial_blocks"]}
    previous_adjacency = None
    interrupted = threading.Event()
    timer = None
    with Solver(name=BACKEND, bootstrap_with=clauses, use_timer=True, incr=True, warm_start=False) as solver:
        ready_ns = time.monotonic_ns()
        ready = {"event": "ready", "ready_monotonic_ns": ready_ns, "utc": utc(),
                 "variables": variables, "clauses": len(clauses), "solver_variables": solver.nof_vars()}
        print(json.dumps(ready), flush=True)
        if sys.stdin.readline().strip() != "go":
            raise RuntimeError("Missing parent go handshake")
        deadline = ready_ns / 1e9 + config["interrupt_seconds"]

        def interrupt():
            interrupted.set()
            solver.interrupt()

        timer = threading.Timer(max(0, deadline - time.monotonic()), interrupt)
        timer.daemon = True
        timer.start()
        state.update(status="RUNNING", ready=ready, solver_object_count=1)
        checkpoint(directory, state)
        try:
            rounds = MAX_GRAPH if encoding["mode"] == "target" else 1
            for number in range(1, rounds + 1):
                if interrupted.is_set() or time.monotonic() >= deadline:
                    state.update(status="INCOMPLETE", reason="internal_deadline_before_solve")
                    break
                event(directory, "solve_start", round=number, active_variables=variables,
                      active_clauses=len(clauses), active_block_count=initial_block_count + len(state["committed_blocks"]),
                      active_residual_clause_count=state["active_residual_clause_count"])
                start = time.monotonic()
                answer = solver.solve_limited(expect_interrupt=True)
                returned_ns = time.monotonic_ns()
                solve_record = {"round": number, "raw_status": answer,
                                "solve_wall_seconds": returned_ns / 1e9 - start,
                                "solve_cpu_seconds": solver.time(), "solver_accumulated_cpu_seconds": solver.time_accum(),
                                "solver_statistics": solver.accum_stats(), "returned_monotonic_ns": returned_ns}
                event(directory, "solve_return", **solve_record)
                state["solve_returns"].append(solve_record)
                if answer is not True:
                    state.update(status="SOLVER_REPORTED_UNSAT" if answer is False else "INCOMPLETE",
                                 reason="solver_false_without_proof" if answer is False else "solver_unknown_or_interrupt")
                    checkpoint(directory, state)
                    break
                model = solver.get_model()
                filename = f"model-{number:04d}.json.gz"
                record = {**solve_record, "schema": SCHEMA, "mode": encoding["mode"],
                          "model": model, "active_variables": variables, "active_clauses": len(clauses),
                          "active_block_count": initial_block_count + len(state["committed_blocks"]),
                          "active_dynamic_block_count": len(state["committed_blocks"]),
                          "active_residual_clause_count": state["active_residual_clause_count"],
                          "n": encoding["n"], "r": encoding["r"], "decode_status": "PENDING",
                          "separation_status": "PENDING", "original_clauses_checked": False}
                # Preserve the raw SAT model even if graph decoding itself fails.
                write_gzip_json(directory / filename, record)
                state["models"].append(filename)
                checkpoint(directory, state)
                adjacency = decode_graph(model, encoding)
                record.update(adjacency=adjacency, adjacency_sha256=digest(compact(adjacency)),
                              arc_count=sum(map(len, adjacency)), outdegree=list(map(len, adjacency)),
                              indegree=[sum(v in row for row in adjacency) for v in range(encoding["n"])],
                              changed_row_count=None if previous_adjacency is None else sum(a != b for a, b in zip(previous_adjacency, adjacency)),
                              decode_status="COMPLETE")
                write_gzip_json(directory / filename, record)
                separation_start = time.monotonic()
                validate_assignment(model, variables, clauses)
                cycles = bfs_cycles(adjacency)
                girth = min(map(len, cycles), default=None)
                matrix_girth = boolean_girth(adjacency)
                if girth != matrix_girth or girth is None or girth < 4:
                    raise ValueError("Independent girth disagreement or violation of initial cycle constraints")
                record.update(cycles=cycles, girth_bfs=girth, girth_boolean=matrix_girth,
                              original_clauses_checked=True, separation_status="COMPLETE",
                              separation_wall_seconds=time.monotonic() - separation_start)
                write_gzip_json(directory / filename, record)
                event(directory, "graph_checked", round=number, girth=girth,
                      separation_wall_seconds=record["separation_wall_seconds"])
                previous_adjacency = adjacency
                if encoding["mode"] != "target":
                    state.update(status="CONTROL_SAT", reason="fixed_control_model_checked")
                    break
                if girth >= 12:
                    state.update(status="SAT_CANDIDATE", reason="full_CH77_predicate_passed_generator_checks",
                                 candidate_model=filename)
                    break
                if number >= MAX_GRAPH:
                    state.update(status="INCOMPLETE", reason="complete_graph_limit")
                    break
                if interrupted.is_set() or time.monotonic() >= deadline:
                    state.update(status="INCOMPLETE", reason="internal_deadline_after_separation")
                    break
                selection_start = time.monotonic()
                record["block_selection"] = select_blocks(adjacency, cycles, known_sets)
                record["residual_supplement"] = residual_supplement(cycles, record["block_selection"], encoding["arc"])
                record["selection_wall_seconds"] = time.monotonic() - selection_start
                write_gzip_json(directory / filename, record)
                chosen = record["block_selection"]["candidates"][:MAX_BLOCK_PER_GRAPH]
                if not chosen:
                    raise ValueError("A forbidden cycle supplied no new order block")
                for batch_index, proposal in enumerate(chosen):
                    if len(state["committed_blocks"]) >= MAX_BLOCK:
                        state.update(status="INCOMPLETE", reason="block_limit")
                        break
                    if interrupted.is_set() or time.monotonic() >= deadline:
                        state.update(status="INCOMPLETE", reason="internal_deadline_during_block_addition")
                        break
                    block = order_block(proposal["vertices"], encoding["arc"], variables, len(clauses),
                                        proposal["origin_cycle"], number)
                    block.update(proposal)
                    if batch_index == 0:
                        block.update(record["residual_supplement"])
                        block["clauses"].extend(block["residual_clauses"])
                        block["clause_range"][1] += block["residual_clause_count"]
                    blockname = f"block-{len(state['committed_blocks']) + 1:04d}.json"
                    write_json(directory / blockname, block)
                    event(directory, "block_pending", filename=blockname, parent_round=number)
                    solver.append_formula(block["clauses"])
                    clauses.extend(block["clauses"])
                    variables = block["variable_range"][1]
                    state["committed_blocks"].append(blockname)
                    known_sets.add(tuple(block["vertices"]))
                    state["active_residual_clause_count"] += block["residual_clause_count"]
                    state.update(active_variables=variables, active_clauses=len(clauses))
                    checkpoint(directory, state)
                    event(directory, "block_committed", filename=blockname,
                          active_variables=variables, active_clauses=len(clauses),
                          active_residual_clause_count=state["active_residual_clause_count"])
                if state["status"] != "RUNNING":
                    break
            else:
                state.update(status="INCOMPLETE", reason="complete_graph_limit")
        except Exception:
            state.update(status="ERROR", reason="worker_exception", traceback=traceback.format_exc())
            event(directory, "worker_exception", traceback=state["traceback"])
        finally:
            timer.cancel()
            timer.join()
            state.update(active_variables=variables, active_clauses=len(clauses),
                         elapsed_seconds_from_ready=(time.monotonic_ns() - ready_ns) / 1e9,
                         internal_interrupt_fired=interrupted.is_set(), finished_utc=utc())
            checkpoint(directory, state)
            event(directory, "worker_finished", status=state["status"], reason=state.get("reason"))


def wait_ready(process):
    deadline = time.monotonic() + STARTUP_SECONDS
    collected = b""
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        while b"\n" not in collected:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not selector.select(remaining):
                raise TimeoutError("Worker did not become ready within twenty seconds")
            part = os.read(process.stdout.fileno(), 4096)
            if not part:
                raise RuntimeError("Worker exited before its ready handshake")
            collected += part
    line, rest = collected.split(b"\n", 1)
    ready = json.loads(line)
    if ready.get("event") != "ready":
        raise RuntimeError("Invalid worker handshake")
    return ready, collected, rest


def finalize_prefix(directory):
    """Archive the last completely committed original-clause prefix after exit."""
    state = read_json(directory / "checkpoint.json")
    variables, clauses = read_cnf(directory / "initial.cnf.gz")
    residual_clause_count = 0
    for filename in state["committed_blocks"]:
        block = read_json(directory / filename)
        if block["variable_range"][0] != variables + 1 or block["clause_range"][0] != len(clauses) + 1:
            raise ValueError("Noncontiguous committed block")
        clauses.extend(block["clauses"])
        variables = block["variable_range"][1]
        residual_clause_count += block["residual_clause_count"]
    if (variables, len(clauses)) != (state["active_variables"], state["active_clauses"]):
        raise ValueError("Checkpoint and original-clause prefix disagree")
    if residual_clause_count != state["active_residual_clause_count"]:
        raise ValueError("Checkpoint and residual-clause count disagree")
    saved_models = []
    for path in sorted(directory.glob("model-*.json.gz")):
        model = json.loads(gzip.decompress(path.read_bytes()))
        saved_models.append({"path": path.name, "gzip_sha256": digest(path.read_bytes()),
                             "round": model["round"], "active_clauses": model["active_clauses"],
                             "active_variables": model["active_variables"],
                             "active_block_count": model["active_block_count"],
                             "active_residual_clause_count": model["active_residual_clause_count"],
                             "separation_status": model["separation_status"]})
    orphans = sorted(path.name for path in directory.glob("block-*.json") if path.name not in state["committed_blocks"])
    result = {"final_original_cnf": save_cnf(directory / "final.cnf.gz", variables, clauses),
              "committed_blocks": state["committed_blocks"], "models": saved_models,
              "residual_clause_count": residual_clause_count,
              "uncommitted_block_files": orphans,
              "partial_files": sorted(path.name for path in directory.glob("*.part")),
              "prefix_scope": "Last fully committed original-clause prefix. A killed pending block may have been partly loaded; no later model is claimed for it.",
              "checkpoint_sha256": digest((directory / "checkpoint.json").read_bytes())}
    write_json(directory / "final.json", result)
    return result


def run_instance(root, mode):
    directory = root / mode
    config = MODES[mode]
    metadata = {"mode": mode, "started_utc": utc(), "config": config,
                "startup_limit_seconds": STARTUP_SECONDS, "raw_worker_returncode": None}
    usage_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    process = None
    ready = None
    received = b""
    with (directory / "stderr.log").open("wb") as stderr:
        try:
            process = subprocess.Popen([sys.executable, str(root / "frozen.source.py"), "--worker", str(directory)],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr, bufsize=0)
            ready, received, _ = wait_ready(process)
            metadata["ready"] = ready
            write_json(directory / "wrapper.json", metadata)
            process.stdin.write(b"go\n")
            process.stdin.flush()
            deadline = ready["ready_monotonic_ns"] / 1e9 + config["hard_seconds"]
            try:
                process.wait(timeout=max(0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=3)
                metadata.update(wrapper_status="KILLED_AT_HARD_DEADLINE", reason="hard wall deadline from worker ready, including separation")
            else:
                metadata["wrapper_status"] = "EXITED" if process.returncode == 0 else "WORKER_ERROR"
        except Exception:
            metadata.update(wrapper_status="WRAPPER_ERROR", traceback=traceback.format_exc())
            if process is not None and process.poll() is None:
                process.kill()
                process.wait(timeout=3)
        finally:
            if process is not None:
                metadata["raw_worker_returncode"] = process.returncode
                if process.stdout is not None:
                    received += process.stdout.read()
                    process.stdout.close()
                if process.stdin is not None:
                    process.stdin.close()
            (directory / "stdout.log").write_bytes(received)
    usage_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    metadata["resource"] = {
        "child_user_cpu_seconds": usage_after.ru_utime - usage_before.ru_utime,
        "child_system_cpu_seconds": usage_after.ru_stime - usage_before.ru_stime,
        "cumulative_child_maximum_rss_native": usage_after.ru_maxrss,
        "rss_scope": "RUSAGE_CHILDREN maximum across this wrapper process's children; not a per-instance peak",
        "rss_unit": "bytes" if sys.platform == "darwin" else "KiB",
    }
    if ready is not None:
        metadata["observed_seconds_from_ready"] = (time.monotonic_ns() - ready["ready_monotonic_ns"]) / 1e9
    state = read_json(directory / "checkpoint.json")
    if metadata["wrapper_status"] != "EXITED" or state["status"] in {"PREPARED", "RUNNING"}:
        state.update(status="INCOMPLETE" if metadata["wrapper_status"] == "KILLED_AT_HARD_DEADLINE" else "ERROR",
                     reason=metadata.get("reason", metadata["wrapper_status"]), parent_finalized_utc=utc())
        write_json(directory / "checkpoint.json", state)
    metadata["status"] = state["status"]
    metadata["reason"] = state.get("reason")
    cleanup_start = time.monotonic()
    metadata["artifact"] = finalize_prefix(directory)
    metadata["finalization_wall_seconds"] = time.monotonic() - cleanup_start
    metadata["finished_utc"] = utc()
    write_json(directory / "wrapper.json", metadata)
    return metadata


def prepare(root):
    if platform.python_version() != "3.13.2" or pysat.__version__ != PYTHON_SAT:
        raise SystemExit("Require Python 3.13.2 and python-sat==1.9.dev15 via uv")
    root.mkdir(parents=False, exist_ok=False)
    source = Path(__file__).resolve()
    protocol = source.with_suffix(".md")
    diagnosis = source.with_name("direction_incremental_order_diagnosis.json")
    if digest(diagnosis.read_bytes()) != DIAGNOSIS_SHA256:
        raise ValueError("The frozen correction diagnosis is missing or changed")
    source_bytes, protocol_bytes = source.read_bytes(), protocol.read_bytes()
    (root / "frozen.source.py").write_bytes(source_bytes)
    (root / "frozen.protocol.md").write_bytes(protocol_bytes)
    frozen = {
        "schema": SCHEMA, "frozen_utc": utc(), "source_sha256": digest(source_bytes),
        "predecessor_source_sha256": PREDECESSOR_SOURCE_SHA256,
        "correction_diagnosis": {"path": str(diagnosis), "sha256": DIAGNOSIS_SHA256},
        "sole_search_change": "Direct clauses for each reported short witness outside every selected order block",
        "selector_changed": False, "initial_cnf_changed": False,
        "expected_initial_raw_sha256": EXPECTED_INITIAL_SHA256,
        "protocol_sha256": digest(protocol_bytes), "python_version": platform.python_version(),
        "python_executable": sys.executable, "python_sat_version": pysat.__version__,
        "solver_backend": BACKEND, "solver_version": "Glucose 4.2.1 bundled by the pinned PySAT wheel",
        "solver_incremental_mode": True, "warm_start": False, "assumptions": [],
        "platform": platform.platform(), "modes": MODES,
        "max_complete_target_graphs": MAX_GRAPH, "max_blocks_per_graph": MAX_BLOCK_PER_GRAPH,
        "max_dynamic_target_blocks": MAX_BLOCK, "startup_seconds": STARTUP_SECONDS,
        "max_residual_clauses_per_graph": 77,
        "maximum_residual_clauses_for_31_batches": 2387,
        "no_seed_or_fixed_target_arc": True, "instances": {},
        "runtime_source": [],
    }
    for path in (Path(pysat.solvers.__file__), Path(pysolvers.__file__)):
        frozen["runtime_source"].append({"path": str(path), "sha256": digest(path.read_bytes())})
    for mode in MODES:
        directory = root / mode
        directory.mkdir()
        encoding, clauses = build_initial(mode)
        write_json(directory / "encoding.json", encoding)
        cnf = save_cnf(directory / "initial.cnf.gz", encoding["variable_count"], clauses)
        if cnf["raw_sha256"] != EXPECTED_INITIAL_SHA256[mode]:
            raise ValueError(f"Initial CNF changed from the frozen predecessor: {mode}")
        state = {"schema": SCHEMA, "mode": mode, "status": "PREPARED", "models": [],
                 "solve_returns": [], "committed_blocks": [],
                 "active_residual_clause_count": 0,
                 "active_variables": encoding["variable_count"], "active_clauses": encoding["clause_count"]}
        write_json(directory / "checkpoint.json", state)
        frozen["instances"][mode] = {"initial_original_cnf": cnf,
                                      "encoding_sha256": digest((directory / "encoding.json").read_bytes())}
    write_json(root / "frozen.json", frozen)
    manifest = {"schema": SCHEMA, "status": "PREPARED", "created_utc": utc(),
                "frozen_sha256": digest((root / "frozen.json").read_bytes()),
                "instances": {}, "target_started": False, "unsat_proof_checked": False}
    manifest["global_residual_supplement_count"] = 0
    write_json(root / "manifest.json", manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--prepare-only", action="store_true")
    action.add_argument("--run", action="store_true")
    action.add_argument("--worker", type=Path)
    parser.add_argument("--output-directory", type=Path,
                        default=Path(__file__).with_name("direction_incremental_complete_artifact"))
    args = parser.parse_args()
    if args.worker is not None:
        worker(args.worker.resolve())
        return
    root = args.output_directory.resolve()
    if root.exists():
        raise SystemExit(f"Refusing to overwrite or resume existing artifact directory: {root}")
    manifest = prepare(root)
    if args.prepare_only:
        print(json.dumps({"status": "PREPARED", "directory": str(root)}))
        return
    for mode, expected in (("control11", "SOLVER_REPORTED_UNSAT"), ("control12", "CONTROL_SAT")):
        result = run_instance(root, mode)
        manifest["instances"][mode] = result
        write_json(root / "manifest.json", manifest)
        if result["status"] != expected:
            manifest.update(status="CONTROL_FAILED", failed_control=mode, finished_utc=utc())
            write_json(root / "manifest.json", manifest)
            print(json.dumps({"status": manifest["status"], "failed_control": mode}))
            return
    manifest.update(status="TARGET_RUNNING", target_started=True)
    write_json(root / "manifest.json", manifest)
    result = run_instance(root, "target")
    manifest["instances"]["target"] = result
    manifest["global_residual_supplement_count"] = result["artifact"]["residual_clause_count"]
    manifest.update(status=result["status"], finished_utc=utc())
    write_json(root / "manifest.json", manifest)
    print(json.dumps({"status": result["status"], "reason": result.get("reason"), "directory": str(root)}))


if __name__ == "__main__":
    main()
