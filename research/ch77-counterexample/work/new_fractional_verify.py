"""Independent exact audit of the new initial-family fractional search."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path
import random

from fractional_search_verify import distances, induced, safe_count
from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_verify import check_certificate


def initial_graphs(seed):
    def cycles(lengths):
        graph = []
        offset = 0
        for length in lengths:
            for vertex in range(length):
                graph.append([offset + (vertex + 1) % length])
            offset += length
        return graph
    generator = random.Random(seed)
    outside = cycles([12])
    for vertex in range(12, 24):
        outside.append(sorted(generator.sample(range(vertex), generator.randint(1, 3))))
    return [cycles([12, 12]), cycles([12, 12, 12]), cycles([12, 13]), outside]


def replay_edit(graph, edits):
    graph = [row[:] for row in graph]
    maximum_empty_rows = sum(not row for row in graph)
    empty_created = 0
    empty_repaired = 0
    for operation, u, v in edits:
        assert u != v
        if operation == "remove":
            assert v in graph[u]
            graph[u].remove(v)
            empty_created += not graph[u]
        else:
            assert operation == "add" and v not in graph[u]
            assert distances(graph, v)[u] >= 11
            empty_repaired += not graph[u]
            graph[u].append(v)
        maximum_empty_rows = max(maximum_empty_rows, sum(not row for row in graph))
    return graph, maximum_empty_rows, empty_created, empty_repaired


def audit(path):
    result = json.loads(path.read_text())
    root = path.parent
    assert hashlib.sha256((root / "new_fractional.py").read_bytes()).hexdigest() == result["script_sha256"]
    for name, digest in result["helper_sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    seeds = initial_graphs(result["seed"])
    assert seeds == [item["adjacency"] for item in result["seed_graph"]]
    records = result["record"]
    checked = []
    for index, item in enumerate(records):
        graph = item["adjacency"]
        assert item["adjacency_sha256"] == canonical_adjacency_sha256(graph)
        assert item["vertex_count"] == len(graph)
        assert item["arc_count"] == sum(map(len, graph))
        assert item["minimum_outdegree"] == min(map(len, graph)) > 0
        assert item["maximum_outdegree"] == max(map(len, graph))
        report = verify_graph_data({"n": len(graph), "r": min(map(len, graph)), "adjacency": graph})
        assert report["algorithms_agree"] and report["bfs_girth"] == item["girth"] >= 12
        certificate = item["fractional_domination"]
        assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
        tau = Fraction(check_certificate(graph, certificate))
        primal = list(map(Fraction, certificate["primal"]))
        dual = list(map(Fraction, certificate["dual"]))
        support = [u for u, value in enumerate(primal) if value > 0]
        assert support == item["primal_support"]
        denominator = lcm(*(primal[u].denominator for u in support))
        assert denominator == item["least_primal_denominator"]
        assert sorted(set(str(primal[u]) for u in support)) == item["positive_primal_value"]
        support_graph = induced(graph, support)
        support_report = verify_graph_data({"n": len(support_graph),
                                           "r": min(map(len, support_graph)),
                                           "adjacency": support_graph})
        assert support_report["algorithms_agree"]
        assert support_report["bfs_girth"] == item["support_girth"]
        packing = item["integral_dual_row"]
        if packing is not None:
            assert all(value in (0, 1) for value in dual)
            assert packing == [u for u, value in enumerate(dual) if value == 1]
            neighborhoods = [set(graph[u]) for u in packing]
            assert sum(map(len, neighborhoods)) == len(set().union(*neighborhoods))
            assert len(packing) == tau
        else:
            assert not all(value in (0, 1) for value in dual)
        checked.append({"record": index, "n": len(graph), "arcs": item["arc_count"],
                        "girth": item["girth"], "support_girth": item["support_girth"],
                        "tau": str(tau), "least_primal_denominator": denominator,
                        "positive_value_count": len(item["positive_primal_value"]),
                        "packing_row": packing,
                        "qualifies": tau <= max(item["girth"], item["support_girth"]) - 1})
    maximum_empty_rows = 0
    accepted_repair_count = 0
    created_count = Counter()
    repaired_count = Counter()
    seen = set()
    for trace in result["trace"]:
        target = records[trace["record"]]["adjacency"]
        assert trace["duplicate"] == (trace["record"] in seen)
        seen.add(trace["record"])
        if trace["operation"] == "initial":
            assert target == seeds[trace["family"]]
            continue
        assert trace["source_record"] in seen
        source = records[trace["source_record"]]["adjacency"]
        graph = [row[:] for row in source]
        if trace["operation"] == "coordinated_ejection":
            if trace["accepted_repair"]:
                assert not trace["discarded_edit"]
                graph, empty, created, repaired = replay_edit(graph, trace["edit"])
                assert all(graph)
                accepted_repair_count += 1
                category = "completed"
            else:
                assert not trace["edit"]
                _, empty, created, repaired = replay_edit(graph, trace["discarded_edit"])
                category = "discarded"
                # The attempted graph is discarded; saturation uses source.
            maximum_empty_rows = max(maximum_empty_rows, empty)
            created_count[category] += created
            repaired_count[category] += repaired
        assert safe_count(graph) == trace["initial_safe_arc_count"]
        for u, v in trace["inserted_arc"]:
            assert u != v and v not in graph[u]
            assert distances(graph, v)[u] >= 11
            graph[u].append(v)
        assert [sorted(row) for row in graph] == target
        assert safe_count(graph) == 0 and all(graph)
    assert len(seen) == len(records)
    def score(item):
        return (Fraction(item["fractional_domination"]["optimum"]),
                -int(item["least_primal_denominator"] >= 7),
                -len(item["positive_primal_value"]),
                -item["least_primal_denominator"], -item["arc_count"])
    assert score(records[result["best_record"]]) == min(map(score, records))
    qualified = [item["record"] for item in checked if item["qualifies"]]
    assert bool(result["counterexample"]) == bool(qualified)
    if qualified:
        candidate = json.loads((root / result["counterexample"]["file"]).read_text())
        assert verify_graph_data(candidate)["is_counterexample"]
    return {
        "verified": True, "source_result_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "verifier_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "unique_graph_count": len(records), "proposal_count": len(result["trace"]),
        "graph": checked, "maximum_temporary_empty_row_count": maximum_empty_rows,
        "completed_coordinated_repair_count": accepted_repair_count,
        "removal_creating_empty_row_count": dict(created_count),
        "insertion_repairing_empty_row_count": dict(repaired_count),
        "repair_outcome_count": dict(Counter(
            str(trace["reason"]) for trace in result["trace"] if trace["operation"] == "coordinated_ejection")),
        "best_record": result["best_record"],
        "best_tau": records[result["best_record"]]["fractional_domination"]["optimum"],
        "qualifying_record": qualified,
        "scope": "Exact LPs and graph/trace safety for this stored bounded batch; no family-wide exclusion.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = audit(args.result)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"verified": True, "unique_graph_count": report["unique_graph_count"],
                      "proposal_count": report["proposal_count"],
                      "best_tau": report["best_tau"],
                      "maximum_temporary_empty_row_count": report["maximum_temporary_empty_row_count"]}, sort_keys=True))
