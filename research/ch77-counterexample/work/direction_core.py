"""Exact fixed controls for Hamiltonian positive cores; no target search."""

from collections import Counter, deque
from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path
import time


def inverse_and_determinant(graph):
    n = len(graph)
    a = [[F(int(j in graph[i])) for j in range(n)] + [F(int(i == j)) for j in range(n)] for i in range(n)]
    determinant = F(1)
    for col in range(n):
        pivot = next((i for i in range(col, n) if a[i][col]), None)
        if pivot is None:
            raise ValueError("singular control")
        if pivot != col:
            a[col], a[pivot] = a[pivot], a[col]
            determinant = -determinant
        value = a[col][col]
        determinant *= value
        a[col] = [v / value for v in a[col]]
        for i in range(n):
            if i != col and a[i][col]:
                factor = a[i][col]
                a[i] = [v - factor * w for v, w in zip(a[i], a[col])]
    inverse = [row[n:] for row in a]
    assert all(sum(inverse[k][j] for k in graph[i]) == int(i == j) for i in range(n) for j in range(n))
    assert all(sum(inverse[i][k] for k in range(n) if j in graph[k]) == int(i == j) for i in range(n) for j in range(n))
    assert determinant.denominator == 1
    return inverse, int(determinant)


def directed_girth(graph):
    best = None
    for source in range(len(graph)):
        distance = {source: 0}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == source:
                    length = distance[u] + 1
                    best = length if best is None else min(best, length)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
        assert len(distance) == len(graph)
    return best


def all_cycle_covers(graph):
    n = len(graph)
    row_order = sorted(range(n), key=lambda u: (len(graph[u]), u))
    permutation = [-1] * n
    covers = []
    nodes = 0

    def visit(depth, used):
        nonlocal nodes
        nodes += 1
        if depth == n:
            unseen = set(range(n))
            cycles = []
            while unseen:
                u = min(unseen)
                cycle = []
                while u in unseen:
                    unseen.remove(u)
                    cycle.append(u)
                    u = permutation[u]
                assert u == cycle[0]
                cycles.append(cycle)
            covers.append({"permutation": permutation[:], "cycles": cycles})
            return
        u = row_order[depth]
        for v in graph[u]:
            if not (used >> v) & 1:
                permutation[u] = v
                visit(depth + 1, used | (1 << v))
        permutation[u] = -1

    visit(0, 0)
    return covers, nodes


def path_cycle_control(g):
    n = 2 * g - 1
    inner = list(range(g - 1, n))
    graph = [[u + 1] for u in range(g - 2)] + [inner]
    graph += [[inner[(j + 1) % g], 0] for j in range(g)]
    return [sorted(row) for row in graph]


def control(name, graph, expected_girth, expected_tau, expected_det, expected_covers):
    n = len(graph)
    assert all(u not in row and len(row) == len(set(row)) for u, row in enumerate(graph))
    inverse, determinant = inverse_and_determinant(graph)
    x = [sum(row) for row in inverse]
    y = [sum(inverse[i][j] for i in range(n)) for j in range(n)]
    assert min(x) > 0 and min(y) > 0 and max(x) <= 1 and max(y) <= 1
    assert all(sum(x[v] for v in row) == 1 for row in graph)
    assert all(sum(y[u] for u, row in enumerate(graph) if v in row) == 1 for v in range(n))
    assert sum(x) == sum(y) == expected_tau
    assert determinant == expected_det
    g = directed_girth(graph)
    assert g == expected_girth
    covers, nodes = all_cycle_covers(graph)
    histogram = Counter(len(c["cycles"]) for c in covers)
    assert histogram == expected_covers
    assert all(len(cycle) >= g for cover in covers for cycle in cover["cycles"])
    assert sum((-1) ** (n - len(c["cycles"])) for c in covers) == determinant
    hamiltonian = histogram[1]
    denominator = math.lcm(*(v.denominator for v in x))
    assert abs(determinant) % denominator == 0
    numerator = [int(abs(determinant) * v) for v in x]
    dual_numerator = [int(abs(determinant) * v) for v in y]
    assert denominator == abs(determinant) // math.gcd(abs(determinant), *numerator)
    private = [(u, row[0]) for u, row in enumerate(graph) if len(row) == 1]
    assert all(sum(v in row for row in graph) == 1 and x[v] == y[u] == 1 for u, v in private)
    if n < 2 * g:
        assert abs(determinant) == hamiltonian
        assert all(c == 1 for c in histogram)
    return {
        "name": name, "adjacency": graph, "order": n, "girth": g,
        "determinant": determinant, "hamiltonian_cycle_count": hamiltonian,
        "cycle_cover_histogram": {str(k): v for k, v in sorted(histogram.items())},
        "all_cycle_covers": covers, "cycle_cover_enumeration_nodes": nodes,
        "exact_inverse": [[str(v) for v in row] for row in inverse],
        "primal": list(map(str, x)), "dual": list(map(str, y)),
        "exact_covering_optimum": str(sum(x)), "least_primal_denominator": denominator,
        "absolute_determinant_primal_numerators": numerator,
        "absolute_determinant_dual_numerators": dual_numerator,
        "private_edges": [list(e) for e in private],
        "minimum_outdegree": min(map(len, graph)),
        "minimum_indegree": min(sum(v in row for row in graph) for v in range(n)),
        "below_twice_girth": n < 2 * g,
        "counterexample": sum(x) <= g - 1,
        "global_or_threshold_minimality_claimed": False,
    }


def report():
    controls = [
        control("observed_C7_1_2", [[(u + s) % 7 for s in (1, 2)] for u in range(7)],
                4, F(7, 2), 2, {1: 2}),
        control("comparison_C10_1_2_3", [[(u + s) % 10 for s in (1, 2, 3)] for u in range(10)],
                4, F(10, 3), -3, {1: 64, 2: 61}),
        control("path_cycle_g4", path_cycle_control(4), 4, F(15, 4), 4, {1: 4}),
        control("path_cycle_g12", path_cycle_control(12), 12, F(143, 12), 12, {1: 12}),
    ]
    assert all(not c["counterexample"] for c in controls)
    root = Path(__file__)
    return {
        "verified": True,
        "source_sha256": hashlib.sha256(root.read_bytes()).hexdigest(),
        "note_sha256": hashlib.sha256(root.with_suffix(".md").read_bytes()).hexdigest(),
        "controls": controls,
        "control_graph_count": len(controls),
        "complete_fixed_graph_cycle_covers": sum(sum(c["cycle_cover_histogram"].values()) for c in controls),
        "solver_calls": 0, "target_graph_search_calls": 0,
        "scope": "Necessary minimum-core reductions and exact fixed controls; no new target family, benchmark, or minimum-order classification is asserted.",
    }


if __name__ == "__main__":
    started = time.monotonic()
    result = report()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": result["verified"], "control_graph_count": result["control_graph_count"],
                      "complete_fixed_graph_cycle_covers": result["complete_fixed_graph_cycle_covers"],
                      "seconds": round(time.monotonic() - started, 6)}, indent=2))
