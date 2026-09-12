"""One unrestricted n=21, d+=7, girth>=4 target with all-root cut witnesses.

Use Python 3.13.2 and ephemeral python-sat==1.9.dev15:
  uv run --python 3.13.2 --with python-sat==1.9.dev15 python work/direction_root_cut_search.py --prepare-only

There are exactly three fixed modes: target, control-cap7, control-cap6.
The two controls FIX every arc to C22 with steps 1,...,7. They are not
changed-domain searches. Each normal invocation has one solver call only.
An explicit reviewed source SHA is required, and existing results prohibit
reruns. Preparation constructs and hashes CNF without invoking a solver.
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
import shutil
import subprocess
import sys
import tempfile
import time

import pysat
import pysolvers
from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Cadical195


MODES = {
    "target": {"n": 21, "r": 7, "cap": 6, "seconds": 300, "expected": None},
    "control-cap7": {"n": 22, "r": 7, "cap": 7, "seconds": 10, "expected": "SAT"},
    "control-cap6": {"n": 22, "r": 7, "cap": 6, "seconds": 10, "expected": "UNSAT"},
}
PROOF_SOFT_LIMIT_BYTES = 256 * 1024**2
PROOF_HARD_LIMIT_BYTES = 512 * 1024**2


def build_formula(mode):
    settings = MODES[mode]
    n, r, cap = (settings[key] for key in ("n", "r", "cap"))
    pool = IDPool()
    arcs = {(u, w): pool.id(("A", u, w)) for u in range(n) for w in range(n) if u != w}
    cuts = {(v, u): pool.id(("S", v, u)) for v in range(n) for u in range(n) if v != u}
    reaches = {(v, u): pool.id(("R", v, u)) for v in range(n) for u in range(n) if v != u}
    formula = CNF()
    counts = {}

    def count(name, before):
        counts[name] = len(formula.clauses) - before

    before = len(formula.clauses)
    for u, w in combinations(range(n), 2):
        formula.append([-arcs[u, w], -arcs[w, u]])
    count("digon", before)
    before = len(formula.clauses)
    for u, w, z in combinations(range(n), 3):
        formula.append([-arcs[u, w], -arcs[w, z], -arcs[z, u]])
        formula.append([-arcs[u, z], -arcs[z, w], -arcs[w, u]])
    count("triangle", before)
    before = len(formula.clauses)
    for u in range(n):
        row = [arcs[u, w] for w in range(n) if w != u]
        formula.extend(CardEnc.equals(row, bound=r, vpool=pool, encoding=EncType.seqcounter))
    count("exact_outdegree", before)

    before = len(formula.clauses)
    for v in range(n):
        for u in range(n):
            if u == v:
                continue
            formula.append([-cuts[v, u], -reaches[v, u]])
            formula.append([-arcs[v, u], cuts[v, u], reaches[v, u]])
            formula.append([-arcs[u, v], cuts[v, u], -reaches[v, u]])
        for u in range(n):
            if u == v:
                continue
            for w in range(n):
                if w == v or w == u:
                    continue
                formula.append([-arcs[u, w], -reaches[v, u], cuts[v, w], reaches[v, w]])
    count("root_cut_partition_and_closure", before)
    before = len(formula.clauses)
    for v in range(n):
        row = [cuts[v, u] for u in range(n) if u != v]
        formula.extend(CardEnc.atmost(row, bound=cap, vpool=pool, encoding=EncType.seqcounter))
    count("cut_cardinality", before)

    # A <=cap cut may be padded. ONE simultaneous vertex relabeling fixing 0
    # then maps this cut to 1,...,cap. No other symmetry choices are imposed.
    before = len(formula.clauses)
    for u in range(1, n):
        formula.append([cuts[0, u] if u <= cap else -cuts[0, u]])
    count("root_zero_cut_symmetry", before)
    before = len(formula.clauses)
    if mode != "target":
        # These are fixed-graph encoding controls, with ALL arcs fixed.
        for (u, w), literal in arcs.items():
            formula.append([literal if 1 <= (w - u) % n <= r else -literal])
    count("fixed_control_arc", before)
    assert sum(counts.values()) == len(formula.clauses)
    return formula, arcs, cuts, reaches, counts


def dimacs_bytes(formula):
    header = f"p cnf {formula.nv} {len(formula.clauses)}\n"
    return (header + "".join(" ".join(map(str, clause)) + " 0\n" for clause in formula.clauses)).encode()


def bfs_girth(adjacency):
    answer = None
    for root in range(len(adjacency)):
        distance = {root: 0}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for w in adjacency[u]:
                if w == root:
                    length = distance[u] + 1
                    answer = length if answer is None else min(answer, length)
                if w not in distance:
                    distance[w] = distance[u] + 1
                    queue.append(w)
    return answer


def matrix_girth(adjacency):
    n = len(adjacency)
    matrix = [[int(w in adjacency[u]) for w in range(n)] for u in range(n)]
    power = [[int(u == w) for w in range(n)] for u in range(n)]
    for length in range(1, n + 1):
        power = [[sum(power[u][j] * matrix[j][w] for j in range(n)) for w in range(n)] for u in range(n)]
        if any(power[u][u] for u in range(n)):
            return length
    return None


def after_cut(adjacency, root, cut):
    """Direct BFS, independent of SAT R variables; detect any return to root."""
    reached = {root}
    queue = deque([root])
    while queue:
        u = queue.popleft()
        for w in adjacency[u]:
            if w in cut:
                continue
            if w == root:
                return True, sorted(reached - {root})
            if w not in reached:
                reached.add(w)
                queue.append(w)
    return False, sorted(reached - {root})


def rooted_vertex_maxflow(adjacency, root):
    """Independent unit vertex-capacity Edmonds-Karp, with a split root."""
    n = len(adjacency)
    size = 2 * n + 2
    source, sink = size - 2, size - 1
    capacity = [[0] * size for _ in range(size)]
    for u in range(n):
        if u != root:
            capacity[2 * u][2 * u + 1] = 1
        for w in adjacency[u]:
            a = source if u == root else 2 * u + 1
            b = sink if w == root else 2 * w
            capacity[a][b] = n
    flow = 0
    while True:
        parent = [-1] * size
        parent[source] = source
        queue = deque([source])
        while queue and parent[sink] == -1:
            u = queue.popleft()
            for w, remaining in enumerate(capacity[u]):
                if remaining > 0 and parent[w] == -1:
                    parent[w] = u
                    queue.append(w)
        if parent[sink] == -1:
            return flow
        increment = n
        w = sink
        while w != source:
            u = parent[w]
            increment = min(increment, capacity[u][w])
            w = u
        w = sink
        while w != source:
            u = parent[w]
            capacity[u][w] -= increment
            capacity[w][u] += increment
            w = u
        flow += increment


def verify_model(mode, formula, arcs, cuts, reaches, model):
    n, r, cap = (MODES[mode][key] for key in ("n", "r", "cap"))
    truth = set(model)
    assert all(-literal not in truth for literal in truth)
    assert {abs(literal) for literal in truth} == set(range(1, formula.nv + 1))
    assert all(any(literal in truth for literal in clause) for clause in formula.clauses)
    adjacency = [[w for w in range(n) if w != u and arcs[u, w] in truth] for u in range(n)]
    assert all(row == sorted(set(row)) and len(row) == r for row in adjacency)
    assert all(u not in adjacency[u] and all(u not in adjacency[w] for w in adjacency[u]) for u in range(n))
    girth, independent_girth = bfs_girth(adjacency), matrix_girth(adjacency)
    assert girth == independent_girth and girth is not None and girth >= 4
    certificate = []
    maxflow = []
    for v in range(n):
        cut = [u for u in range(n) if u != v and cuts[v, u] in truth]
        reach = [u for u in range(n) if u != v and reaches[v, u] in truth]
        assert len(cut) <= cap and not set(cut).intersection(reach)
        cycle_survives, actual_reach = after_cut(adjacency, v, set(cut))
        assert not cycle_survives
        assert set(actual_reach).issubset(reach)
        value = rooted_vertex_maxflow(adjacency, v)
        assert value <= len(cut) <= cap
        maxflow.append(value)
        certificate.append({"root": v, "cut": cut, "model_R": reach, "actual_reachable_after_cut": actual_reach})
    assert certificate[0]["cut"] == list(range(1, cap + 1))
    if mode != "target":
        assert adjacency == [sorted((u + step) % n for step in range(1, r + 1)) for u in range(n)]
        assert maxflow == [7] * n
    return {
        "all_cnf_clauses_satisfied": True,
        "adjacency": adjacency,
        "adjacency_sha256": sha256(json.dumps(adjacency, separators=(",", ":")).encode()).hexdigest(),
        "outdegree": list(map(len, adjacency)),
        "indegree": [sum(v in row for row in adjacency) for v in range(n)],
        "girth_bfs": girth,
        "girth_integer_matrix": independent_girth,
        "all_root_cut_certificates": certificate,
        "independent_rooted_vertex_maxflow": maxflow,
        "all_cut_certificates_independently_verified": True,
        "full_solver_model_sha256": sha256(json.dumps(model, separators=(",", ":")).encode()).hexdigest(),
    }


def worker(formula_path, proof_path):
    resource.setrlimit(resource.RLIMIT_FSIZE, (PROOF_HARD_LIMIT_BYTES, PROOF_HARD_LIMIT_BYTES))
    formula = CNF(from_file=str(formula_path))
    with Cadical195(use_timer=True) as solver:
        # This is exactly Cadical195.new(with_proof=True)'s native registration,
        # substituting a named binary file for its anonymous TemporaryFile.
        # It preserves partial raw DRAT if the bounded worker is terminated.
        solver.prfile = proof_path.open("w+b")
        pysolvers.cadical195_tracepr(solver.cadical, solver.prfile)
        solver.append_formula(formula.clauses)
        print(json.dumps({"event": "ready", "variables": solver.nof_vars()}), flush=True)
        start = time.perf_counter()
        answer = solver.solve()  # Exactly one solver call for this invocation.
        payload = {
            "status": "SAT" if answer else "UNSAT",
            "solve_wall_seconds": time.perf_counter() - start,
            "solve_cpu_seconds": solver.time(),
            "solver_statistics": solver.accum_stats(),
        }
        if answer:
            payload["model"] = solver.get_model()
    # Native solver deletion flushes the binary DRAT before the result marker.
    print(json.dumps(payload), flush=True)


def file_record(path):
    if not path.exists():
        return {"path": str(path), "exists": False}
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": digest.hexdigest()}


def check_unsat_proof(formula_path, proof_path, log_path):
    executable = shutil.which("drat-trim")
    if executable is None:
        return {"checked": False, "reason": "drat-trim executable unavailable"}
    started = time.perf_counter()
    with log_path.open("w") as log:
        process = subprocess.Popen([executable, str(formula_path), str(proof_path)], stdout=log, stderr=subprocess.STDOUT)
        try:
            process.wait(timeout=30)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            return {"checked": False, "reason": "independent checker exceeded 30 seconds", "log": file_record(log_path)}
    log_text = log_path.read_text()
    return {
        "checked": process.returncode == 0 and "s VERIFIED" in log_text,
        "checker": file_record(Path(executable)),
        "returncode": process.returncode,
        "wall_seconds": time.perf_counter() - started,
        "log": file_record(log_path),
    }


def read_ready_marker(process):
    """Read exactly one raw line, without prefetching a fast solver result."""
    deadline = time.perf_counter() + 20
    line = bytearray()
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        while len(line) < 16384:
            remaining = deadline - time.perf_counter()
            if remaining <= 0 or not selector.select(timeout=remaining):
                break
            character = os.read(process.stdout.fileno(), 1)
            if not character:
                break
            line.extend(character)
            if character == b"\n":
                break
    return line.decode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--mode", choices=MODES, default="target")
    parser.add_argument("--reviewed-script-sha256")
    parser.add_argument("--worker", type=Path)
    parser.add_argument("--worker-proof", type=Path)
    args = parser.parse_args()
    if args.worker:
        if args.worker_proof is None:
            raise SystemExit("Worker requires a proof path")
        worker(args.worker, args.worker_proof)
        return
    if sys.version_info[:3] != (3, 13, 2) or pysat.__version__ != "1.9.dev15":
        raise SystemExit("Use Python 3.13.2 with python-sat==1.9.dev15")
    script_hash = sha256(Path(__file__).read_bytes()).hexdigest()
    if not args.prepare_only and args.reviewed_script_sha256 != script_hash:
        raise SystemExit("A completed explicit code review of this exact source SHA is required")
    settings = MODES[args.mode]
    suffix = "" if args.mode == "target" else "." + args.mode
    stem = Path(__file__).with_suffix("").with_name(Path(__file__).stem + suffix)
    output_path = Path(str(stem) + ".json")
    formula_path = Path(str(stem) + ".cnf")
    proof_path = Path(str(stem) + ".drat")
    persistent_proof_path = proof_path
    proof_log_path = Path(str(stem) + ".proof.log")
    if not args.prepare_only and any(path.exists() for path in (output_path, formula_path, proof_path, proof_log_path)):
        raise SystemExit("Refusing a second run: this mode already has a result or solver artifact")
    formula, arcs, cuts, reaches, counts = build_formula(args.mode)
    serialized = dimacs_bytes(formula)
    metadata = {
        "experiment": "All-root cycle-hitting-cut encoding of unrestricted CH n21 degree7 girth4 target",
        "mode": args.mode,
        "domain": {
            "n": settings["n"], "exact_outdegree": settings["r"], "minimum_girth": 4,
            "all_root_cut_cap": settings["cap"], "loops": False,
            "arc_domain": "All nonloop arcs free" if args.mode == "target" else "Every arc fixed to C22 with steps 1 through 7",
            "indegree_constraint": None, "cyclic_or_hamiltonian_constraint": None, "parent_constraint": None,
            "sole_symmetry": f"S[0]={{1,...,{settings['cap']}}}; pad a smaller cut and use one simultaneous relabeling fixing root0",
            "root_cut_necessity_for_target": "Seven internally vertex-disjoint rooted cycles of length>=4 would use at least 1+7*3=22 vertices; rooted vertex Menger supplies a cut of at most6 for each root on21 vertices",
            "root_cut_encoding": "Disjoint S,R; v->outsideS entersR; R has no arc to v or to vertices outside S union R",
        },
        "python_version": platform.python_version(), "python_sat_version": pysat.__version__,
        "solver": "CaDiCaL195 (CaDiCaL 1.9.5 backend)", "platform": platform.platform(),
        "script_sha256": script_hash,
        "formula": {"variables": formula.nv, "clauses": len(formula.clauses), "clause_category": counts,
                    "arc_variables": len(arcs), "cut_variables": len(cuts), "reach_variables": len(reaches),
                    "dimacs_bytes": len(serialized), "dimacs_sha256": sha256(serialized).hexdigest(),
                    "cardinality_encoding": "PySAT sequential counter", "reconstruct": f"Run --mode {args.mode} --prepare-only with recorded Python and PySAT versions"},
        "limit": {"solver_calls": 1, "solver_wall_seconds": settings["seconds"], "worker_processes": 1,
                  "proof_soft_limit_bytes": PROOF_SOFT_LIMIT_BYTES, "proof_hard_limit_bytes": PROOF_HARD_LIMIT_BYTES,
                  "proof_checker_wall_seconds": 30},
        "expected_control_status": settings["expected"], "unsat_proof_checked": False,
        "solver_calls_started": 0,
    }
    if args.prepare_only:
        metadata["status"] = "PREPARED_ONLY_NO_SOLVER_CALL"
        print(json.dumps(metadata, indent=2))
        return

    metadata.update(status="RUNNING", started_utc=datetime.now(timezone.utc).isoformat())
    output_path.write_text(json.dumps(metadata, indent=2) + "\n")
    formula_path.write_bytes(serialized)
    temporary_proof = tempfile.TemporaryDirectory(prefix="ch-root-cut-proof-") if args.mode == "target" else None
    if temporary_proof is not None:
        proof_path = Path(temporary_proof.name) / "target.drat"
    usage_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--worker", str(formula_path), "--worker-proof", str(proof_path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    ready_line = read_ready_marker(process)
    ready = json.loads(ready_line) if ready_line else {}
    if ready.get("event") != "ready":
        process.kill()
        stdout, stderr = process.communicate()
        metadata.update(status="ERROR", reason="worker did not provide a ready marker within20 seconds", stdout=stdout, ready_line=ready_line)
    else:
        metadata["solver_calls_started"] = 1
        metadata["solver_ready"] = ready
        output_path.write_text(json.dumps(metadata, indent=2) + "\n")
        print(json.dumps({"event": "solver_started", "mode": args.mode, "formula_sha256": metadata["formula"]["dimacs_sha256"]}), flush=True)
        started = time.perf_counter()
        while True:
            remaining = settings["seconds"] - (time.perf_counter() - started)
            exceeded_proof = proof_path.exists() and proof_path.stat().st_size >= PROOF_SOFT_LIMIT_BYTES
            if remaining <= 0 or exceeded_proof:
                process.kill()
                stdout, stderr = process.communicate()
                reason = "raw proof reached256 MiB" if exceeded_proof else f"{settings['seconds']}-second solve wall limit"
                metadata.update(status="UNKNOWN", reason=reason + "; worker killed without another solver call")
                break
            try:
                stdout, stderr = process.communicate(timeout=min(1, remaining))
            except subprocess.TimeoutExpired:
                continue
            if process.returncode != 0:
                metadata.update(status="UNKNOWN", reason="worker exited unsuccessfully; no complete solver result", stdout=stdout)
            else:
                payload = json.loads(stdout.strip())
                model = payload.pop("model", None)
                metadata.update(payload)
                if metadata["status"] == "SAT":
                    metadata["verification"] = verify_model(args.mode, formula, arcs, cuts, reaches, model)
            break
        metadata["parent_observed_solve_wall_seconds"] = time.perf_counter() - started
    metadata["worker_returncode"] = process.returncode
    metadata["worker_stderr"] = stderr
    usage_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    metadata["resource"] = {
        "worker_user_cpu_seconds": usage_after.ru_utime - usage_before.ru_utime,
        "worker_system_cpu_seconds": usage_after.ru_stime - usage_before.ru_stime,
        "worker_maximum_resident_set_size_native": usage_after.ru_maxrss,
        "maximum_resident_set_size_unit": "bytes on macOS, kibibytes on Linux",
    }
    if temporary_proof is not None and metadata["status"] == "UNSAT":
        shutil.move(str(proof_path), str(persistent_proof_path))
        proof_path = persistent_proof_path
    metadata["raw_drat"] = file_record(proof_path)
    metadata["raw_drat"]["format"] = "binary DRAT emitted by CaDiCaL195; partial and unflushed if interrupted"
    metadata["raw_drat"]["complete_unsat_proof"] = metadata["status"] == "UNSAT"
    metadata["raw_drat"]["retained"] = temporary_proof is None or metadata["status"] == "UNSAT"
    if temporary_proof is not None:
        temporary_proof.cleanup()
    if metadata["status"] == "UNSAT":
        metadata["proof_verification"] = check_unsat_proof(formula_path, proof_path, proof_log_path)
        metadata["unsat_proof_checked"] = metadata["proof_verification"]["checked"]
        metadata["interpretation"] = "Independently DRAT-checked UNSAT for the recorded formula" if metadata["unsat_proof_checked"] else "Solver-reported UNSAT only; proof is not independently verified"
    elif metadata["status"] == "SAT":
        metadata["interpretation"] = "Independently verified CH counterexample at n21,d+=7,g>=4" if args.mode == "target" else "Fixed C22 cap7 encoding control passed; this graph is not a CH counterexample"
    else:
        metadata["interpretation"] = "No satisfiability conclusion; no graph or parameter range is excluded"
    if settings["expected"] is not None:
        metadata["control_passed"] = metadata["status"] == settings["expected"]
    metadata["finished_utc"] = datetime.now(timezone.utc).isoformat()
    output_path.write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps({key: metadata[key] for key in ("mode", "status", "formula", "resource", "interpretation")}, indent=2))


if __name__ == "__main__":
    main()
