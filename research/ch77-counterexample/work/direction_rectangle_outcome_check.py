"""Independently check one saved rectangle outcome using exact arithmetic only."""

from __future__ import annotations

from fractions import Fraction as F
import json
import math
import os
from pathlib import Path
import signal
import sys
import time

from direction_rectangle_check import digest, floyd_girth, graph_rows, normalized_constraint, read


HERE = Path(__file__).resolve().parent


def artifact(suffix):
    return HERE / ("direction_rectangle" + suffix)


def induced(graph, labels):
    positions = {label: i for i, label in enumerate(labels)}
    return [[positions[v] for v in graph[u] if v in positions] for u in labels]


def kosaraju(graph):
    """Two-pass DFS; component order is canonicalized after construction."""
    seen, finished = set(), []

    def visit(u):
        seen.add(u)
        for v in graph[u]:
            if v not in seen:
                visit(v)
        finished.append(u)

    for u in range(len(graph)):
        if u not in seen:
            visit(u)
    reverse = [[] for _ in graph]
    for u, row in enumerate(graph):
        for v in row:
            reverse[v].append(u)
    seen, components = set(), []
    for u in reversed(finished):
        if u in seen:
            continue
        seen.add(u)
        stack, component = [u], []
        while stack:
            v = stack.pop()
            component.append(v)
            for w in reverse[v]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        components.append(sorted(component))
    return sorted(components, key=lambda part: part[0])


def certificate(graph, record):
    primal, dual = list(map(F, record["primal"])), list(map(F, record["dual"]))
    assert len(primal) == len(dual) == len(graph)
    assert all(value >= 0 for value in primal + dual)
    assert all(sum(primal[v] for v in row) >= 1 for row in graph)
    assert all(sum(dual[u] for u, row in enumerate(graph) if v in row) <= 1
               for v in range(len(graph)))
    assert sum(primal) == sum(dual) == F(record["optimum"])
    return primal


def cycle_witness(graph, cycle, girth):
    assert len(cycle) == girth + 1 and cycle[0] == cycle[-1]
    assert len(set(cycle[:-1])) == girth
    assert all(v in graph[u] for u, v in zip(cycle, cycle[1:]))


def graph_report(report, graph, demand, girth):
    graph_rows(graph)
    n, threshold = len(graph), (len(graph) + demand - 1) // demand
    assert 1 <= demand < n and all(len(row) >= demand for row in graph)
    counterexample = girth > threshold
    assert report["n"] == n and report["r"] == demand
    assert report["valid_graph"] and report["algorithms_agree"]
    assert report["bfs_girth"] == report["boolean_matrix_girth"] == girth
    assert report["ch_threshold"] == threshold
    assert report["is_counterexample"] == counterexample
    assert report["no_cycle_at_or_below_ch_threshold"] == counterexample
    assert report["positive_degree_cycle_exists"]
    assert report["arc_count"] == sum(map(len, graph))
    assert report["outdegree"] == {
        "minimum": min(map(len, graph)), "maximum": max(map(len, graph)),
        "exactly_r": all(len(row) == demand for row in graph)}
    cycle_witness(graph, report["bfs_shortest_cycle"], girth)


def check():
    model = read(artifact(".model.json"))
    preparation = read(HERE / "direction_rectangle_check.prepare.json")
    assert preparation["status"] == "pass"
    assert preparation["model_sha256"] == digest(artifact(".model.json"))
    assert preparation["checker_sha256"] == digest(HERE / "direction_rectangle_check.py")
    assert preparation["production_source_sha256"] == model["source_sha256"]
    for name, expected in model["source_sha256"].items():
        assert Path(name).name == name and digest(HERE / name) == expected
    raw, accepted = read(artifact(".raw.json")), read(artifact(".acceptance.json"))
    assert raw["model_sha256"] == accepted["model_sha256"] == digest(artifact(".model.json"))
    assert accepted["raw_sha256"] == digest(artifact(".raw.json"))
    assert raw["global_optimality_certified"] is False and raw["infeasibility_certified"] is False
    assert accepted["global_optimality_certified"] is False
    for phase, limit in (("solve", 45), ("accept", 90)):
        run = read(artifact(f".{phase}.run.json"))
        assert run["status"] == "terminal" and run["phase"] == phase
        assert run["external_limit_seconds"] == limit
        assert run["model_sha256"] == digest(artifact(".model.json"))
        assert run["source_sha256"] == model["source_sha256"]
        assert run["process"]["returncode"] == 0 and not run["process"]["external_timeout"]
    assert raw["options"]["time_limit"] == 30.0 and raw["options"]["threads"] == 1
    assert raw["options"]["parallel"] == "off"
    m, vector = model["n"], raw["x"]
    assert vector is not None and len(vector) == 2 * m
    assert all(math.isfinite(v) and min(abs(v), abs(v - 1)) <= 1e-6 for v in vector[:m])
    labels = [i for i, value in enumerate(vector[:m]) if value > 0.5]
    assert labels and accepted["activation_labels"] == labels
    stages = accepted["stages"]
    assert stages
    checked_stages = []
    for index, stage in enumerate(stages):
        assert stage["labels"] == labels and labels == sorted(set(labels))
        graph = induced(model["adjacency"], labels)
        graph_rows(graph)
        assert stage["adjacency"] == graph and all(graph)
        weights = certificate(graph, stage["certificate"])
        girth = floyd_girth(graph)
        assert girth is not None and girth >= 4 and stage["girth"] == girth
        cycle_witness(graph, stage["shortest_cycle"], girth)
        components = kosaraju(graph)
        assert stage["sccs"] == components
        if index == 0:
            assignment = [F(0)] * (2 * m)
            for u, label in enumerate(labels):
                assignment[label], assignment[m + label] = F(1), weights[u]
            feasible = all(0 <= value <= 1 for value in assignment)
            for row in model["constraints"]:
                coefficients, lower, upper = normalized_constraint(row, 2 * m)
                value = sum(coefficient * assignment[u] for u, coefficient in coefficients.items())
                feasible = feasible and (lower is None or value >= lower) and (upper is None or value <= upper)
            assert accepted["activation_exact_model_feasible"] == feasible
            initial_feasible = feasible
        support = [u for u, weight in enumerate(weights) if weight > 0]
        if len(support) < len(graph):
            restriction = "positive_primal_support"
        elif len(components) > 1:
            sinks = [part for part in components
                     if all(set(graph[u]) <= set(part) for u in part)]
            support = min(sinks, key=lambda part: min(labels[u] for u in part))
            restriction = "sink_scc_with_smallest_original_label"
        else:
            restriction = None
        checked_stages.append({"order": len(graph), "mass": str(sum(weights)),
                               "girth": girth, "scc_count": len(components), "restriction": restriction})
        if restriction is None:
            assert index == len(stages) - 1 and "restriction" not in stage
        else:
            assert index < len(stages) - 1 and stage["restriction"] == restriction
            assert 0 < len(support) < len(graph)
            labels = [labels[u] for u in support]

    assert all(weight > 0 for weight in weights) and len(components) == 1
    assert accepted["support_labels"] == labels and accepted["support_adjacency"] == graph
    assert list(map(F, accepted["weights"])) == weights
    tau = sum(weights)
    denominator = math.lcm(*(weight.denominator for weight in weights))
    integer_weights = [int(weight * denominator) for weight in weights]
    common = math.gcd(denominator, *integer_weights)
    demand, integer_weights = denominator // common, [weight // common for weight in integer_weights]
    n = sum(integer_weights)
    assert F(n, demand) == tau
    assert F(accepted["support_tau"]) == tau and accepted["support_girth"] == girth
    assert accepted["least_denominator"] == denominator
    assert accepted["primitive_integer_weights"] == integer_weights
    assert accepted["primitive_demand"] == demand and accepted["expanded_order"] == n
    assert accepted["matched_mass_improved"] == (tau < F(24, 7))
    assert accepted["below_degree_seven_reference_mass"] == (tau < F(22, 7))
    assert accepted["exact_selected_support_within_budget"] == (tau <= F(24, 7))
    assert F(accepted["rational_gap"]) == tau - (girth - 1)
    assert accepted["integer_slack"] == n - demand * (girth - 1)
    assert accepted["critical_same_degree_girth_order"] == (girth - 1) * demand + 1
    weighted_input = read(artifact(".weighted.json"))
    assert weighted_input == {"n": len(graph), "adjacency": graph, "weights": integer_weights,
                              "r": demand, "target_n": n, "girth": girth}
    result = {"status": "pass", "optimizer_calls": 0, "initial_activation_model_feasible": initial_feasible,
              "stages": checked_stages, "support_tau": str(tau), "support_girth": girth,
              "primitive_n": n, "primitive_r": demand, "is_counterexample": False}
    star_indices = model["star_indices"]
    if set(labels) == set(star_indices):
        template_graph = read(HERE / "direction_tiling_launch.candidate.json")["adjacency"]
        to_template = [star_indices.index(label) for label in labels]
        assert len(set(to_template)) == len(template_graph)
        for u, row in enumerate(graph):
            assert sorted(to_template[v] for v in row) == template_graph[to_template[u]]
        result["support_is_exact_column_star_template"] = True
        result["support_vertex_to_template_vertex"] = to_template
    else:
        result["support_is_exact_column_star_template"] = False
    if n > 4096:
        assert accepted["status"] == "exact_specification_explicit_expansion_pending_size_guard"
        assert accepted["is_counterexample"] is False
        result["explicit_expansion_pending"] = True
        return result

    # Reconstruct the complete positive blowup, then retain the r smallest targets.
    base_for_clone = [u for u, weight in enumerate(integer_weights) for _ in range(weight)]
    expanded = [[j for j, target in enumerate(base_for_clone) if target in graph[source]]
                for source in base_for_clone]
    assert all(len(row) >= demand for row in expanded)
    thinned = [row[:demand] for row in expanded]
    graph_rows(expanded)
    graph_rows(thinned)
    expanded_girth, final_girth = floyd_girth(expanded), floyd_girth(thinned)
    assert expanded_girth == girth and final_girth >= girth
    final_object = {"n": n, "r": demand, "adjacency": thinned}
    assert read(artifact(".graph.json")) == final_object
    weighted = accepted["weighted_verification"]
    assert weighted["graph"] == final_object and weighted["weights"] == integer_weights
    assert weighted["valid_construction"] and weighted["satisfies_declared_model"] and weighted["meets_required_girth"]
    assert weighted["r"] == demand and weighted["expanded_n"] == weighted["target_n"] == n
    assert weighted["base_n"] == len(graph) and weighted["required_girth"] == girth
    assert weighted["weighted_outdegrees"] == [sum(integer_weights[v] for v in row) for row in graph]
    assert weighted["graph_json_sha256"] == digest(artifact(".graph.json"))
    graph_report(weighted["base_verification"], graph, 1, girth)
    graph_report(weighted["expanded_verification"], expanded, demand, expanded_girth)
    graph_report(weighted["thinned_verification"], thinned, demand, final_girth)
    graph_report(weighted["graph_verification"], thinned, demand, final_girth)
    graph_report(accepted["final_verification"], thinned, demand, final_girth)
    assert accepted["final_verification"]["raw_file_sha256"] == digest(artifact(".graph.json"))
    threshold = (n + demand - 1) // demand
    counterexample = final_girth > threshold
    assert accepted["status"] == "exact_expansion_and_thinning_verified"
    assert accepted["is_counterexample"] == weighted["is_counterexample"] == counterexample
    assert accepted["final_girth"] == final_girth
    assert F(accepted["final_rational_gap"]) == tau - (final_girth - 1)
    assert accepted["final_integer_slack"] == n - demand * (final_girth - 1)
    assert accepted["final_critical_same_degree_girth_order"] == (final_girth - 1) * demand + 1
    result.update({"explicit_expansion_pending": False, "final_girth": final_girth,
                   "ch_threshold": threshold, "is_counterexample": counterexample,
                   "final_integer_slack": n - demand * (final_girth - 1),
                   "final_reference_order": (final_girth - 1) * demand + 1,
                   "final_graph_sha256": digest(artifact(".graph.json"))})
    return result


def main():
    output = HERE / "direction_rectangle_outcome_check.json"
    if output.exists():
        raise FileExistsError("independent outcome check record already exists")
    started = time.monotonic()
    signal.alarm(60)
    result = check()
    filenames = ["direction_rectangle_outcome_check.py", "direction_rectangle_check.py",
                 "direction_rectangle_check.prepare.json", "direction_rectangle.model.json",
                 "direction_rectangle.raw.json", "direction_rectangle.acceptance.json",
                 "direction_rectangle.solve.run.json", "direction_rectangle.accept.run.json",
                 "direction_rectangle.weighted.json", "direction_tiling_launch.candidate.json"]
    if artifact(".graph.json").exists():
        filenames.append("direction_rectangle.graph.json")
    result.update({"source_and_artifact_sha256": {name: digest(HERE / name) for name in filenames},
                   "python_version": sys.version, "elapsed_seconds": time.monotonic() - started,
                   "girth_algorithm": "Floyd-Warshall distances followed by minimum over arc returns",
                   "scc_algorithm": "Kosaraju two-pass DFS"})
    temporary = output.with_name(output.name + ".tmp")
    temporary.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    os.replace(temporary, output)
    signal.alarm(0)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
