"""Exact Figure 1 transcription controls; no solver or candidate-family scan."""

from collections import deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations
import argparse
import json
from pathlib import Path
import time


PATTERNS = {
    "twisted_circle": [[1, 3], [2], [3], []],
    "in_pendant": [[1, 2], [2], [], [1]],
    "out_pendant": [[1, 2], [2, 3], [], []],
}


def partitions(n):
    """Every set partition, in restricted-growth order."""
    labels = [0] * n

    def visit(k, largest):
        if k == n:
            yield [[u for u in range(n) if labels[u] == b]
                   for b in range(largest + 1)]
            return
        for label in range(largest + 2):
            labels[k] = label
            yield from visit(k + 1, max(largest, label))

    yield from visit(1, 0)


def oriented(graph):
    n = len(graph)
    return all(
        u not in row and len(row) == len(set(row))
        and all(0 <= v < n and u not in graph[v] for v in row)
        for u, row in enumerate(graph)
    )


def pattern_record(name, graph):
    assert oriented(graph) and sum(map(len, graph)) == 4
    twin_controls = []
    for u, v in combinations(range(4), 2):
        if v in graph[u] or u in graph[v]:
            continue
        candidates = []
        for w in range(4):
            if w in (u, v):
                continue
            if (w in graph[u]) != (w in graph[v]):
                candidates.append({"vertex": w, "direction": "outgoing",
                                   "adjacency": [int(w in graph[u]), int(w in graph[v])]})
            if (u in graph[w]) != (v in graph[w]):
                candidates.append({"vertex": w, "direction": "incoming",
                                   "adjacency": [int(u in graph[w]), int(v in graph[w])]})
        assert candidates
        twin_controls.append({"nonadjacent_pair": [u, v], "distinction": candidates[0]})
    assert len(twin_controls) == 2
    partition_controls = []
    all_partitions = list(partitions(4))
    assert len(all_partitions) == 15
    for blocks in all_partitions:
        if len(blocks) in (1, 4):
            continue
        witness = None
        for left, right in permutations(blocks, 2):
            pairs = [(u, v) for u in left for v in right]
            yes = next(((u, v) for u, v in pairs if v in graph[u]), None)
            no = next(((u, v) for u, v in pairs if v not in graph[u]), None)
            if yes is not None and no is not None:
                witness = {"arc": list(yes), "nonarc": list(no)}
                break
        assert witness is not None
        partition_controls.append({"blocks": blocks, "external_nonuniformity": witness})
    assert len(partition_controls) == 13
    return {"name": name, "adjacency": graph, "arc_count": 4,
            "nonadjacent_pair_controls": twin_controls,
            "all_nontrivial_partition_controls": partition_controls}


def induced_occurrences(graph, pattern):
    result = []
    for subset in combinations(range(len(graph)), len(pattern)):
        for labels in permutations(subset):
            if all((v in pattern[u]) == (labels[v] in graph[labels[u]])
                   for u in range(len(pattern)) for v in range(len(pattern))):
                result.append({"vertices": list(subset),
                               "pattern_to_graph_labels": list(labels)})
                break
    return result


def girths(graph):
    n = len(graph)
    bfs = None
    for root in range(n):
        distance = {root: 0}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == root:
                    length = distance[u] + 1
                    bfs = length if bfs is None else min(bfs, length)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    relation = [set(row) for row in graph]
    boolean = None
    for length in range(1, n + 1):
        if any(u in row for u, row in enumerate(relation)):
            boolean = length
            break
        relation = [set().union(*(set(graph[v]) for v in row))
                    for row in relation]
    assert bfs == boolean
    return {"bfs": bfs, "boolean": boolean}


def cover_record(graph, primal, dual):
    x, y = list(map(F, primal)), list(map(F, dual))
    n = len(graph)
    assert len(x) == len(y) == n and min(x + y) >= 0
    rows = [sum(x[v] for v in row) for row in graph]
    columns = [sum(y[u] for u, row in enumerate(graph) if v in row)
               for v in range(n)]
    assert min(rows) >= 1 and max(columns) <= 1 and sum(x) == sum(y)
    labels = [u for u in range(n) if x[u] > 0]
    index = {old: new for new, old in enumerate(labels)}
    support = [[index[v] for v in graph[u] if v in index] for u in labels]
    return {"primal": list(map(str, x)), "dual": list(map(str, y)),
            "primal_row_sums": list(map(str, rows)),
            "dual_column_sums": list(map(str, columns)), "exact_tau": str(sum(x)),
            "support_original_labels": labels, "support_adjacency": support,
            "support_girth": girths(support),
            "support_induced_patterns": {
                name: induced_occurrences(support, pattern)
                for name, pattern in PATTERNS.items()
            }}


def report():
    started = time.monotonic()
    root = Path(__file__).parent
    pattern_data = [pattern_record(name, graph) for name, graph in PATTERNS.items()]
    assert all(girths(pattern) == {"bfs": None, "boolean": None}
               for pattern in PATTERNS.values())
    graph = [sorted(((u + 1) % 8, (u + 3) % 8)) for u in range(8)]
    assert oriented(graph)
    assert all(len(row) == 2 for row in graph)
    assert all(sum(v in row for row in graph) == 2 for v in range(8))
    full_girth = girths(graph)
    assert full_girth == {"bfs": 4, "boolean": 4}
    occurrences = {name: induced_occurrences(graph, pattern)
                   for name, pattern in PATTERNS.items()}
    assert any(c["pattern_to_graph_labels"] == [0, 1, 2, 3]
               for c in occurrences["twisted_circle"])
    assert not occurrences["in_pendant"] and not occurrences["out_pendant"]
    full = cover_record(graph, ["1/2"] * 8, ["1/2"] * 8)
    sparse = cover_record(graph, [1, 1, 0, 0, 1, 1, 0, 0], ["1/2"] * 8)
    assert full["exact_tau"] == sparse["exact_tau"] == "4"
    assert full["support_original_labels"] == list(range(8))
    assert sparse["support_adjacency"] == [[1], [2], [3], [0]]
    assert all(not v for v in sparse["support_induced_patterns"].values())
    return {
        "verified": True,
        "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "note_sha256": sha256(Path(__file__).with_suffix(".md").read_bytes()).hexdigest(),
        "primary_source": {
            "file": "direction_extremal_source.pdf",
            "sha256": sha256((root / "direction_extremal_source.pdf").read_bytes()).hexdigest(),
            "url": "https://arxiv.org/pdf/1107.2247v2",
            "figure": 1, "figure_printed_page": 3,
            "claim": "2.2", "theorem": "3.1", "theorem_printed_page": 7,
            "visual_transcription": True,
        },
        "patterns": pattern_data,
        "fixed_control": {
            "adjacency": graph, "order": 8, "indegree": 2, "outdegree": 2,
            "girth": full_girth, "induced_patterns": occurrences,
            "positive_optimal_cover": full, "alternative_optimal_cover": sparse,
            "counterexample": False,
        },
        "nontrivial_partitions_checked": 39,
        "nonadjacent_pairs_checked": 6,
        "solver_calls": 0, "candidate_family_scan_calls": 0,
        "scope": "Exact primary Figure 1 patterns, finite twin/module checks, and one containing control; not a counterexample or a search target.",
        "seconds": round(time.monotonic() - started, 6),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    result = report()
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": result["verified"], "seconds": result["seconds"],
                      "control_order": result["fixed_control"]["order"]}))
