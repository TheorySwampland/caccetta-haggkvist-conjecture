"""Bounded lazy SAT for C78 rows {1,...,6,7+F[u]}; no third-party Python.

Run from the research unit with uv run work/seven_eight.py --seconds 30.
Every added clause is accompanied by the short simple directed cycle it forbids.
"""

from __future__ import annotations

import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time


N = 78
BOUND = 11


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def graph(selected):
    return [[(u + d) % N for d in (*range(1, 7), 7 + selected[u])]
            for u in range(N)]


def cycles(adjacency):
    found = set()
    for root in range(N):
        distance = [-1] * N
        parent = [-1] * N
        distance[root] = 0
        queue = deque([root])
        witness = None
        while queue and witness is None:
            u = queue.popleft()
            if distance[u] >= BOUND:
                continue
            for v in adjacency[u]:
                if v == root:
                    chain = [u]
                    while chain[-1] != root:
                        chain.append(parent[chain[-1]])
                    chain.reverse()
                    pivot = chain.index(min(chain))
                    witness = tuple(chain[pivot:] + chain[:pivot])
                    break
                if distance[v] < 0:
                    distance[v] = distance[u] + 1
                    parent[v] = u
                    queue.append(v)
        if witness is not None:
            found.add(witness)
    return sorted(found)


def cycle_clause(cycle):
    assert 2 <= len(cycle) <= BOUND and len(set(cycle)) == len(cycle)
    clause = []
    for u, v in zip(cycle, cycle[1:] + cycle[:1]):
        step = (v - u) % N
        assert 1 <= step <= 8
        if step == 7:
            clause.append(u + 1)
        elif step == 8:
            clause.append(-(u + 1))
    assert clause
    return tuple(sorted(clause, key=abs))


def write_cnf(path, clauses):
    with path.open("w") as stream:
        stream.write(f"p cnf {N} {len(clauses)}\n")
        for clause in clauses:
            stream.write(" ".join(map(str, clause)) + " 0\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--prefix", type=Path, default=Path("work/seven_eight"))
    args = parser.parse_args()
    if not 0 < args.seconds <= 60:
        parser.error("this bounded probe requires 0 < seconds <= 60")
    solver = shutil.which("cadical")
    checker = shutil.which("drat-trim")
    if solver is None or checker is None:
        raise RuntimeError("cadical and drat-trim must be on PATH")
    prefix = str(args.prefix)
    cnf_path = Path(prefix + ".cnf")
    proof_path = Path(prefix + ".drat")
    witness_path = Path(prefix + "_cuts.json")
    result_path = Path(prefix + "_result.json")
    solver_log = Path(prefix + "_solver.log")
    checker_log = Path(prefix + "_drat.log")
    # The nonempty clause specifies the family. Rotation makes F[0]=1 WLOG.
    clauses = [tuple(range(1, N + 1)), (1,)]
    cuts = []
    seen = set()

    def add(cycle, origin):
        clause = cycle_clause(cycle)
        if clause in seen:
            return False
        seen.add(clause)
        clauses.append(clause)
        cuts.append({"cycle": list(cycle), "clause": list(clause), "origin": origin})
        return True

    for u in range(N):
        add(tuple([u] + [(u + 8 + 7 * j) % N for j in range(10)]), "single_8_seed")
    started = time.monotonic()
    deadline = started + args.seconds
    rounds = []
    status = "timeout"
    selected = None
    while time.monotonic() < deadline:
        write_cnf(cnf_path, clauses)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        command = [solver, "-q", str(cnf_path), str(proof_path)]
        try:
            run = subprocess.run(command, capture_output=True, text=True, timeout=remaining)
        except subprocess.TimeoutExpired as error:
            solver_log.write_bytes((error.stdout or b"") + (error.stderr or b""))
            break
        solver_log.write_text(run.stdout + run.stderr)
        if run.returncode == 20:
            status = "unsat"
            rounds.append({"clauses": len(clauses), "solver": "unsat"})
            break
        if run.returncode != 10:
            raise RuntimeError(f"CaDiCaL exit {run.returncode}: {run.stderr}")
        values = {}
        for line in run.stdout.splitlines():
            if line.startswith("v "):
                for token in line[2:].split():
                    literal = int(token)
                    if literal:
                        values[abs(literal)] = int(literal > 0)
        if set(values) != set(range(1, N + 1)):
            raise RuntimeError("solver did not return a complete 78-variable model")
        selected = [values[u + 1] for u in range(N)]
        assert all(any(bool(values[abs(x)]) == (x > 0) for x in c) for c in clauses)
        witnesses = cycles(graph(selected))
        new = sum(add(c, "lazy_bfs") for c in witnesses)
        rounds.append({"clauses": len(clauses) - new, "solver": "sat",
                       "selected": sum(selected), "new_cuts": new})
        if not witnesses:
            status = "sat_girth_at_least_12"
            break
        assert new > 0
    elapsed = time.monotonic() - started
    # On timeout, this may add the last batch not yet submitted to the solver.
    write_cnf(cnf_path, clauses)
    witness_path.write_text(json.dumps({"n": N, "bound": BOUND,
        "base_clauses": [list(range(1, N + 1)), [1]],
        "symmetry": "nonempty F rotated to F[0]=1", "cuts": cuts}, indent=2) + "\n")
    result = {"status": status, "n": N, "outdegree": 7, "bound": BOUND,
              "variables": N, "clauses": len(clauses), "cycle_cuts": len(cuts),
              "budget_seconds": args.seconds, "search_seconds": elapsed,
              "rounds": rounds, "solver": solver, "checker": checker,
              "generator_sha256": digest(__file__), "cnf": str(cnf_path),
              "cnf_sha256": digest(cnf_path), "cuts": str(witness_path),
              "cuts_sha256": digest(witness_path), "symmetry_f0": True}
    if status == "unsat":
        check_started = time.monotonic()
        command = [checker, str(cnf_path), str(proof_path)]
        check = subprocess.run(command, capture_output=True, text=True, timeout=30)
        checker_log.write_text(check.stdout + check.stderr)
        verified = check.returncode == 0 and "s VERIFIED" in check.stdout
        result.update(proof=str(proof_path), proof_sha256=digest(proof_path),
                      proof_bytes=proof_path.stat().st_size,
                      drat_verified=verified, drat_exit=check.returncode,
                      drat_seconds=time.monotonic() - check_started,
                      drat_log=str(checker_log), drat_log_sha256=digest(checker_log))
    elif status == "sat_girth_at_least_12":
        graph_path = Path(prefix + "_graph.json")
        graph_path.write_text(json.dumps({"n": N, "r": 7, "F": selected,
                                        "adjacency": graph(selected)}, indent=2) + "\n")
        result.update(graph=str(graph_path), graph_sha256=digest(graph_path))
    result_path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "rounds"}, indent=2))


if __name__ == "__main__":
    main()
