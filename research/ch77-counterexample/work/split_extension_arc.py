"""Exact safe missing arcs for all 63 normalized proper C78 vertex splits.

Compare a closed distance formula against independent all-pairs directed BFS.
No subsets of candidate additions are enumerated.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import time


COPIES = (0, 78)
ORDINARY = tuple(range(1, 78))
TAILS = set(range(71, 78))


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def seed(mask):
    incoming = {0: {71} | {72 + bit for bit in range(6) if mask & (1 << bit)}}
    incoming[78] = TAILS - incoming[0]
    assert incoming[0] and incoming[78]
    adjacency = [[(u + step) % 78 for step in range(1, 8)] for u in range(78)]
    adjacency.append(list(range(1, 8)))
    for u in incoming[78]:
        adjacency[u] = [78 if v == 0 else v for v in adjacency[u]]
    return [sorted(row) for row in adjacency], incoming


def bfs(adjacency):
    result = []
    for root in range(79):
        distance = [-1] * 79
        distance[root] = 0
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in adjacency[u]:
                if distance[v] < 0:
                    distance[v] = distance[u] + 1
                    queue.append(v)
        assert min(distance) >= 0
        result.append(distance)
    return result


def closed_distance(u, v, incoming):
    if u == v:
        return 0
    if u in COPIES:
        return 12 if v in COPIES else (v + 6) // 7
    if v not in COPIES:
        return ((v - u) % 78 + 6) // 7
    part = incoming[v]
    if u <= 70:
        return 1 + (min(part) - u + 6) // 7
    if u in part:
        return 1
    return 2 if u < max(part) else 12


def closed_safe_arcs(incoming):
    arcs = {(0, 78), (78, 0)}
    for copy, part in incoming.items():
        arcs.update((u, copy) for u in TAILS - part)
        arcs.update((copy, v) for v in range(8, min(part) - 63))
        arcs.update((copy, v) for v in range(max(part) + 1, 78))
    return sorted(arcs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("work/split_extension_arc_result.json"))
    args = parser.parse_args()
    started = time.monotonic()
    records = []
    for mask in range(63):
        adjacency, incoming = seed(mask)
        assert all(len(row) == len(set(row)) == 7 for row in adjacency)
        distances = bfs(adjacency)
        formula = [[closed_distance(u, v, incoming) for v in range(79)] for u in range(79)]
        assert distances == formula
        assert min(distances[v][u] + 1 for u, row in enumerate(adjacency) for v in row) == 12
        actual = sorted((u, v) for u in range(79) for v in range(79)
                        if u != v and v not in adjacency[u] and distances[v][u] >= 11)
        expected = closed_safe_arcs(incoming)
        assert actual == expected
        assert all(u in COPIES or v in COPIES for u, v in actual)
        count_formula = 21 - sum(max(part) - min(part) for part in incoming.values())
        assert len(actual) == count_formula
        assert (0, 78) in actual and (78, 0) in actual
        records.append({"mask": mask, "incoming_0": sorted(incoming[0]),
                        "incoming_78": sorted(incoming[78]),
                        "extrema": {str(c): [min(incoming[c]), max(incoming[c])] for c in COPIES},
                        "adjacency_sha256": canonical_hash(adjacency),
                        "distance_matrix_sha256": canonical_hash(distances),
                        "girth": 12, "safe_count": len(actual),
                        "safe_missing_arcs": [list(arc) for arc in actual]})
    counts = Counter(record["safe_count"] for record in records)
    assert dict(counts) == {16: 6, 15: 5, 14: 8, 13: 12, 12: 16, 11: 16}
    assert sum(record["safe_count"] for record in records) == 807
    result = {"status": "all_checks_pass", "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "partition_count": len(records), "distance_entries_checked": 63 * 79 * 79,
              "total_safe_arcs_across_seeds": 807,
              "safe_count_distribution": dict(sorted(counts.items())),
              "simultaneous_safety_counterexample": {"individually_safe_arcs": [[0, 78], [78, 0]],
                                                       "cycle_if_both_added": [0, 78, 0]},
              "records": records, "elapsed_seconds": time.monotonic() - started,
              "scope": "Every individually safe missing arc before additions, for all normalized proper incoming partitions; no compatible-subset enumeration."}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "records"}, indent=2))


if __name__ == "__main__":
    main()
