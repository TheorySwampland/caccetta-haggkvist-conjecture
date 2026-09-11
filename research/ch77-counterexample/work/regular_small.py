"""All-row small controls for exact-degree, exact-girth nonregular digraphs."""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from math import ceil, lcm
from pathlib import Path
import shutil
import subprocess
import time

from regular_repair import repair_family
from sat_search import parse_model, sha256, write_dimacs
from verify import canonical_adjacency_sha256, verify_graph_data


ROOT = Path(__file__).parent
CASES = ((7, 2, 4), (9, 2, 5), (10, 3, 4))


def search():
    solver = shutil.which("cadical")
    if solver is None:
        raise RuntimeError("CaDiCaL unavailable")
    checker = Path("/Users/Reiko/.local/bin/drat-trim")
    result = {"solver": solver,
              "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "total_solver_wall_limit_seconds": 10,
              "per_case_solver_wall_limit_seconds": 3,
              "scope": "All outgoing rows free; specified chordless cycle of length g; unequal indegree required. No coverage of graphs with girth greater than g is claimed.",
              "source_sha256": {name: sha256(ROOT / name) for name in
                                ("regular_small.py", "regular_repair.py", "sat_anchor.py", "sat_search.py", "verify.py")},
              "case": []}
    total_solver_seconds = 0.0
    for n, degree, girth in CASES:
        encoding, baseline, labels, free = repair_family(n, degree, girth, free_rows=n)
        assert not encoding.fixed_rows and free == list(range(n))
        stem = ROOT / f"regular_small_{n}_{degree}_{girth}"
        cnf = stem.with_suffix(".cnf")
        proof = stem.with_suffix(".drat")
        log = stem.with_suffix(".log")
        item = {"n": n, "degree": degree, "girth": girth, "encoding": encoding.metadata(),
                "free_original_rows": free, "new_to_original_label": labels,
                "cnf_file": cnf.name, "clauses": write_dimacs(cnf, encoding, []),
                "status": "unknown", "unsat_independently_checked": False}
        item["cnf_sha256"] = sha256(cnf)
        limit = min(3.0, 10.0 - total_solver_seconds)
        if limit <= 0:
            item["stop_reason"] = "total_solver_limit"
            result["case"].append(item)
            continue
        command = [solver, "-q", "-t", str(ceil(limit)), str(cnf), str(proof)]
        item["solver_command"] = command
        started = time.monotonic()
        with log.open("w") as stream:
            try:
                done = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=limit)
                item["solver_returncode"] = done.returncode
            except subprocess.TimeoutExpired:
                item["stop_reason"] = "external_wall_time_limit"
        elapsed = time.monotonic() - started
        total_solver_seconds += elapsed
        item["solver_seconds"] = round(elapsed, 6)
        item["solver_log_file"] = log.name
        item["solver_log_sha256"] = sha256(log)
        stdout = log.read_text()
        if item.get("solver_returncode") == 10 and "s SATISFIABLE" in stdout:
            graph = parse_model(stdout, encoding)
            verification, indegree = encoding.check(graph)
            item.update({"status": "sat_independently_verified", "adjacency": graph,
                         "adjacency_sha256": canonical_adjacency_sha256(graph),
                         "indegree": indegree, "independent_verification": verification,
                         "changed_rows_from_anchored_seed": [u for u in range(n) if graph[u] != baseline[u]]})
        elif item.get("solver_returncode") == 20 and "s UNSATISFIABLE" in stdout:
            item["status"] = "solver_reported_unsat"
            item["proof_file"] = proof.name
            item["proof_sha256"] = sha256(proof)
            if checker.is_file():
                checked = subprocess.run([str(checker), str(cnf), str(proof), "-t", "5"],
                                         text=True, capture_output=True, timeout=6)
                check_log = stem.with_suffix(".proof.log")
                check_log.write_text(checked.stdout + checked.stderr)
                item["proof_check_log_file"] = check_log.name
                item["proof_check_log_sha256"] = sha256(check_log)
                item["proof_check_returncode"] = checked.returncode
                if checked.returncode == 0 and "s VERIFIED" in checked.stdout:
                    item["status"] = "unsat_proof_checked"
                    item["unsat_independently_checked"] = True
        elif item.get("solver_returncode") not in (None, 0):
            raise RuntimeError(f"Unexpected solver exit: {item}")
        result["case"].append(item)
        print(json.dumps({"n": n, "degree": degree, "girth": girth,
                          "status": item["status"], "solver_seconds": item["solver_seconds"]}), flush=True)
    result["total_solver_seconds"] = round(total_solver_seconds, 6)
    (ROOT / "regular_small_search.json").write_text(json.dumps(result, indent=2) + "\n")


def certify():
    from fractional_search import covering_certificate
    from weighted_verify import check_certificate
    from sage.all import version

    path = ROOT / "regular_small_search.json"
    search_record = json.loads(path.read_text())
    result = {"search_file": path.name, "search_sha256": sha256(path),
              "source_sha256": {name: sha256(ROOT / name) for name in
                                ("regular_small.py", "fractional_search.py", "weighted_probe.py", "weighted_verify.py", "verify.py")},
              "sage_version": version(), "case": []}
    for item in search_record["case"]:
        if item["status"] != "sat_independently_verified":
            continue
        graph, n, degree, girth = item["adjacency"], item["n"], item["degree"], item["girth"]
        certificate = covering_certificate(graph)
        assert certificate["demand"] == 1 and certificate["lower_weight"] == 0
        tau = Fraction(check_certificate(graph, certificate))
        weights = list(map(Fraction, certificate["primal"]))
        verified = verify_graph_data({"n": n, "r": degree, "adjacency": graph})
        assert verified["algorithms_agree"] and verified["bfs_girth"] == girth
        result["case"].append({"n": n, "degree": degree, "girth": girth,
                               "adjacency": graph, "adjacency_sha256": canonical_adjacency_sha256(graph),
                               "indegree": item["indegree"], "fractional_domination": certificate,
                               "uniform_benchmark": str(Fraction(n, degree)),
                               "strict_improvement_over_uniform": tau < Fraction(n, degree),
                               "qualifies": tau <= girth - 1,
                               "least_primal_denominator": lcm(*(x.denominator for x in weights)),
                               "positive_primal_values": sorted({str(x) for x in weights if x}),
                               "independent_verification": verified})
    (ROOT / "regular_small_result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps([{key: item[key] for key in ("n", "degree", "girth", "indegree", "strict_improvement_over_uniform", "qualifies")}
                      | {"tau": item["fractional_domination"]["optimum"]} for item in result["case"]], indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("search", "certify"))
    args = parser.parse_args()
    search() if args.command == "search" else certify()
