"""One unseeded n=22 joint-parent SAT control, with a 120-second solve limit.

Run from the unit using:
uv run --with python-sat==1.9.dev15 python work/direction_convex_synthesis.py

--prepare-only builds and hashes the formula without calling a solver.
The normal invocation refuses to overwrite an existing result.
"""

import argparse
from collections import deque
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import platform
import resource
import subprocess
import sys
import tempfile
import time

import pysat
from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Solver


N = 22
PARENT_COUNT = 4
TIME_LIMIT_SECONDS = 120


def build_formula():
    pool = IDPool()
    parent = [
        {(u, v): pool.id(("parent", i, u, v)) for u in range(N) for v in range(N) if u != v}
        for i in range(PARENT_COUNT)
    ]
    child = {(u, v): pool.id(("child", u, v)) for u in range(N) for v in range(N) if u != v}
    formula = CNF()

    def exclude_short_cycles(arcs):
        for u, v in combinations(range(N), 2):
            formula.append([-arcs[u, v], -arcs[v, u]])
        for u, v, w in combinations(range(N), 3):
            formula.append([-arcs[u, v], -arcs[v, w], -arcs[w, u]])
            formula.append([-arcs[u, w], -arcs[w, v], -arcs[v, u]])

    for i, arcs in enumerate(parent):
        exclude_short_cycles(arcs)
        for u in range(N):
            row = [arcs[u, v] for v in range(N) if u != v]
            formula.extend(CardEnc.atleast(row, bound=6, vpool=pool, encoding=EncType.seqcounter))
            upper = 6 if u == i else 8
            formula.extend(CardEnc.atmost(row, bound=upper, vpool=pool, encoding=EncType.seqcounter))

    for edge, child_literal in child.items():
        inputs = [arcs[edge] for arcs in parent]
        for pair in combinations(inputs, 2):
            formula.append([-child_literal, *pair])
        for triple in combinations(inputs, 3):
            formula.append([child_literal, *(-literal for literal in triple)])
    for u in range(N):
        row = [child[u, v] for v in range(N) if u != v]
        formula.extend(CardEnc.atleast(row, bound=7, vpool=pool, encoding=EncType.seqcounter))

    # These constraints already follow from threshold membership and parental
    # cycle exclusions. They restrict no additional models.
    exclude_short_cycles(child)
    return formula, parent, child


def dimacs_bytes(formula):
    header = f"p cnf {formula.nv} {len(formula.clauses)}\n"
    return (header + "".join(" ".join(map(str, clause)) + " 0\n" for clause in formula.clauses)).encode()


def bfs_girth(adjacency):
    answer = None
    for start in range(len(adjacency)):
        distance = {start: 0}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in adjacency[u]:
                if v == start:
                    length = distance[u] + 1
                    answer = length if answer is None else min(answer, length)
                if v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return answer


def integer_matrix_girth(adjacency):
    n = len(adjacency)
    matrix = [[int(v in adjacency[u]) for v in range(n)] for u in range(n)]
    power = [[int(u == v) for v in range(n)] for u in range(n)]
    for length in range(1, n + 1):
        power = [
            [sum(power[u][j] * matrix[j][v] for j in range(n)) for v in range(n)]
            for u in range(n)
        ]
        if any(power[v][v] for v in range(n)):
            return length
    return None


def check_graph(adjacency):
    assert len(adjacency) == N
    assert all(row == sorted(set(row)) for row in adjacency)
    assert all(0 <= v < N and v != u for u, row in enumerate(adjacency) for v in row)
    outdegree = list(map(len, adjacency))
    indegree = [sum(v in row for row in adjacency) for v in range(N)]
    girth = bfs_girth(adjacency)
    independent_girth = integer_matrix_girth(adjacency)
    assert girth == independent_girth and (girth is None or girth >= 4)
    return {
        "adjacency": adjacency,
        "adjacency_sha256": sha256(json.dumps(adjacency, separators=(",", ":")).encode()).hexdigest(),
        "n": N,
        "m": sum(outdegree),
        "outdegree": outdegree,
        "indegree": indegree,
        "minimum_outdegree": min(outdegree),
        "maximum_outdegree": max(outdegree),
        "girth_bfs": girth,
        "girth_integer_matrix": independent_girth,
    }


def verify_model(formula, parent, child, model):
    truth = set(model)
    assert all(-literal not in truth for literal in truth)
    assert {abs(literal) for literal in truth} == set(range(1, formula.nv + 1))
    assert all(any(literal in truth for literal in clause) for clause in formula.clauses)

    def decode(arcs):
        return [[v for v in range(N) if v != u and arcs[u, v] in truth] for u in range(N)]

    parental_adjacency = [decode(arcs) for arcs in parent]
    child_adjacency = decode(child)
    parents = [check_graph(adjacency) for adjacency in parental_adjacency]
    checked_child = check_graph(child_adjacency)
    for i, graph in enumerate(parents):
        assert graph["minimum_outdegree"] == 6
        assert graph["maximum_outdegree"] <= 8
        assert graph["outdegree"][i] == 6
    assert checked_child["minimum_outdegree"] >= 7
    recomputed = [
        [v for v in range(N) if v != u and sum(v in adjacency[u] for adjacency in parental_adjacency) >= 3]
        for u in range(N)
    ]
    assert recomputed == child_adjacency
    return {
        "all_cnf_clauses_satisfied": True,
        "exact_membership_checked": True,
        "parent": parents,
        "child": checked_child,
        "full_solver_model_sha256": sha256(json.dumps(model, separators=(",", ":")).encode()).hexdigest(),
    }


def worker(path):
    formula = CNF(from_file=str(path))
    with Solver(name="cadical195", bootstrap_with=formula.clauses, use_timer=True) as solver:
        print(json.dumps({"event": "ready", "variables": solver.nof_vars()}), flush=True)
        start = time.perf_counter()
        answer = solver.solve()  # The only target solver call.
        payload = {
            "status": "SAT" if answer else "UNSAT",
            "solve_wall_seconds": time.perf_counter() - start,
            "solve_cpu_seconds": solver.time(),
            "solver_statistics": solver.accum_stats(),
        }
        if answer:
            payload["model"] = solver.get_model()
        print(json.dumps(payload), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--worker", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    if args.worker:
        worker(args.worker)
        return
    if not args.prepare_only and args.output.exists():
        raise SystemExit("Refusing a second run: result path already exists")
    if sys.version_info[:3] != (3, 13, 2):
        raise SystemExit("Use the unit's pinned Python 3.13.2")
    formula, parent, child = build_formula()
    serialized = dimacs_bytes(formula)
    metadata = {
        "experiment": "One unplanted joint-parent topology synthesis control",
        "domain": {
            "n": N,
            "forbidden_max_cycle_length": 3,
            "parent_count": PARENT_COUNT,
            "parent_row_degree_range": [6, 8],
            "designated_degree_six_vertex": [0, 1, 2, 3],
            "distinct_deficit_scope": "Distinct parental degree-six witnesses are an explicit domain restriction; not assumed WLOG for arbitrary parent families",
            "child_membership": "arc iff present in at least three of four parents",
            "child_minimum_outdegree": 7,
            "redundant_child_digon_triangle_exclusions": True,
            "fixed_arcs_or_seed": None,
            "indegree_constraint": None,
            "block_cyclic_or_symmetry_constraint": None,
        },
        "python_version": platform.python_version(),
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "python_sat_version": pysat.__version__,
        "solver": "CaDiCaL195 (CaDiCaL 1.9.5 backend)",
        "platform": platform.platform(),
        "cardinality_encoding": "PySAT sequential counter",
        "formula": {
            "variables": formula.nv,
            "clauses": len(formula.clauses),
            "dimacs_bytes": len(serialized),
            "dimacs_sha256": sha256(serialized).hexdigest(),
            "reconstruct": "Run this script with --prepare-only using the recorded PySAT version",
        },
        "limit": {"target_solver_calls": 1, "solver_wall_seconds": TIME_LIMIT_SECONDS, "worker_processes": 1},
        "unsat_proof_checked": False,
    }
    if args.prepare_only:
        print(json.dumps(metadata, indent=2))
        return

    # Write a marker before starting; an interruption cannot silently authorize
    # a second invocation. Temporary DIMACS has the exact hash recorded above.
    metadata["status"] = "RUNNING"
    metadata["started_utc"] = datetime.now(timezone.utc).isoformat()
    args.output.write_text(json.dumps(metadata, indent=2) + "\n")
    usage_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    with tempfile.TemporaryDirectory(prefix="ch-convex-synthesis-") as temporary:
        formula_path = Path(temporary) / "formula.cnf"
        formula_path.write_bytes(serialized)
        process = subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), "--worker", str(formula_path)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        ready_line = process.stdout.readline()
        ready = json.loads(ready_line) if ready_line else {}
        if ready.get("event") != "ready":
            stdout, stderr = process.communicate()
            metadata.update(status="ERROR", stdout=stdout, stderr=stderr, ready_line=ready_line)
        else:
            print(json.dumps({"event": "solver_started", "formula_sha256": metadata["formula"]["dimacs_sha256"]}), flush=True)
            start = time.perf_counter()
            try:
                stdout, stderr = process.communicate(timeout=TIME_LIMIT_SECONDS)
            except subprocess.TimeoutExpired:
                process.kill()
                stdout, stderr = process.communicate()
                metadata.update(status="UNKNOWN", reason="120-second solver timeout from ready marker; worker killed without a grace interval")
            else:
                if process.returncode != 0:
                    metadata.update(status="ERROR", reason="worker exited unsuccessfully", stdout=stdout)
                else:
                    payload = json.loads(stdout.strip())
                    model = payload.pop("model", None)
                    metadata.update(payload)
                    if metadata["status"] == "SAT":
                        metadata["verification"] = verify_model(formula, parent, child, model)
                    elif metadata["status"] == "UNSAT":
                        metadata["interpretation"] = "Solver-reported UNSAT for this domain; no independently checked proof"
            metadata["parent_observed_solve_wall_seconds"] = time.perf_counter() - start
            metadata["worker_returncode"] = process.returncode
            metadata["worker_stderr"] = stderr
    usage_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    metadata["resource"] = {
        "worker_user_cpu_seconds": usage_after.ru_utime - usage_before.ru_utime,
        "worker_system_cpu_seconds": usage_after.ru_stime - usage_before.ru_stime,
        "worker_maximum_resident_set_size_native": usage_after.ru_maxrss,
        "maximum_resident_set_size_unit": "bytes on macOS, kibibytes on Linux",
    }
    metadata["interpretation"] = metadata.get("interpretation", "This control is not itself a CH counterexample target; no automatic parameter growth is selected")
    metadata["finished_utc"] = datetime.now(timezone.utc).isoformat()
    args.output.write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps({key: metadata[key] for key in ("status", "formula", "resource", "interpretation")}, indent=2))


if __name__ == "__main__":
    main()
