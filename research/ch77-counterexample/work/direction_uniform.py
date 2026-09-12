"""Exact integer gate for uniform tight cores; one fixed boundary control."""

from collections import deque
from fractions import Fraction as F
from hashlib import sha256
import argparse
import json
from pathlib import Path
import time


def girths(graph):
    n = len(graph)
    bfs = None
    for source in range(n):
        distance = {source: 0}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == source:
                    length = distance[u] + 1
                    bfs = length if bfs is None else min(bfs, length)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    reach = [set(row) for row in graph]
    boolean = None
    for length in range(1, n + 1):
        if any(u in row for u, row in enumerate(reach)):
            boolean = length
            break
        reach = [set().union(*(set(graph[v]) for v in row)) for row in reach]
    assert bfs == boolean
    return {"bfs": bfs, "boolean": boolean}


def report():
    started = time.monotonic()
    pairs = [(k, r) for k in range(4, 11) for r in range(1, k)]
    assert len(pairs) == 42
    gap = [(k, r) for k, r in pairs if 3 < F(k, r) < F(10, 3)]
    assert gap == []
    records = []
    for k, r in pairs:
        if 2 * r > k - 1 or F(k, r) >= F(10, 3):
            continue
        assert k <= 3 * r and r <= 4
        internal = 3 * r - k + 1
        if r <= 3:
            assert internal >= 1
            reason = "positive_outdegree_on_at_most_three_vertices"
        else:
            assert r == 4 and internal >= 3
            assert r * internal > r * (r - 1) // 2
            reason = "too_many_arcs_in_oriented_four_vertex_neighborhood"
        records.append({"order": k, "degree": r, "uniform_tau": str(F(k, r)),
                        "outneighborhood_order": r,
                        "forced_internal_minimum_outdegree": internal,
                        "rejection": reason})
    assert [(row["order"], row["degree"]) for row in records] == [
        (5, 2), (6, 2), (7, 3), (8, 3), (9, 3), (9, 4), (10, 4)
    ]
    graph = [sorted((u + step) % 10 for step in (1, 2, 3)) for u in range(10)]
    assert all(u not in row and len(row) == len(set(row)) == 3
               for u, row in enumerate(graph))
    assert all(u not in graph[v] for u, row in enumerate(graph) for v in row)
    assert all(sum(v in row for row in graph) == 3 for v in range(10))
    x = [F(1, 3)] * 10
    assert all(sum(x[v] for v in row) == 1 for row in graph)
    assert all(sum(x[u] for u, row in enumerate(graph) if v in row) == 1
               for v in range(10))
    assert sum(x) == F(10, 3)
    checked_girth = girths(graph)
    assert checked_girth == {"bfs": 4, "boolean": 4}
    cycle = [0, 1, 4, 7, 0]
    assert all(v in graph[u] for u, v in zip(cycle, cycle[1:]))
    root = Path(__file__).parent
    return {
        "verified": True,
        "scope": "Uniform positive tight cores of order at most ten and girth at least four cannot have tau below 10/3.",
        "complete_integer_pairs_checked": len(pairs),
        "pairs_strictly_between_three_and_ten_thirds": gap,
        "oriented_density_and_threshold_survivors": records,
        "fixed_boundary_control": {
            "adjacency": graph, "order": 10, "indegree": 3, "outdegree": 3,
            "primal": list(map(str, x)), "dual": list(map(str, x)),
            "exact_tau": "10/3", "girth": checked_girth, "cycle": cycle,
            "strict_threshold_met": False,
        },
        "external_theorems_used_in_proof": [],
        "primary_context": [
            {"url": "https://www.sciencedirect.com/science/article/pii/0095895687900098",
             "title": "A note on minimal directed graphs with given girth",
             "doi": "10.1016/0095-8956(87)90009-8",
             "verified_scope": "Publisher abstract states the CH case r=3."},
            {"url": "https://www.sciencedirect.com/science/article/pii/0012365X87901221",
             "title": "A note on short cycles in digraphs",
             "doi": "10.1016/0012-365X(87)90122-1",
             "verified_scope": "Publisher abstract states the CH cases r=4 and r=5."},
        ],
        "source_inspection": "Indexed primary publisher abstracts; direct full-text retrieval failed. The proof does not use these theorems.",
        "source_sha256": {
            name: sha256((root / name).read_bytes()).hexdigest()
            for name in ("direction_uniform.py", "direction_uniform.md", "direction_core.md")
        },
        "solver_calls": 0, "target_graph_search_calls": 0,
        "fixed_control_graph_count": 1,
        "seconds": round(time.monotonic() - started, 6),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    result = report()
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": result["verified"],
                      "integer_survivors_excluded": len(result["oriented_density_and_threshold_survivors"]),
                      "seconds": result["seconds"]}))
