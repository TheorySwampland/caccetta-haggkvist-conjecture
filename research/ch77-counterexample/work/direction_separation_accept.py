"""Exact fixed-graph certification for joint continuous-cover incumbents.

Run inside Sage. Numerical weights and global MILP bounds are never used as
mathematical certificates. This module makes no graph-search solver call.
"""

from __future__ import annotations

from fractions import Fraction as F
import json
import math
from pathlib import Path

from direction_separation import assignment, decode_adjacency, exact_feasible
from verify import verify_graph_data, canonical_adjacency_sha256
from verify_weighted import verify_weighted_data, write_verified_graph


def cover_certificate(graph):
    """Exact primal/dual LP; empty incoming columns impose no dual condition."""
    from sage.all import MixedIntegerLinearProgram
    n = len(graph)
    primal = MixedIntegerLinearProgram(maximization=False, solver="PPL")
    x = primal.new_variable(nonnegative=True)
    primal.set_objective(sum(x[v] for v in range(n)))
    for row in graph:
        if not row:
            raise ValueError("empty row has no covering solution")
        primal.add_constraint(sum(x[v] for v in row), min=1)
    primal.solve()
    weights = [F(str(primal.get_values(x[v]))) for v in range(n)]
    dual = MixedIntegerLinearProgram(maximization=True, solver="PPL")
    y = dual.new_variable(nonnegative=True)
    dual.set_objective(sum(y[u] for u in range(n)))
    for v in range(n):
        incoming = [u for u in range(n) if v in graph[u]]
        if incoming:
            dual.add_constraint(sum(y[u] for u in incoming), max=1)
    dual.solve()
    certificate = [F(str(dual.get_values(y[u]))) for u in range(n)]
    if (min(weights) < 0 or min(certificate) < 0
            or any(sum(weights[v] for v in row) < 1 for row in graph)
            or any(sum(certificate[u] for u in range(n) if v in graph[u]) > 1 for v in range(n))
            or sum(weights) != sum(certificate)):
        raise ValueError("rational primal/dual covering certificate failed")
    return {"optimum": str(sum(weights)), "primal": list(map(str, weights)),
            "dual": list(map(str, certificate)), "checked_with": "fractions.Fraction"}


def require_graph(graph):
    report = verify_graph_data({"n": len(graph), "r": 1, "adjacency": graph})
    if not report["valid_graph"] or not report["algorithms_agree"] or not report["positive_degree_cycle_exists"] or report["bfs_girth"] < 4:
        raise ValueError("independent graph algorithms reject the girth-four graph")
    return report


def equality_certificate(model, graph):
    from sage.all import MixedIntegerLinearProgram
    p = MixedIntegerLinearProgram(maximization=False, solver="PPL")
    x = p.new_variable(nonnegative=True)
    total = sum(x[v] for v in range(len(graph)))
    for v in range(len(graph)):
        p.add_constraint(x[v], max=1)
    for row in graph:
        p.add_constraint(sum(x[v] for v in row), min=1, max=1)
    p.add_constraint(total, max=F(model["budget"]))
    p.set_objective(total)
    p.solve()
    weights = [F(str(p.get_values(x[v]))) for v in range(len(graph))]
    if not exact_feasible(model, assignment(model, graph, weights)):
        raise ValueError("exact equality solution violates the recorded model")
    return {"weights": list(map(str, weights)), "total": str(sum(weights)), "full_rational_model_checked": True}


def circulant10_map(graph):
    if len(graph) != 10 or any(len(row) != 3 for row in graph):
        return None
    rows = list(map(set, graph))
    near = [[v for v in range(10) if v != u and len(rows[u] & rows[v]) == 2] for u in range(10)]
    if any(len(row) != 2 for row in near):
        return None
    for second in near[0]:
        order = [0, second]
        for _ in range(8):
            choices = [v for v in near[order[-1]] if v != order[-2]]
            if len(choices) != 1:
                break
            order.append(choices[0])
        if len(order) == len(set(order)) == 10 and all(rows[u] == {order[(i + s) % 10] for s in (1, 2, 3)} for i, u in enumerate(order)):
            return {"cycle_position_to_vertex": order, "all_adjacency_entries_checked": True}
    return None


def accept(model, raw, output):
    output = Path(output)
    result = {"status": "candidate_received", "is_counterexample": False,
              "global_milp_optimality_certified": False}

    def save():
        output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

    graph = decode_adjacency(model, raw["x"])
    result["decoded_adjacency"] = graph
    result["decoded_graph_verification"] = require_graph(graph)
    result["decoded_circulant10_match"] = circulant10_map(graph)
    save()
    try:
        result["equality_model_certificate"] = equality_certificate(model, graph)
        result["exact_model_feasible"] = True
    except Exception as error:
        # A valid graph may still deserve exact cover evaluation even when its
        # numerical incumbent does not satisfy the equality-normalized model.
        result["exact_model_feasible"] = None
        result["equality_model_certification_status"] = "not_certified"
        result["equality_model_error"] = f"{type(error).__name__}: {error}"
    save()

    labels = list(range(len(graph)))
    stages = []
    while True:
        certificate = cover_certificate(graph)
        weights = list(map(F, certificate["primal"]))
        support = [i for i, weight in enumerate(weights) if weight > 0]
        stages.append({"adjacency": graph, "original_labels": labels,
                       "adjacency_sha256": canonical_adjacency_sha256(graph),
                       "cover_certificate": certificate, "graph_verification": require_graph(graph)})
        result["support_reoptimization"] = stages
        save()
        if len(support) == len(graph):
            break
        if len(support) < 2:
            raise ValueError("covered loopless support has fewer than two vertices")
        relabel = {old: new for new, old in enumerate(support)}
        graph = [[relabel[v] for v in graph[u] if v in relabel] for u in support]
        labels = [labels[u] for u in support]

    tau = sum(weights)
    denominator = math.lcm(*(weight.denominator for weight in weights))
    raw_weights = [int(weight * denominator) for weight in weights]
    common = math.gcd(*raw_weights)
    if denominator % common:
        raise ValueError("primitive scaling does not divide the demand")
    primitive = [weight // common for weight in raw_weights]
    demand = denominator // common
    if min(sum(primitive[v] for v in row) for row in graph) != demand:
        raise ValueError("optimal covering certificate has no tight row")
    order = sum(primitive)
    weighted = {"n": len(graph), "r": demand, "target_n": order, "girth": 4,
                "adjacency": graph, "weights": primitive}
    weighted_path = output.with_suffix(".weighted.json")
    weighted_path.write_text(json.dumps(weighted, indent=2, sort_keys=True) + "\n")
    result.update({"status": "exact_base_certified_expansion_pending", "support_adjacency": graph,
                   "support_original_labels": labels, "support_girth": require_graph(graph)["bfs_girth"],
                   "support_tau": str(tau), "least_cover_denominator": denominator,
                   "primitive_integer_weights": primitive, "primitive_demand": demand,
                   "expanded_order": order, "benchmark_improvement": tau < F(10, 3),
                   "triangle_counterexample_threshold_met": tau <= 3,
                   "exact_support_within_budget": tau <= F(model["budget"]),
                   "support_circulant10_match": circulant10_map(graph),
                   "weighted_input_file": weighted_path.name})
    save()
    verified = verify_weighted_data(weighted)
    if not verified["valid_construction"] or not verified["meets_required_girth"] or not verified["satisfies_declared_model"]:
        raise ValueError("full independent weighted verification rejected construction")
    graph_path = output.with_suffix(".graph.json")
    verified["graph_verification"] = write_verified_graph(verified, graph_path)
    expected_counterexample = result["support_girth"] > (order + demand - 1) // demand
    if expected_counterexample and not verified["is_counterexample"]:
        raise ValueError("base ceiling/girth implication disagrees with expansion acceptance")
    if verified["is_counterexample"] != verified["graph_verification"]["is_counterexample"]:
        raise ValueError("final graph and weighted counterexample verdict disagree")
    result.update({"status": "graph_and_weighted_expansion_certified",
                   "weighted_verification": verified, "expanded_graph_file": graph_path.name,
                   "base_girth_certifies_counterexample": expected_counterexample,
                   "is_counterexample": verified["is_counterexample"]})
    save()
    return result
