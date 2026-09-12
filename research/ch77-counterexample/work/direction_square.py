"""Exact one-parent square-closure SAT model and bounded standalone runner.

Frozen target: n=22, all loopless parent arcs A free, exact parent outdegree3.
For every distinct u,w,v, T[u,w,v] iff A[u,w] and A[w,v]. For u!=v,
H[u,v] iff A[u,v] or at least one T[u,w,v]. H has no digon or triangle
and minimum outdegree7. No indegree, connectivity, seed, anchor, symmetry,
or parent-family constraint is imposed. These short-cycle constraints on H
are equivalent to parent girth at least7.

Modes control6/control7 fix every A arc to C22 steps1,2,3 and require H
outdegree at least6/7 respectively. Each control has one call bounded by5s.
Target has one call bounded by120s. All use one CaDiCaL195 worker and proof
logging disabled. UNSAT is solver-reported only; no unchecked exclusion.
The script never restarts, enlarges a domain, or overwrites a prior result.

Pinned invocation from the unit, after source review:
  uv run --python 3.13.2 --with python-sat==1.9.dev15 python work/direction_square.py --mode MODE --reviewed-script-sha256 SHA
--prepare-only constructs/hashes CNF with zero solver calls. No mode runs
another mode automatically. SAT saves full A/H adjacency, the full literal
assignment, every-clause verification and independent square/girth checks.
"""

import argparse
from collections import deque
from datetime import datetime, timezone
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
import time
import traceback

import pysat
from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Cadical195


N = 22
PARENT_DEGREE = 3
MODES = {
    "target": {"child_degree": 7, "seconds": 120, "expected": None},
    "control6": {"child_degree": 6, "seconds": 5, "expected": "SAT"},
    "control7": {"child_degree": 7, "seconds": 5, "expected": "UNSAT"},
}


def require_environment():
    if sys.version_info[:3] != (3, 13, 2) or pysat.__version__ != "1.9.dev15":
        raise SystemExit("Use Python3.13.2 with python-sat==1.9.dev15")


def build_formula(mode):
    pool = IDPool()
    parent = {(u, v): pool.id(("A", u, v)) for u in range(N) for v in range(N) if u != v}
    child = {(u, v): pool.id(("H", u, v)) for u in range(N) for v in range(N) if u != v}
    two_path = {(u, w, v): pool.id(("T", u, w, v))
                for u in range(N) for w in range(N) for v in range(N) if len({u, w, v}) == 3}
    formula = CNF()
    counts = {}

    def end_category(name, before):
        counts[name] = len(formula.clauses) - before

    before = len(formula.clauses)
    for u in range(N):
        row = [parent[u, v] for v in range(N) if v != u]
        formula.extend(CardEnc.equals(row, bound=PARENT_DEGREE, vpool=pool, encoding=EncType.seqcounter))
    end_category("parent_exact_outdegree", before)

    before = len(formula.clauses)
    for (u, w, v), literal in two_path.items():
        a, b = parent[u, w], parent[w, v]
        formula.append([-literal, a])
        formula.append([-literal, b])
        formula.append([literal, -a, -b])
    end_category("two_path_biconditional", before)

    before = len(formula.clauses)
    for (u, v), h in child.items():
        terms = [parent[u, v]] + [two_path[u, w, v] for w in range(N) if w != u and w != v]
        formula.append([-h, *terms])
        for term in terms:
            formula.append([-term, h])
    end_category("square_biconditional", before)

    before = len(formula.clauses)
    for u, v in combinations(range(N), 2):
        formula.append([-child[u, v], -child[v, u]])
    end_category("child_digon", before)
    before = len(formula.clauses)
    for u, v, w in combinations(range(N), 3):
        formula.append([-child[u, v], -child[v, w], -child[w, u]])
        formula.append([-child[u, w], -child[w, v], -child[v, u]])
    end_category("child_triangle", before)
    before = len(formula.clauses)
    for u in range(N):
        row = [child[u, v] for v in range(N) if v != u]
        formula.extend(CardEnc.atleast(row, bound=MODES[mode]["child_degree"], vpool=pool, encoding=EncType.seqcounter))
    end_category("child_minimum_outdegree", before)

    before = len(formula.clauses)
    if mode != "target":
        for (u, v), literal in parent.items():
            formula.append([literal if 1 <= (v - u) % N <= PARENT_DEGREE else -literal])
    end_category("fixed_control_parent_arc", before)
    assert sum(counts.values()) == len(formula.clauses)
    assert len(parent) == len(child) == 462 and len(two_path) == 9240
    assert counts["two_path_biconditional"] == 27720
    assert counts["square_biconditional"] == 10164
    assert counts["child_digon"] == 231 and counts["child_triangle"] == 3080
    return formula, parent, child, two_path, counts


def dimacs_bytes(formula):
    header = f"p cnf {formula.nv} {len(formula.clauses)}\n"
    return (header + "".join(" ".join(map(str, clause)) + " 0\n" for clause in formula.clauses)).encode()


def bfs_girth(graph):
    best = None
    for root in range(len(graph)):
        distance = [-1] * len(graph)
        distance[root] = 0
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == root:
                    length = distance[u] + 1
                    best = length if best is None else min(best, length)
                if distance[v] < 0:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return best


def boolean_matrix_girth(graph):
    n = len(graph)
    matrix = [sum(1 << v for v in row) for row in graph]
    power = [1 << u for u in range(n)]
    for length in range(1, n + 1):
        following = []
        for row in power:
            result = 0
            while row:
                low = row & -row
                row -= low
                result |= matrix[low.bit_length() - 1]
            following.append(result)
        power = following
        if any(row & (1 << u) for u, row in enumerate(power)):
            return length
    return None


def direct_square(parent):
    rows = list(map(set, parent))
    return [[v for v in range(len(parent)) if v != u and
             (v in rows[u] or any(w in rows[u] and v in rows[w] for w in range(len(parent))))]
            for u in range(len(parent))]


def graph_record(graph):
    assert len(graph) == N
    assert all(row == sorted(set(row)) for row in graph)
    assert all(0 <= v < N and v != u for u, row in enumerate(graph) for v in row)
    girth = bfs_girth(graph)
    assert girth == boolean_matrix_girth(graph)
    outdegree = list(map(len, graph))
    return {"adjacency": graph, "adjacency_sha256": sha256(json.dumps(graph, separators=(",", ":")).encode()).hexdigest(),
            "n": N, "arc_count": sum(outdegree), "outdegree": outdegree,
            "indegree": [sum(v in row for row in graph) for v in range(N)],
            "minimum_outdegree": min(outdegree), "maximum_outdegree": max(outdegree),
            "girth_bfs": girth, "girth_boolean_matrix": girth}


def fixed_control_check(mode):
    a = [sorted((u + step) % N for step in (1, 2, 3)) for u in range(N)]
    h = direct_square(a)
    assert h == [sorted((u + step) % N for step in range(1, 7)) for u in range(N)]
    parent, child = graph_record(a), graph_record(h)
    assert parent["outdegree"] == [3] * N and parent["girth_bfs"] == 8
    assert child["outdegree"] == [6] * N and child["girth_bfs"] == 4
    meets_bound = min(map(len, h)) >= MODES[mode]["child_degree"]
    assert meets_bound == (mode == "control6")
    return {"parent": parent, "child": child, "meets_child_degree_bound": meets_bound,
            "interpretation": "All fixed A arcs determine every T and H; H is exactly C22 steps1..6, so the6/7 degree test is respectively true/false"}


def decode(arcs, model):
    positive = {literal for literal in model if literal > 0}
    return [[v for v in range(N) if v != u and arcs[u, v] in positive] for u in range(N)]


def verify_model(mode, formula, parent, child, two_path, model):
    truth = set(model)
    assert len(truth) == len(model)
    assert all(-literal not in truth for literal in truth)
    assert {abs(literal) for literal in truth} == set(range(1, formula.nv + 1))
    assert all(any(literal in truth for literal in clause) for clause in formula.clauses)
    a, h = decode(parent, model), decode(child, model)
    assert h == direct_square(a)
    for (u, w, v), literal in two_path.items():
        assert (literal in truth) == (w in a[u] and v in a[w])
    parent_record, child_record = graph_record(a), graph_record(h)
    assert parent_record["outdegree"] == [3] * N
    assert child_record["minimum_outdegree"] >= MODES[mode]["child_degree"]
    ga, gh = parent_record["girth_bfs"], child_record["girth_bfs"]
    assert ga is not None and ga >= 7 and gh is not None and gh >= 4
    assert gh == (ga + 1) // 2
    if mode != "target":
        expected = fixed_control_check(mode)
        assert a == expected["parent"]["adjacency"] and h == expected["child"]["adjacency"]
    return {
        "all_cnf_clauses_checked": len(formula.clauses), "all_cnf_clauses_satisfied": True,
        "all_two_path_biconditionals_checked": len(two_path), "exact_offdiagonal_square_checked": True,
        "parent": parent_record, "child": child_record,
        "parent_girth_at_least7_checked": True, "exact_square_girth_identity_checked": True,
        "parent_ch_counterexample": ga > (N + PARENT_DEGREE - 1) // PARENT_DEGREE,
        "child_ch_counterexample": gh > (N + child_record["minimum_outdegree"] - 1) // child_record["minimum_outdegree"],
        "child_uniform_feasible_cover_upper_bound": f"{N}/{MODES[mode]['child_degree']}",
        "cover_scope": "A feasible uniform upper bound only; no optimality or benchmark improvement inferred",
    }


def worker(path, expected_hash):
    require_environment()
    assert sha256(path.read_bytes()).hexdigest() == expected_hash
    formula = CNF(from_file=str(path))
    with Cadical195(use_timer=True, with_proof=False) as solver:
        solver.append_formula(formula.clauses)
        ready_ns = time.monotonic_ns()
        print(json.dumps({"event": "ready", "variables": solver.nof_vars(), "ready_monotonic_ns": ready_ns}), flush=True)
        start = time.perf_counter()
        answer = solver.solve()  # Exactly one call for the selected mode.
        payload = {"status": "SAT" if answer is True else "UNSAT" if answer is False else "UNKNOWN",
                   "solve_wall_seconds": time.perf_counter() - start, "solve_cpu_seconds": solver.time(),
                   "solver_statistics": solver.accum_stats()}
        if answer is True:
            payload["model"] = solver.get_model()
    print(json.dumps(payload), flush=True)


def read_ready(process):
    """Exact raw-fd line read: never prefetch a fast control's result line."""
    deadline = time.monotonic() + 20
    line = bytearray()
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        while len(line) < 16384:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not selector.select(timeout=remaining):
                break
            character = os.read(process.stdout.fileno(), 1)
            if not character:
                break
            line.extend(character)
            if character == b"\n":
                break
    return line.decode(errors="replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=MODES, default="target")
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--reviewed-script-sha256")
    parser.add_argument("--worker", type=Path)
    parser.add_argument("--expected-formula-sha256")
    args = parser.parse_args()
    require_environment()
    if args.worker:
        if not args.expected_formula_sha256:
            raise SystemExit("Worker needs the expected formula hash")
        worker(args.worker, args.expected_formula_sha256)
        return
    source_hash = sha256(Path(__file__).read_bytes()).hexdigest()
    if not args.prepare_only and args.reviewed_script_sha256 != source_hash:
        raise SystemExit("The exact source SHA requires completed root review before execution")
    suffix = "" if args.mode == "target" else "." + args.mode
    stem = Path(__file__).with_suffix("").with_name(Path(__file__).stem + suffix)
    output_path, formula_path, model_path = (Path(str(stem) + ending) for ending in (".json", ".cnf", ".model.json"))
    if not args.prepare_only and any(path.exists() for path in (output_path, formula_path, model_path)):
        raise SystemExit("Refusing another run: this mode already has a solver artifact")
    formula, parent, child, two_path, counts = build_formula(args.mode)
    serialized = dimacs_bytes(formula)
    settings = MODES[args.mode]
    metadata = {
        "experiment": "One free-parent exact off-diagonal square-closure construction", "mode": args.mode,
        "domain": {"n": N, "parent_exact_outdegree": 3, "child_minimum_outdegree": settings["child_degree"],
                   "parent_arcs": "all offdiagonal arcs free" if args.mode == "target" else "all arcs fixed to C22 steps1,2,3",
                   "two_path": "T[u,w,v] iff A[u,w] and A[w,v], all distinct", "child": "H=(A OR A^2) offdiagonal, exact iff",
                   "child_forbidden_cycles": [2, 3], "equivalent_parent_minimum_girth": 7,
                   "parent_loops": False, "child_loops": False, "indegree_constraint": None,
                   "connectivity_constraint": None, "seed": None, "anchor": None, "symmetry_normalization": None},
        "source_sha256": source_hash, "python_version": platform.python_version(), "python_sat_version": pysat.__version__,
        "solver": "CaDiCaL195 (CaDiCaL1.9.5 backend)", "platform": platform.platform(),
        "proof_logging_enabled": False, "unsat_proof_checked": False,
        "formula": {"variables": formula.nv, "clauses": len(formula.clauses), "clause_category": counts,
                    "parent_arc_variables": len(parent), "child_arc_variables": len(child), "two_path_variables": len(two_path),
                    "variable_label_rule": "A IDs1..462 in lex(u,v), H463..924 in lex(u,v), T925..10164 in lex(u,w,v); all indexed vertices distinct where required; auxiliary IDs follow",
                    "dimacs_bytes": len(serialized), "dimacs_sha256": sha256(serialized).hexdigest(),
                    "cardinality_encoding": "PySAT sequential counter", "path": str(formula_path),
                    "reconstruct": f"Run the same source/environment with --mode {args.mode} --prepare-only"},
        "limit": {"solver_calls": 1, "solver_wall_seconds": settings["seconds"], "worker_processes": 1, "startup_wall_seconds": 20,
                  "deadline_origin": "worker monotonic marker immediately before the only solve call", "automatic_restart": False},
        "expected_control_status": settings["expected"], "solver_calls_started": 0,
    }
    if args.mode != "target":
        metadata["fixed_control_direct_check"] = fixed_control_check(args.mode)
    if args.prepare_only:
        metadata["status"] = "PREPARED_ONLY_NO_SOLVER_CALL"
        print(json.dumps(metadata, indent=2))
        return
    metadata.update(status="RUNNING", started_utc=datetime.now(timezone.utc).isoformat())
    output_path.write_text(json.dumps(metadata, indent=2) + "\n")
    formula_path.write_bytes(serialized)
    usage_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--worker", str(formula_path),
                                "--expected-formula-sha256", metadata["formula"]["dimacs_sha256"]],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    ready_line = read_ready(process)
    try:
        ready = json.loads(ready_line) if ready_line else {}
    except json.JSONDecodeError:
        ready = {}
    if not isinstance(ready, dict) or ready.get("event") != "ready":
        process.kill()
        stdout, stderr = process.communicate()
        metadata.update(status="ERROR", reason="worker supplied no valid ready marker", ready_line=ready_line, stdout=stdout)
    else:
        metadata.update(solver_calls_started=1, solver_ready=ready)
        output_path.write_text(json.dumps(metadata, indent=2) + "\n")
        print(json.dumps({"event": "solver_started", "mode": args.mode, "formula_sha256": metadata["formula"]["dimacs_sha256"]}), flush=True)
        deadline_ns = ready["ready_monotonic_ns"] + settings["seconds"] * 10**9
        try:
            stdout, stderr = process.communicate(timeout=max(0, (deadline_ns - time.monotonic_ns()) / 10**9))
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate()
            metadata.update(status="UNKNOWN", reason=f"{settings['seconds']}-second wall limit; worker killed; no restart or domain growth")
        else:
            if process.returncode != 0:
                metadata.update(status="UNKNOWN", reason="worker exited unsuccessfully without a complete result", stdout=stdout)
            else:
                try:
                    payload = json.loads(stdout.strip())
                    model = payload.pop("model", None)
                    metadata.update(payload)
                    if metadata["status"] == "SAT":
                        model_path.write_text(json.dumps(model, separators=(",", ":")) + "\n")
                        metadata["full_model"] = {"path": str(model_path), "sha256": sha256(model_path.read_bytes()).hexdigest(), "bytes": model_path.stat().st_size}
                        metadata["parent_adjacency"] = decode(parent, model)
                        metadata["child_adjacency"] = decode(child, model)
                except Exception:
                    metadata.update(status="ERROR", reason="invalid worker result", error=traceback.format_exc(), stdout=stdout)
        metadata["parent_observed_worker_wall_seconds"] = (time.monotonic_ns() - ready["ready_monotonic_ns"]) / 10**9
        if metadata["status"] == "SAT":
            verification_start = time.perf_counter()
            try:
                metadata["verification"] = verify_model(args.mode, formula, parent, child, two_path, model)
            except Exception:
                metadata.update(status="SAT_VERIFICATION_FAILED", solver_status="SAT", error=traceback.format_exc())
            metadata["verification_wall_seconds"] = time.perf_counter() - verification_start
    metadata["worker_returncode"], metadata["worker_stderr"] = process.returncode, stderr
    usage_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    metadata["resource"] = {"worker_user_cpu_seconds": usage_after.ru_utime - usage_before.ru_utime,
                            "worker_system_cpu_seconds": usage_after.ru_stime - usage_before.ru_stime,
                            "worker_maximum_resident_set_size_native": usage_after.ru_maxrss,
                            "maximum_resident_set_size_unit": "bytes on macOS, kibibytes on Linux"}
    if metadata["status"] == "SAT":
        metadata["interpretation"] = "Verified literal parent and exact square exported; child uniformcover upperbound is not an optimality or new-benchmark claim" if args.mode == "target" else "Fixed C22 square control SAT and independently verified"
    elif metadata["status"] == "UNSAT":
        metadata["interpretation"] = "Solver-reported UNSAT only; proof logging disabled and no independently checked mathematical exclusion claimed"
    else:
        metadata["interpretation"] = "No verified SAT/UNSAT conclusion; no graph exclusion, restart, or parameter growth"
    if settings["expected"] is not None:
        metadata["control_passed"] = metadata["status"] == settings["expected"]
    metadata["finished_utc"] = datetime.now(timezone.utc).isoformat()
    output_path.write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps({key: metadata[key] for key in ("mode", "status", "formula", "resource", "interpretation")}, indent=2))


if __name__ == "__main__":
    main()
