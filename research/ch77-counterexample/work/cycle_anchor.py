#!/usr/bin/env python3
"""Finite audit of cycle attachment classification and excursion reduction.

This checks a local 12-cycle attachment table and a smaller exhaustive model;
it does not enumerate or exclude general CH77 digraphs.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import sys

from verify import bfs_shortest_cycle


def members(mask: int, size: int) -> list[int]:
    return [vertex for vertex in range(size) if mask & (1 << vertex)]


def attachment_patterns(girth: int, maximum_outdegree: int | None = None) -> list[tuple[int, int]]:
    """Enumerate all pairs of cycle in/out masks satisfying local return bounds."""
    result = []
    full = (1 << girth) - 1
    for incoming in range(full + 1):
        allowed = full
        for source in members(incoming, girth):
            allowed &= (1 << ((source + 1) % girth)) | (1 << ((source + 2) % girth))
        outgoing = allowed
        while True:
            if maximum_outdegree is None or outgoing.bit_count() <= maximum_outdegree:
                result.append((incoming, outgoing))
            if outgoing == 0:
                break
            outgoing = (outgoing - 1) & allowed
    return result


def graph_from_patterns(girth: int, patterns: tuple[tuple[int, int], ...], internal_mask: int = 0) -> list[list[int]]:
    size = girth + len(patterns)
    graph = [[(vertex + 1) % girth] if vertex < girth else [] for vertex in range(size)]
    for index, (incoming, outgoing) in enumerate(patterns):
        vertex = girth + index
        for source in members(incoming, girth):
            graph[source].append(vertex)
        graph[vertex].extend(members(outgoing, girth))
    bit = 0
    for source in range(len(patterns)):
        for target in range(len(patterns)):
            if source == target:
                continue
            if internal_mask & (1 << bit):
                graph[girth + source].append(girth + target)
            bit += 1
    return graph


def excursion_condition(graph: list[list[int]], girth: int) -> bool:
    """Independent distance formulation on the induced external digraph."""
    size = len(graph)
    external = [vertex for vertex in range(girth, size)]
    outside_graph = [[target - girth for target in graph[source] if target >= girth] for source in external]
    cycle = bfs_shortest_cycle(outside_graph)
    if cycle is not None and len(cycle) - 1 < girth:
        return False
    for source in external:
        distance = {source: 0}
        queue = deque([source])
        while queue:
            vertex = queue.popleft()
            for target in graph[vertex]:
                if target >= girth and target not in distance:
                    distance[target] = distance[vertex] + 1
                    queue.append(target)
        for cycle_source in range(girth):
            if source not in graph[cycle_source]:
                continue
            for target, length in distance.items():
                for cycle_target in graph[target]:
                    if cycle_target < girth and length + 2 + (cycle_source - cycle_target) % girth < girth:
                        return False
    return True


def audit() -> dict:
    patterns = attachment_patterns(12, maximum_outdegree=7)
    mixed = {(incoming, outgoing) for incoming, outgoing in patterns if incoming and outgoing}
    expected = set()
    classified = []
    for anchor in range(12):
        first, second, third = (1 << ((anchor + offset) % 12) for offset in range(3))
        for name, incoming, outgoing in [
            ("one_to_next", first, second),
            ("one_to_second", first, third),
            ("one_to_two", first, second | third),
            ("two_to_one", first | second, third),
        ]:
            expected.add((incoming, outgoing))
            classified.append({"type": name, "anchor": anchor,
                               "incoming_cycle_position": members(incoming, 12),
                               "outgoing_cycle_position": members(outgoing, 12)})
    assert len(patterns) == 7445 and mixed == expected and len(mixed) == 48
    for pattern in patterns:
        cycle = bfs_shortest_cycle(graph_from_patterns(12, (pattern,)))
        assert cycle is not None and len(cycle) - 1 == 12
    counts = Counter("mixed" if incoming and outgoing else "receive_only" if incoming else "send_only" if outgoing else "neither"
                     for incoming, outgoing in patterns)

    small_girth = 5
    small_patterns = attachment_patterns(small_girth)
    checked = 0
    accepted = 0
    for first in small_patterns:
        for second in small_patterns:
            for internal_mask in range(4):
                graph = graph_from_patterns(small_girth, (first, second), internal_mask)
                cycle = bfs_shortest_cycle(graph)
                global_condition = cycle is not None and len(cycle) - 1 >= small_girth
                reduced_condition = excursion_condition(graph, small_girth)
                assert global_condition == reduced_condition
                checked += 1
                accepted += global_condition
    return {
        "schema_version": 1,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "python_version": sys.version.split()[0],
        "local_cycle_length": 12,
        "external_maximum_outdegree": 7,
        "local_attachment_count": len(patterns),
        "local_attachment_type_count": dict(sorted(counts.items())),
        "local_attachment_bfs_check_count": len(patterns),
        "mixed_attachment_count": len(mixed),
        "mixed_attachment_pattern": classified,
        "smaller_exhaustive_model": {
            "cycle_length": small_girth,
            "external_vertex_count": 2,
            "local_attachment_count_per_external_vertex": len(small_patterns),
            "internal_graph_count": 4,
            "graph_count": checked,
            "girth_condition_pass_count": accepted,
            "equivalence_disagreement_count": 0,
            "scope": "All fixed chordless 5-cycle plus 2 external-vertex graphs satisfying the one-vertex attachment condition; no degree constraints.",
        },
        "scope": "Local classification and smaller finite audit; not a CH77 enumeration or exclusion.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit()
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output), "local_patterns": result["local_attachment_count"],
                      "smaller_graphs": result["smaller_exhaustive_model"]["graph_count"],
                      "disagreements": result["smaller_exhaustive_model"]["equivalence_disagreement_count"]}, sort_keys=True))
