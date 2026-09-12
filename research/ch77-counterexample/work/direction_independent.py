"""One-reset acyclic network: exact control and disjoint-row certificate."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from verify import verify_graph_data
from verify_weighted import verify_weighted_data
from weighted_verify import check_certificate


def reset_packing(adjacency, reset):
    """Construct disjoint outgoing rows and a cycle when deleting reset is acyclic."""
    n = len(adjacency)
    assert 0 <= reset < n
    rows = [set(row) for row in adjacency]
    assert all(rows[u] and u not in rows[u] and len(rows[u]) == len(adjacency[u])
               and all(0 <= v < n for v in rows[u]) for u in range(n))
    # Check the defining acyclic-network condition by deleting sinks.
    unchecked = set(range(n)) - {reset}
    reverse_topological_order = []
    while unchecked:
        sinks = sorted(u for u in unchecked if not rows[u] & unchecked)
        assert sinks, "Deleting the reset must leave an acyclic graph"
        u = sinks[0]
        reverse_topological_order.append(u)
        unchecked.remove(u)

    remaining = set(range(n))
    used_targets = set()
    paths = {}
    chosen = []
    trace = []
    while reset in remaining:
        ordinary = remaining - {reset}
        u = min(v for v in ordinary if not rows[v] & ordinary) if ordinary else reset
        targets = rows[u]
        assert not targets & used_targets
        assert targets <= (set(range(n)) - remaining) | {reset}
        newly_removed = sorted(v for v in remaining if rows[v] & targets)
        new_paths = {}
        for v in newly_removed:
            head = min(rows[v] & targets)
            new_paths[v] = [v, reset] if head == reset else [v] + paths[head]
            path = new_paths[v]
            assert all(b in rows[a] for a, b in zip(path, path[1:]))
            assert len(path) - 1 <= len(chosen) + 1
            assert len(set(path[:-1])) == len(path) - 1
            assert reset not in path[1:-1]
        paths.update(new_paths)
        chosen.append(u)
        used_targets |= targets
        remaining.difference_update(newly_removed)
        trace.append({"chosen_owner": u, "packed_neighborhood": sorted(targets),
                      "newly_removed_owners": newly_removed,
                      "paths_to_reset": {str(v): new_paths[v] for v in newly_removed}})

    dual = [int(u in chosen) for u in range(n)]
    assert all(sum(dual[u] for u in range(n) if v in rows[u]) <= 1 for v in range(n))
    cycle = paths[reset]
    assert cycle[0] == cycle[-1] == reset
    assert len(set(cycle[:-1])) == len(cycle) - 1
    assert len(cycle) - 1 <= len(chosen)
    return {"reset": reset, "reverse_topological_order_after_reset_deletion": reverse_topological_order,
            "trace": trace, "packed_owners": chosen, "integral_cover_dual": dual,
            "dual_value": len(chosen), "cycle_witness": cycle}


def run():
    started = time.monotonic()
    adjacency = [[1, 2, 3], [4, 5], [5, 6], [4, 6], [0], [0, 4], [0]]
    certificate = {"demand": 1, "lower_weight": 0, "optimum": "7/2",
                   "primal": ["1", "1/3", "1/3", "1/3", "1/2", "1/2", "1/2"],
                   "dual": ["1", "1/2", "1/2", "1/2", "1", "0", "0"]}
    assert check_certificate(adjacency, certificate) == "7/2"
    primal = list(map(Fraction, certificate["primal"]))
    assert all(value > 0 for value in primal)
    weights = [int(6 * value) for value in primal]
    assert all(6 * value == weight for value, weight in zip(primal, weights))
    assert weights == [6, 2, 2, 2, 3, 3, 3] and sum(weights) == 21
    verification = verify_graph_data({"n": 7, "r": 1, "adjacency": adjacency})
    assert verification["valid_graph"] and verification["algorithms_agree"]
    assert verification["bfs_girth"] == 3
    weighted = verify_weighted_data({"n": 7, "adjacency": adjacency, "weights": weights,
                                     "r": 6, "target_n": 21, "girth": 3})
    assert weighted["valid_construction"] and weighted["meets_required_girth"]
    assert not weighted["is_counterexample"]
    for source in range(7):
        reached = {source}
        for _ in range(7):
            reached |= {v for u in list(reached) for v in adjacency[u]}
        assert len(reached) == 7
    cycles = [[0, 1, 4, 0], [0, 1, 5, 4, 0]]
    assert all(all(v in adjacency[u] for u, v in zip(cycle, cycle[1:])) for cycle in cycles)
    packing = reset_packing(adjacency, 0)
    assert packing["dual_value"] == 3 and len(packing["cycle_witness"]) - 1 == 3
    root = Path(__file__).parent
    return {"verified": True,
            "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in
                              ("direction_independent.py", "verify.py", "verify_weighted.py", "weighted_verify.py")},
            "mechanism": "Acyclic processing network with one reset vertex; every cycle meets the reset",
            "general_obstruction": "tau(G) >= directed_girth(G) whenever G-z is acyclic and all rows are nonempty",
            "control": {"n": 7, "adjacency": adjacency, "reset": 0,
                        "fractional_covering": certificate, "packing": packing,
                        "graph_verification": verification, "weighted_verification": weighted,
                        "positive_integer_weights": weights, "denominator": 6,
                        "expanded_order": 21, "expanded_minimum_outdegree": 6,
                        "directed_girth": 3, "fractional_gap_to_girth_minus_one": "3/2",
                        "integer_slack": 9, "strongly_connected": True,
                        "cycle_witnesses": cycles,
                        "no_homomorphism_to_directed_cycle_of_length_at_least_two": True,
                        "benchmark_improvement": False},
            "solver_calls": 0, "target_search_calls": 0, "graph_scan_calls": 0,
            "scope": "The entire one-reset acyclic-network mechanism is excluded; no multi-reset family is selected",
            "diagnostic_seconds": round(time.monotonic() - started, 6)}


if __name__ == "__main__":
    result = run()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": True, "control_girth": 3, "control_tau": "7/2",
                      "general_obstruction": result["general_obstruction"],
                      "diagnostic_seconds": result["diagnostic_seconds"]}, indent=2))
