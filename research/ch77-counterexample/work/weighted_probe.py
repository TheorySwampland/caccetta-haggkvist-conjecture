"""Exact LP and integer certificates for bounded weighted blow-up examples.

Execute with the installed Sage interpreter, launched by uv:
    DOT_SAGE=/private/tmp/ch77-weighted-sage \
    PYTHONPYCACHEPREFIX=/private/tmp/ch77-weighted-pycache \
    uv --cache-dir /private/tmp/ch77-uv-cache run /usr/local/bin/sage -python \
        research/ch77-counterexample/work/weighted_probe.py \
        --output research/ch77-counterexample/work/weighted_result.json

PPL provides exact rational LP solutions. Every reported optimum is checked
again using fractions.Fraction and explicit primal/dual inequalities.
"""

from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path

from sage.all import MixedIntegerLinearProgram, version


def frac(value):
    return Fraction(str(value))


def girth(graph):
    best = len(graph) + 1
    for source in range(len(graph)):
        dist = {source: 0}
        todo = deque([source])
        while todo:
            v = todo.popleft()
            for u in graph[v]:
                if u == source:
                    best = min(best, dist[v] + 1)
                elif u not in dist:
                    dist[u] = dist[v] + 1
                    todo.append(u)
    return best


def circulant(n, degree):
    return [[(v + step) % n for step in range(1, degree + 1)] for v in range(n)]


def lp_certificate(graph, demand, lower):
    """Minimize total weights with A weights >= demand and weights >= lower."""
    n = len(graph)
    rhs = [demand - lower * len(row) for row in graph]
    primal = MixedIntegerLinearProgram(maximization=False, solver="PPL")
    x = primal.new_variable(nonnegative=True)
    primal.set_objective(sum(x[v] for v in range(n)))
    for v, row in enumerate(graph):
        primal.add_constraint(sum(x[u] for u in row) >= rhs[v])
    primal.solve()
    residual = [frac(primal.get_values(x[v])) for v in range(n)]
    weight = [value + lower for value in residual]
    dual = MixedIntegerLinearProgram(maximization=True, solver="PPL")
    y = dual.new_variable(nonnegative=True)
    dual.set_objective(sum(rhs[v] * y[v] for v in range(n)))
    for u in range(n):
        dual.add_constraint(sum(y[v] for v in range(n) if u in graph[v]) <= 1)
    dual.solve()
    dual_weight = [frac(dual.get_values(y[v])) for v in range(n)]
    assert min(weight) >= lower
    assert all(sum(weight[u] for u in row) >= demand for row in graph)
    assert min(dual_weight) >= 0
    assert all(sum(dual_weight[v] for v in range(n) if u in graph[v]) <= 1 for u in range(n))
    optimum = sum(weight)
    assert optimum == n * lower + sum(rhs[v] * dual_weight[v] for v in range(n))
    return {
        "demand": demand,
        "lower_weight": lower,
        "optimum": str(optimum),
        "primal": list(map(str, weight)),
        "dual": list(map(str, dual_weight)),
        "certificate_checked_with": "fractions.Fraction",
    }


def blow_up(graph, weight):
    offset = [0]
    for size in weight:
        assert isinstance(size, int) and size >= 1
        offset.append(offset[-1] + size)
    result = [[] for _ in range(offset[-1])]
    for v, row in enumerate(graph):
        target = [clone for u in row for clone in range(offset[u], offset[u + 1])]
        for clone in range(offset[v], offset[v + 1]):
            result[clone] = target[:]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    argument = parser.parse_args()
    example = [[1, 4], [2, 4], [0, 4], [0, 1, 2], [3]]
    example_lp = lp_certificate(example, 1, 0)
    assert example_lp["optimum"] == "8/3"
    example_lift = blow_up(example, [1, 1, 1, 3, 2])
    assert len(example_lift) == 8 and min(map(len, example_lift)) == 3
    assert girth(example_lift) == girth(example) == 3
    integer_example = min(
        (sum(w), w)
        for w in product(range(1, 8), repeat=5)
        if all(sum(w[u] for u in row) >= 7 for row in example)
    )
    assert integer_example[0] == 19
    regular = []
    for degree in range(1, 8):
        n = 11 * degree + 1
        target_n = (7 * n + degree - 1) // degree
        weight = [((i + 1) * target_n) // n - (i * target_n) // n for i in range(n)]
        graph = circulant(n, degree)
        lift = blow_up(graph, weight)
        assert sum(weight) == target_n
        assert min(weight) >= 1
        assert min(map(len, lift)) >= 7
        assert girth(graph) == girth(lift) == 12
        regular.append({
            "base_vertex_count": n,
            "base_degree": degree,
            "fractional_domination_optimum": str(Fraction(n, degree)),
            "positive_integer_weight_minimum_for_demand_7": target_n,
            "integer_weight_witness": weight,
            "lift_girth": 12,
        })
    full = circulant(78, 7)
    deleted = [[u - 1 for u in full[v] if u != 0] for v in range(1, 78)]
    maximal = [row[:] for row in deleted]
    for j in range(1, 10):
        maximal[7 * j - 1].append(7 * j + 7)
    heuristic_path = Path(__file__).with_name("heuristic_ejection_best.json")
    heuristic_bytes = heuristic_path.read_bytes()
    heuristic = json.loads(heuristic_bytes)["adjacency"]
    baseline = []
    for name, graph in (
        ("deleted78", deleted),
        ("maximal_deleted78_extension", maximal),
        ("heuristic_ejection_best", heuristic),
    ):
        assert all(v not in row and len(set(row)) == len(row) for v, row in enumerate(graph))
        assert all(v not in graph[u] for v, row in enumerate(graph) for u in row)
        baseline.append({
            "name": name,
            "vertex_count": len(graph),
            "adjacency": graph,
            "adjacency_sha256": hashlib.sha256(json.dumps(graph, separators=(",", ":")).encode()).hexdigest(),
            "girth": girth(graph),
            "fractional_domination": lp_certificate(graph, 1, 0),
            "positive_weight_demand_7_relaxation": lp_certificate(graph, 7, 1),
        })
    result = {
        "scope": "Analytic circulant family, one published five-vertex example, three fixed 77-vertex LPs",
        "sage_version": version(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "published_example": {
            "adjacency": example,
            "girth": 3,
            "fractional_domination": example_lp,
            "denominator_3_lift": {"weight": [1, 1, 1, 3, 2], "n": 8, "minimum_outdegree": 3, "girth": 3},
            "demand_7_integer_minimum": integer_example[0],
            "demand_7_integer_witness": integer_example[1],
        },
        "regular_circulant_family": regular,
        "baseline": baseline,
        "heuristic_source_file_sha256": hashlib.sha256(heuristic_bytes).hexdigest(),
        "counterexample_found": False,
    }
    serialized = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if argument.output:
        argument.output.write_text(serialized, encoding="utf-8")
    print(json.dumps({
        "published_example_fractional_optimum": example_lp["optimum"],
        "published_example_demand_7_integer_minimum": integer_example[0],
        "regular_circulant_integer_minimum": [x["positive_integer_weight_minimum_for_demand_7"] for x in regular],
        "baseline": [{
            "name": item["name"],
            "fractional_domination": item["fractional_domination"]["optimum"],
            "positive_weight_demand_7_relaxation": item["positive_weight_demand_7_relaxation"]["optimum"],
        } for item in baseline],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
