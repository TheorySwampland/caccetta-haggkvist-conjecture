"""Rebuild the small formulas, check their DRAT proofs and positive controls."""

from fractions import Fraction
import json
from pathlib import Path
import subprocess
import tempfile

from regular_repair import RegularRepairEncoding, repair_family
from sat_search import sha256, write_dimacs
from test_sat_search import unit_consistent
from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_verify import check_certificate


def audit():
    root = Path(__file__).parent
    original_path, split_path = (root / name for name in
                                 ("regular_small_search.json", "regular_small_split_search.json"))
    original, split = (json.loads(path.read_text()) for path in (original_path, split_path))
    assert split["previous_search_sha256"] == sha256(original_path)
    assert split["previous_solver_seconds"] == original["total_solver_seconds"]
    for record in (original, split):
        for name, digest in record["source_sha256"].items():
            assert sha256(root / name) == digest
    checked, controls = [], []
    checker = "/Users/Reiko/.local/bin/drat-trim"
    with tempfile.TemporaryDirectory(prefix="ch77-regular-small-check-") as temporary:
        rebuilt = Path(temporary) / "rebuilt.cnf"
        for item in original["case"] + split["case"]:
            n, degree, girth = item["n"], item["degree"], item["girth"]
            assert n == degree * (girth - 1) + 1
            encoding, baseline, labels, free = repair_family(n, degree, girth, free_rows=n)
            assert encoding.fixed_rows == {} and free == list(range(n))
            extra = []
            if "high_indegree_vertex" in item:
                vertex = item["high_indegree_vertex"]
                extra = [(encoding.nonregular_witness[vertex],)]
                assert list(extra[0]) == item["extra_unit_clause"]
            else:
                assert labels == item["new_to_original_label"] and free == item["free_original_rows"]
            assert write_dimacs(rebuilt, encoding, extra) == item["clauses"]
            assert sha256(rebuilt) == item["cnf_sha256"] == sha256(root / item["cnf_file"])
            assert sha256(root / item["solver_log_file"]) == item["solver_log_sha256"]
            proof_checked = False
            if item["status"] == "unsat_proof_checked":
                assert item["solver_returncode"] == 20 and item["unsat_independently_checked"]
                assert "s UNSATISFIABLE" in (root / item["solver_log_file"]).read_text()
                assert sha256(root / item["proof_file"]) == item["proof_sha256"]
                assert sha256(root / item["proof_check_log_file"]) == item["proof_check_log_sha256"]
                done = subprocess.run([checker, str(rebuilt), str(root / item["proof_file"]), "-t", "5"],
                                      text=True, capture_output=True, timeout=6)
                assert done.returncode == 0 and "s VERIFIED" in done.stdout
                proof_checked = True
            else:
                assert item["status"] == "unknown" and not item["unsat_independently_checked"]
            checked.append({"n": n, "degree": degree, "girth": girth,
                            "high_indegree_vertex": item.get("high_indegree_vertex"),
                            "status": item["status"], "cnf_rebuilt": True,
                            "drat_rechecked": proof_checked})
        for n, degree, girth in ((7, 2, 4), (9, 2, 5), (10, 3, 4)):
            nonregular, graph, labels, _ = repair_family(n, degree, girth, free_rows=n)
            regular_allowed = RegularRepairEncoding(n, degree, girth, require_nonregular=False)
            assignment = {literal: v in graph[u] for (u, v), literal in regular_allowed.edges.items()}
            assert unit_consistent(list(regular_allowed.clauses()), assignment)
            assert not unit_consistent(list(nonregular.clauses()), assignment)
            indegree = [sum(v in row for row in graph) for v in range(n)]
            assert indegree == [degree] * n and all(len(row) == degree for row in graph)
            verified = verify_graph_data({"n": n, "r": degree, "adjacency": graph})
            assert verified["algorithms_agree"] and verified["bfs_girth"] == girth
            certificate = {"demand": 1, "lower_weight": 0, "optimum": str(Fraction(n, degree)),
                           "primal": [str(Fraction(1, degree))] * n,
                           "dual": [str(Fraction(1, degree))] * n}
            assert certificate["demand"] == 1 and certificate["lower_weight"] == 0
            assert check_certificate(graph, certificate) == str(Fraction(n, degree))
            controls.append({"n": n, "degree": degree, "girth": girth, "adjacency": graph,
                             "new_to_original_label": labels, "indegree": indegree,
                             "adjacency_sha256": canonical_adjacency_sha256(graph),
                             "independent_verification": verified, "fractional_domination": certificate,
                             "baseline_passes_regular_allowed_formula": True,
                             "baseline_rejected_by_nonregular_formula": True})
    assert [(r["n"], r["degree"], r["girth"], r["status"]) for r in original["case"]] == [
        (7, 2, 4, "unsat_proof_checked"), (9, 2, 5, "unsat_proof_checked"), (10, 3, 4, "unknown")]
    assert [(r["high_indegree_vertex"], r["status"]) for r in split["case"]] == [
        (0, "unsat_proof_checked"), (4, "unsat_proof_checked")]
    total = sum(item["solver_seconds"] for item in original["case"] + split["case"])
    assert total <= 10 and abs(total - split["total_solver_seconds_including_previous"]) < 0.00001
    return {"verified": True, "search_sha256": sha256(original_path),
            "split_search_sha256": sha256(split_path), "verifier_source_sha256": sha256(Path(__file__)),
            "solver_seconds_total": round(total, 6), "formula": checked, "positive_control": controls,
            "nonregular_witness_count": 0,
            "scope": "No unequal-indegree graph of exact girth g for (n,d,g)=(7,2,4),(9,2,5),(10,3,4); no statement about girth greater than g or other parameters."}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_name("regular_small_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "positive_control"}, indent=2))
