"""Exact controls for a joint graph/weight reformulation; no optimization."""

from collections import deque
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path


def shortest(graph, source):
    distance = [None] * len(graph)
    distance[source] = 0
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if distance[v] is None:
                distance[v] = distance[u] + 1
                queue.append(v)
    return distance


def girth(graph):
    cycles = []
    for s in range(len(graph)):
        dist = shortest(graph, s)
        cycles.extend(dist[u] + 1 for u in range(len(graph)) if s in graph[u] and dist[u] is not None)
    return min(cycles) if cycles else None


def potential_check(a, x, z, potentials, g):
    n = len(a)
    assert all(F(0) <= t <= F(1) for t in x)
    for u in range(n):
        assert a[u][u] == z[u][u] == 0
        assert sum(z[u]) == 1
        for v in range(n):
            if u == v:
                continue
            assert 0 <= a[u][v] <= 1
            assert 0 <= z[u][v] <= x[v]
            assert z[u][v] <= a[u][v]
            assert z[u][v] >= x[v] + a[u][v] - 1
            assert a[u][v] + a[v][u] <= 1
            assert potentials[v][u] >= 1 + (g - 2) * a[u][v]
            for s in range(n):
                if s != v:
                    assert potentials[s][v] <= potentials[s][u] + 1 + (g - 2) * (1 - a[u][v])
    for s in range(n):
        assert potentials[s][s] == 0
        assert all(1 <= potentials[s][v] <= g - 1 for v in range(n) if v != s)


def report():
    # One arithmetic instance of the symbolic relaxation, matching the
    # separately authorized n=10, girth-four model size. No model is solved.
    n, g = 10, 4
    alpha = F(1, n - 1)
    a = [[alpha if u != v else F(0) for v in range(n)] for u in range(n)]
    x = [alpha] * n
    z = [row[:] for row in a]
    p = [[1 + (g - 2) * alpha if s != v else F(0) for v in range(n)] for s in range(n)]
    potential_check(a, x, z, p, g)
    assert sum(x) == F(n, n - 1)
    cycle_constraints = []
    for length in range(2, min(g - 1, n) + 1):
        assert length * alpha <= length - 1
        cycle_constraints.append({"length": length, "left": str(length * alpha), "right": length - 1})
    cut_constraints = []
    for size in range(1, n):
        count = size * (n - size) * alpha
        assert count >= 1
        cut_constraints.append({"subset_size": size, "each_directed_cut_value": str(count)})

    # One nonuniform fixed graph control, with explicit primal and dual.
    graph = [[1], [2], [0, 3], [1]]
    weights = [F(1, 2), F(1), F(1), F(1, 2)]
    dual = weights[:]
    assert girth(graph) == 3
    assert all(sum(weights[v] for v in row) == 1 for row in graph)
    assert all(sum(dual[u] for u, row in enumerate(graph) if v in row) == 1 for v in range(len(graph)))
    assert sum(weights) == sum(dual) == 3
    adjacency = [[F(int(v in graph[u])) for v in range(4)] for u in range(4)]
    products = [[adjacency[u][v] * weights[v] for v in range(4)] for u in range(4)]
    potentials = []
    for s in range(4):
        distance = shortest(graph, s)
        potentials.append([F(min(2, d)) if d is not None else F(2) for d in distance])
    potential_check(adjacency, weights, products, potentials, 3)
    multiplicity = [int(2 * value) for value in weights]
    fibers = []
    offset = 0
    for size in multiplicity:
        fibers.append(list(range(offset, offset + size)))
        offset += size
    expanded = [[] for _ in range(offset)]
    for u, row in enumerate(graph):
        targets = [v for head in row for v in fibers[head]]
        for owner in fibers[u]:
            expanded[owner] = targets[:]
    assert all(len(set(row)) == 2 and u not in row for u, row in enumerate(expanded))
    assert girth(expanded) == 3
    root = Path(__file__)
    return {
        "verified": True,
        "source_sha256": hashlib.sha256(root.read_bytes()).hexdigest(),
        "note_sha256": hashlib.sha256(root.with_suffix(".md").read_bytes()).hexdigest(),
        "relaxation_control": {"order": n, "target_girth": g, "arc_weight_product_value": str(alpha),
                               "off_diagonal_potential": str(p[0][1]), "exact_relaxed_optimum": str(sum(x)),
                               "short_cycle_inequalities": cycle_constraints, "connectivity_cuts_by_size": cut_constraints},
        "fixed_graph_control": {"adjacency": graph, "girth": 3, "primal": list(map(str, weights)),
                                "dual": list(map(str, dual)), "exact_covering_optimum": "3",
                                "primal_is_positive": True, "uniqueness_claimed": False,
                                "rooted_potentials": [[str(t) for t in row] for row in potentials],
                                "least_denominator": 2, "expanded_adjacency": expanded,
                                "expanded_order": 6, "expanded_exact_outdegree": 2,
                                "rational_target_gap": "1", "integer_target_slack": 2,
                                "counterexample": False, "benchmark_improvement": False},
        "solver_calls": 0, "target_graph_trials": 0,
        "scope": "An exact free graph/weight formulation, a symbolic relaxation obstruction, and one fixed calibration graph; no counterexample or target infeasibility result.",
    }


if __name__ == "__main__":
    result = report()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": result["verified"], "relaxed_optimum": result["relaxation_control"]["exact_relaxed_optimum"],
                      "control_optimum": result["fixed_graph_control"]["exact_covering_optimum"],
                      "solver_calls": 0}, indent=2))
