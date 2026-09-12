"""Check exactly two frozen phase products and their four full components.

Run with: uv run --no-project python research/ch77-counterexample/work/direction_phase_product_check.py
Only the adjacent JSON result is written. No solver or third-party package is used.
"""

from collections import deque
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path


F = Fraction
HERE = Path(__file__).resolve().parent
POINTS = tuple(range(5))
PAIRS = tuple(combinations(POINTS, 2))
ORDER = 15


def reverse(graph):
    result = [[] for _ in graph]
    for tail, row in enumerate(graph):
        for head in row:
            result[head].append(tail)
    return result


def incidence_factor():
    graph = [[] for _ in range(ORDER)]
    for point in POINTS:
        for index, pair in enumerate(PAIRS, 5):
            tail, head = (point, index) if point in pair else (index, point)
            graph[tail].append(head)
    return graph


def product(left, right):
    return [
        [head_left * ORDER + head_right for head_left in left[u] for head_right in right[v]]
        for u in range(ORDER)
        for v in range(ORDER)
    ]


def reachable(graph, start):
    seen = {start}
    queue = deque([start])
    while queue:
        for head in graph[queue.popleft()]:
            if head not in seen:
                seen.add(head)
                queue.append(head)
    return seen


def girth(graph, support):
    best = len(support) + 1
    witness = None
    for start in sorted(support):
        distance = {start: 0}
        parent = {}
        queue = deque([start])
        while queue:
            tail = queue.popleft()
            for head in graph[tail]:
                assert head in support
                if head == start and distance[tail] + 1 < best:
                    best = distance[tail] + 1
                    vertex = tail
                    path = [vertex]
                    while vertex != start:
                        vertex = parent[vertex]
                        path.append(vertex)
                    witness = list(reversed(path))
                if head not in distance:
                    distance[head] = distance[tail] + 1
                    parent[head] = tail
                    queue.append(head)
    assert witness is not None
    assert len(witness) == best == len(set(witness))
    assert all(witness[(i + 1) % best] in graph[tail] for i, tail in enumerate(witness))
    return best, witness


def certificate(graph, primal, dual):
    transpose = reverse(graph)
    assert all(sum((primal[head] for head in row), F(0)) == 1 for row in graph)
    assert all(sum((dual[tail] for tail in row), F(0)) == 1 for row in transpose)
    assert all(weight > 0 for weight in primal + dual)
    assert sum(primal, F(0)) == sum(dual, F(0))


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def summarize_weight(values):
    counts = {}
    for value in values:
        key = str(value)
        counts[key] = counts.get(key, 0) + 1
    return counts


def main():
    factor = incidence_factor()
    opposite = reverse(factor)
    primal_a = [F(1, 3)] * 5 + [F(1, 4)] * 10
    dual_a = [F(1, 2)] * 5 + [F(1, 6)] * 10
    primal_b = [F(1, 2)] * 5 + [F(1, 6)] * 10
    dual_b = [F(1, 3)] * 5 + [F(1, 4)] * 10
    certificate(factor, primal_a, dual_a)
    certificate(opposite, primal_b, dual_b)

    # The only two product models in this check.
    frozen = [
        ("candidate_A_tensor_A_opposite", opposite, primal_b, dual_b,
         [(125, 1200, F(25, 3)), (100, 1300, F(325, 36))]),
        ("control_A_tensor_A", factor, primal_a, dual_a,
         [(125, 1300, F(325, 36)), (100, 1200, F(25, 3))]),
    ]
    result = {
        "scope": "Exactly the frozen D(5,2) reversal pair: two full tensor products and their four full SCCs. No parameter or induced-support search.",
        "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "factor_vertex_label": {
            "point": "0 through 4",
            "pair": {str(i): list(pair) for i, pair in enumerate(PAIRS, 5)},
        },
        "product_vertex_label": "15*u + v; witnesses give [u,v] pairs",
        "factor_tau": "25/6",
        "method": {
            "cover": "Exact rational positive primal and dual certificates; every row and column equality checked.",
            "component": "Forward and reverse reachability equal each prescribed phase set; the two sets partition all vertices.",
            "girth": "Breadth-first distance search from every vertex, followed by a separately checked cycle witness.",
        },
        "graph": [],
    }
    for name, second, primal_second, dual_second, expected in frozen:
        graph = product(factor, second)
        transpose = reverse(graph)
        assert len(graph) == 225
        assert sum(map(len, graph)) == 2500
        assert all(len(row) == len(set(row)) and tail not in row for tail, row in enumerate(graph))
        assert all(tail not in graph[head] for tail, row in enumerate(graph) for head in row)
        record = {
            "name": name,
            "order": len(graph),
            "arc_count": sum(map(len, graph)),
            "adjacency_sha256": digest(graph),
            "component": [],
        }
        partition = []
        total_mass = F(0)
        for offset, (expected_order, expected_arcs, expected_mass) in enumerate(expected):
            support = {
                u * ORDER + v
                for u in range(ORDER)
                for v in range(ORDER)
                if ((u < 5) != (v < 5)) == bool(offset)
            }
            partition.append(support)
            start = min(support)
            assert reachable(graph, start) == reachable(transpose, start) == support
            primal = {z: primal_a[z // ORDER] * primal_second[z % ORDER] for z in support}
            dual = {z: dual_a[z // ORDER] * dual_second[z % ORDER] for z in support}
            assert all(sum((primal[v] for v in graph[u]), F(0)) == 1 for u in support)
            assert all(sum((dual[u] for u in transpose[v]), F(0)) == 1 for v in support)
            assert all(weight > 0 for weight in list(primal.values()) + list(dual.values()))
            mass = sum(primal.values(), F(0))
            assert mass == sum(dual.values(), F(0)) == expected_mass
            arc_count = sum(len(graph[u]) for u in support)
            assert len(support) == expected_order and arc_count == expected_arcs
            actual_girth, witness = girth(graph, support)
            assert actual_girth == 4
            total_mass += mass
            record["component"].append({
                "phase_offset": offset,
                "phase_set": "UU union VV" if offset == 0 else "UV union VU",
                "order": len(support),
                "arc_count": arc_count,
                "tau": str(mass),
                "girth": actual_girth,
                "gap_tau_minus_girth_minus_one": str(mass - (actual_girth - 1)),
                "primal_support_size": len(primal),
                "dual_support_size": len(dual),
                "primal_weight_count": summarize_weight(primal.values()),
                "dual_weight_count": summarize_weight(dual.values()),
                "girth_witness": [[z // ORDER, z % ORDER] for z in witness],
            })
        assert not partition[0] & partition[1]
        assert partition[0] | partition[1] == set(range(225))
        assert total_mass == F(625, 36)
        record["whole_tau"] = str(total_mass)
        record["minimum_component_tau"] = str(min(F(c["tau"]) for c in record["component"]))
        result["graph"].append(record)
    result["conclusion"] = {
        "same_aligned_component_mass_saving": "25/36",
        "same_aligned_component_relative_saving": "1/13",
        "optimized_control_mass_saving": "0",
        "all_component_girth": 4,
        "minimum_component_tau": "25/3",
        "counterexample_found": False,
        "support_scope": "The displayed full-positive certificates are witnesses, not uniqueness assertions. Arbitrary correlated induced supports were not enumerated or excluded.",
    }
    target = HERE / "direction_phase_product_check.json"
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"result": str(target), "graphs": 2, "components": 4, "verified": True}))


if __name__ == "__main__":
    main()
