"""Exact planted regression for thresholded convex graph aggregation.

Run with uv run --no-project <this file>. Standard library only.
This reconstructs a specified control; it does not search for a graph.
"""

import argparse
from collections import deque
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import platform


SOURCE = {
    "author": "Pierre Charbit",
    "title": "Circuits in Graphs and Digraphs via Embeddings",
    "version": "Doctoral thesis defended 2005-12-12; English PDF",
    "section": "5.3, printed pages 64-68; convex iteration on pages 67-68",
    "url": "https://www.irif.fr/~charbit/Recherche/publis/these_en.pdf",
    "retrieved": "2026-09-12",
    "bytes": 721084,
    "sha256": "e814029d8612c9133086698c89960830dab064b4a79ca56e444e1e8facbe690f",
}


def aggregate(parents, weights, forbidden_max_length):
    assert sum(weights) == 1 and all(p >= 0 for p in weights)
    threshold = 1 - Fraction(1, forbidden_max_length)
    return {
        edge
        for edge in set().union(*parents)
        if sum(p for graph, p in zip(parents, weights) if edge in graph)
        > threshold
    }


def bfs_girth(adjacency):
    answer = None
    for start in range(len(adjacency)):
        distance = {start: 0}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in adjacency[u]:
                if v == start:
                    length = distance[u] + 1
                    answer = length if answer is None else min(answer, length)
                if v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return answer


def matrix_girth(edges, n):
    matrix = [[int((u, v) in edges) for v in range(n)] for u in range(n)]
    power = [[int(u == v) for v in range(n)] for u in range(n)]
    for length in range(1, n + 1):
        power = [
            [sum(power[u][j] * matrix[j][v] for j in range(n)) for v in range(n)]
            for u in range(n)
        ]
        if any(power[v][v] for v in range(n)):
            return length
    return None


def inspect(edges, n):
    assert all(0 <= u < n and 0 <= v < n and u != v for u, v in edges)
    assert not any((v, u) in edges for u, v in edges)
    adjacency = [sorted(v for u, v in edges if u == a) for a in range(n)]
    outdegree = [len(row) for row in adjacency]
    indegree = [sum(v in row for row in adjacency) for v in range(n)]
    girth_bfs = bfs_girth(adjacency)
    girth_matrix = matrix_girth(edges, n)
    assert girth_bfs == girth_matrix
    canonical = json.dumps(adjacency, separators=(",", ":")).encode()
    return {
        "n": n,
        "m": len(edges),
        "adjacency": adjacency,
        "adjacency_sha256": sha256(canonical).hexdigest(),
        "outdegree": outdegree,
        "indegree": indegree,
        "minimum_outdegree": min(outdegree),
        "maximum_outdegree": max(outdegree),
        "girth_bfs": girth_bfs,
        "girth_integer_matrix": girth_matrix,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-pdf", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    source = dict(SOURCE)
    if args.source_pdf:
        data = args.source_pdf.read_bytes()
        assert len(data) == SOURCE["bytes"]
        assert sha256(data).hexdigest() == SOURCE["sha256"]
        source["local_pdf_hash_verified"] = True
    else:
        source["local_pdf_hash_verified"] = False

    n, k = 8, 3
    expected_adjacency = [[1, 3], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [0, 7], [0, 1]]
    expected = {(u, v) for u, row in enumerate(expected_adjacency) for v in row}
    removed = [
        {(0, 1), (3, 5), (4, 5), (7, 1)},
        {(0, 3), (1, 2), (4, 6), (5, 6)},
        {(1, 3), (2, 3), (5, 7), (6, 0)},
        {(2, 4), (3, 4), (6, 7), (7, 0)},
    ]
    assert set().union(*removed) == expected
    assert sum(map(len, removed)) == len(expected)
    parents = [expected - missing for missing in removed]
    weights = [Fraction(1, 4)] * 4
    child = aggregate(parents, weights, k)
    assert child == expected
    trimmed = [
        {(u, min(v for a, v in graph if a == u)) for u in range(n)}
        for graph in parents
    ]
    trimmed_child = aggregate(trimmed, weights, k)
    result = {
        "purpose": "Planted operator regression, not graph discovery or a counterexample",
        "python_version": platform.python_version(),
        "source": source,
        "forbidden_max_cycle_length": k,
        "strict_threshold": "2/3",
        "parent_weights": ["1/4"] * 4,
        "removed_arc_partition": [sorted(part) for part in removed],
        "parent": [inspect(graph, n) for graph in parents],
        "child": inspect(child, n),
        "trim_rule": "Keep only the numerically smallest out-neighbor in each parental row",
        "trimmed_parent": [inspect(graph, n) for graph in trimmed],
        "trimmed_child": inspect(trimmed_child, n),
    }
    assert [g["minimum_outdegree"] for g in result["parent"]] == [1] * 4
    assert [g["maximum_outdegree"] for g in result["parent"]] == [2] * 4
    assert result["child"]["minimum_outdegree"] == 2
    assert result["child"]["girth_bfs"] == 4
    assert result["trimmed_child"]["maximum_outdegree"] == 1
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "output": str(args.output),
        "parent_girth": [g["girth_bfs"] for g in result["parent"]],
        "child": {key: result["child"][key] for key in ("n", "m", "minimum_outdegree", "girth_bfs")},
        "trimmed_child": {key: result["trimmed_child"][key] for key in ("m", "maximum_outdegree", "girth_bfs")},
        "source_hash_verified": source["local_pdf_hash_verified"],
    }, indent=2))


if __name__ == "__main__":
    main()
