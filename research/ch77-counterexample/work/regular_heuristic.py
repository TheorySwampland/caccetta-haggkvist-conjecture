"""Attach exact LP and independent graph certificates to retained search states."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path

from sage.all import version

from fractional_search import covering_certificate, induced
from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_probe import blow_up
from weighted_verify import check_certificate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("search", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.search.read_bytes()
    search = json.loads(raw)
    root = Path(__file__).parent
    records = []
    candidate = None
    graphs = [(f"state_{i}", item) for i, item in enumerate(search["state"])]
    graphs.append(("permutation_control", search["permutation_control"]))
    for name, data in graphs:
        graph = data["adjacency"]
        assert data["n"] == 78 and data["r"] == 7 and all(len(row) == 7 for row in graph)
        report = verify_graph_data(data)
        assert report["algorithms_agree"] and report["bfs_girth"] >= 12
        certificate = covering_certificate(graph)
        assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
        tau = Fraction(check_certificate(graph, certificate))
        indegrees = Counter(v for row in graph for v in row)
        primal = list(map(Fraction, certificate["primal"]))
        support = [u for u, value in enumerate(primal) if value > 0]
        denominator = lcm(*(primal[u].denominator for u in support))
        support_graph = induced(graph, support)
        support_report = verify_graph_data({"n": len(support_graph),
                                           "r": min(map(len, support_graph)),
                                           "adjacency": support_graph})
        record = {
            "name": name, "graph": data, "adjacency_sha256": canonical_adjacency_sha256(graph),
            "verification": report, "fractional_domination": certificate,
            "indegree_histogram": dict(sorted(Counter(indegrees[u] for u in range(78)).items())),
            "unequal_indegree": any(indegrees[u] != 7 for u in range(78)),
            "least_primal_denominator": denominator,
            "positive_primal_value": sorted(set(str(primal[u]) for u in support)),
            "primal_support": support, "support_girth": support_report["bfs_girth"],
        }
        records.append(record)
        if tau <= max(report["bfs_girth"], support_report["bfs_girth"]) - 1:
            weights = [int(primal[u] * denominator) for u in support]
            expanded = blow_up(support_graph, weights)
            data = {"n": len(expanded), "r": denominator, "adjacency": expanded}
            verified = verify_graph_data(data)
            assert verified["is_counterexample"]
            path = root / "regular_heuristic_counterexample.json"
            path.write_text(json.dumps(data, indent=2) + "\n")
            candidate = {"file": path.name, "verification": verified}
    result = {
        "schema_version": 1,
        "search_file": args.search.name,
        "search_file_sha256": hashlib.sha256(raw).hexdigest(),
        "search_source_sha256": hashlib.sha256((root / "regular_heuristic.cpp").read_bytes()).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "helper_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                          for name in ("fractional_search.py", "weighted_probe.py")},
        "sage_version": version(), "record": records, "counterexample": candidate,
        "scope": "Exact certificates for retained states and the relabeling control; rejected proposals are not an exclusion certificate.",
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output), "certified_graphs": len(records),
                      "retained_states": len(search["state"]),
                      "unequal_indegree_found": any(item["unequal_indegree"] for item in records),
                      "tau": [item["fractional_domination"]["optimum"] for item in records]}, sort_keys=True))


if __name__ == "__main__":
    main()
