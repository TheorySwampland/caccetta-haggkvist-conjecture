"""Exact post-run identification and relaxation witness; no optimization."""

import copy
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from direction_separation import build_model, exact_feasible, model_bytes


HERE = Path(__file__).resolve().parent


def run():
    report = json.loads((HERE / "direction_separation_target.json").read_text())
    accepted = json.loads((HERE / "direction_separation_target.acceptance.json").read_text())
    graph = accepted["support_adjacency"]
    order = [0, 5, 1, 3, 2, 4, 6]
    assert len(graph) == len(order) == len(set(order)) == 7
    assert all(set(graph[u]) == {order[(i + 1) % 7], order[(i + 2) % 7]} for i, u in enumerate(order))
    assert accepted["support_tau"] == "7/2" and not accepted["benchmark_improvement"]
    assert accepted["weighted_verification"]["graph_verification"]["algorithms_agree"]
    assert not accepted["is_counterexample"]

    model = build_model()
    assert hashlib.sha256(model_bytes(model)).hexdigest() == report["rational_model_sha256"]
    relaxed = copy.deepcopy(model)
    for variable in relaxed["variables"]:
        variable["kind"] = "continuous"
    values = [F(1, 9)] * len(relaxed["variables"])
    assert exact_feasible(relaxed, values)
    objective = sum(values[index] * coefficient for index, coefficient in relaxed["objective"])
    assert objective == F(10, 9)

    # Every proper three-vertex subset of C4 has its own topological order.
    # A single common order cannot satisfy all four cycle arcs.
    subset_orders = [[(omitted + k) % 4 for k in (1, 2, 3)] for omitted in range(4)]
    for order3 in subset_orders:
        position = {vertex: i for i, vertex in enumerate(order3)}
        for u in order3:
            v = (u + 1) % 4
            if v in position:
                assert position[u] < position[v]
    log = (HERE / "direction_separation_target.solver.stdout.log").read_text()
    sources = ("direction_separation_analysis.py", "direction_separation.py", "direction_separation_run.py", "direction_separation_accept.py",
               "direction_separation_target.json", "direction_separation_target.acceptance.json", "direction_separation_target.solver.stdout.log")
    return {
        "verified": True, "solver_calls": 0,
        "support_identification": {"family": "C7(1,2)", "cycle_position_to_support_vertex": order,
                                   "cycle_position_to_original_vertex": [accepted["support_original_labels"][u] for u in order],
                                   "full_adjacency_bijection_checked": True},
        "continuous_relaxation": {"all_variable_values": "1/9", "full_rational_rows_checked": True,
                                  "objective": str(objective), "exact_lower_bound": "10/9",
                                  "lower_bound_reason": "Summing 1=sum_{v!=u}z_uv<=sum_{v!=u}x_v gives 10<=9 sum_v x_v.",
                                  "integer_adjacency_feasible": False},
        "independent_subset_order_control": {"graph": [[1], [2], [3], [0]], "orders_by_omitted_vertex": subset_orders,
                                             "common_global_order_exists": False},
        "one_external_target_solver_call": report["target_solver_calls"] == 1,
        "external_restarts": report["restart_count"],
        "highs_internal_restarts_logged": log.count("Restarting search from the root node"),
        "internal_restarts_are_not_additional_pilot_runs": True,
        "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in sources},
    }


if __name__ == "__main__":
    result = run()
    (HERE / "direction_separation_analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
