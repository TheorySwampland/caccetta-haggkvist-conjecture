"""Independent rational, graph and deterministic trace audit of regular_79."""

from collections import Counter
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path
import random

from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_verify import check_certificate


def graph_from_pattern(pattern):
    selected = set(pattern)
    graph = []
    for source in range(79):
        row = [(source + j) % 79 for j in range(1, 7)]
        row.append((source + 7 + int(source in selected)) % 79)
        graph.append(sorted(row))
    return graph


def rotate_pattern(pattern):
    if not pattern:
        return [], 0
    candidates = [(sorted((v - shift) % 79 for v in pattern), shift) for shift in pattern]
    return min(candidates)


def audit():
    root = Path(__file__).parent
    path = root / "regular_79_result.json"
    result = json.loads(path.read_text())
    for name, digest in result["source_sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    records = result["record"]
    checked = []
    for index, item in enumerate(records):
        pattern = item["pattern"]
        assert pattern == sorted(set(pattern)) and all(type(v) is int and 0 <= v < 79 for v in pattern)
        assert rotate_pattern(pattern)[0] == pattern
        graph = graph_from_pattern(pattern)
        assert graph == item["adjacency"]
        assert all(len(row) == 7 and (u + 1) % 79 in row for u, row in enumerate(graph))
        assert canonical_adjacency_sha256(graph) == item["adjacency_sha256"]
        verified = verify_graph_data({"n": 79, "r": 7, "adjacency": graph})
        assert verified == item["independent_verification"]
        assert verified["algorithms_agree"] and verified["bfs_girth"] == item["girth"] == 12
        indegree = [sum(v in row for row in graph) for v in range(79)]
        assert indegree == item["indegree"]
        assert all(indegree[v] == 7 - int((v - 7) % 79 in pattern)
                   + int((v - 8) % 79 in pattern) for v in range(79))
        assert item["unequal_indegree"] == (len(set(indegree)) > 1) == bool(pattern)
        certificate = item["fractional_domination"]
        assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
        tau = Fraction(check_certificate(graph, certificate))
        weights = list(map(Fraction, certificate["primal"]))
        dual = list(map(Fraction, certificate["dual"]))
        # Complementary slackness is redundant, but directly checks the row and column scope.
        for u, row in enumerate(graph):
            assert dual[u] * (sum(weights[v] for v in row) - 1) == 0
        for v in range(79):
            assert weights[v] * (1 - sum(dual[u] for u in range(79) if v in graph[u])) == 0
        support = [u for u in range(79) if weights[u] > 0]
        assert support == item["primal_support"]
        local_label = {v: i for i, v in enumerate(support)}
        local = [[local_label[v] for v in graph[u] if v in local_label] for u in support]
        assert all(local)
        assert canonical_adjacency_sha256(local) == item["support_adjacency_sha256"]
        support_verified = verify_graph_data({"n": len(local), "r": min(map(len, local)), "adjacency": local})
        assert support_verified["algorithms_agree"] and support_verified["bfs_girth"] == item["support_girth"] == 12
        q = lcm(*(value.denominator for value in weights))
        assert q == item["least_primal_denominator"]
        assert sorted({str(value) for value in weights if value > 0}) == item["positive_primal_value"]
        mapping = item["recognized_circulant_support"]
        if mapping is not None:
            degree, size, order = (mapping[key] for key in
                                   ("degree", "vertex_count", "cyclic_order_original_vertex"))
            assert size == len(support) == 11 * degree + 1 and sorted(order) == support
            assert all(weights[v] == Fraction(1, degree) for v in support)
            for i, u in enumerate(order):
                assert set(graph[u]) & set(support) == {order[(i + j) % size] for j in range(1, degree + 1)}
            support_certificate = {"demand": 1, "lower_weight": 0, "optimum": str(Fraction(size, degree)),
                                   "primal": [str(Fraction(1, degree))] * size,
                                   "dual": [str(Fraction(1, degree))] * size}
            assert Fraction(check_certificate(local, support_certificate)) == tau
        assert item["beats_79_over_7"] == (tau < Fraction(79, 7))
        assert item["beats_78_over_7"] == (tau < Fraction(78, 7))
        assert item["qualifies"] == (tau <= max(item["girth"], item["support_girth"]) - 1)
        assert not item["qualifies"]
        checked.append({"record": index, "pattern": pattern, "tau": str(tau),
                        "q": q, "indegree_distribution": dict(sorted(Counter(indegree).items())),
                        "support_size": len(support),
                        "support_circulant_degree": mapping["degree"] if mapping else None,
                        "strongly_connected_by_fixed_plus_one_cycle": True})
    assert records[0]["pattern"] == [] and records[0]["fractional_domination"]["optimum"] == "79/7"
    assert records[1]["pattern"] == [0] and records[1]["fractional_domination"]["optimum"] == "45/4"
    assert len({tuple(item["pattern"]) for item in records}) == len(records)
    trace = result["trace"]
    assert trace[0] == {"operation": "initial", "pattern": [], "record": 0}
    assert trace[1] == {"operation": "single_switch", "source_record": 0, "toggle": [0],
                        "pattern": [0], "record": 1, "accepted_to_chain": True}
    available, current = 2, 1
    seen = {(): 0, (0,): 1}
    statuses = Counter()
    for iteration, event in enumerate(trace[2:]):
        assert event["iteration"] == iteration and event["seed"] == result["seed"] + iteration
        rng = random.Random(event["seed"])
        source = rng.randrange(available) if iteration % 5 == 4 else current
        assert source == event["source_record"]
        toggles = sorted(rng.sample(range(79), (1, 2, 3, 4)[iteration % 4]))
        assert toggles == event["toggle"]
        pattern, rotation = rotate_pattern(set(records[source]["pattern"]) ^ set(toggles))
        assert pattern == event["pattern"] and rotation == event["rotation"]
        graph = graph_from_pattern(pattern)
        verified = verify_graph_data({"n": 79, "r": 7, "adjacency": graph})
        assert verified["algorithms_agree"]
        statuses[event["status"]] += 1
        if event["status"] == "short_cycle_rejected":
            cycle = event["short_cycle"]
            assert cycle[0] == cycle[-1] and len(set(cycle[:-1])) == len(cycle) - 1
            assert all(v in graph[u] for u, v in zip(cycle, cycle[1:]))
            assert len(cycle) - 1 == verified["bfs_girth"] < 12
            continue
        assert verified["bfs_girth"] >= 12
        index = event["record"]
        if event["status"] == "new_valid":
            assert tuple(pattern) not in seen and index == available
            assert records[index]["pattern"] == pattern
            seen[tuple(pattern)] = index
            available += 1
        else:
            assert event["status"] == "duplicate_valid" and seen[tuple(pattern)] == index
        assert event["chain_before"] == current
        draw = rng.random()
        assert draw == event["acceptance_draw"]
        accepted = (Fraction(records[index]["fractional_domination"]["optimum"])
                    <= Fraction(records[current]["fractional_domination"]["optimum"]) or draw < 0.15)
        assert accepted == event["accepted_to_chain"]
        if accepted:
            current = index
    assert available == len(records) and current == result["current_record"]
    assert result["best_record"] == min(range(len(records)), key=lambda i: Fraction(records[i]["fractional_domination"]["optimum"]))
    assert result["stop_reason"] == "known_support_plateau" and len(records) == 9
    assert all(item["recognized_circulant_support"] is not None
               and item["recognized_circulant_support"]["degree"] <= 6
               and not item["beats_78_over_7"] for item in records[1:])
    assert len(records) <= result["distinct_pattern_limit"] and result["counterexample"] is None
    return {"verified": True, "result_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "verifier_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "record": checked, "trace_entries": len(trace), "toggle_proposals": len(trace) - 2,
            "proposal_status": dict(statuses), "best_tau": records[result["best_record"]]["fractional_domination"]["optimum"],
            "complete_seed_and_chain_replay": True, "counterexample": False,
            "scope": "All nine persisted LPs, full graphs, supports, explicit maps and all 18 deterministic trace entries; no unsearched-pattern claim."}


if __name__ == "__main__":
    report = audit()
    Path(__file__).with_name("regular_79_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "record"}, indent=2))
