"""Exact LP, routing, dynamic priority and safe-insertion replay checker."""

from collections import Counter
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path
import random

from vertex_split_verify import distances, safe, check_strong
from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_verify import check_certificate


def construct(other, variant, seed):
    projection = list(range(78)) + [0, other]
    rows = [[(projection[u] + j) % 78 for j in range(1, 8)] for u in range(80)]
    rng = random.Random(seed)
    routing = []
    for i, head in enumerate((0, other)):
        tails = [u for u, row in enumerate(rows) if head in row]
        rest = tails[1:]
        rng.shuffle(rest)
        amount = len(tails) // 2 if variant == 0 else (1 if i == 0 else len(tails) - 1)
        original = sorted([tails[0]] + rest[:amount - 1])
        clone = sorted(rest[amount - 1:])
        assert original and clone
        routing.append({"base_vertex": head, "clone_vertex": 78 + i, "incoming_tail": tails,
                        "original_incoming_tail": original, "clone_incoming_tail": clone})
        # Only the original base-head value is replaced; the other head is distinct.
        for u in clone:
            rows[u] = [78 + i if v == head else v for v in rows[u]]
    return [sorted(row) for row in rows], projection, routing


def audit():
    root = Path(__file__).parent
    path = root / "double_split_result.json"
    result = json.loads(path.read_text())
    for name, digest in result["source_sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    records = result["record"]
    checked = []
    for index, item in enumerate(records):
        graph, n = item["adjacency"], item["vertex_count"]
        assert n == len(graph) and n in (78, 80)
        assert graph == [sorted(row) for row in graph]
        assert canonical_adjacency_sha256(graph) == item["adjacency_sha256"]
        degree = min(map(len, graph))
        assert degree == item["minimum_outdegree"] >= 7
        assert max(map(len, graph)) == item["maximum_outdegree"]
        assert sum(map(len, graph)) == item["arc_count"]
        verified = verify_graph_data({"n": n, "r": degree, "adjacency": graph})
        assert verified == item["independent_verification"]
        assert verified["algorithms_agree"] and verified["bfs_girth"] == item["girth"] == 12
        check_strong(graph)
        assert item["strongly_connected"] is True
        certificate = item["fractional_domination"]
        assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
        tau = Fraction(check_certificate(graph, certificate))
        x, y = [list(map(Fraction, certificate[key])) for key in ("primal", "dual")]
        for u, row in enumerate(graph):
            assert y[u] * (sum(x[v] for v in row) - 1) == 0
        for v in range(n):
            assert x[v] * (1 - sum(y[u] for u, row in enumerate(graph) if v in row)) == 0
        support = [u for u, value in enumerate(x) if value > 0]
        assert support == item["primal_support"]
        label = {v: u for u, v in enumerate(support)}
        local = [[label[v] for v in graph[u] if v in label] for u in support]
        assert all(local) and canonical_adjacency_sha256(local) == item["support_adjacency_sha256"]
        support_check = verify_graph_data({"n": len(local), "r": min(map(len, local)), "adjacency": local})
        assert support_check["algorithms_agree"] and support_check["bfs_girth"] == item["support_girth"] == 12
        q = lcm(*(value.denominator for value in x))
        assert q == item["least_primal_denominator"]
        assert sorted({str(value) for value in x if value > 0}) == item["positive_primal_value"]
        mapping = item["recognized_circulant_support"]
        assert mapping is not None
        d, size, order = [mapping[key] for key in ("degree", "vertex_count", "cyclic_order_original_vertex")]
        assert d in (5, 6, 7) and size == len(support) == 11 * d + 1 and sorted(order) == support
        assert all(x[v] == Fraction(1, d) for v in support)
        for i, u in enumerate(order):
            assert set(graph[u]) & set(support) == {order[(i + j) % size] for j in range(1, d + 1)}
        uniform = {"demand": 1, "lower_weight": 0, "primal": [str(Fraction(1, d))] * size,
                   "dual": [str(Fraction(1, d))] * size, "optimum": str(Fraction(size, d))}
        assert Fraction(check_certificate(local, uniform)) == tau
        assert item["beats_78_over_7"] == (tau < Fraction(78, 7))
        assert item["qualifies"] == (tau <= max(item["girth"], item["support_girth"]) - 1)
        assert not item["qualifies"] and not item["beats_78_over_7"]
        checked.append({"record": index, "label": item["label"], "tau": str(tau),
                        "arc_count": item["arc_count"], "q": q, "support_degree": d})
    cases = [(other, variant) for variant in (0, 1) for other in (7, 13, 39, 1)]
    assert result["case_order"] == [list(case) for case in cases]
    schedule = [("baseline", None, None)]
    for case_index in range(len(cases)):
        schedule.extend([("split_seed", case_index, None), ("saturation", case_index, 0),
                         ("saturation", case_index, 1)])
    available, by_hash, sources, saturated = 0, {}, {}, set()
    summaries = []
    decisions_count = added_count = duplicates = 0
    for event, scheduled in zip(result["trace"], schedule):
        operation, case_index, mode = scheduled
        assert event["operation"] == operation
        if operation == "baseline":
            graph = [sorted((u + j) % 78 for j in range(1, 8)) for u in range(78)]
        elif operation == "split_seed":
            other, variant = cases[case_index]
            seed = result["seed"] + 1000 + case_index
            graph, projection, routing = construct(other, variant, seed)
            assert event["case_index"] == case_index
            assert event["other_split_vertex"] == other and event["variant"] == variant
            assert event["routing_seed"] == seed and event["projection"] == projection
            assert event["split_vertex"] == [0, other] and event["clone_vertex"] == [78, 79]
            assert event["routing"] == routing
            assert all(len(row) == 7 for row in graph)
            assert all(1 <= (projection[v] - projection[u]) % 78 <= 7 for u, row in enumerate(graph) for v in row)
            assert all(any(v in row for row in graph) for v in (0, other, 78, 79))
        else:
            assert event["case_index"] == case_index and event["priority_mode"] == mode
            source = sources[case_index]
            assert event["source_record"] == source
            graph = [row[:] for row in records[source]["adjacency"]]
            other, variant = cases[case_index]
            expected_seed_graph, projection, _ = construct(other, variant, result["seed"] + 1000 + case_index)
            assert graph == expected_seed_graph
            x, y = [list(map(Fraction, records[source]["fractional_domination"][key])) for key in ("primal", "dual")]
            load = [sum(y[u] for u, row in enumerate(graph) if v in row) for v in range(80)]
            assert all(value <= 1 for value in load)
            initial_distances = [distances(graph, v) for v in range(80)]
            candidates = [(u, v) for u in range(80) for v in range(80) if u != v and v not in graph[u]
                          and (initial_distances[v][u] is None or initial_distances[v][u] >= 11)]
            seed = result["seed"] + 2 * case_index + mode
            assert event["saturation_seed"] == seed
            random.Random(seed).shuffle(candidates)
            assert [list(arc) for arc in candidates] == event["initial_candidate_order"]
            observed, added, first_invalidating = [], [], None

            def priority(arc):
                u, v = arc
                excess = y[u] - (1 - load[v])
                indicator = int(y[u] > 0 and excess > 0)
                return ((indicator, excess, y[u] * x[v], y[u]) if mode == 0 else
                        (indicator, y[u] * x[v], excess, y[u]))

            while candidates:
                position = max(range(len(candidates)), key=lambda i: priority(candidates[i]))
                u, v = candidates.pop(position)
                slack = 1 - load[v]
                permitted, feasible = safe(graph, u, v), all(value <= 1 for value in load)
                observed.append({"arc": [u, v], "dual_tail": str(y[u]), "column_slack_before": str(slack),
                                 "excess": str(y[u] - slack), "safe": permitted, "source_dual_feasible_before": feasible})
                if permitted:
                    if feasible and y[u] > slack:
                        assert first_invalidating is None and y[u] > 0
                        first_invalidating = [u, v]
                    assert v not in graph[u] and u != v
                    graph[u].append(v)
                    load[v] += y[u]
                    added.append([u, v])
            graph = [sorted(row) for row in graph]
            assert observed == event["candidate_decision"] and added == event["added_arc"]
            assert list(map(str, load)) == event["source_dual_final_column_load"]
            assert all(value <= 1 for value in load) == event["source_dual_feasible_after"]
            recomputed_load = [sum(y[u] for u, row in enumerate(graph) if v in row) for v in range(80)]
            assert recomputed_load == load
            final_distances = [distances(graph, v) for v in range(80)]
            assert all(final_distances[v][u] is not None and final_distances[v][u] <= 10
                       for u in range(80) for v in range(80) if u != v and v not in graph[u])
            broken = [[u, v] for u, row in enumerate(graph) for v in row
                      if not 1 <= (projection[v] - projection[u]) % 78 <= 7]
            assert broken
            decisions_count += len(observed)
            added_count += len(added)
            summaries.append({"case_index": case_index, "pair": [0, other], "variant": variant,
                              "mode": mode, "record": event["record"], "candidate_count": len(observed),
                              "added_arc_count": len(added), "first_invalidating_arc": first_invalidating,
                              "source_dual_survives": first_invalidating is None,
                              "collapse_breaking_arc_count": len(broken),
                              "seed_tau": records[source]["fractional_domination"]["optimum"],
                              "completed_tau": records[event["record"]]["fractional_domination"]["optimum"]})
        index, digest = event["record"], canonical_adjacency_sha256(graph)
        assert graph == records[index]["adjacency"]
        if event["duplicate"]:
            assert by_hash[digest] == index
            duplicates += 1
        else:
            assert digest not in by_hash and index == available
            assert records[index]["label"] == event["label"]
            by_hash[digest] = index
            available += 1
        if operation == "split_seed":
            sources[case_index] = index
            assert Fraction(records[index]["fractional_domination"]["optimum"]) >= Fraction(78, 7)
        elif operation == "saturation":
            saturated.add(index)
    assert len(result["trace"]) <= len(schedule) and available == len(records) == 17
    assert saturated == set(result["saturated_record"]) and len(saturated) == 8
    assert result["stop_reason"] == "known_support_plateau"
    assert result["best_record"] == min(range(len(records)), key=lambda i: Fraction(records[i]["fractional_domination"]["optimum"]))
    assert len(records) <= result["distinct_graph_limit"] and result["counterexample"] is None
    return {"verified": True, "result_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "verifier_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "verifier_helper_sha256": hashlib.sha256((root / "vertex_split_verify.py").read_bytes()).hexdigest(),
            "record": checked, "saturation": summaries, "trace_entries": len(result["trace"]),
            "duplicate_trace_count": duplicates, "candidate_decisions_replayed": decisions_count,
            "arc_additions_replayed": added_count,
            "source_dual_invalidated_trace_count": sum(s["first_invalidating_arc"] is not None for s in summaries),
            "saturated_tau_distribution": dict(Counter(records[i]["fractional_domination"]["optimum"] for i in saturated)),
            "all_saturations_maximal": True, "full_deterministic_replay": True,
            "best_tau": records[result["best_record"]]["fractional_domination"]["optimum"], "counterexample": False,
            "scope": "All 17 LP graphs, complete support maps and 24 routing/saturation trace entries; no untested-routing claim."}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_name("double_split_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("record", "saturation")}, indent=2))
