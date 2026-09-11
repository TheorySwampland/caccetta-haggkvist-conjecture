"""Independent LP/rank audit and a small ownership-independent hitting test."""

from collections import Counter
from fractions import Fraction
import hashlib
from itertools import permutations
import json
from pathlib import Path
import shutil
import subprocess
import time

from verify import boolean_matrix_girth, verify_graph_data
from weighted_verify import check_certificate


def rank(matrix):
    values = [[Fraction(value) for value in row] for row in matrix]
    pivot = 0
    for col in range(len(values[0])):
        found = next((r for r in range(pivot, len(values)) if values[r][col]), None)
        if found is None:
            continue
        values[pivot], values[found] = values[found], values[pivot]
        scalar = values[pivot][col]
        values[pivot] = [v / scalar for v in values[pivot]]
        for r in range(pivot + 1, len(values)):
            factor = values[r][col]
            if factor:
                values[r] = [a - factor * b for a, b in zip(values[r], values[pivot])]
        pivot += 1
        if pivot == len(values):
            break
    return pivot


def hitting_cnf(rows, bound):
    n = len(rows)
    clauses = [[v + 1 for v in row] for row in rows]
    variables, previous = n, {0: True}
    def neg(value):
        return not value if isinstance(value, bool) else -value
    for i in range(1, n + 1):
        current = {0: True}
        for j in range(1, min(i, bound + 1) + 1):
            variables += 1
            z, a, b = variables, previous.get(j, False), previous.get(j - 1, False)
            for raw in ((neg(a), z), (neg(b), -i, z), (a, b, -z), (a, i, -z)):
                if any(value is True for value in raw):
                    continue
                clauses.append([value for value in raw if value is not False])
            current[j] = z
        previous = current
    clauses.append([-previous[bound + 1]])
    return variables, clauses


def main():
    root = Path(__file__).parent
    started = time.monotonic()
    source = root / "direction_constructive_result.json"
    data = json.loads(source.read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    main_checks, small_checks = [], []
    for item in data["main_diagnostic"]:
        rows, weight, q = item["set_system"], item["column_weight"], item["demand"]
        n = len(rows)
        assert n == len(weight) == 48 and sum(weight) == 96 and q == 11
        assert len({tuple(row) for row in rows}) == n
        assert all(row == sorted(set(row)) and sum(weight[v] for v in row) == q for row in rows)
        certificate = item["fractional_domination"]
        assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
        tau = Fraction(check_certificate(rows, certificate))
        x, y = [list(map(Fraction, certificate[key])) for key in ("primal", "dual")]
        incidence = [[int(v in row) for v in range(n)] for row in rows]
        slack = [1 - sum(y[u] for u in range(n) if v in rows[u]) for v in range(n)]
        active = [incidence[u] for u in range(n) if y[u] > 0]
        active.extend([int(j == v) for j in range(n)] for v in range(n) if slack[v] > 0)
        incidence_rank, optimum_face_rank = rank(incidence), rank(active)
        assignment = item["loopless_row_assignment"]
        assert sorted(assignment) == list(range(n))
        graph = [rows[i] for i in assignment]
        assert graph == item["loopless_graph"] and all(u not in row for u, row in enumerate(graph))
        permuted = item["loopless_graph_permuted_certificate"]
        assert permuted == dict(certificate, dual=[certificate["dual"][i] for i in assignment])
        assert Fraction(check_certificate(graph, permuted)) == tau
        check = verify_graph_data({"n": n, "r": min(map(len, graph)), "adjacency": graph})
        assert check == item["loopless_graph_verification"] and check["algorithms_agree"]
        main_checks.append({"seed": item["seed"], "supplied_cover_total": str(Fraction(sum(weight), q)),
                            "supplied_cover_full_positive": True, "supplied_cover_is_optimal": tau == Fraction(sum(weight), q),
                            "optimum": str(tau), "optimal_support_size": sum(value > 0 for value in x),
                            "stored_optimum_full_positive": all(value > 0 for value in x),
                            "stored_dual_full_positive": all(value > 0 for value in y),
                            "incidence_rank": incidence_rank, "complementarity_constraint_rank": optimum_face_rank,
                            "unique_optimum_certified_by_rank": optimum_face_rank == n,
                            "loopless_control_girth": check["bfs_girth"]})
    for item in data["small_control"]:
        rows, certificate = item["set_system"], item["fractional_domination"]
        assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
        check_certificate(rows, certificate)
        counts = Counter()
        for assignment in permutations(range(8)):
            graph = [rows[i] for i in assignment]
            if any(u in row for u, row in enumerate(graph)):
                counts["has_loop"] += 1
            else:
                counts[str(boolean_matrix_girth(graph))] += 1
        assert dict(counts) == item["assignment_girth_distribution"]
        assert sum(counts.values()) == item["permutations_tested"] == 40320
        assert max(int(g) for g in counts if g != "has_loop") == item["maximum_girth"]
        assert check_certificate(item["best_graph"], item["best_graph_permuted_certificate"]) == certificate["optimum"]
        small_checks.append({"seed": item["seed"], "permutations_verified": 40320,
                             "assignment_girth_distribution": dict(counts), "maximum_girth": item["maximum_girth"]})
    item = data["main_diagnostic"][0]
    rows, bound = item["set_system"], item["target_girth"] - 1
    variables, clauses = hitting_cnf(rows, bound)
    cnf, proof, log = (root / name for name in
                      ("direction_constructive_hitting.cnf", "direction_constructive_hitting.drat", "direction_constructive_hitting.log"))
    cnf.write_text(f"p cnf {variables} {len(clauses)}\n" + "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses))
    solver = shutil.which("cadical")
    assert solver is not None
    hitting = {"bound": bound, "variables": variables, "clauses": len(clauses),
               "cnf_file": cnf.name, "cnf_sha256": hashlib.sha256(cnf.read_bytes()).hexdigest(),
               "status": "unknown", "solver_wall_limit_seconds": 2}
    solver_started = time.monotonic()
    with log.open("w") as stream:
        try:
            done = subprocess.run([solver, "-q", "-t", "2", str(cnf), str(proof)],
                                  stdout=stream, stderr=subprocess.STDOUT, timeout=2.1)
            hitting["solver_returncode"] = done.returncode
        except subprocess.TimeoutExpired:
            hitting["stop_reason"] = "time_limit"
    hitting["solver_seconds"] = round(time.monotonic() - solver_started, 6)
    output = log.read_text()
    if hitting.get("solver_returncode") == 10 and "s SATISFIABLE" in output:
        positive = {int(value) for line in output.splitlines() if line.startswith("v ") for value in line.split()[1:] if int(value) > 0}
        transversal = [v for v in range(len(rows)) if v + 1 in positive]
        assert len(transversal) <= bound and all(set(row) & set(transversal) for row in rows)
        hitting.update({"status": "transversal_independently_verified", "transversal": transversal,
                        "size": len(transversal), "all_row_assignments_have_cycle_at_most": len(transversal)})
    elif hitting.get("solver_returncode") == 20 and "s UNSATISFIABLE" in output:
        checked = subprocess.run(["/Users/Reiko/.local/bin/drat-trim", str(cnf), str(proof), "-t", "5"],
                                 text=True, capture_output=True, timeout=6)
        assert checked.returncode == 0 and "s VERIFIED" in checked.stdout
        hitting.update({"status": "unsat_proof_checked", "proof_file": proof.name,
                        "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()})
    hitting["solver_log_file"] = log.name
    hitting["solver_log_sha256"] = hashlib.sha256(log.read_bytes()).hexdigest()
    result = {"verified": True, "diagnostic_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
              "checker_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "main_check": main_checks, "small_check": small_checks, "hitting_test": hitting,
              "checker_seconds": round(time.monotonic() - started, 6)}
    (root / "direction_constructive_check.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
