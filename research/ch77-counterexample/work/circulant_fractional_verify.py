"""Independent exact verification of the bounded C78 mutation experiment."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path

from fractional_search_verify import distances, induced, safe_count
from new_fractional_verify import replay_edit
from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_verify import check_certificate


def audit(path):
    result = json.loads(path.read_text())
    root = path.parent
    assert hashlib.sha256((root / "circulant_fractional.py").read_bytes()).hexdigest() == result["script_sha256"]
    for name, digest in result["helper_sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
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
        support = [u for u, value in enumerate(primal) if value > 0]
        assert support == item["primal_support"]
        assert lcm(*(primal[u].denominator for u in support)) == item["least_primal_denominator"]
        assert sorted(set(str(primal[u]) for u in support)) == item["positive_primal_value"]
        supported = induced(graph, support)
        support_report = verify_graph_data({"n": len(supported), "r": min(map(len, supported)),
                                           "adjacency": supported})
        assert support_report["algorithms_agree"] and support_report["bfs_girth"] == item["support_girth"]
        mapping = item["recognized_circulant_support"]
        if mapping is not None:
            degree = mapping["degree"]
            order = mapping["cyclic_order_original_vertex"]
            assert len(order) == len(set(order)) == len(support) == mapping["vertex_count"] == 11 * degree + 1
            assert set(order) == set(support)
            assert all(primal[u] == Fraction(1, degree) for u in support)
            for position, vertex in enumerate(order):
                expected = {order[(position + step) % len(order)] for step in range(1, degree + 1)}
                assert set(graph[vertex]) & set(support) == expected
        checked.append({
            "record": index, "n": len(graph), "arcs": item["arc_count"],
            "girth": item["girth"], "tau": str(tau),
            "support_girth": item["support_girth"],
            "least_primal_denominator": item["least_primal_denominator"],
            "positive_value_count": len(item["positive_primal_value"]),
            "support_map_checked": mapping is not None,
            "support_circulant_degree": None if mapping is None else mapping["degree"],
            "qualifies": tau <= max(item["girth"], item["support_girth"]) - 1,
        })
    seen = set()
    maximum_empty = 0
    new_graph_mutations = 0
    completed_mutations = 0
    for trace in result["trace"]:
        index = trace["record"]
        assert trace["duplicate"] == (index in seen)
        target = records[index]["adjacency"]
        if trace["operation"] == "initial":
            expected = [sorted((u + step) % 78 for step in range(1, 8)) for u in range(78)]
            assert not seen and target == expected
            assert records[index]["fractional_domination"]["optimum"] == result["benchmark"] == "78/7"
            seen.add(index)
            continue
        assert trace["source_record"] in seen
        source = records[trace["source_record"]]["adjacency"]
        if trace["operation"] == "support_restriction":
            assert trace["support"] == records[trace["source_record"]]["primal_support"]
            assert induced(source, trace["support"]) == target
        else:
            completed_mutations += 1
            new_graph_mutations += not trace["duplicate"]
            graph, empty, _, _ = replay_edit(source, trace["edit"])
            maximum_empty = max(maximum_empty, empty)
            if trace["discarded_edit"]:
                assert not trace["edit"]
                _, empty, _, _ = replay_edit(source, trace["discarded_edit"])
                maximum_empty = max(maximum_empty, empty)
            assert all(graph)
            assert safe_count(graph) == trace["initial_safe_arc_count"]
            for u, v in trace["inserted_arc"]:
                assert u != v and v not in graph[u]
                assert distances(graph, v)[u] >= 11
                graph[u].append(v)
            assert [sorted(row) for row in graph] == target
            assert safe_count(graph) == 0
        seen.add(index)
    assert len(seen) == len(records) and completed_mutations == result["completed_mutations"]
    def score(item):
        return (Fraction(item["fractional_domination"]["optimum"]),
                -int(item["least_primal_denominator"] >= 7),
                -len(item["positive_primal_value"]),
                -item["least_primal_denominator"], -item["arc_count"])
    assert score(records[result["best_record"]]) == min(map(score, records))
    if result["stopped_without_support_novelty"]:
        assert completed_mutations == 128
        assert all(item["recognized_circulant_support"] is not None
                   and Fraction(item["fractional_domination"]["optimum"]) >= Fraction(78, 7)
                   for item in records)
    qualified = [item["record"] for item in checked if item["qualifies"]]
    assert bool(result["counterexample"]) == bool(qualified)
    if qualified:
        candidate = json.loads((root / result["counterexample"]["file"]).read_text())
        assert verify_graph_data(candidate)["is_counterexample"]
    return {
        "verified": True, "source_result_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "verifier_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "unique_graph_count": len(records), "completed_mutation_count": completed_mutations,
        "proposal_count": len(result["trace"]), "new_graph_mutation_count": new_graph_mutations,
        "maximum_temporary_empty_row_count": maximum_empty,
        "graph": checked, "best_record": result["best_record"],
        "best_tau": records[result["best_record"]]["fractional_domination"]["optimum"],
        "support_degree_count": dict(sorted(Counter(
            item["recognized_circulant_support"]["degree"]
            for item in records if item["recognized_circulant_support"] is not None).items())),
        "qualifying_record": qualified,
        "scope": "Exact certificates, explicit support isomorphisms and recorded edit safety for this bounded batch; no universal mutation invariant.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = audit(args.result)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"verified": True, "unique_graph_count": report["unique_graph_count"],
                      "completed_mutation_count": report["completed_mutation_count"],
                      "best_tau": report["best_tau"],
                      "support_degree_count": report["support_degree_count"]}, sort_keys=True))
