"""Independently check offset-7/8 cycle semantics and a terminal DRAT proof.

Uses Python stdlib and external drat-trim, never imports the search implementation.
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


def graph_girth(adjacency):
    # Exact Boolean relation powers; no BFS or search-code imports.
    n = len(adjacency)
    edges = [sum(1 << v for v in row) for row in adjacency]
    reach = list(edges)
    for length in range(1, n + 1):
        if any(row & (1 << u) for u, row in enumerate(reach)):
            return length
        next_reach = []
        for mask in reach:
            out = 0
            while mask:
                bit = mask & -mask
                out |= edges[bit.bit_length() - 1]
                mask -= bit
            next_reach.append(out)
        reach = next_reach
    return None


def verify(result_path, output):
    started = time.monotonic()
    result = json.loads(result_path.read_text())
    require((result["n"], result["outdegree"], result["bound"], result["variables"])
            == (78, 7, 11, 78), "wrong parameters")
    require(result["symmetry_f0"] is True, "unsupported symmetry")
    generator = Path(__file__).with_name("seven_eight.py")
    require(digest(generator) == result["generator_sha256"], "generator hash mismatch")
    for key in ("cnf", "cuts"):
        require(digest(result[key]) == result[key + "_sha256"], key + " hash mismatch")
    archive = json.loads(Path(result["cuts"]).read_text())
    require((archive["n"], archive["bound"]) == (78, 11), "archive parameters")
    require(archive["base_clauses"] == [list(range(1, 79)), [1]], "base clauses")
    require(archive["symmetry"] == "nonempty F rotated to F[0]=1", "symmetry description")
    expected = [list(range(1, 79)), [1]]
    seed_roots = set()
    seen = set()
    lengths = {}
    for cut in archive["cuts"]:
        cycle = cut["cycle"]
        require(2 <= len(cycle) <= 11, "invalid cycle length")
        require(all(type(u) is int and 0 <= u < 78 for u in cycle), "invalid vertex")
        require(len(set(cycle)) == len(cycle), "cycle repeats vertex")
        clause = []
        for index, u in enumerate(cycle):
            v = cycle[(index + 1) % len(cycle)]
            step = (v - u) % 78
            require(1 <= step <= 8, "arc outside the family")
            if step >= 7:
                clause.append((u + 1) * (1 if step == 7 else -1))
        clause.sort(key=abs)
        require(clause == cut["clause"] and bool(clause), "invalid cycle clause")
        require(tuple(clause) not in seen, "duplicate cycle clause")
        seen.add(tuple(clause))
        expected.append(clause)
        lengths[str(len(cycle))] = lengths.get(str(len(cycle)), 0) + 1
        if cut["origin"] == "single_8_seed":
            u = cycle[0]
            require(cycle == [u] + [(u + 8 + 7 * j) % 78 for j in range(10)], "seed cycle")
            seed_roots.add(u)
        else:
            require(cut["origin"] == "lazy_bfs", "unexpected origin")
    require(seed_roots == set(range(78)), "missing seed cycle")
    lines = Path(result["cnf"]).read_text().splitlines()
    require(lines[0] == f"p cnf 78 {len(expected)}", "wrong CNF header")
    actual = []
    for line in lines[1:]:
        tokens = list(map(int, line.split()))
        require(tokens[-1] == 0 and all(tokens[:-1]), "invalid DIMACS clause")
        actual.append(tokens[:-1])
    require(actual == expected, "CNF differs from necessary clauses")
    require(result["clauses"] == len(expected), "clause count mismatch")
    require(result["cycle_cuts"] == len(expected) - 2, "cut count mismatch")
    # Controls independently verify that the all-zero baseline is allowed only
    # before nonempty-F is imposed, and all-one F has a forbidden cycle.
    controls = {}
    for bit in (0, 1):
        adjacency = [[(u + d) % 78 for d in list(range(1, 7)) + [7 + bit]] for u in range(78)]
        controls[str(bit)] = graph_girth(adjacency)
    require(controls == {"0": 12, "1": 10}, "Boolean girth controls failed")
    report = {"result_sha256": digest(result_path), "verifier_sha256": digest(__file__),
              "status": result["status"], "semantics_verified": True,
              "variables": 78, "clauses": len(expected), "cycle_lengths": lengths,
              "control_girths": controls}
    if result["status"] == "unsat":
        for key in ("proof", "drat_log"):
            require(digest(result[key]) == result[key + "_sha256"], key + " hash mismatch")
        checker = shutil.which("drat-trim")
        require(checker is not None, "drat-trim unavailable")
        command = [checker, result["cnf"], result["proof"]]
        run = subprocess.run(command, capture_output=True, text=True, timeout=30)
        require(run.returncode == 0 and "s VERIFIED" in run.stdout, "DRAT proof rejected")
        report.update(drat_verified=True, checker=checker,
                      drat_output=run.stdout + run.stderr)
    elif result["status"] == "sat_girth_at_least_12":
        require(digest(result["graph"]) == result["graph_sha256"], "graph hash mismatch")
        data = json.loads(Path(result["graph"]).read_text())
        selected = data["F"]
        require(len(selected) == 78 and all(type(x) is int and x in (0, 1) for x in selected), "F data")
        require(selected[0] == 1 and any(selected), "F symmetry")
        adjacency = [[(u + d) % 78 for d in list(range(1, 7)) + [7 + selected[u]]] for u in range(78)]
        require(data["adjacency"] == adjacency and data["n"] == 78 and data["r"] == 7, "graph family")
        girth = graph_girth(adjacency)
        require(girth is not None and girth >= 12, "graph has forbidden cycle")
        report.update(girth=girth, graph_verified=True)
    else:
        require(result["status"] == "timeout", "unknown terminal status")
        report["scope"] = "Valid necessary clauses only; no satisfiability conclusion."
    report["elapsed_seconds"] = time.monotonic() - started
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "drat_output"}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path, nargs="?", default=Path("work/seven_eight_result.json"))
    parser.add_argument("--output", type=Path, default=Path("work/seven_eight_verification.json"))
    args = parser.parse_args()
    verify(args.result, args.output)
