"""Verify stored weighted certificates using exact standard-library arithmetic."""

from collections import deque
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys


def check_graph(graph):
    n = len(graph)
    for v, row in enumerate(graph):
        assert len(row) == len(set(row)) and v not in row
        assert all(type(u) is int and 0 <= u < n and v not in graph[u] for u in row)
    cycle = n + 1
    for source in range(n):
        found = {source: 0}
        queue = deque([source])
        while queue:
            v = queue.popleft()
            for u in graph[v]:
                if u == source:
                    cycle = min(cycle, found[v] + 1)
                elif u not in found:
                    found[u] = found[v] + 1
                    queue.append(u)
    return cycle


def check_certificate(graph, certificate):
    n = len(graph)
    demand = Fraction(certificate["demand"])
    lower = Fraction(certificate["lower_weight"])
    x = list(map(Fraction, certificate["primal"]))
    y = list(map(Fraction, certificate["dual"]))
    assert len(x) == len(y) == n
    assert all(value >= lower for value in x)
    assert all(sum(x[u] for u in row) >= demand for row in graph)
    assert all(value >= 0 for value in y)
    for u in range(n):
        assert sum(y[v] for v in range(n) if u in graph[v]) <= 1
    dual_value = n * lower + sum(
        (demand - lower * len(row)) * y[v] for v, row in enumerate(graph)
    )
    assert sum(x) == dual_value == Fraction(certificate["optimum"])
    return str(dual_value)


def main():
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name("weighted_result.json")
    record = json.loads(path.read_text())
    probe = path.with_name("weighted_probe.py")
    assert hashlib.sha256(probe.read_bytes()).hexdigest() == record["script_sha256"]
    example = record["published_example"]
    assert check_graph(example["adjacency"]) == example["girth"] == 3
    assert check_certificate(example["adjacency"], example["fractional_domination"]) == "8/3"
    example_weight = example["demand_7_integer_witness"]
    assert all(type(w) is int and 1 <= w <= 7 for w in example_weight)
    assert sum(example_weight) == example["demand_7_integer_minimum"] == 19
    assert all(sum(example_weight[u] for u in row) >= 7 for row in example["adjacency"])
    # The exact LP lower bound 7*(8/3) rounds up to the integer witness19.
    assert (7 * 8 + 3 - 1) // 3 == 19
    for item in record["regular_circulant_family"]:
        n, degree = item["base_vertex_count"], item["base_degree"]
        assert n == 11 * degree + 1
        assert Fraction(item["fractional_domination_optimum"]) == Fraction(n, degree)
        weight = item["integer_weight_witness"]
        assert len(weight) == n and all(type(w) is int and 1 <= w <= 7 for w in weight)
        assert all(sum(weight[(v + j) % n] for j in range(1, degree + 1)) >= 7 for v in range(n))
        assert sum(weight) == (7 * n + degree - 1) // degree == item["positive_integer_weight_minimum_for_demand_7"]
        assert item["lift_girth"] == 12
    checked = []
    deleted = [[(v + j) % 78 - 1 for j in range(1, 8) if (v + j) % 78 != 0] for v in range(1, 78)]
    maximal = [row[:] for row in deleted]
    for j in range(1, 10):
        maximal[7 * j - 1].append(7 * j + 7)
    for item in record["baseline"]:
        graph = item["adjacency"]
        if item["name"] == "deleted78":
            assert graph == deleted
        elif item["name"] == "maximal_deleted78_extension":
            assert graph == maximal
        assert check_graph(graph) == item["girth"] == 12
        assert len(graph) == item["vertex_count"]
        encoded = json.dumps(graph, separators=(",", ":")).encode()
        assert hashlib.sha256(encoded).hexdigest() == item["adjacency_sha256"]
        tau = check_certificate(graph, item["fractional_domination"])
        positive = check_certificate(graph, item["positive_weight_demand_7_relaxation"])
        integer_witness = list(map(Fraction, item["positive_weight_demand_7_relaxation"]["primal"]))
        assert all(w.denominator == 1 and 1 <= w <= 7 for w in integer_witness)
        assert Fraction(tau) > 11 and Fraction(positive) > 77
        checked.append({"name": item["name"], "tau": tau, "positive_demand_7_lower_bound": positive})
    heuristic_path = path.with_name("heuristic_ejection_best.json")
    heuristic_bytes = heuristic_path.read_bytes()
    current_match = hashlib.sha256(heuristic_bytes).hexdigest() == record["heuristic_source_file_sha256"]
    if current_match:
        heuristic_record = next(item for item in record["baseline"] if item["name"] == "heuristic_ejection_best")
        assert json.loads(heuristic_bytes)["adjacency"] == heuristic_record["adjacency"]
    print(json.dumps({
        "verified": True,
        "checked": checked,
        "heuristic_source_snapshot_matches_current_file": current_match,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
