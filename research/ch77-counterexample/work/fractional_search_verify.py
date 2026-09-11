"""Independent standard-library audit of fractional-search graphs and LPs."""

from __future__ import annotations

import argparse
from collections import Counter, deque
from fractions import Fraction
import hashlib
import json
from pathlib import Path

from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_verify import check_certificate


def distances(graph, source):
    result = [len(graph) + 1] * len(graph)
    result[source] = 0
    queue = deque([source])
    while queue:
        vertex = queue.popleft()
        for target in graph[vertex]:
            if result[target] > len(graph):
                result[target] = result[vertex] + 1
                queue.append(target)
    return result


def safe_count(graph):
    distance = [distances(graph, source) for source in range(len(graph))]
    return sum(u != v and v not in graph[u] and distance[v][u] >= 11
               for u in range(len(graph)) for v in range(len(graph)))


def induced(graph, support):
    mapping = {vertex: index for index, vertex in enumerate(support)}
    return [[mapping[v] for v in graph[u] if v in mapping] for u in support]


def audit(path):
    result = json.loads(path.read_text())
    root = path.parent
    assert hashlib.sha256((root / "fractional_search.py").read_bytes()).hexdigest() == result["script_sha256"]
    assert hashlib.sha256((root / "weighted_probe.py").read_bytes()).hexdigest() == result["lp_helper_sha256"]
    source_bytes = (root / result["source_snapshot_file"]).read_bytes()
    assert hashlib.sha256(source_bytes).hexdigest() == result["source_snapshot_sha256"]
    source = json.loads(source_bytes)
    records = result["record"]
    checked = []
    indegree_zero_records = []
    qualifying_records = []
    disjoint_row_certificates = []
    support_observations = []
    for index, item in enumerate(records):
        graph = item["adjacency"]
        assert item["adjacency_sha256"] == canonical_adjacency_sha256(graph)
        assert item["vertex_count"] == len(graph)
        assert item["arc_count"] == sum(map(len, graph))
        assert item["minimum_outdegree"] == min(map(len, graph))
        assert item["maximum_outdegree"] == max(map(len, graph))
        report = verify_graph_data({"n": len(graph), "r": min(map(len, graph)), "adjacency": graph})
        assert report["algorithms_agree"] and report["bfs_girth"] == item["girth"] >= 12
        certificate = item["fractional_domination"]
        assert Fraction(certificate["demand"]) == 1
        assert Fraction(certificate["lower_weight"]) == 0
        tau = Fraction(check_certificate(graph, certificate))
        dual = list(map(Fraction, item["fractional_domination"]["dual"]))
        if all(value in (0, 1) for value in dual):
            chosen = [v for v, value in enumerate(dual) if value == 1]
            neighborhoods = [set(graph[v]) for v in chosen]
            assert sum(map(len, neighborhoods)) == len(set().union(*neighborhoods))
            disjoint_row_certificates.append({"record": index, "row": chosen,
                                              "lower_bound": len(chosen)})
        if tau <= item["girth"] - 1:
            qualifying_records.append(index)
        primal = list(map(Fraction, certificate["primal"]))
        support = [u for u, value in enumerate(primal) if value > 0]
        support_graph = induced(graph, support)
        support_report = verify_graph_data({"n": len(support_graph),
                                           "r": min(map(len, support_graph)),
                                           "adjacency": support_graph})
        assert support_report["algorithms_agree"]
        support_observations.append({
            "record": index, "support_vertex_count": len(support),
            "positive_primal_value": sorted(set(map(str, (primal[u] for u in support)))),
            "support_girth": support_report["bfs_girth"],
            "primal_reaches_support_counterexample_threshold": tau <= support_report["bfs_girth"] - 1,
        })
        indegrees = Counter(v for row in graph for v in row)
        if any(indegrees[v] == 0 for v in range(len(graph))):
            indegree_zero_records.append(index)
        checked.append({"record": index, "n": len(graph), "arcs": item["arc_count"],
                        "girth": item["girth"], "tau": str(tau),
                        "safe_missing_arc_count": safe_count(graph)})
    for trace in result["trace"]:
        target = records[trace["record"]]["adjacency"]
        if trace["operation"] == "initial":
            base_name = trace["label"].removesuffix("_initial")
            use_support = base_name.endswith("_support")
            if use_support:
                base_name = base_name.removesuffix("_support")
            original = next(item for item in source["baseline"] if item["name"] == base_name)
            graph = original["adjacency"]
            if use_support:
                support = [u for u, value in enumerate(original["fractional_domination"]["primal"])
                           if Fraction(value) > 0]
                graph = induced(graph, support)
            assert [sorted(row) for row in graph] == target
            continue
        graph = [row[:] for row in records[trace["source_record"]]["adjacency"]]
        if trace["operation"] in ("delete_then_saturate", "eject_then_saturate"):
            deleted_vertex = trace["deleted_vertex"]
            if deleted_vertex is not None:
                graph = induced(graph, [u for u in range(len(graph)) if u != deleted_vertex])
            for u, v in trace["deleted_arc"]:
                assert v in graph[u]
                graph[u].remove(v)
            proposal_arc = trace["proposal_arc"]
            if proposal_arc is not None:
                u, v = proposal_arc
                assert u != v and v not in graph[u]
                assert distances(graph, v)[u] >= 11
                graph[u].append(v)
        assert safe_count(graph) == trace["initial_safe_arc_count"]
        for u, v in trace["inserted_arc"]:
            assert u != v and v not in graph[u]
            assert distances(graph, v)[u] >= 11
            graph[u].append(v)
        assert [sorted(row) for row in graph] == target
        assert safe_count(graph) == 0

    regression = result["zero_indegree_regression"]
    graph = regression["adjacency"]
    vertex = regression["zero_indegree_vertex"]
    assert all(vertex not in row for row in graph) and graph[vertex] == [0]
    assert len(graph) == len(regression["fractional_domination"]["primal"]) == 13
    assert Fraction(regression["fractional_domination"]["demand"]) == 1
    assert Fraction(regression["fractional_domination"]["lower_weight"]) == 0
    assert check_certificate(graph, regression["fractional_domination"]) == "12"
    assert Fraction(regression["fractional_domination"]["primal"][vertex]) == 0
    assert verify_graph_data({"n": 13, "r": 1, "adjacency": graph})["bfs_girth"] == 12
    best = records[result["best_record"]]
    assert Fraction(best["fractional_domination"]["optimum"]) == min(
        Fraction(item["fractional_domination"]["optimum"]) for item in records)
    assert result["counterexample_found"] == bool(qualifying_records)
    if qualifying_records:
        data = json.loads((root / "fractional_search_counterexample.json").read_text())
        assert verify_graph_data(data)["is_counterexample"]
    return {
        "verified": True,
        "source_result_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "verifier_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "unique_graph_count": len(records),
        "proposal_count": len(result["trace"]),
        "graph": checked,
        "indegree_zero_record": indegree_zero_records,
        "zero_indegree_regression_passed": True,
        "qualifying_record": qualifying_records,
        "disjoint_outneighborhood_certificate": disjoint_row_certificates,
        "optimal_primal_support_observation": support_observations,
        "best_record": result["best_record"],
        "best_tau": best["fractional_domination"]["optimum"],
        "scope": "Each stored graph and its exact optimum, plus recorded insertions and saturation; no unsearched-base exclusion.",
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
                      "indegree_zero_record": report["indegree_zero_record"]}, sort_keys=True))
