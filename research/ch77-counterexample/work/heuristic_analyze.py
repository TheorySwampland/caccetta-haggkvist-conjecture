#!/usr/bin/env python3
"""Analyze a partial ejection-search graph; this does not accept a CH77 object."""

from __future__ import annotations

import argparse
from collections import Counter, deque
import json
from pathlib import Path

from verify import canonical_adjacency_sha256, verify_file


def seed_adjacency() -> list[list[int]]:
    return [[v for step in range(1, 8) if (v := (u + step) % 78) < 77] for u in range(77)]


def refinement_compare(first: list[list[int]], second: list[list[int]]) -> dict:
    """Joint directed color refinement; a discrete match proves isomorphism.

    A mismatched color histogram proves nonisomorphism. A nondiscrete match
    alone is inconclusive, and is never reported as a proof of isomorphism.
    """
    graphs = [first, second]
    incoming = []
    for adjacency in graphs:
        rows = [[] for _ in adjacency]
        for u, targets in enumerate(adjacency):
            for v in targets:
                rows[v].append(u)
        incoming.append(rows)
    colors = [[0] * len(graph) for graph in graphs]
    rounds = 0
    while True:
        signatures = [
            [
                (colors[index][u], tuple(sorted(colors[index][v] for v in adjacency[u])),
                 tuple(sorted(colors[index][v] for v in incoming[index][u])))
                for u in range(len(adjacency))
            ]
            for index, adjacency in enumerate(graphs)
        ]
        palette = {signature: color for color, signature in enumerate(sorted(set(sum(signatures, []))))}
        updated = [[palette[signature] for signature in group] for group in signatures]
        rounds += 1
        previous_classes = len(set(sum(colors, [])))
        colors = updated
        if Counter(colors[0]) != Counter(colors[1]):
            return {"status": "proved_nonisomorphic", "rounds": rounds,
                    "reason": "directed_color_histograms_differ"}
        if len(set(sum(colors, []))) == previous_classes:
            break
    if len(set(colors[0])) == len(first):
        inverse = {color: vertex for vertex, color in enumerate(colors[1])}
        mapping = [inverse[color] for color in colors[0]]
        valid = all({mapping[v] for v in first[u]} == set(second[mapping[u]]) for u in range(len(first)))
        if not valid:
            raise AssertionError("Discrete matching refinement produced an invalid mapping.")
        return {"status": "proved_isomorphic", "rounds": rounds, "vertex_mapping_seed_to_result": mapping}
    return {"status": "inconclusive", "rounds": rounds, "color_classes": len(set(colors[0]))}


def analyze(path: Path) -> dict:
    report = verify_file(path)
    if not report["algorithms_agree"]:
        raise AssertionError("Independent cycle algorithms disagree.")
    graph = json.loads(path.read_text())["adjacency"]
    n = len(graph)
    distances = []
    for root in range(n):
        distance = [n + 1] * n
        distance[root] = 0
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if distance[v] == n + 1:
                    distance[v] = distance[u] + 1
                    queue.append(v)
        distances.append(distance)
    safe_arcs = [[u, v] for u in range(n) for v in range(n)
                 if u != v and v not in graph[u] and distances[v][u] >= 11]
    seed = seed_adjacency()
    added = [[u, v] for u in range(n) for v in graph[u] if v not in seed[u]]
    removed = [[u, v] for u in range(n) for v in seed[u] if v not in graph[u]]
    indegrees = Counter(v for row in graph for v in row)
    return {
        "input_file": str(path),
        "canonical_adjacency_sha256": canonical_adjacency_sha256(graph),
        "verification": report,
        "target_arc_count": 539,
        "missing_arc_count": 539 - sum(map(len, graph)),
        "outdegree_histogram": dict(sorted(Counter(map(len, graph)).items())),
        "indegree_histogram": dict(sorted(Counter(indegrees[u] for u in range(n)).items())),
        "deficient_vertices": [u for u in range(n) if len(graph[u]) < 7],
        "safe_missing_arc_count_for_girth_at_least_12": len(safe_arcs),
        "safe_missing_arcs_for_girth_at_least_12": safe_arcs,
        "safe_missing_arcs_with_deficient_tail": [[u, v] for u, v in safe_arcs if len(graph[u]) < 7],
        "added_arcs_from_labeled_seed": len(added),
        "removed_arcs_from_labeled_seed": len(removed),
        "seed_isomorphism_check": refinement_compare(seed, graph),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = analyze(args.graph)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output), "arcs": result["verification"]["arc_count"],
                      "girth": result["verification"]["bfs_girth"],
                      "seed_isomorphism": result["seed_isomorphism_check"]["status"]}, sort_keys=True))
