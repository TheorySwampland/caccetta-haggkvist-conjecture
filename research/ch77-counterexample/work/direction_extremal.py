"""One explicit heterogeneous extremal digraph from Razborov's tree construction."""

import argparse
from collections import Counter, deque
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time


def build():
    flat = [[(u + k) % 16 for k in range(1, 6)] for u in range(16)]
    nested = []
    for u in range(16):
        a, b = divmod(u, 4)
        nested.append(sorted([4 * ((a + 1) % 4) + t for t in range(4)]
                             + [4 * a + (b + 1) % 4]))
    graph = []
    coordinates = []
    for cell in range(4):
        internal = flat if cell == 0 else nested
        for u in range(16):
            graph.append(sorted([16 * cell + v for v in internal[u]]
                                + [16 * ((cell + 1) % 4) + v for v in range(16)]))
            a, b = divmod(u, 4)
            coordinates.append([Fraction(cell, 4), Fraction(u, 16), Fraction(0)]
                               if cell == 0 else
                               [Fraction(cell, 4), Fraction(a, 4), Fraction(b, 4)])
    return flat, nested, graph, coordinates


def bfs_girth(graph):
    result = len(graph) + 1
    for root in range(len(graph)):
        distance = {root: 0}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == root:
                    result = min(result, distance[u] + 1)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return result


def boolean_girth(graph):
    power = list(map(set, graph))
    for k in range(1, len(graph) + 1):
        if any(i in row for i, row in enumerate(power)):
            return k
        power = [set().union(*(graph[j] for j in row)) for row in power]
    return None


def determinant(matrix):
    a = [row[:] for row in matrix]
    n, previous, sign = len(a), 1, 1
    for k in range(n - 1):
        pivot_row = next((i for i in range(k, n) if a[i][k]), None)
        if pivot_row is None:
            return 0
        if pivot_row != k:
            a[k], a[pivot_row] = a[pivot_row], a[k]
            sign = -sign
        pivot = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                numerator = pivot * a[i][j] - a[i][k] * a[k][j]
                assert numerator % previous == 0
                a[i][j] = numerator // previous
            a[i][k] = 0
        previous = pivot
    return sign * a[-1][-1]


def audit():
    started = time.monotonic()
    flat, nested, graph, coordinates = build()
    n, degree = 64, 21
    assert len(graph) == n
    assert all(len(row) == degree and len(set(row)) == degree and u not in row
               for u, row in enumerate(graph))
    assert all(sum(v in row for row in graph) == degree for v in range(n))
    assert all(u not in graph[v] for u, row in enumerate(graph) for v in row)
    # Independently evaluate the first-differing-coordinate definition.
    for u in range(n):
        for v in range(n):
            if u == v:
                continue
            a, b = next((a, b) for a, b in zip(coordinates[u], coordinates[v]) if a != b)
            assert (v in graph[u]) == (0 < (b - a) % 1 < Fraction(1, 3))
    x = [Fraction(1, degree)] * n
    assert all(sum(x[v] for v in row) == 1 for row in graph)
    assert all(sum(x[u] for u, row in enumerate(graph) if v in row) == 1 for v in range(n))
    assert sum(x) == Fraction(64, 21)
    assert bfs_girth(graph) == boolean_girth(graph) == 4
    cycle = [0, 16, 32, 48, 0]
    assert all(v in graph[u] for u, v in zip(cycle, cycle[1:]))
    invariants = [sum(v in graph[u] for u in row for v in row) for row in graph]
    assert invariants == [170] * 16 + [168] * 48
    matrix = [[int(v in graph[u]) for v in range(n)] for u in range(n)]
    det = determinant(matrix)
    assert det == -8610509061
    source = Path(__file__).with_name("direction_extremal_source.pdf")
    return {
        "verified": True,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "primary_source": {
            "author": "Alexander A. Razborov",
            "title": "On the Caccetta-Haggkvist Conjecture with Forbidden Subgraphs",
            "url": "https://arxiv.org/pdf/1107.2247v2",
            "version": "arXiv:1107.2247v2; margin dated 17 August 2012",
            "location": "Section 2, printed page 6: mixed flat and depth-two branches",
            "local_pdf_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "quote": "These in particular lead to extremal examples that do not possess a vertex-transitive group of automorphisms.",
            "scope": "An explicit finite instance of a known extremal substitution class, not a new escape mechanism.",
        },
        "construction": {
            "outer_graph": "directed C4",
            "cell_types": ["C16(1,2,3,4,5)", "C4[C4]", "C4[C4]", "C4[C4]"],
            "cell_size": 16,
            "flat_internal_adjacency": flat, "nested_internal_adjacency": nested,
            "rational_lexicographic_coordinates": [[str(t) for t in c] for c in coordinates],
        },
        "n": n, "r": degree, "adjacency": graph,
        "arc_count": sum(map(len, graph)), "indegree": [degree] * n, "outdegree": [degree] * n,
        "bfs_girth": 4, "boolean_girth": 4, "short_cycle": cycle,
        "primal": list(map(str, x)), "dual": list(map(str, x)), "exact_tau": "64/21",
        "adjacency_determinant": det, "unique_full_positive_optimum": True,
        "outneighborhood_induced_arc_counts": invariants,
        "outneighborhood_invariant_histogram": dict(Counter(invariants)),
        "not_vertex_transitive": True, "not_circulant": True,
        "fractional_gap": "1/21", "integer_weights": [1] * n, "integer_slack": 1,
        "same_parameter_circulant_benchmark": "C64(1,...,21): same n,r,g,tau and slack",
        "is_counterexample": False, "solver_calls": 0, "candidate_scan_calls": 0,
        "seconds": round(time.monotonic() - started, 6),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    result = audit()
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in
                      ("verified", "n", "r", "exact_tau", "adjacency_determinant",
                       "not_vertex_transitive", "fractional_gap", "integer_slack", "seconds")}, indent=2))
