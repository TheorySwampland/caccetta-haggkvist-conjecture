"""Finite exact two-weight extreme-core gate; no graph or optimization solve."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import hashlib
import json
from math import comb, gcd
from pathlib import Path
import time


HERE = Path(__file__).resolve().parent


def rank(rows, columns):
    basis = {}
    for mask in rows:
        row = [F((mask >> j) & 1) for j in range(columns)]
        for pivot, earlier in sorted(basis.items()):
            coefficient = row[pivot]
            if coefficient:
                row = [x - coefficient * y for x, y in zip(row, earlier)]
        pivot = next((j for j, x in enumerate(row) if x), None)
        if pivot is not None:
            scale = row[pivot]
            basis[pivot] = [x / scale for x in row]
            if len(basis) == columns:
                break
    return len(basis)


def distinct_row_matching(domains):
    """Rows remain indexed by their full column subsets."""
    matching = {}

    def augment(owner, seen):
        for row in domains[owner]:
            if row in seen:
                continue
            seen.add(row)
            if row not in matching or augment(matching[row], seen):
                matching[row] = owner
                return True
        return False

    return all(augment(owner, set()) for owner in range(len(domains)))


def spectrum(a, b, p, q, denominator, girth=4):
    n = a + b
    total = a * p + b * q
    objective = F(total, denominator)
    types = [(u, v) for u in range(a + 1) for v in range(b + 1)
             if p * u + q * v == denominator and 1 <= u + v <= n - girth + 1]
    if len(types) < 2:
        return "fewer_than_two_types", None
    barycenter = F(a, 1) / objective
    if not min(u for u, _ in types) < barycenter < max(u for u, _ in types):
        return "dual_barycenter", None
    rows = []
    for u, v in types:
        for low in combinations(range(a), u):
            for high in combinations(range(a, n), v):
                rows.append(sum(1 << j for j in low + high))
    domains = [[row for row in rows if not (row >> owner) & 1] for owner in range(n)]
    if any(not domain for domain in domains):
        return "empty_owner_domain", None
    available = sorted(set().union(*map(set, domains)))
    if rank(available, n) != n:
        return "insufficient_row_span", None
    if not distinct_row_matching(domains):
        return "no_distinct_row_matching", None
    size = 1
    for domain in domains:
        size *= len(domain)
    return "survives", {
        "n": n, "low_multiplicity": a, "high_multiplicity": b,
        "primitive_low": p, "primitive_high": q, "denominator": denominator,
        "objective": str(objective), "tight_row_types": [list(t) for t in types],
        "tight_row_count": len(rows), "owner_domain_counts": list(map(len, domains)),
        "labeled_row_choice_product": size,
        "domain_digest": hashlib.sha256(json.dumps(domains, separators=(",", ":")).encode()).hexdigest(),
    }


def graph_girth(graph):
    answer = None
    for start in range(len(graph)):
        distance = {start: 0}
        queue = [start]
        for vertex in queue:
            for nxt in graph[vertex]:
                if nxt == start:
                    length = distance[vertex] + 1
                    answer = length if answer is None else min(answer, length)
                elif nxt not in distance:
                    distance[nxt] = distance[vertex] + 1
                    queue.append(nxt)
    return answer


def certificate(graph, primal, dual):
    n = len(graph)
    assert all(u not in row and row and len(row) == len(set(row)) for u, row in enumerate(graph))
    assert all(x > 0 for x in primal + dual)
    assert all(sum(primal[v] for v in row) == 1 for row in graph)
    assert all(sum(dual[u] for u in range(n) if v in graph[u]) == 1 for v in range(n))
    masks = [sum(1 << v for v in row) for row in graph]
    assert rank(masks, n) == n
    assert sum(primal) == sum(dual)
    return {"adjacency": graph, "primal": list(map(str, primal)), "dual": list(map(str, dual)),
            "objective": str(sum(primal)), "girth": graph_girth(graph), "rank": n}


def controls():
    # Bipartite blocks I and J-I. Singleton outgoing rows are legal at fixed girth.
    graph = [[4 + i] for i in range(4)] + [[j for j in range(4) if j != i] for i in range(4)]
    bipartite = certificate(graph, [F(1, 3)] * 4 + [F(1)] * 4,
                            [F(1)] * 4 + [F(1, 3)] * 4)
    status, data = spectrum(4, 4, 1, 3, 3)
    assert status == "survives" and data["objective"] == "16/3"
    assert bipartite["girth"] == 4
    bipartite["parameter_and_structural_gate"] = status
    bipartite["benchmark_gate"] = False
    bipartite["has_outdegree_one"] = True
    regular = certificate([[(u + s) % 10 for s in (1, 2, 3)] for u in range(10)],
                          [F(1, 3)] * 10, [F(1, 3)] * 10)
    assert regular["girth"] == 4
    regular["inside_exactly_two_weight_branch"] = False
    assert spectrum(2, 2, 1, 2, 3)[0] == "fewer_than_two_types"
    # At n=5 the sole tight type is (1,1); the annihilated class vector
    # demonstrates the rank issue independently of the girth row-size bound.
    one_type_masks = [(1 << u) | (1 << v) for u in range(2) for v in range(2, 5)]
    assert rank(one_type_masks, 5) == 4
    return {"two_weight_fixed_girth_positive": bipartite, "uniform_benchmark": regular,
            "single_type_rank_control": {"class_sizes": [2, 3], "row_type": [1, 1], "rank": 4}}


def run():
    started = time.monotonic()
    tally = Counter()
    by_order = {}
    survivors = []
    primitive_pairs = 0
    denominator_cases = 0
    threshold_cases = 0
    for n in range(4, 11):
        local = Counter()
        for a in range(1, n):
            b = n - a
            for p in range(1, b + 1):
                for q in range(p + 1, a + 1):
                    if gcd(p, q) != 1:
                        continue
                    primitive_pairs += 1
                    total = a * p + b * q
                    for denominator in range(q, total + 1):
                        denominator_cases += 1
                        if F(total, denominator) >= F(10, 3):
                            continue
                        threshold_cases += 1
                        status, data = spectrum(a, b, p, q, denominator)
                        local[status] += 1
                        tally[status] += 1
                        if data:
                            survivors.append(data)
        by_order[str(n)] = dict(local)
    products = [s["labeled_row_choice_product"] for s in survivors]
    optimum_relaxation = min((F(s["objective"]) for s in survivors), default=None)
    for s in survivors:
        a = s["low_multiplicity"]
        b = s["high_multiplicity"]
        p = s["primitive_low"]
        q = s["primitive_high"]
        assert 1 <= p < q <= a and p <= b
        assert s["denominator"] <= a * p + b * q <= 2 * a * b
    benchmark_only = [s for s in survivors if F(s["objective"]) > 3]
    sources = ("direction_core_search.py", "direction_core_search.md", "direction_joint_tight.md", "direction_composition.md", "direction_duality.md")
    return {
        "scope": "Necessary catalogue for an unrestricted minimum-order girth>=4 strict-threshold core whose unique optimum has exactly two values; not all graphs and not all two-valued feasible covers.",
        "order_range": [4, 10], "objective_strict_ceiling": "10/3", "solver_calls": 0,
        "graph_enumerations": 0, "primitive_ratio_and_multiplicity_cases": primitive_pairs,
        "all_proved_denominator_cases": denominator_cases, "strict_threshold_cases": threshold_cases,
        "outcomes": dict(tally), "outcomes_by_order": by_order,
        "surviving_spectra": survivors,
        "next_full_labeled_row_assignment_domain": {
            "spectrum_count": len(survivors), "minimum_product": min(products, default=0),
            "maximum_product": max(products, default=0), "sum_of_products": sum(products),
            "note": "Each product chooses one complete tight loopless row independently for every owner. Duplicate rows, further rank/duality failure, digons and triangles remain in this upper search space; weights are normalized but graph isomorphisms are not removed.",
        },
        "minimum_surviving_objective": str(optimum_relaxation),
        "survivors_at_most_triangle_threshold": sum(F(s["objective"]) <= 3 for s in survivors),
        "survivors_strictly_between_triangle_and_benchmark": {
            "spectrum_count": len(benchmark_only),
            "sum_of_labeled_row_choice_products": sum(s["labeled_row_choice_product"] for s in benchmark_only),
        },
        "controls": controls(),
        "raw_extreme_basis_upper_spaces": {str(k): comb(2 ** k - 1, k) for k in (7, 10, 17)},
        "hamiltonian_optional_arc_spaces": {"k7_g4": 2 ** 21, "k17_g12": 2 ** 85},
        "elapsed_seconds": time.monotonic() - started,
        "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in sources},
    }


if __name__ == "__main__":
    result = run()
    path = HERE / "direction_core_search.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("surviving_spectra", "controls")}, indent=2))
