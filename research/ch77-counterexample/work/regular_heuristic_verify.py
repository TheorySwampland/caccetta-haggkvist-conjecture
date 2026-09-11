"""Standard-library verification of exact-degree search output and certificates."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path

from fractional_search_verify import induced
from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_verify import check_certificate


def audit(path):
    result = json.loads(path.read_text())
    root = path.parent
    raw = (root / result["search_file"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == result["search_file_sha256"]
    search = json.loads(raw)
    assert hashlib.sha256((root / "regular_heuristic.cpp").read_bytes()).hexdigest() == result["search_source_sha256"]
    assert hashlib.sha256((root / "regular_heuristic.py").read_bytes()).hexdigest() == result["script_sha256"]
    for name, digest in result["helper_sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    base = [sorted((u + step) % 78 for step in range(1, 8)) for u in range(78)]
    assert search["state"][0] == {"n": 78, "r": 7, "adjacency": base}
    permutation = list(range(78))
    permutation[0], permutation[1] = permutation[1], permutation[0]
    relabeled = [[] for _ in base]
    for u, row in enumerate(base):
        relabeled[permutation[u]] = sorted(permutation[v] for v in row)
    assert search["permutation_control"] == {"n": 78, "r": 7, "adjacency": relabeled}
    assert len(search["transition"]) == len(search["state"]) - 1
    assert search["completed_iterations"] == search["row_refill_proposals"] + search["cycle_repair_proposals"]
    assert search["recognized_circulant_proposals"] <= search["valid_proposals"] <= search["completed_proposals"] <= search["completed_iterations"]
    for index, transition in enumerate(search["transition"], 1):
        assert transition["target_state"] == index
        source = transition["source_state"]
        assert 0 <= source < index
        graph = [row[:] for row in search["state"][source]["adjacency"]]
        changed = []
        for row in transition["replacement_row"]:
            u = row["source"]
            assert u not in changed and graph[u] != row["target"]
            changed.append(u)
            graph[u] = row["target"]
        assert graph == search["state"][index]["adjacency"]
    expected = [(f"state_{i}", data) for i, data in enumerate(search["state"])]
    expected.append(("permutation_control", search["permutation_control"]))
    assert len(result["record"]) == len(expected)
    checked = []
    for item, (name, data) in zip(result["record"], expected):
        assert item["name"] == name and item["graph"] == data
        graph = data["adjacency"]
        assert len(graph) == 78 and all(len(row) == 7 for row in graph)
        assert item["adjacency_sha256"] == canonical_adjacency_sha256(graph)
        report = verify_graph_data(data)
        assert report == item["verification"] and report["algorithms_agree"]
        assert report["bfs_girth"] >= 12
        certificate = item["fractional_domination"]
        assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
        tau = Fraction(check_certificate(graph, certificate))
        assert tau <= Fraction(78, 7)  # Uniform 1/7 is feasible in every exact-row state.
        indegrees = Counter(v for row in graph for v in row)
        histogram = {str(k): v for k, v in sorted(Counter(indegrees[u] for u in range(78)).items())}
        assert item["indegree_histogram"] == histogram
        assert item["unequal_indegree"] == any(indegrees[u] != 7 for u in range(78))
        primal = list(map(Fraction, certificate["primal"]))
        support = [u for u, value in enumerate(primal) if value > 0]
        assert support == item["primal_support"]
        assert lcm(*(primal[u].denominator for u in support)) == item["least_primal_denominator"]
        assert sorted(set(str(primal[u]) for u in support)) == item["positive_primal_value"]
        supported = induced(graph, support)
        support_report = verify_graph_data({"n": len(supported), "r": min(map(len, supported)),
                                           "adjacency": supported})
        assert support_report["algorithms_agree"] and support_report["bfs_girth"] == item["support_girth"]
        checked.append({"name": name, "tau": str(tau), "girth": report["bfs_girth"],
                        "unequal_indegree": item["unequal_indegree"],
                        "qualifies": tau <= max(report["bfs_girth"], item["support_girth"]) - 1})
    assert search["unequal_indegree_found"] == any(item["unequal_indegree"] for item in result["record"][:-1])
    assert bool(result["counterexample"]) == any(item["qualifies"] for item in checked)
    if result["counterexample"]:
        data = json.loads((root / result["counterexample"]["file"]).read_text())
        assert verify_graph_data(data)["is_counterexample"]
    return {
        "verified": True,
        "result_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "verifier_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "record": checked, "retained_state_count": len(search["state"]),
        "retained_transition_count": len(search["transition"]),
        "search_reported_valid_proposals": search["valid_proposals"],
        "scope": "All retained states, transitions and LP certificates; aggregate rejected-proposal counts remain search instrumentation.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = audit(args.result)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"verified": True, "retained_state_count": report["retained_state_count"],
                      "retained_transition_count": report["retained_transition_count"]}, sort_keys=True))
