"""Exact rational specification of the free graph/cover MILP.

The target has ten labeled vertices, all adjacency choices free, girth at
least four, and equality-normalized continuous covering weights. This module
does not invoke a solver. Zero weights represent supported bases of any
smaller order through zero-source padding.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
import hashlib
import json
import math
from pathlib import Path
import time


HERE = Path(__file__).resolve().parent


def build_model(order=10, budget=Fraction(4), *, fixed_graph=None):
    if type(order) is not int or order < 4 or Fraction(budget) <= 0:
        raise ValueError("require order>=4 and positive rational budget")
    variables, edges, weights, products, rows = [], {}, {}, {}, []

    def variable(name, kind="continuous"):
        index = len(variables)
        variables.append({"name": name, "kind": kind, "lower": "0", "upper": "1"})
        return index

    def constraint(kind, terms, lower=None, upper=None):
        rows.append({"kind": kind, "terms": [[i, c] for i, c in terms],
                     "lower": None if lower is None else str(Fraction(lower)),
                     "upper": None if upper is None else str(Fraction(upper))})

    for u in range(order):
        for v in range(order):
            if u != v:
                edges[u, v] = variable(f"E_{u}_{v}", "binary")
    for v in range(order):
        weights[v] = variable(f"x_{v}")
    for pair in edges:
        u, v = pair
        products[pair] = variable(f"z_{u}_{v}")
        z, e, x = products[pair], edges[pair], weights[v]
        constraint("product_below_weight", [(z, 1), (x, -1)], upper=0)
        constraint("product_below_edge", [(z, 1), (e, -1)], upper=0)
        constraint("product_lower", [(z, 1), (e, -1), (x, -1)], lower=-1)
    for u in range(order):
        constraint("weighted_row_equality", [(products[u, v], 1) for v in range(order) if u != v], lower=1, upper=1)
    for u, v in combinations(range(order), 2):
        constraint("digon", [(edges[u, v], 1), (edges[v, u], 1)], upper=1)
    for u, v, w in combinations(range(order), 3):
        for cycle in ((u, v, w), (u, w, v)):
            constraint("triangle", [(edges[cycle[i], cycle[(i + 1) % 3]], 1) for i in range(3)], upper=2)
    constraint("total_weight_budget", [(weights[v], 1) for v in range(order)], upper=budget)
    if fixed_graph is not None:
        if len(fixed_graph) != order:
            raise ValueError("wrong fixed graph order")
        for u, row in enumerate(fixed_graph):
            if len(row) != len(set(row)) or any(type(v) is not int or not 0 <= v < order or v == u for v in row):
                raise ValueError("invalid fixed graph")
        for (u, v), index in edges.items():
            value = str(int(v in fixed_graph[u]))
            variables[index]["lower"] = variables[index]["upper"] = value
    return {
        "order": order, "girth_required": 4, "budget": str(Fraction(budget)),
        "row_normalization": "equality_optimizer_preserving_over_free_graphs_and_supports",
        "fixed_control_graph": fixed_graph,
        "all_adjacency_choices_free": fixed_graph is None,
        "variables": variables, "constraints": rows,
        "edges": [[u, v, index] for (u, v), index in edges.items()],
        "weights": [weights[v] for v in range(order)],
        "products": [[u, v, index] for (u, v), index in products.items()],
        "objective": [[weights[v], 1] for v in range(order)],
    }


def model_bytes(model):
    return (json.dumps(model, indent=2, sort_keys=True) + "\n").encode()


def assignment(model, graph, weights):
    values = [Fraction(0)] * len(model["variables"])
    for u, v, index in model["edges"]:
        values[index] = Fraction(v in graph[u])
    for v, index in enumerate(model["weights"]):
        values[index] = Fraction(weights[v])
    for u, v, index in model["products"]:
        values[index] = Fraction(weights[v]) if v in graph[u] else Fraction(0)
    return values


def exact_feasible(model, values):
    if len(values) != len(model["variables"]):
        return False
    for value, variable in zip(values, model["variables"]):
        if not Fraction(variable["lower"]) <= value <= Fraction(variable["upper"]):
            return False
        if variable["kind"] == "binary" and value not in (0, 1):
            return False
    for row in model["constraints"]:
        value = sum(values[i] * c for i, c in row["terms"])
        if row["lower"] is not None and value < Fraction(row["lower"]):
            return False
        if row["upper"] is not None and value > Fraction(row["upper"]):
            return False
    return True


def decode_adjacency(model, raw_values):
    if len(raw_values) != len(model["variables"]) or any(not math.isfinite(float(v)) for v in raw_values):
        raise ValueError("incomplete or nonfinite solver assignment")
    graph = [[] for _ in range(model["order"])]
    for u, v, index in model["edges"]:
        value = float(raw_values[index])
        if min(abs(value), abs(value - 1)) > 1e-6:
            raise ValueError("nonintegral adjacency in incumbent")
        if value > 0.5:
            graph[u].append(v)
    if model["fixed_control_graph"] is not None and graph != [sorted(row) for row in model["fixed_control_graph"]]:
        raise ValueError("incumbent violates fixed control adjacency")
    return graph


def control(name):
    if name == "circulant10":
        graph = [[(u + s) % 10 for s in (1, 2, 3)] for u in range(10)]
        return graph, [Fraction(1, 3)] * 10, [Fraction(1, 3)] * 10, Fraction(10, 3)
    if name == "nonuniform10":
        graph = [[1], [2], [3, 4, 5, 6], [0, 4], [0, 5], [0, 6], [0, 3], [1], [1], [1]]
        primal = list(map(Fraction, ("3/4", "1", "1", "1/4", "1/4", "1/4", "1/4", "0", "0", "0")))
        dual = list(map(Fraction, ("1", "1", "3/4", "1/4", "1/4", "1/4", "1/4", "0", "0", "0")))
        return graph, primal, dual, Fraction(4)
    raise ValueError("unknown control")


def diagnostic():
    from verify import boolean_matrix_girth, bfs_shortest_cycle, verify_graph_data
    start = time.monotonic()
    # Direct, exhaustive full-model evaluation using integer-scaled coefficients.
    small = build_model(4, 4)
    rows = [(row["terms"], None if row["lower"] is None else 2 * Fraction(row["lower"]),
             None if row["upper"] is None else 2 * Fraction(row["upper"])) for row in small["constraints"]]
    checked = accepted = 0
    pairs = list(combinations(range(4), 2))
    for orientations in product(range(3), repeat=6):
        graph = [[] for _ in range(4)]
        for (u, v), direction in zip(pairs, orientations):
            if direction == 1:
                graph[u].append(v)
            elif direction == 2:
                graph[v].append(u)
        cycle = bfs_shortest_cycle(graph)
        girth = None if cycle is None else len(cycle) - 1
        assert girth == boolean_matrix_girth(graph)
        for weights2 in product(range(3), repeat=4):
            values = [0] * len(small["variables"])
            for u, v, i in small["edges"]:
                values[i] = 2 * int(v in graph[u])
            for v, i in enumerate(small["weights"]):
                values[i] = weights2[v]
            for u, v, i in small["products"]:
                values[i] = weights2[v] if v in graph[u] else 0
            actual = all((lower is None or sum(values[i] * c for i, c in terms) >= lower)
                         and (upper is None or sum(values[i] * c for i, c in terms) <= upper)
                         for terms, lower, upper in rows)
            expected = (girth is None or girth >= 4) and all(sum(weights2[v] for v in row) == 2 for row in graph)
            assert actual == expected
            checked += 1
            accepted += actual
    product_checks = 0
    for e, x, z in product((Fraction(0), Fraction(1)), (Fraction(0), Fraction(1, 2), Fraction(1)), (Fraction(0), Fraction(1, 2), Fraction(1))):
        assert (z <= e and z <= x and z >= e + x - 1) == (z == e * x)
        product_checks += 1
    controls = {}
    for name in ("circulant10", "nonuniform10"):
        graph, primal, dual, budget = control(name)
        model = build_model(10, budget, fixed_graph=graph)
        assert exact_feasible(model, assignment(model, graph, primal))
        assert all(sum(primal[v] for v in row) == 1 for row in graph)
        assert all(sum(dual[u] for u in range(10) if v in graph[u]) <= 1 for v in range(10))
        assert sum(primal) == sum(dual)
        checked_graph = verify_graph_data({"n": 10, "r": 1, "adjacency": graph})
        assert checked_graph["algorithms_agree"] and checked_graph["bfs_girth"] == 4
        controls[name] = {"adjacency": graph, "primal": list(map(str, primal)), "dual": list(map(str, dual)),
                          "tau": str(sum(primal)), "budget": str(budget), "graph_verification": checked_graph,
                          "model_sha256": hashlib.sha256(model_bytes(model)).hexdigest()}
    target = build_model()
    return {"verified": True, "solver_calls": 0, "full_model_assignments_checked": checked,
            "full_model_assignments_accepted": accepted, "product_cases_checked": product_checks,
            "controls": controls, "target_model_variables": len(target["variables"]),
            "target_model_constraints": len(target["constraints"]),
            "target_model_sha256": hashlib.sha256(model_bytes(target)).hexdigest(),
            "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in ("direction_separation.py", "verify.py")},
            "diagnostic_seconds": round(time.monotonic() - start, 6)}


if __name__ == "__main__":
    result = diagnostic()
    (HERE / "direction_separation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("verified", "full_model_assignments_checked", "full_model_assignments_accepted", "target_model_variables", "target_model_constraints", "diagnostic_seconds")}))
