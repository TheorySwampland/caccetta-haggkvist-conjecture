"""Spend the remaining small-control solver budget on two indegree witnesses."""

import json
from pathlib import Path
import shutil
import subprocess
import time

from regular_repair import repair_family
from sat_search import parse_model, sha256, write_dimacs
from verify import canonical_adjacency_sha256


def main():
    root = Path(__file__).parent
    previous_path = root / "regular_small_search.json"
    previous = json.loads(previous_path.read_text())
    solver = shutil.which("cadical")
    checker = "/Users/Reiko/.local/bin/drat-trim"
    result = {"previous_search_sha256": sha256(previous_path),
              "source_sha256": {name: sha256(root / name) for name in
                                ("regular_small_split.py", "regular_repair.py", "sat_anchor.py", "sat_search.py", "verify.py")},
              "previous_solver_seconds": previous["total_solver_seconds"],
              "scope": "All rows free on 10 vertices, exact outdegree 3, prescribed 4-cycle; require indegree at least 4 at vertex 0 or vertex 4 in separate calls.",
              "case": []}
    total = previous["total_solver_seconds"]
    for vertex in (0, 4):
        encoding, _, _, _ = repair_family(10, 3, 4, free_rows=10)
        witness = encoding.nonregular_witness[vertex]
        assert type(witness) is int
        stem = root / f"regular_small_10_3_4_witness{vertex}"
        cnf, proof, log = (stem.with_suffix(suffix) for suffix in (".cnf", ".drat", ".log"))
        item = {"n": 10, "degree": 3, "girth": 4, "high_indegree_vertex": vertex,
                "extra_unit_clause": [witness], "status": "unknown",
                "clauses": write_dimacs(cnf, encoding, [(witness,)]),
                "cnf_file": cnf.name, "cnf_sha256": sha256(cnf),
                "unsat_independently_checked": False}
        limit = min(3.0, 9.95 - total)
        assert limit > 0
        command = [solver, "-q", "-t", "3", str(cnf), str(proof)]
        item["solver_command"] = command
        started = time.monotonic()
        with log.open("w") as stream:
            try:
                done = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=limit)
                item["solver_returncode"] = done.returncode
            except subprocess.TimeoutExpired:
                item["stop_reason"] = "external_wall_time_limit"
        elapsed = time.monotonic() - started
        total += elapsed
        item["solver_seconds"] = round(elapsed, 6)
        item["solver_log_file"], item["solver_log_sha256"] = log.name, sha256(log)
        stdout = log.read_text()
        if item.get("solver_returncode") == 10 and "s SATISFIABLE" in stdout:
            graph = parse_model(stdout, encoding)
            verification, indegree = encoding.check(graph)
            assert indegree[vertex] >= 4
            item.update({"status": "sat_independently_verified", "adjacency": graph,
                         "indegree": indegree, "independent_verification": verification,
                         "adjacency_sha256": canonical_adjacency_sha256(graph)})
        elif item.get("solver_returncode") == 20 and "s UNSATISFIABLE" in stdout:
            item["status"] = "solver_reported_unsat"
            item["proof_file"], item["proof_sha256"] = proof.name, sha256(proof)
            checked = subprocess.run([checker, str(cnf), str(proof), "-t", "5"],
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
            raise RuntimeError(f"Unexpected solver result {item}")
        result["case"].append(item)
        print(json.dumps({"high_indegree_vertex": vertex, "status": item["status"],
                          "solver_seconds": item["solver_seconds"]}), flush=True)
    result["total_solver_seconds_including_previous"] = round(total, 6)
    (root / "regular_small_split_search.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
