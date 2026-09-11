"""Fresh bounded solve with all all-negative short-cycle clauses eager.

Reuses the frozen seven_eight graph/BFS helpers; preserves the initial run.
"""

from __future__ import annotations

import argparse
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import time

import seven_eight as base


def words(length, target, alphabet):
    if length == 0:
        if target == 0:
            yield ()
        return
    for step in alphabet:
        remaining = target - step
        if (length - 1) * min(alphabet) <= remaining <= (length - 1) * max(alphabet):
            for tail in words(length - 1, remaining, alphabet):
                yield (step,) + tail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--prefix", type=Path, default=Path("work/seven_eight_seeded"))
    args = parser.parse_args()
    if not 0 < args.seconds <= 30:
        parser.error("require 0 < seconds <= 30")
    solver, checker = shutil.which("cadical"), shutil.which("drat-trim")
    if solver is None or checker is None:
        raise RuntimeError("CaDiCaL and drat-trim required")
    prefix = str(args.prefix)
    paths = {key: Path(prefix + suffix) for key, suffix in
             {"cnf": ".cnf", "proof": ".drat", "cuts": "_cuts.json",
              "result": "_result.json", "solver_log": "_solver.log",
              "drat_log": "_drat.log"}.items()}
    clauses = [tuple(range(1, 79)), (1,)]
    seen = set()
    cuts = []

    def add(cycle, origin):
        clause = base.cycle_clause(cycle)
        if clause in seen:
            return False
        seen.add(clause)
        clauses.append(clause)
        cuts.append({"cycle": list(cycle), "clause": list(clause), "origin": origin})
        return True

    seed_start = time.monotonic()
    for u in range(78):
        add(tuple([u] + [(u + 8 + 7 * j) % 78 for j in range(10)]), "single_8_seed")
    word_counts = {}
    for length in (10, 11):
        step_words = list(words(length, 78, (1, 2, 3, 4, 5, 6, 8)))
        word_counts[str(length)] = len(step_words)
        for steps in step_words:
            partial = [0]
            for step in steps[:-1]:
                partial.append(partial[-1] + step)
            for u in range(78):
                add(tuple((u + v) % 78 for v in partial), "all_negative_seed")
    for small_positions in combinations(range(10), 2):
        steps = [7 if i in small_positions else 8 for i in range(10)]
        partial = [0]
        for step in steps[:-1]:
            partial.append(partial[-1] + step)
        for u in range(78):
            add(tuple((u + v) % 78 for v in partial), "ten_cycle_seed")
    seed_seconds = time.monotonic() - seed_start
    seed_clauses = len(clauses)
    print(json.dumps({"seed_clauses": seed_clauses, "all_negative_words": word_counts,
                      "seed_seconds": seed_seconds}), flush=True)
    started = time.monotonic()
    deadline = started + args.seconds
    rounds = []
    status = "timeout"
    selected = None
    while time.monotonic() < deadline:
        base.write_cnf(paths["cnf"], clauses)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        try:
            run = subprocess.run([solver, "-q", str(paths["cnf"]), str(paths["proof"])],
                                 capture_output=True, text=True, timeout=remaining)
        except subprocess.TimeoutExpired as error:
            paths["solver_log"].write_bytes((error.stdout or b"") + (error.stderr or b""))
            break
        paths["solver_log"].write_text(run.stdout + run.stderr)
        if run.returncode == 20:
            status = "unsat"
            rounds.append({"clauses": len(clauses), "solver": "unsat"})
            break
        if run.returncode != 10:
            raise RuntimeError(f"CaDiCaL returned {run.returncode}")
        values = {}
        for line in run.stdout.splitlines():
            if line.startswith("v "):
                for token in line[2:].split():
                    literal = int(token)
                    if literal:
                        values[abs(literal)] = int(literal > 0)
        assert set(values) == set(range(1, 79))
        selected = [values[u + 1] for u in range(78)]
        assert all(any(bool(values[abs(x)]) == (x > 0) for x in c) for c in clauses)
        witnesses = base.cycles(base.graph(selected))
        new = sum(add(c, "lazy_bfs") for c in witnesses)
        rounds.append({"clauses": len(clauses) - new, "solver": "sat",
                       "selected": sum(selected), "new_cuts": new})
        if not witnesses:
            status = "sat_girth_at_least_12"
            break
        assert new > 0
    elapsed = time.monotonic() - started
    base.write_cnf(paths["cnf"], clauses)
    paths["cuts"].write_text(json.dumps({"n": 78, "bound": 11,
        "base_clauses": [list(range(1, 79)), [1]], "symmetry": "nonempty F rotated to F[0]=1",
        "cuts": cuts}, separators=(",", ":")) + "\n")
    result = {"status": status, "n": 78, "outdegree": 7, "bound": 11,
              "variables": 78, "clauses": len(clauses), "cycle_cuts": len(cuts),
              "seed_clauses": seed_clauses, "all_negative_words": word_counts,
              "seed_seconds": seed_seconds, "budget_seconds": args.seconds,
              "search_seconds": elapsed, "rounds": rounds, "solver": solver,
              "checker": checker, "generator": str(Path(__file__).relative_to(Path.cwd())),
              "generator_sha256": base.digest(__file__),
              "helper": str(Path(base.__file__).relative_to(Path.cwd())),
              "helper_sha256": base.digest(base.__file__), "symmetry_f0": True}
    for key in ("cnf", "cuts"):
        result[key] = str(paths[key])
        result[key + "_sha256"] = base.digest(paths[key])
    if status == "unsat":
        check_start = time.monotonic()
        run = subprocess.run([checker, str(paths["cnf"]), str(paths["proof"])],
                             capture_output=True, text=True, timeout=30)
        paths["drat_log"].write_text(run.stdout + run.stderr)
        result.update(drat_verified=run.returncode == 0 and "s VERIFIED" in run.stdout,
                      drat_exit=run.returncode, drat_seconds=time.monotonic() - check_start)
        for key in ("proof", "drat_log"):
            result[key] = str(paths[key])
            result[key + "_sha256"] = base.digest(paths[key])
    elif status == "sat_girth_at_least_12":
        path = Path(prefix + "_graph.json")
        path.write_text(json.dumps({"n": 78, "r": 7, "F": selected,
                                   "adjacency": base.graph(selected)}, indent=2) + "\n")
        result.update(graph=str(path), graph_sha256=base.digest(path))
    paths["result"].write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "rounds"}, indent=2))


if __name__ == "__main__":
    main()
