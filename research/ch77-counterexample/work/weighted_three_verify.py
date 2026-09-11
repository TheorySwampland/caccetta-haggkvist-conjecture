"""Independently reconstruct and check the fixed-girth-12 attachment certificate.

Run from the unit directory with README cache exports:
    uv run work/weighted_three_verify.py work/weighted_three_result.json

Uses set combinations and explicit modular inequalities, not the generator's
window-rotation, Floyd-Warshall, or vertex-cover routines.
"""

from collections import deque
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys


OUTSIDE_GRAPH = {
    "empty": [],
    "one_arc": [[0, 1]],
    "out_star": [[0, 1], [0, 2]],
    "in_star": [[0, 2], [1, 2]],
    "chain": [[0, 1], [1, 2]],
    "transitive": [[0, 1], [0, 2], [1, 2]],
}


def mask(vertex):
    return sum(1 << v for v in vertex)


def decode(value, n):
    assert type(value) is int and 0 <= value < 1 << n
    return {v for v in range(n) if value & (1 << v)}


def reach(graph, start):
    distance = {start: 0}
    todo = deque([start])
    while todo:
        v = todo.popleft()
        for u in graph[v]:
            if u not in distance:
                distance[u] = distance[v] + 1
                todo.append(u)
    return distance


def interface_candidates(g, span, allow_empty, normalize):
    answer = []
    for size in range(1, span + 1):
        for values in combinations(range(g), size):
            if normalize:
                good = values[0] == 0 and values[-1] < span
            else:
                good = any(all((v - start) % g < span for v in values) for start in values)
            if good:
                answer.append(frozenset(values))
    if allow_empty:
        answer.append(frozenset())
    return answer


def boolean_girth(row, g):
    n = len(row)
    adjacency = [mask(target) for target in row]
    power = adjacency[:]
    for length in range(1, g + 1):
        diagonal = any(value & (1 << v) for v, value in enumerate(power))
        assert diagonal == (length == g)
        following = []
        for value in power:
            result = 0
            for v in range(n):
                if value & (1 << v):
                    result |= adjacency[v]
            following.append(result)
        power = following


def main():
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name("weighted_three_result.json")
    stored = json.loads(path.read_text())
    assert stored["cycle_length"] == 12 and stored["outside_vertex_count"] == 3
    assert sha256(path.with_name("weighted_three.py").read_bytes()).hexdigest() == stored["script_sha256"]
    g, n = 12, 15
    assert len(stored["dag"]) == len(OUTSIDE_GRAPH)
    assert {record["name"] for record in stored["dag"]} == set(OUTSIDE_GRAPH)
    summary = []
    for record in stored["dag"]:
        edges = OUTSIDE_GRAPH[record["name"]]
        assert edges == record["outside_arc"]
        outside = [{v for u, v in edges if u == z} for z in range(3)]
        sources = {z for z in range(3) if not any(z == v for _, v in edges)}
        sinks = {z for z in range(3) if not outside[z]}
        distance = [reach(outside, z) for z in range(3)]
        span = [min(distance[z][w] + 2 for w in sinks if w in distance[z]) for z in range(3)]
        assert span == record["window_length"]
        candidate = [
            interface_candidates(g, span[z], allow_empty=z not in sources, normalize=z == 0)
            for z in range(3)
        ]
        assert list(map(len, candidate)) == record["candidate_count"]
        expected = {}
        family_count = 0
        for incoming in product(*candidate):
            family_count += 1
            outgoing = []
            for w in range(3):
                outgoing.append({
                    j for j in range(g)
                    if all(
                        1 <= (j - i) % g <= distance[z][w] + 2
                        for z in range(3) if w in distance[z]
                        for i in incoming[z]
                    )
                })
            if any(not outgoing[w] for w in sinks):
                continue
            key = tuple(map(mask, incoming))
            assert key not in expected
            expected[key] = tuple(map(mask, outgoing))
        assert family_count == record["count"]["entry_family"]
        actual = {}
        digest = sha256()
        for entry, exits, removed in record["packing_certificate"]:
            key = tuple(entry)
            assert key not in actual
            actual[key] = tuple(exits)
            assert len(entry) == len(exits) == 3
            row = [{(v + 1) % g} for v in range(g)] + [decode(value, g) for value in exits]
            for z, value in enumerate(entry):
                for i in decode(value, g):
                    row[i].add(g + z)
            for z, w in edges:
                row[g + z].add(g + w)
            removed_vertex = decode(removed, n)
            assert len(removed_vertex) <= 3
            selected = set(range(n)) - removed_vertex
            assert len(selected) >= 12
            for target in range(n):
                assert sum(target in row[v] for v in selected) <= 1
            assert len(reach(row, 0)) == n
            reverse = [{v for v in range(n) if u in row[v]} for u in range(n)]
            assert len(reach(reverse, 0)) == n
            boolean_girth(row, g)
            digest.update(json.dumps([entry, exits, removed], separators=(",", ":")).encode())
            digest.update(b"\n")
        assert actual == expected
        assert digest.hexdigest() == record["packing_certificate_sha256"]
        assert not record["packing_defect"]
        assert len(actual) == record["count"]["packing_certificate"] == record["count"]["maximal_graph"]
        summary.append({"name": record["name"], "entry_family": family_count, "certificate": len(actual)})
    print(json.dumps({
        "status": "pass",
        "scope": "Complete fixed cycle length12, three outsiders; explicit integral dual packings",
        "entry_family_total": sum(item["entry_family"] for item in summary),
        "certificate_total": sum(item["certificate"] for item in summary),
        "dag": summary,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
