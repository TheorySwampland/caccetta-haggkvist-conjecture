"""Check every strengthened CNF clause against its cycle, then DRAT if UNSAT.

No search implementation is imported. Eager-seed completeness is not needed for
an UNSAT implication; every clause must be a valid necessary condition.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path, nargs="?", default=Path("work/seven_eight_seeded_result.json"))
    parser.add_argument("--output", type=Path, default=Path("work/seven_eight_seeded_verification.json"))
    args = parser.parse_args()
    started = time.monotonic()
    result = json.loads(args.result.read_text())
    require(tuple(result[k] for k in ("n", "outdegree", "bound", "variables")) == (78, 7, 11, 78), "parameters")
    require(result["symmetry_f0"] is True, "symmetry")
    for key in ("generator", "helper", "cnf", "cuts"):
        require(digest(result[key]) == result[key + "_sha256"], key + " hash")
    archive = json.loads(Path(result["cuts"]).read_text())
    require((archive["n"], archive["bound"]) == (78, 11), "archive parameters")
    require(archive["base_clauses"] == [list(range(1, 79)), [1]], "base clauses")
    require(archive["symmetry"] == "nonempty F rotated to F[0]=1", "rotation symmetry")
    expected = [list(range(1, 79)), [1]]
    seen = set()
    seed_roots = set()
    origin_counts, length_counts = {}, {}
    for cut in archive["cuts"]:
        vertices = cut["cycle"]
        require(2 <= len(vertices) <= 11 and len(set(vertices)) == len(vertices), "simple short cycle")
        require(all(type(v) is int and 0 <= v < 78 for v in vertices), "vertex range")
        literals, steps = [], []
        for index, u in enumerate(vertices):
            step = (vertices[(index + 1) % len(vertices)] - u) % 78
            require(1 <= step <= 8, "invalid edge")
            steps.append(step)
            if step == 7:
                literals.append(u + 1)
            if step == 8:
                literals.append(-u - 1)
        literals.sort(key=abs)
        require(literals and literals == cut["clause"], "wrong forbidden pattern")
        require(tuple(literals) not in seen, "duplicate clause")
        require(sum(steps) == 78 and len(steps) in (10, 11), "single-lap cycle")
        seen.add(tuple(literals))
        expected.append(literals)
        origin = cut["origin"]
        require(origin in ("single_8_seed", "all_negative_seed", "ten_cycle_seed", "lazy_bfs"), "origin")
        if origin == "single_8_seed":
            require(steps == [8] + [7] * 10, "gap seed")
            seed_roots.add(vertices[0])
        elif origin == "all_negative_seed":
            require(all(x < 0 for x in literals), "all-negative seed")
        elif origin == "ten_cycle_seed":
            require(sorted(steps) == [7] * 2 + [8] * 8, "ten-cycle seed")
        origin_counts[origin] = origin_counts.get(origin, 0) + 1
        length_counts[str(len(vertices))] = length_counts.get(str(len(vertices)), 0) + 1
    require(seed_roots == set(range(78)), "gap seed coverage")
    lines = Path(result["cnf"]).read_text().splitlines()
    require(lines[0] == f"p cnf 78 {len(expected)}", "CNF header")
    actual = []
    for line in lines[1:]:
        tokens = list(map(int, line.split()))
        require(tokens and tokens[-1] == 0 and all(tokens[:-1]), "CNF syntax")
        actual.append(tokens[:-1])
    require(actual == expected, "CNF/archive binding")
    require(result["clauses"] == len(expected) and result["cycle_cuts"] == len(expected) - 2, "counts")
    report = {"result_sha256": digest(args.result), "verifier_sha256": digest(__file__),
              "status": result["status"], "semantics_verified": True,
              "variables": 78, "clauses": len(expected), "origins": origin_counts,
              "cycle_lengths": length_counts}
    if result["status"] == "unsat":
        for key in ("proof", "drat_log"):
            require(digest(result[key]) == result[key + "_sha256"], key + " hash")
        checker = shutil.which("drat-trim")
        require(checker is not None, "drat-trim unavailable")
        run = subprocess.run([checker, result["cnf"], result["proof"]],
                             capture_output=True, text=True, timeout=30)
        require(run.returncode == 0 and "s VERIFIED" in run.stdout, "DRAT rejected")
        report.update(drat_verified=True, checker=checker, drat_output=run.stdout + run.stderr)
    else:
        require(result["status"] == "timeout", "SAT graph requires separate exact graph verification")
        report["scope"] = "Necessary clauses verified; no satisfiability conclusion."
    report["elapsed_seconds"] = time.monotonic() - started
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "drat_output"}, indent=2))


if __name__ == "__main__":
    main()
