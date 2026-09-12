"""One n=10 dual-cut worker with complete half-integral initialization.

Derivative of the frozen packing worker; no old cuts or graphs are loaded.
No imported search helpers, seeds, proof logging, or internal supervisor.
The supervisor owns terminal.json and the 60-second/32-MiB limits.
"""

import argparse
from collections import deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from math import ceil, gcd, lcm
from pathlib import Path
import platform
import subprocess
import sys
import time
import traceback


N, GATE, MAX_ROUNDS = 10, F(10, 3), 64
CADICAL = Path("/opt/homebrew/bin/cadical")
ARCS = [(u, v) for u in range(N) for v in range(N) if u != v]
VAR = {arc: i + 1 for i, arc in enumerate(ARCS)}
SHARED = [(a, b, v) for a, b in combinations(range(N), 2) for v in range(N) if v not in (a, b)]
QVAR = {triple: 91 + i for i, triple in enumerate(SHARED)}
PAIRS, TRIPLES = list(combinations(range(N), 2)), list(combinations(range(N), 3))
RVAR = {pair: 451 + i for i, pair in enumerate(PAIRS)}
SHARED3 = [(a, b, c, v) for a, b, c in TRIPLES for v in range(N) if v not in (a, b, c)]
TVAR = {quadruple: 496 + i for i, quadruple in enumerate(SHARED3)}
TRVAR = {triple: 1336 + i for i, triple in enumerate(TRIPLES)}


def binding(path):
    path = Path(path)
    digest, size = sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
            size += len(block)
    return {"path": str(path.absolute()), "sha256": digest.hexdigest(), "bytes": size}


def atomic(path, value):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def graph_data(graph):
    n, shortest = len(graph), None
    assert all(row == sorted(set(row)) and row and u not in row
               and all(0 <= v < len(graph) for v in row) for u, row in enumerate(graph))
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
    raw = json.dumps(graph, separators=(",", ":")).encode()
    return {"adjacency": graph, "adjacency_sha256": sha256(raw).hexdigest(),
            "girth": len(shortest), "shortest_cycle": shortest}


def base_clauses():
    clauses = [[VAR[u, v] for v in range(N) if u != v] for u in range(N)]
    clauses += [[-VAR[u, v], -VAR[v, u]] for u, v in combinations(range(N), 2)]
    for u, v, w in combinations(range(N), 3):
        for cycle in ((u, v, w), (u, w, v)):
            clauses.append([-VAR[cycle[i], cycle[(i + 1) % 3]] for i in range(3)])
    assert len(clauses) == 295
    for a, b, v in SHARED:
        q, left, right = QVAR[a, b, v], VAR[a, v], VAR[b, v]
        clauses.extend([[-q, left], [-q, right], [q, -left, -right]])
    for a, b in PAIRS:
        common = [QVAR[a, b, v] for v in range(N) if v not in (a, b)]
        clauses.append([-RVAR[a, b]] + common)
        clauses.extend([[-q, RVAR[a, b]] for q in common])
    for a, b, c, v in SHARED3:
        t, left, right = TVAR[a, b, c, v], QVAR[a, b, v], VAR[c, v]
        clauses.extend([[-t, left], [-t, right], [t, -left, -right]])
    for a, b, c in TRIPLES:
        common = [TVAR[a, b, c, v] for v in range(N) if v not in (a, b, c)]
        clauses.append([-TRVAR[a, b, c]] + common)
        clauses.extend([[-t, TRVAR[a, b, c]] for t in common])
    for owners in combinations(range(N), 4):
        clauses.append([RVAR[a, b] for a, b in combinations(owners, 2)])
    assert len(clauses) == 5470
    for h in range(3):
        for high in combinations(range(N), h):
            remaining = [v for v in range(N) if v not in high]
            for low in combinations(remaining, 7 - 2 * h):
                owners = sorted(high + low)
                clause = [RVAR[a, b] for a, b in combinations(owners, 2) if a in high or b in high]
                clause.extend(TRVAR[triple] for triple in combinations(low, 3))
                assert len(clause) == (35, 15, 8)[h]
                clauses.append(clause)
    assert len(QVAR) == 360 and len(RVAR) == 45 and len(TVAR) == 840 and len(TRVAR) == 120
    assert max(TRVAR.values()) == 1455 and len(clauses) == 9370 and sum(map(len, clauses)) == 57585
    return clauses


def threshold_clauses(weights, denominator, arc_variables, selector):
    assert len(weights) == len(arc_variables) <= 9 and all(w > 0 for w in weights)
    assert len(set(arc_variables + [selector])) == len(arc_variables) + 1
    maximal, clauses = [], []
    for mask in range(1 << len(weights)):
        total = sum(w for i, w in enumerate(weights) if mask & (1 << i))
        if total <= denominator and all(mask & (1 << i) or total + w > denominator
                                        for i, w in enumerate(weights)):
            maximal.append(mask)
            clauses.append([-selector] + [v for i, v in enumerate(arc_variables) if not mask & (1 << i)])
    return maximal, clauses


def dual_cut(dual, round_index):
    denominator = lcm(*(w.denominator for w in dual))
    weights = [int(w * denominator) for w in dual]
    assert all(w >= 0 for w in weights) and sum(dual) >= GATE
    selectors = list(range(1456 + 10 * round_index, 1466 + 10 * round_index))
    clauses, columns = [selectors], []
    for j, selector in enumerate(selectors):
        owners = [i for i in range(N) if i != j and weights[i] > 0]
        arc_variables, local = [VAR[i, j] for i in owners], [weights[i] for i in owners]
        masks, encoded = threshold_clauses(local, denominator, arc_variables, selector)
        columns.append({"column": j, "selector": selector, "owners": owners,
                        "arc_variables": arc_variables, "weights": local, "maximal_bad_masks": masks})
        clauses.extend(encoded)
    return {"D": denominator, "a": weights, "dual_mass": str(sum(dual)),
            "selectors": selectors, "columns": columns, "clauses": clauses}


def encoding_control():
    clauses, graphs = base_clauses(), []
    for name, size, steps, expected in (("padded_C7_step12", 7, (1, 2), False),
                                       ("C10_step123", 10, (1, 2, 3), True)):
        graph = [sorted((u + step) % size for step in steps) for u in range(size)]
        graph += [graph[0][:] for _ in range(N - size)]
        values = {VAR[u, v]: v in graph[u] for u, v in ARCS}
        values.update({QVAR[a, b, v]: values[VAR[a, v]] and values[VAR[b, v]] for a, b, v in SHARED})
        values.update({RVAR[a, b]: any(values[QVAR[a, b, v]] for v in range(N) if v not in (a, b))
                       for a, b in PAIRS})
        values.update({TVAR[a, b, c, v]: values[QVAR[a, b, v]] and values[VAR[c, v]]
                       for a, b, c, v in SHARED3})
        values.update({TRVAR[a, b, c]: any(values[TVAR[a, b, c, v]] for v in range(N) if v not in (a, b, c))
                       for a, b, c in TRIPLES})
        failed = [i for i, row in enumerate(clauses) if not any(values[abs(v)] == (v > 0) for v in row)]
        assert all(i >= 5470 for i in failed) and (not failed) == expected
        checked = graph_data(graph)
        assert checked["girth"] == 4
        graphs.append({"name": name, "graph": checked, "expected_satisfied": expected,
                       "assignment": [i if values[i] else -i for i in range(1, 1456)],
                       "violated_clause_indices": failed})
        if expected:
            weights = [F(1, 3)] * N
            assert all(sum(weights[v] for v in row) == 1 for row in graph)
            assert all(sum(weights[u] for u in range(N) if v in graph[u]) == 1 for v in range(N))
            assert sum(weights) == GATE
            graphs[-1]["direct_certificate"] = {"primal": list(map(str, weights)), "dual": list(map(str, weights)),
                                                "optimum": str(GATE)}
    return {"status": "PASSED", "graphs": graphs, "base_variables": 1455, "base_clauses": 9370,
            "scope": "Literal assignments to the half-integral relaxation; direct rational control certificate, no SAT or LP calls, no strict-gate claim"}


def support_data(graph, primal):
    labels = [u for u, weight in enumerate(primal) if weight > 0]
    index = {v: i for i, v in enumerate(labels)}
    support = [[index[v] for v in graph[u] if v in index] for u in labels]
    weights = [primal[u] for u in labels]
    assert all(sum(weights[v] for v in row) >= 1 for row in support)
    result = graph_data(support)
    denominator = lcm(*(w.denominator for w in weights))
    integers = [int(w * denominator) for w in weights]
    divisor = gcd(*integers)
    integers = [w // divisor for w in integers]
    order, degree = sum(integers), min(sum(integers[v] for v in row) for row in support)
    result.update(labels=labels, weights=list(map(str, weights)), mass=str(sum(weights)), optimality_claimed=False,
                  primitive_expansion={"denominator": denominator, "weight_gcd": divisor,
                      "integer_weights": integers, "expanded_order": order, "minimum_outdegree": degree,
                      "ratio": str(F(order, degree)), "ceiling": ceil(F(order, degree)),
                      "counterexample": result["girth"] > ceil(F(order, degree))})
    return result


def parse_sat(stdout, returncode, variables, clauses):
    statuses, signed = [], {}
    for line in stdout.splitlines():
        if line.startswith("s "):
            statuses.append(line[2:].strip())
        if line.startswith("v "):
            for literal in map(int, line[2:].split()):
                if literal:
                    assert 1 <= abs(literal) <= variables and abs(literal) not in signed
                    signed[abs(literal)] = literal
    assert len(statuses) == 1
    status = statuses[0]
    if status == "SATISFIABLE":
        assert returncode == 10 and set(signed) == set(range(1, variables + 1))
        assert all(any(signed[abs(v)] == v for v in row) for row in clauses)
    elif status == "UNSATISFIABLE":
        assert returncode == 20 and not signed
    else:
        assert status == "UNKNOWN" and not signed
    return status, [signed[i] for i in sorted(signed)]


def run(args):
    out = args.artifact_dir
    assert out.is_absolute() and out.is_dir() and args.protocol.is_absolute() and args.bindings.is_absolute()
    assert {p.name for p in out.iterdir()} <= {"bindings.json", "supervisor.json", "stdout.log", "stderr.log"}
    freeze = json.loads(args.bindings.read_text())
    counts = {"sat_calls_started": 0, "lp_calls_started": 0, "completed_pairs": 0, "cuts_completed": 0}
    manifest = {"schema": "ch77-cover-half-worker-v1", "freeze": freeze, "bindings_file": binding(args.bindings),
                "source": binding(__file__), "protocol": binding(args.protocol),
                "supervisor_start_monotonic": args.supervisor_start_monotonic,
                "arc_variables": [[u, v, VAR[u, v]] for u, v in ARCS],
                "q_variables": [[a, b, v, QVAR[a, b, v]] for a, b, v in SHARED],
                "R_variables": [[a, b, RVAR[a, b]] for a, b in PAIRS],
                "t_variables": [[a, b, c, v, TVAR[a, b, c, v]] for a, b, c, v in SHARED3],
                "T_variables": [[a, b, c, TRVAR[a, b, c]] for a, b, c in TRIPLES],
                "base_variables": 1455, "base_clauses": base_clauses(),
                "limits_owner": "supervisor", "runtime": {"python": platform.python_version()}}
    record, record_path = None, None

    def checkpoint(stage, update_round=True):
        if record is not None and update_round:
            record["stage"] = stage
            atomic(record_path, record)
        atomic(out / "progress.json", {"stage": stage, "round": None if record is None else record["round"],
                                       "elapsed_seconds": time.monotonic() - args.supervisor_start_monotonic, **counts})

    def finish(status, error=None):
        checkpoint("worker_finished", update_round=False)
        inventory = {p.name: binding(p) for p in sorted(out.iterdir()) if p.is_file()
                     and p.name not in {"result.json", "terminal.json", "supervisor.json", "stdout.log", "stderr.log"}}
        result = {"status": status, **counts, "artifact_inventory": inventory,
                  "elapsed_seconds": time.monotonic() - args.supervisor_start_monotonic,
                  "global_exclusion_certified": False, "proof_logging": False, "error": error}
        atomic(out / "result.json", result)
        return result

    atomic(out / "manifest.json", manifest)
    try:
        checkpoint("bindings_check")
        assert freeze["schema"] == "ch77-cover-half-freeze-v1"
        assert freeze["baseline_commit"] == "a01b41383c6f6ae0966d66bcea6fe1d74153f6b1"
        assert freeze["parameters"] == {"n": N, "threshold": str(GATE), "max_rounds": MAX_ROUNDS,
                "worker_wall_seconds": 60, "artifact_byte_cap": 33554432, "packing_owner_count": 4,
                "half_integral_dual": True}
        bound_paths = set()
        for item in freeze["sources"] + freeze["tools"]:
            actual = binding(item["path"])
            assert all(actual[key] == item[key] for key in ("sha256", "bytes"))
            bound_paths.add(Path(item["path"]).resolve())
        assert {Path(__file__).resolve(), args.protocol.resolve(), CADICAL.resolve(), Path(sys.executable).resolve()} <= bound_paths
        checkpoint("sage_import")
        from sage.all import MixedIntegerLinearProgram
        from sage.env import SAGE_VERSION, SAGE_DATE
        manifest["runtime"].update(sage_version=SAGE_VERSION, sage_date=SAGE_DATE,
                                   executable=binding(sys.executable), cadical=binding(CADICAL))
        atomic(out / "manifest.json", manifest)
        checkpoint("encoding_control")
        atomic(out / "encoding_control.json", encoding_control())
        clauses, variables = base_clauses(), 1455
        for k in range(MAX_ROUNDS):
            prefix = out / f"round_{k:03d}"
            record_path = prefix.with_suffix(".json")
            record = {"round": k}
            cnf = prefix.with_suffix(".cnf")
            checkpoint("cnf_writing")
            cnf.write_text(f"p cnf {variables} {len(clauses)}\n" + "".join(" ".join(map(str, row)) + " 0\n" for row in clauses))
            record["cnf"] = {**binding(cnf), "variables": variables, "clauses": len(clauses)}
            checkpoint("cnf_ready")
            stdout, stderr = prefix.with_suffix(".sat.stdout"), prefix.with_suffix(".sat.stderr")
            record["sat"] = {"command": [str(CADICAL), str(cnf)], "started_monotonic": time.monotonic()}
            counts["sat_calls_started"] += 1
            checkpoint("sat_running")
            with stdout.open("wb") as standard_out, stderr.open("wb") as standard_error:
                process = subprocess.Popen(record["sat"]["command"], stdout=standard_out, stderr=standard_error)
                record["sat"]["pid"] = process.pid
                checkpoint("sat_running")
                code = process.wait()
            ended = time.monotonic()
            record["sat"].update(returncode=code, finished_monotonic=ended,
                                  seconds=ended - record["sat"]["started_monotonic"],
                                  stdout=binding(stdout), stderr=binding(stderr))
            checkpoint("sat_returned")
            status, assignment = parse_sat(stdout.read_text(), code, variables, clauses)
            record["sat"].update(status=status, assignment=assignment)
            checkpoint("sat_complete")
            if status != "SATISFIABLE":
                return finish("solver_UNSAT_UNVERIFIED" if status == "UNSATISFIABLE" else "solver_UNKNOWN")
            graph = [[v for v in range(N) if u != v and assignment[VAR[u, v] - 1] > 0] for u in range(N)]
            record["graph"] = graph_data(graph)
            assert record["graph"]["girth"] >= 4
            checkpoint("graph_saved")
            record["lp"] = {}
            vectors = {}
            for kind in ("primal", "dual"):
                counts["lp_calls_started"] += 1
                record["lp"][kind + "_status"] = "RUNNING"
                checkpoint(kind + "_running")
                lp = MixedIntegerLinearProgram(maximization=kind == "dual", solver="PPL")
                x = lp.new_variable(nonnegative=True)
                lp.set_objective(sum(x[u] for u in range(N)))
                rows = graph if kind == "primal" else [[u for u in range(N) if v in graph[u]] for v in range(N)]
                for row in rows:
                    if row:
                        if kind == "primal":
                            lp.add_constraint(sum(x[u] for u in row) >= 1)
                        else:
                            lp.add_constraint(sum(x[u] for u in row) <= 1)
                started = time.monotonic()
                objective = F(str(lp.solve()))
                vector = [F(str(lp.get_values(x[u]))) for u in range(N)]
                assert all(w >= 0 for w in vector) and sum(vector) == objective
                loads = [sum(vector[u] for u in row) for row in rows]
                assert all(load >= 1 for load in loads) if kind == "primal" else all(load <= 1 for load in loads)
                record["lp"].update({kind: list(map(str, vector)), kind + "_objective": str(objective),
                    kind + "_status": "EXACT_CERTIFICATE", kind + "_seconds": time.monotonic() - started,
                    "primal_row_loads" if kind == "primal" else "dual_column_loads": list(map(str, loads))})
                vectors[kind] = vector
                checkpoint(kind + "_complete")
            primal, dual = vectors["primal"], vectors["dual"]
            tau = sum(primal)
            assert tau == sum(dual)
            record["lp"]["optimum"] = str(tau)
            record["support"] = support_data(graph, primal)
            record["candidate"] = {"full_cover_gain": tau < GATE,
                "full_cover_counterexample": record["graph"]["girth"] > ceil(tau),
                "support_cover_counterexample": record["support"]["girth"] > ceil(tau),
                "support_counterexample": record["support"]["primitive_expansion"]["counterexample"]}
            counts["completed_pairs"] += 1
            checkpoint("pair_complete")
            if any(record["candidate"].values()):
                atomic(out / "candidate.json", {"round": k, "reason": record["candidate"],
                    "full_graph": record["graph"], "full_certificate": record["lp"], "positive_support": record["support"],
                    "scope": "Full cover optimum exact; support weights transferred; exact compact expansion parameters, no support optimum or materialized expansion"})
                return finish("CANDIDATE")
            record["cut"] = dual_cut(dual, k)
            clauses.extend(record["cut"]["clauses"])
            variables += N
            counts["cuts_completed"] += 1
            checkpoint("cut_complete")
        return finish("ROUND_LIMIT")
    except Exception as error:
        if record is not None:
            record["error"] = {"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()}
            atomic(record_path, record)
        return finish("ERROR", {"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--supervisor-start-monotonic", type=float, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--bindings", type=Path, required=True)
    outcome = run(parser.parse_args())
    print(json.dumps({key: outcome[key] for key in ("status", "sat_calls_started", "lp_calls_started", "completed_pairs")}))
    sys.exit(1 if outcome["status"] == "ERROR" else 0)
