"""One exact collision-exclusion candidate/control diagnostic; no search.

Run with uv run work/direction_fresh.py [--check].  All LP optima are checked
by rational primal/dual certificates, with no optimization dependency.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path

import verify
import verify_weighted
from weighted_verify import check_certificate


HERE = Path(__file__).resolve().parent


def induced(graph, vertices):
    index = {old: new for new, old in enumerate(vertices)}
    return [[index[v] for v in graph[u] if v in index] for u in vertices]


def components(graph):
    reachable = []
    for root in range(len(graph)):
        seen, stack = {root}, [root]
        while stack:
            for v in graph[stack.pop()]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        reachable.append(seen)
    remaining, result = set(range(len(graph))), []
    while remaining:
        u = min(remaining)
        component = sorted(v for v in remaining if v in reachable[u] and u in reachable[v])
        result.append(component)
        remaining.difference_update(component)
    return result


def triangle_list(graph):
    # The least vertex starts each oriented triangle; reversal is not identified.
    return [[u, v, w, u] for u in range(len(graph)) for v in graph[u]
            for w in graph[v] if u < v and u < w and u in graph[w]]


def cycle_checks(graph):
    for u, row in enumerate(graph):
        assert u not in row and row == sorted(set(row))
        assert all(type(v) is int and 0 <= v < len(graph) for v in row)
    cycle = verify.bfs_shortest_cycle(graph)
    girth = None if cycle is None else len(cycle) - 1
    assert girth == verify.boolean_matrix_girth(graph)
    return {"bfs_girth": girth, "boolean_matrix_girth": girth,
            "shortest_cycle": cycle, "algorithms_agree": True}


def certificate(graph, primal, dual):
    cert = {"demand": 1, "lower_weight": 0,
            "primal": list(map(str, primal)), "dual": list(map(str, dual)),
            "optimum": str(sum(map(Fraction, primal)))}
    assert cert["demand"] == 1 and cert["lower_weight"] == 0
    check_certificate(graph, cert)
    return cert


def forced_unique(graph, primal):
    # This particular pair has an elementary uniqueness certificate: singleton
    # rows force every positive coordinate to at least one, attaining the total.
    forced = sorted({row[0] for row in graph if len(row) == 1})
    support = [v for v, weight in enumerate(primal) if weight]
    assert forced == support
    assert all(primal[v] == 1 for v in support)
    assert sum(primal) == len(forced)
    return {"singleton_forced_vertices": forced, "unique_optimum": True,
            "reason": "Forced coordinates are at least one and exhaust the certified optimum; all other coordinates must be zero."}


def graph_record(graph):
    checks = cycle_checks(graph)
    sccs = components(graph)
    record = {"n": len(graph), "adjacency": graph,
              "adjacency_sha256": verify.canonical_adjacency_sha256(graph),
              "arc_count": sum(map(len, graph)),
              "minimum_outdegree": min(map(len, graph)),
              "maximum_outdegree": max(map(len, graph)),
              "sccs": sccs, "strongly_connected": len(sccs) == 1,
              "cycle_check": checks}
    if record["minimum_outdegree"]:
        r = record["minimum_outdegree"]
        record["r"] = r
        record["n_over_r"] = str(Fraction(len(graph), r))
        record["verification"] = verify.verify_graph_data({"n": len(graph), "r": r, "adjacency": graph})
        assert record["verification"]["algorithms_agree"]
        assert not record["verification"]["is_counterexample"]
    return record


def feasible_record(graph, states, primal, dual, with_support=False):
    record = graph_record(graph)
    record["states"] = states
    record["ordinary_cover"] = certificate(graph, primal, dual)
    record["uniqueness"] = forced_unique(graph, primal)
    record["row_masses"] = [sum(primal[v] for v in row) for row in graph]
    record["dual_column_masses"] = [sum(dual[u] for u, row in enumerate(graph) if v in row) for v in range(len(graph))]
    record["tau_minus_girth_minus_one"] = str(Fraction(sum(primal)) - (record["cycle_check"]["bfs_girth"] - 1))
    if with_support:
        support = [v for v, weight in enumerate(primal) if weight]
        support_graph = induced(graph, support)
        support_record = graph_record(support_graph)
        support_record["parent_vertices"] = support
        support_record["states"] = [states[v] for v in support]
        support_record["ordinary_cover"] = certificate(support_graph, [1] * len(support), [1] * len(support))
        component_records = []
        for scc in components(support_graph):
            child = induced(support_graph, scc)
            assert all(len(row) == 1 for row in child)
            item = graph_record(child)
            item["support_vertices"] = scc
            item["states"] = [support_record["states"][v] for v in scc]
            item["ordinary_cover"] = certificate(child, [1] * len(child), [1] * len(child))
            item["primitive_n"] = len(child)
            item["primitive_r"] = 1
            item["rational_gap"] = str(len(child) - (item["cycle_check"]["bfs_girth"] - 1))
            item["integer_slack"] = len(child) - (item["cycle_check"]["bfs_girth"] - 1)
            component_records.append(item)
        support_record["component_records"] = component_records
        weighted = verify_weighted.verify_weighted_data({
            "adjacency": support_graph, "weights": [1] * len(support),
            "r": 1, "target_n": len(support), "girth": support_record["cycle_check"]["bfs_girth"]})
        assert weighted["valid_construction"] and weighted["meets_required_girth"]
        assert weighted["satisfies_declared_model"] and not weighted["is_counterexample"]
        assert weighted["graph"]["adjacency"] == support_graph
        support_record["primitive_expansion"] = {
            "least_denominator": 1, "positive_weight_values": ["1"],
            "n": len(support), "r": 1, "n_over_r": str(len(support)),
            "rational_gap": record["tau_minus_girth_minus_one"],
            "integer_slack": len(support) - (support_record["cycle_check"]["bfs_girth"] - 1),
            "weighted_verification": weighted}
        record["positive_support"] = support_record
    return record


def audit():
    base = [[1, 2], [3], [1], [0]]
    reverse = [[u for u, row in enumerate(base) if v in row] for v in range(4)]
    base_x, base_y = [1, 1, 0, 1], [0, 1, 1, 1]
    reverse_x, reverse_y = [1, 1, 0, 1], [1, 0, 1, 1]
    base_record = feasible_record(base, list(range(4)), base_x, base_y)
    reverse_record = feasible_record(reverse, list(range(4)), reverse_x, reverse_y)
    assert triangle_list(base) == [[0, 1, 3, 0]]
    assert all(v in base[u] for u, v in zip([0, 2, 1, 3], [2, 1, 3, 0]))

    states = [[u, v] for u in range(4) for v in range(4)]
    state_index = {tuple(pair): i for i, pair in enumerate(states)}
    full = [[state_index[u1, v1] for u1 in base[u] for v1 in reverse[v]] for u, v in states]
    x = [base_x[u] * reverse_x[v] for u, v in states]
    y = [base_y[u] * reverse_y[v] for u, v in states]
    control = feasible_record(full, states, x, y, with_support=True)
    assert control["strongly_connected"] and control["ordinary_cover"]["optimum"] == "9"
    triangles = triangle_list(full)
    diagonal = [i for i, (u, v) in enumerate(states) if u == v]
    assert len(triangles) == 3
    triangle_collisions = [[i for i in cycle[:-1] if i in diagonal] for cycle in triangles]
    assert all(len(collisions) == 1 for collisions in triangle_collisions)

    collision_free = [i for i, (u, v) in enumerate(states) if u != v]
    raw = induced(full, collision_free)
    raw_states = [states[i] for i in collision_free]
    assert raw == [[3, 4, 6], [3, 6], [7], [], [9], [10], [5], [3, 4], [], [2], [1], []]
    raw_record = graph_record(raw)
    raw_record["states"] = raw_states
    raw_record["parent_vertices"] = collision_free
    empty_rows = [i for i, row in enumerate(raw) if not row]
    assert empty_rows == [3, 8, 11]
    raw_record["ordinary_cover"] = {"status": "infeasible", "empty_rows": empty_rows,
                                     "exact_contradiction": "Each listed row requires 0 >= 1."}
    remaining, peel_rounds = list(range(len(raw))), []
    while True:
        current = induced(raw, remaining)
        dead = [remaining[i] for i, row in enumerate(current) if not row]
        if not dead:
            break
        peel_rounds.append(dead)
        remaining = [i for i in remaining if i not in dead]
    core = induced(raw, remaining)
    core_states = [raw_states[i] for i in remaining]
    assert remaining == [0, 1, 2, 4, 5, 6, 7, 9, 10]
    assert peel_rounds == [[3, 8, 11]]
    assert core == [[3, 5], [5], [6], [7], [8], [4], [3], [2], [1]]
    core_x = [0] + [1] * 8
    candidate = feasible_record(core, core_states, core_x, core_x, with_support=True)
    candidate["raw_parent_vertices"] = remaining
    candidate["sink_peeling_rounds"] = peel_rounds
    candidate["maximal_induced_nonempty_row_core"] = True
    candidate["transient_source"] = 0
    assert all(0 not in row for row in core)
    assert candidate["row_masses"] == [2] + [1] * 8
    assert candidate["ordinary_cover"]["optimum"] == "8"
    assert core[6] == [3] and core[1] == [5] and core[0] == [3, 5]
    candidate["all_row_equality"] = {
        "feasible": False, "singleton_rows": [6, 1], "forced_coordinates": [3, 5],
        "contradictory_row": 0,
        "exact_contradiction": "Rows 6 and 1 force x3 = x5 = 1, but row 0 would require x3 + x5 = 1."}
    assert raw_record["cycle_check"]["bfs_girth"] == candidate["cycle_check"]["bfs_girth"] == 4
    assert [len(c) for c in control["positive_support"]["sccs"]] == [3, 3, 3]
    assert [len(c) for c in candidate["positive_support"]["sccs"]] == [4, 4]

    source_files = ["direction_fresh.py", "verify.py", "weighted_verify.py", "verify_weighted.py"]
    return {
        "schema_version": 1, "verified": True,
        "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in source_files},
        "scope": {"mechanism": "Two distinguishable counter-propagating agents with collision exclusion.",
                  "candidate_control_pairs": 1, "solver_calls": 0, "random_trials": 0,
                  "rule": "Construct exactly this pair, check full ordinary LPs, remove only deadlocks to the maximal viable induced core, then report support and SCC costs. Stop without renewal."},
        "base": base_record, "reverse_base": reverse_record,
        "full_control": control, "raw_collision_free": raw_record, "viable_candidate": candidate,
        "triangle_collision_certificate": {"full_triangles": triangles, "diagonal_vertices": diagonal,
                                             "diagonal_vertex_in_each_triangle": triangle_collisions},
        "comparison": {
            "aggregate": {"delta_girth": 1, "delta_tau": -1, "delta_girth_minus_delta_tau": 2,
                          "control_gap": "7", "candidate_gap": "5"},
            "per_cyclic_support_component": {"control_girth": 3, "control_tau": "3",
                                             "candidate_girth": 4, "candidate_tau": "4",
                                             "delta_girth": 1, "delta_tau": 1,
                                             "delta_girth_minus_delta_tau": 0,
                                             "control_gap": "1", "candidate_gap": "1"},
            "girth_four_benchmark": "10/3", "girth_four_counterexample_threshold": "3",
            "counterexample_found": False, "benchmark_improved": False,
            "renewal_evidence": False,
            "interpretation": "Collision exclusion delays returns, but its apparent aggregate covering gain is explained by changing from three triangle supports to two four-cycle supports."}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = audit()
    destination = HERE / "direction_fresh.json"
    if args.check:
        assert json.loads(destination.read_text()) == result
    else:
        destination.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"verified": True, "mode": "check" if args.check else "write",
                      "control_tau": "9", "raw_empty_rows": 3, "candidate_tau": "8",
                      "component_tau": ["3", "4"], "renewal_evidence": False}, sort_keys=True))


if __name__ == "__main__":
    main()
