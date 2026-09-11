"""Bounded unrestricted triangle pilot, with independent graph acceptance."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from direction_exact_probe import ShortGirthEncoding
from sat_anchor import compress_file
from sat_search import parse_model, sha256, write_dimacs
from verify import verify_graph_data


def recognize_circulant(graph, degree):
    """Try overlap-cycle reconstruction, accepting only a full checked bijection."""
    n = len(graph)
    rows = list(map(set, graph))
    near = {u: [v for v in range(n) if v != u and len(rows[u] & rows[v]) == degree - 1]
            for u in range(n)}
    if any(len(row) != 2 for row in near.values()):
        return None
    for second in near[0]:
        order = [0, second]
        for _ in range(n - 2):
            next_vertex = [v for v in near[order[-1]] if v != order[-2]]
            if len(next_vertex) != 1:
                break
            order.append(next_vertex[0])
        if len(order) == len(set(order)) == n and all(
                rows[u] == {order[(i + step) % n] for step in range(1, degree + 1)}
                for i, u in enumerate(order)):
            return {"cycle_position_to_vertex": order, "degree": degree,
                    "full_adjacency_bijection_checked": True}
    return None


def decode(encoding, stdout):
    graph = parse_model(stdout, encoding)
    verified = verify_graph_data({"n": encoding.n, "r": encoding.degree, "adjacency": graph})
    if (any(len(row) != encoding.degree for row in graph) or
            verified.get("algorithms_agree") is not True or
            verified.get("positive_degree_cycle_exists") is not True or
            type(verified.get("bfs_girth")) is not int or verified["bfs_girth"] <= encoding.bound):
        raise ValueError("independent graph verification rejected the SAT model")
    if encoding.n <= encoding.degree * encoding.bound and verified.get("is_counterexample") is not True:
        raise ValueError("target model did not pass the mother-counterexample predicate")
    return graph, verified


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver, checker = shutil.which(args.solver), shutil.which(args.checker)
    if solver is None:
        raise ValueError("CaDiCaL unavailable")
    started = time.monotonic()
    encoding = ShortGirthEncoding(args.n, 7, 3)
    result = {"status": "unknown", "scope": "all_labeled_loopless_exact_outdegree_seven_graphs_without_digons_or_triangles",
              "role": "unpinned_positive_boundary" if args.n == 22 else "mother_counterexample_target",
              "encoding": {**encoding.metadata(), "method": "direct_triangle_clauses",
                           "all_rows_free": True, "no_indegree_condition": True}, "unsat_independently_checked": False,
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("direction_exact_search.py", "direction_exact_probe.py", "sat_search.py",
                                 "test_sat_search.py", "sat_anchor.py", "verify.py")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "proof_wall_seconds": args.proof_seconds}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ch-direction-exact-") as temporary:
        cnf, proof = Path(temporary) / "input.cnf", Path(temporary) / "proof.drat"
        result["clauses"] = write_dimacs(cnf, encoding, [])
        result["cnf_sha256"] = sha256(cnf)
        result["encoding_seconds"] = round(time.monotonic() - started, 6)
        print(json.dumps({"phase": "solver_started", "n": args.n, "variables": encoding.variables,
                          "clauses": result["clauses"], "solver_wall_seconds": args.seconds}), flush=True)
        solve_started = time.monotonic()
        try:
            completed = subprocess.run([solver, "-q", "-t", str(math.ceil(args.seconds)), str(cnf), str(proof)],
                                       text=True, capture_output=True, timeout=args.seconds + 2)
        except subprocess.TimeoutExpired:
            result["stop_reason"] = "external_wall_time_limit"
            result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
        else:
            result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
            result["solver_returncode"] = completed.returncode
            if completed.returncode == 10 and "s SATISFIABLE" in completed.stdout:
                graph, verified = decode(encoding, completed.stdout)
                indegree = [sum(v in row for row in graph) for v in range(args.n)]
                result.update({"status": "sat_independently_verified", "adjacency": graph,
                               "independent_verification": verified, "indegree": indegree,
                               "unequal_indegree": len(set(indegree)) > 1,
                               "standard_circulant_match": recognize_circulant(graph, 7)})
            elif completed.returncode == 20 and "s UNSATISFIABLE" in completed.stdout:
                result["status"] = "solver_reported_unsat"
                check_started = time.monotonic()
                if checker:
                    try:
                        checked = subprocess.run([checker, str(cnf), str(proof), "-t", str(math.ceil(args.proof_seconds))],
                                                 text=True, capture_output=True, timeout=args.proof_seconds + 2)
                        result["proof_check"] = {"checker": checker, "returncode": checked.returncode,
                                                 "stdout_tail": checked.stdout[-3000:], "stderr_tail": checked.stderr[-1000:]}
                        if checked.returncode == 0 and "s VERIFIED" in checked.stdout:
                            result["status"] = "unsat_proof_checked"
                            result["unsat_independently_checked"] = True
                    except subprocess.TimeoutExpired:
                        result["proof_check"] = "checker_time_limit"
                else:
                    result["proof_check"] = "checker_unavailable"
                result["checker_seconds"] = round(time.monotonic() - check_started, 6)
                for source, kind, suffix in ((cnf, "cnf", ".cnf.gz"), (proof, "proof", ".drat.gz")):
                    target = output.with_suffix(suffix)
                    compress_file(source, target)
                    result[kind + "_file"] = target.name
                    result[kind + "_sha256"] = sha256(source)
                    result[kind + "_archive_sha256"] = sha256(target)
            elif completed.returncode == 0:
                result["stop_reason"] = "solver_limit"
            else:
                raise RuntimeError(f"solver failed ({completed.returncode}): {completed.stderr[-1000:]}")
    result["elapsed_seconds"] = round(time.monotonic() - started, 6)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in
                      {"selected_extras", "adjacency", "independent_verification", "indegree",
                       "permutation_to_standard", "proof_check", "encoding"}}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, choices=(21, 22), required=True)
    parser.add_argument("--seconds", type=float, required=True)
    parser.add_argument("--proof-seconds", type=float, default=120)
    parser.add_argument("--solver", default="cadical")
    parser.add_argument("--checker", default="/Users/Reiko/.local/bin/drat-trim")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.seconds <= 0 or args.proof_seconds <= 0:
        parser.error("time limits must be positive")
    run(args)


if __name__ == "__main__":
    main()
