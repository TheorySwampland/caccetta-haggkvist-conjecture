"""Small diagnostic for fixing a covering LP before assigning directed rows."""

from collections import Counter
from fractions import Fraction
import hashlib
from itertools import permutations
import json
from math import lcm
from pathlib import Path
import random
import time

from sage.all import version

from fractional_search import covering_certificate
from verify import bfs_shortest_cycle, canonical_adjacency_sha256, verify_graph_data
from weighted_verify import check_certificate


def set_system(weight, demand, seed):
    rng = random.Random(seed)
    n = len(weight)
    rows, seen = [], set()
    while len(rows) < n:
        remaining, row = demand, []
        while remaining:
            possible = [v for v in range(n) if v not in row and weight[v] <= remaining]
            if not possible:
                break
            v = rng.choice(possible)
            row.append(v)
            remaining -= weight[v]
        row = tuple(sorted(row))
        if remaining == 0 and row not in seen:
            rows.append(list(row))
            seen.add(row)
    return rows


def certificate_for(rows):
    # Rows are unlabeled subsets here, so self-membership is not a loop.
    certificate = covering_certificate(rows)
    assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
    check_certificate(rows, certificate)
    x = list(map(Fraction, certificate["primal"]))
    return certificate, lcm(*(value.denominator for value in x)), sorted({str(v) for v in x if v > 0})


def loopless_assignment(rows):
    n = len(rows)
    matched = {}
    def augment(vertex, seen):
        for i, row in enumerate(rows):
            if vertex in row or i in seen:
                continue
            seen.add(i)
            if i not in matched or augment(matched[i], seen):
                matched[i] = vertex
                return True
        return False
    if not all(augment(vertex, set()) for vertex in range(n)):
        return None
    assignment = [None] * n
    for i, vertex in matched.items():
        assignment[vertex] = i
    return assignment


def main():
    root = Path(__file__).parent
    started = time.monotonic()
    diagnostic = []
    for seed in (4801101, 4801102, 4801103, 4801104):
        if time.monotonic() - started >= 15:
            break
        weights, demand = [1] * 16 + [2] * 16 + [3] * 16, 11
        rows = set_system(weights, demand, seed)
        assert all(sum(weights[v] for v in row) == demand for row in rows)
        certificate, denominator, values = certificate_for(rows)
        assignment = loopless_assignment(rows)
        assert assignment is not None
        graph = [rows[i] for i in assignment]
        permuted = dict(certificate, dual=[certificate["dual"][i] for i in assignment])
        assert check_certificate(graph, permuted) == certificate["optimum"]
        checked = verify_graph_data({"n": 48, "r": min(map(len, graph)), "adjacency": graph})
        assert checked["algorithms_agree"]
        indegree = [sum(v in row for row in rows) for v in range(48)]
        novelty = denominator >= 7 and len(values) >= 2 and len(set(map(len, rows))) >= 2 and len(set(indegree)) >= 2
        item = {"seed": seed, "column_weight": weights, "demand": demand, "target_girth": 10,
                "expansion_order": sum(weights), "set_system": rows,
                "incidence_sha256": canonical_adjacency_sha256(rows), "fractional_domination": certificate,
                "least_primal_denominator": denominator, "positive_primal_values": values,
                "row_size_distribution": dict(sorted(Counter(map(len, rows)).items())),
                "column_count_distribution": dict(sorted(Counter(indegree).items())),
                "passes_predeclared_novelty_gate": novelty, "loopless_row_assignment": assignment,
                "loopless_graph": graph, "loopless_graph_verification": checked,
                "loopless_graph_permuted_certificate": permuted,
                "note": "The loopless matching is only a control; no girth optimization was performed."}
        diagnostic.append(item)
        print(json.dumps({"main_seed": seed, "tau": certificate["optimum"], "q": denominator,
                          "positive_values": len(values), "novelty": novelty,
                          "control_girth": checked["bfs_girth"]}), flush=True)
        if novelty:
            break
    small = []
    for seed in (80401, 80402, 80403):
        if time.monotonic() - started >= 18:
            break
        weight, demand = [1] * 4 + [2] * 4, 4
        rows = set_system(weight, demand, seed)
        certificate, denominator, values = certificate_for(rows)
        masks = [sum(1 << v for v in row) for row in rows]
        counts = Counter()
        best_girth, best_assignment = 0, None
        tested = 0
        for assignment in permutations(range(8)):
            tested += 1
            if any(masks[assignment[u]] & (1 << u) for u in range(8)):
                counts["has_loop"] += 1
                continue
            graph = [rows[i] for i in assignment]
            if any(v in graph[u] and u in graph[v] for u in range(8) for v in range(u + 1, 8)):
                girth = 2
            else:
                cycle = bfs_shortest_cycle(graph)
                assert cycle is not None
                girth = len(cycle) - 1
            counts[str(girth)] += 1
            if girth > best_girth:
                best_girth, best_assignment = girth, list(assignment)
        assert tested == 40320 and best_assignment is not None
        best = [rows[i] for i in best_assignment]
        permuted = dict(certificate, dual=[certificate["dual"][i] for i in best_assignment])
        assert check_certificate(best, permuted) == certificate["optimum"]
        check = verify_graph_data({"n": 8, "r": min(map(len, best)), "adjacency": best})
        assert check["algorithms_agree"] and check["bfs_girth"] == best_girth
        small.append({"seed": seed, "column_weight": weight, "demand": demand, "target_girth": 4,
                      "set_system": rows, "fractional_domination": certificate,
                      "least_primal_denominator": denominator, "positive_primal_values": values,
                      "permutations_tested": tested, "assignment_girth_distribution": dict(counts),
                      "maximum_girth": best_girth, "best_row_assignment": best_assignment,
                      "best_graph": best, "best_graph_verification": check,
                      "best_graph_permuted_certificate": permuted})
        print(json.dumps({"small_seed": seed, "tau": certificate["optimum"], "counts": dict(counts),
                          "maximum_girth": best_girth}), flush=True)
    result = {"elapsed_seconds_after_sage_setup": round(time.monotonic() - started, 6),
              "computation_limit_seconds": 20, "main_diagnostic": diagnostic, "small_control": small,
              "sage_version": version(), "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                for name in ("direction_constructive.py", "fractional_search.py", "weighted_probe.py", "weighted_verify.py", "verify.py")},
              "scope": "Exact LP and one loopless matching for at most four 48-point set systems; exhaustive row assignments only for three 8-point controls. No main-target girth search."}
    assert result["elapsed_seconds_after_sage_setup"] < 20
    (root / "direction_constructive_result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"elapsed": result["elapsed_seconds_after_sage_setup"],
                      "main_matrices": len(diagnostic), "small_matrices": len(small)}), flush=True)


if __name__ == "__main__":
    main()
