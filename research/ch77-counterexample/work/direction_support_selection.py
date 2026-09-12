"""A fixed diagnostic of greedy outgoing-cover support selection.

Build one 70-vertex wrapper around the recorded 64-vertex control. Check the
wrapper, its unique optimal support, and all three first-cycle deletion
branches. No LP, target search, or parameter scan is performed.
"""

from collections import deque
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from verify import bfs_shortest_cycle, boolean_matrix_girth, validate_graph_data


HERE = Path(__file__).resolve().parent


def induced(graph, support):
    labels = sorted(support)
    index = {v: i for i, v in enumerate(labels)}
    return [[index[v] for v in graph[u] if v in index] for u in labels]


def reachable(graph, root):
    seen = {root}
    queue = deque([root])
    while queue:
        for v in graph[queue.popleft()]:
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return seen


def reverse(graph):
    result = [[] for _ in graph]
    for u, row in enumerate(graph):
        for v in row:
            result[v].append(u)
    return result


def certify(graph, primal, dual):
    n = len(graph)
    validate_graph_data({"n": n, "r": min(map(len, graph)), "adjacency": graph})
    assert all(u not in graph[v] for u, row in enumerate(graph) for v in row)
    assert len(primal) == len(dual) == n
    assert all(x >= 0 for x in primal + dual)
    assert all(sum(primal[v] for v in row) >= 1 for row in graph)
    loads = [sum(dual[u] for u, row in enumerate(graph) if v in row) for v in range(n)]
    assert all(load <= 1 for load in loads)
    mass = sum(primal)
    assert mass == sum(dual)
    cycle = bfs_shortest_cycle(graph)
    girth = len(cycle) - 1
    assert girth == boolean_matrix_girth(graph)
    assert reachable(graph, 0) == reachable(reverse(graph), 0) == set(range(n))
    return {
        "n": n,
        "r": min(map(len, graph)),
        "adjacency": graph,
        "arc_count": sum(map(len, graph)),
        "adjacency_sha256": sha256(json.dumps(graph, separators=(",", ":")).encode()).hexdigest(),
        "girth": girth,
        "cycle": cycle,
        "strong": True,
        "primal": list(map(str, primal)),
        "dual": list(map(str, dual)),
        "tau": str(mass),
        "gap": str(mass - (girth - 1)),
        "is_counterexample": mass <= girth - 1,
    }


def peel_sink(graph, support):
    support = set(support)
    layers = []
    while True:
        sinks = sorted(v for v in support if not support.intersection(graph[v]))
        if not sinks:
            return support, layers
        layers.append(sinks)
        support.difference_update(sinks)


def sink_components(graph, support):
    """Finite reachability equivalence, independent of LP support selection."""
    support = set(support)
    restricted = [[v for v in row if v in support] if u in support else []
                  for u, row in enumerate(graph)]
    backward = reverse(restricted)
    remaining = set(support)
    result = []
    while remaining:
        root = min(remaining)
        component = reachable(restricted, root) & reachable(backward, root)
        remaining.difference_update(component)
        if all(set(graph[u]) & support <= component for u in component):
            result.append(sorted(component))
    return sorted(result)


def main():
    source = HERE / "direction_extremal.json"
    core_data = json.loads(source.read_text())
    core = core_data["adjacency"]
    assert len(core) == 64
    core_result = certify(core, [Fraction(1, 21)] * 64, [Fraction(1, 21)] * 64)
    assert (core_result["girth"], core_result["tau"]) == (4, "64/21")

    # Labels 0,1,2 are a_i; 3,4,5 are d_i; labels 6,...,69 are B.
    graph = [[(i + 1) % 3, 3 + (i + 1) % 3] for i in range(3)]
    graph += [[i] for i in range(3)]
    graph += [[1] + [6 + v for v in row] for row in core]
    graph[0] += list(range(6, 70))
    graph = [sorted(row) for row in graph]
    primal = [Fraction(1)] * 3 + [Fraction(0)] * 67
    dual = [Fraction(0)] * 3 + [Fraction(1)] * 3 + [Fraction(0)] * 64
    wrapper_result = certify(graph, primal, dual)
    assert (wrapper_result["girth"], wrapper_result["tau"]) == (3, "3")
    # These three rows force every optimal primal coordinate exactly.
    assert graph[3:6] == [[0], [1], [2]]
    wrapper_result["unique_optimum"] = True
    wrapper_result["unique_optimum_reason"] = "Rows d_i force x(a_i)>=1; total cost is exactly 3."
    triangle = induced(graph, {0, 1, 2})
    greedy = certify(triangle, [Fraction(1)] * 3, [Fraction(1)] * 3)

    first_cycle = wrapper_result["cycle"][:-1]
    assert set(first_cycle) == {0, 1, 2}
    branches = []
    for removed in first_cycle:
        surviving, layers = peel_sink(graph, set(range(70)) - {removed})
        components = sink_components(graph, surviving)
        assert components == [list(range(6, 70))]
        recovered = induced(graph, components[0])
        assert recovered == core
        branches.append({
            "removed_vertex": removed,
            "peeled_sink_layers": layers,
            "surviving_order": len(surviving),
            "sink_component": components[0],
            "recovered_adjacency_sha256": core_result["adjacency_sha256"],
            "girth": 4,
            "tau": "64/21",
        })

    result = {
        "scope": "One fixed wrapper, its unique cover support, the recorded core, and three first-cycle deletion branches.",
        "verified": True,
        "source_sha256": {
            "direction_support_selection.py": sha256(Path(__file__).read_bytes()).hexdigest(),
            "direction_extremal.json": sha256(source.read_bytes()).hexdigest(),
            "verify.py": sha256((HERE / "verify.py").read_bytes()).hexdigest(),
        },
        "wrapper": wrapper_result,
        "greedy_support": greedy,
        "recovered_core": core_result,
        "cycle_deletion_branch": branches,
        "solver_calls": 0,
        "parameter_scan": False,
        "all_induced_supports_optimized": False,
        "counterexample": False,
        "conclusion": "Unique full-row cover optimization can discard a better girth-mass tradeoff; a target-girth support step recovers this planted control.",
    }
    output = HERE / "direction_support_selection.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "verified": True, "wrapper": [70, 3, "3"],
        "greedy": [3, 3, "3"], "recovered": [64, 4, "64/21"],
        "branches": len(branches), "counterexample": False,
    }))


if __name__ == "__main__":
    main()
