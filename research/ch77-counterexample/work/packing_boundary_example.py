"""Exact sharp outside-boundary examples; these are not CH counterexamples."""

from collections import deque
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import argparse
import json
from pathlib import Path


def exact_example(g):
    n = 2 * g - 1
    adjacency = [{(v + 1) % n, (v + 2) % n} for v in range(n)]
    shortest_cycle = n + 1
    for source in range(n):
        distance = {source: 0}
        queue = deque([source])
        while queue:
            v = queue.popleft()
            for u in adjacency[v]:
                if u == source:
                    shortest_cycle = min(shortest_cycle, distance[v] + 1)
                elif u not in distance:
                    distance[u] = distance[v] + 1
                    queue.append(u)
        assert len(distance) == n
    assert shortest_cycle == g
    for a in range(n):
        for b in range(a + 1, n):
            assert bool(adjacency[a] & adjacency[b]) == ((b - a) % n in (1, n - 1))
    maximum = None
    chosen = None
    for size in range(n, 0, -1):
        for subset in combinations(range(n), size):
            if all(adjacency[a].isdisjoint(adjacency[b]) for a, b in combinations(subset, 2)):
                maximum, chosen = size, subset
                break
        if maximum is not None:
            break
    assert maximum == g - 1
    x = [Fraction(1, 2)] * n
    y = x[:]
    assert all(sum(x[u] for u in row) == 1 for row in adjacency)
    assert all(sum(y[v] for v in range(n) if u in adjacency[v]) == 1 for u in range(n))
    tau = sum(x)
    assert tau == sum(y) == g - Fraction(1, 2)
    return {
        "girth": g, "order": n, "adjacency": [sorted(row) for row in adjacency],
        "maximum_disjoint_neighborhood_packing": maximum,
        "packing_witness": chosen,
        "fractional_primal": list(map(str, x)), "fractional_dual": list(map(str, y)),
        "tau": str(tau),
        "lies_inside_conjectured_order_bound": False,
        "is_ch_counterexample": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {
        "scope": "C_(2g−1)(1,2), girth3through7; one vertex outside proposed packing threshold",
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "example": [exact_example(g) for g in range(3, 8)],
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps([{
        "girth": e["girth"], "order": e["order"],
        "packing": e["maximum_disjoint_neighborhood_packing"], "tau": e["tau"],
    } for e in result["example"]]))


if __name__ == "__main__":
    main()
