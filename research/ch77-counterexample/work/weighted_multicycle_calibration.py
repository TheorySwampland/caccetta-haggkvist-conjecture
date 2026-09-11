"""No-solver exact calibration of the unrestricted two-cycle interface.

The duplicated C23 control is supplied as a semantic calibration only. It is
not retained as a search seed, a fixed row pattern, or a target restriction.
"""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from sat_weighted import WeightedEncoding
from verify import canonical_adjacency_sha256, verify_graph_data
from vertex_split_verify import check_strong
from weighted_multicycle import MulticycleEncoding, semantic_model
from weighted_multicycle_accept import accept_model
from weighted_multicycle_verify import full_model
from weighted_verify import check_certificate


def audit():
    started = time.monotonic()
    root = Path(__file__).parent
    old_graph = [[(v + 1) % 23, (v + 2) % 23] for v in range(23)] + [[1, 2]]
    for tail in (21, 22):
        old_graph[tail].append(23)
    new_to_old = [0] + list(range(2, 23, 2)) + [23] + list(range(1, 23, 2))
    old_to_new = {old: new for new, old in enumerate(new_to_old)}
    graph = [sorted(old_to_new[v] for v in old_graph[old]) for old in new_to_old]
    old_weights = [3] + [3 if v % 2 else 4 for v in range(1, 23)] + [1]
    weights = [old_weights[old] for old in new_to_old]
    fractional = [Fraction(1, 4) if old in (0, 23) else Fraction(1, 2) for old in new_to_old]
    certificate = {"demand": 1, "lower_weight": 0, "optimum": "23/2",
                   "primal": list(map(str, fractional)), "dual": list(map(str, fractional))}
    assert check_certificate(graph, certificate) == "23/2"
    assert all(sum(fractional[v] for v in row) == 1 for row in graph)
    assert all(sum(fractional[u] for u in range(24) if v in graph[u]) == 1 for v in range(24))
    assert sum(weights) == 81 and all(1 <= w <= 7 for w in weights)
    assert min(sum(weights[v] for v in row) for row in graph) == 7
    assert (7 * 23 + 1) // 2 == 81
    check_strong(graph)
    checked = verify_graph_data({"n": 24, "r": 2, "adjacency": graph})
    assert checked["algorithms_agree"] and checked["bfs_girth"] == 12
    actual_checks = []
    for budget in (77, 80, 81, 83):
        encoding = MulticycleEncoding(2, 7, budget)
        model, count, rejected = semantic_model(encoding, graph, weights)
        plain = WeightedEncoding(24, 7, budget, 12, topological=False)
        independent_model, independent_count, independent_rejected = full_model(plain, graph, weights)
        assert independent_model == model and independent_count == count
        assert independent_rejected == len(rejected)
        assert bool(rejected) == (budget < 81)
        if budget >= 81:
            assert encoding.decode(model) == (graph, weights)
            weighted, verified = accept_model(encoding, model, require_counterexample=False)
            assert weighted["adjacency"] == graph and weighted["weights"] == weights
            assert verified["valid_construction"] and verified["meets_required_girth"]
            assert not verified["is_counterexample"] and not verified["is_target_counterexample"]
            assert verified["expanded_n"] == 81
            try:
                accept_model(encoding, model, require_counterexample=True)
            except ValueError:
                pass
            else:
                raise AssertionError("a calibration was accepted as a counterexample")
        actual_checks.append({"budget": budget, "encoding": encoding.metadata(), "clause_count": count,
                              "violated_clause_indices": rejected,
                              "complete_model_sha256": hashlib.sha256(model.encode()).hexdigest(),
                              "all_clauses_satisfied": not rejected})
    # Inherited decode deliberately checks only the original anchor. Verify
    # that the new acceptance guard also enforces the second required cycle.
    encoding = MulticycleEncoding(2, 7, 83)
    mutant = [row[:] for row in graph]
    removed_arc = [old_to_new[21], old_to_new[23]]
    mutant[removed_arc[0]].remove(removed_arc[1])
    model, _, rejected = semantic_model(encoding, mutant, weights)
    assert encoding.decode(model) == (mutant, weights)
    mutant_check = verify_graph_data({"n": 24, "r": 2, "adjacency": mutant})
    assert mutant_check["algorithms_agree"] and mutant_check["bfs_girth"] == 12
    assert min(sum(weights[v] for v in row) for row in mutant) == 7
    assert len(rejected) == 1
    try:
        accept_model(encoding, model, require_counterexample=False)
    except ValueError as error:
        assert "prescribed directed 12-cycle" in str(error)
    else:
        raise AssertionError("broken exterior cycle was accepted")
    return {"verified": True, "solver_calls": 0,
            "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                              for name in ("weighted_multicycle_calibration.py", "weighted_multicycle_accept.py",
                                           "weighted_multicycle.py", "weighted_multicycle_verify.py",
                                           "sat_weighted.py", "sat_anchor.py", "sat_search.py",
                                           "verify.py", "verify_weighted.py", "weighted_verify.py")},
            "new_to_old_labels": new_to_old, "old_adjacency": old_graph,
            "adjacency": graph, "adjacency_sha256": canonical_adjacency_sha256(graph),
            "weights": weights, "weighted_outdegrees": [sum(weights[v] for v in row) for row in graph],
            "fractional_domination": certificate, "positive_demand7_integer_minimum": 81,
            "integer_minimum_proof": "ceil(7 * 23/2) = 81, attained by the stored positive integer weights",
            "forced_cycles": encoding.forced_cycles, "graph_verification": checked,
            "strongly_connected": True, "full_formula_control": actual_checks,
            "weighted_verification_at_budget83": verified,
            "negative_decoder_control": {"removed_arc": removed_arc,
                                          "adjacency": mutant, "graph_verification": mutant_check,
                                          "weighted_demand_met": True, "inherited_decode_accepts": True,
                                          "actual_formula_violated_clause_count": len(rejected),
                                          "new_acceptance_guard_rejects": True},
            "scope": "Supplied duplicated-C23 calibration only; no retained search seed, target solver call or family exclusion.",
            "verification_seconds": round(time.monotonic() - started, 6)}


if __name__ == "__main__":
    report = audit()
    Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"verified": report["verified"], "solver_calls": 0,
                      "fractional_optimum": "23/2", "positive_integer_minimum": 81,
                      "formula_accepts_budgets": [81, 83], "formula_rejects_budgets": [77, 80],
                      "second_cycle_decode_regression_passes": True,
                      "verification_seconds": report["verification_seconds"]}, indent=2))
