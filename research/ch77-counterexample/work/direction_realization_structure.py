"""Rational five-transversal inequality on frozen row domains, without a solver."""

from collections import Counter, deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from pathlib import Path


HERE = Path(__file__).resolve().parent


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def score(degree):
    assert 1 <= degree <= 4
    return min(degree - 1, 2)


def coefficient(a, b, s, t, u, v, owner_class):
    """Unconditional probabilities: owner is selected and has internal degree d."""
    probabilities = [F(0) for _ in range(5)]
    if owner_class == "low":
        assert u <= a - 1
        if s == 0:
            return probabilities
        A, B, S, T, inclusion = a - 1, b, s - 1, t, F(s, a)
    else:
        assert owner_class == "high" and v <= b - 1
        if t == 0:
            return probabilities
        A, B, S, T, inclusion = a, b - 1, s, t - 1, F(t, b)
    denominator = choose(A, S) * choose(B, T)
    assert denominator
    for i in range(S + 1):
        for j in range(T + 1):
            numerator = (choose(u, i) * choose(A - u, S - i)
                         * choose(v, j) * choose(B - v, T - j))
            probabilities[i + j] += inclusion * F(numerator, denominator)
    assert sum(probabilities) == inclusion
    assert probabilities[0] == 0  # Every selected owner row meets this transversal.
    return probabilities


def direct_coefficient(a, b, s, t, u, v, owner_class):
    """Independent column-subset sum for a single fixed canonical row."""
    owner = 0 if owner_class == "low" else a
    lows = [x for x in range(a) if x != owner]
    highs = [x for x in range(a, a + b) if x != owner]
    row = set(lows[:u] + highs[:v])
    assert len(row) == u + v and owner not in row
    counts = [0] * 5
    total = 0
    for L in combinations(range(a), s):
        for H in combinations(range(a, a + b), t):
            T = set(L + H)
            if owner in T:
                degree = len(row & T)
                assert degree
                counts[degree] += 1
            total += 1
    assert total == choose(a, s) * choose(b, t)
    return [F(value, total) for value in counts], total


def graph_girth(rows):
    answer = None
    for start in range(len(rows)):
        distance = {start: 0}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in rows[u]:
                if v == start:
                    length = distance[u] + 1
                    answer = length if answer is None else min(answer, length)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return answer


def controls():
    examples = [
        [[1], [2], [3], [4], [0]],
        [[1], [2], [3], [0], [0, 1]],
        [[1], [2], [3], [0], [0, 1, 2]],
        [[1, 4], [2], [3], [0], [1, 2]],
        [[1], [2], [3], [0], [0, 1, 2, 3]],
    ]
    expected = [(1, 1, 1, 1, 1), (2, 1, 1, 1, 1),
                (3, 1, 1, 1, 1), (2, 2, 1, 1, 1), (4, 1, 1, 1, 1)]
    records = []
    for rows, profile in zip(examples, expected):
        assert all(row and u not in row and len(row) == len(set(row))
                   for u, row in enumerate(rows))
        girth = graph_girth(rows)
        assert girth >= 4
        assert tuple(sorted(map(len, rows), reverse=True)) == profile
        total = sum(score(len(row)) for row in rows)
        assert total <= 2
        records.append({"adjacency": rows, "girth": girth,
                        "outdegree_profile": list(profile), "branch_score": total})
    return {"fixed_control_graphs": records, "control_graph_searches": 0}


def digest(name):
    return sha256((HERE / name).read_bytes()).hexdigest()


def report():
    source = json.loads((HERE / "direction_core_search.json").read_text())
    combined = json.loads((HERE / "direction_spectrum_combined.json").read_text())
    gate = json.loads((HERE / "direction_spectrum_gate.json").read_text())
    for result in (source, combined, gate):
        for name, expected in result["source_sha256"].items():
            assert digest(name) == expected, name
    spectra = source["surviving_spectra"]
    indices = combined["remaining_spectrum_indices"]
    assert len(indices) == 81
    coefficients_checked = 0
    explicit_subsets_checked = 0
    composition_count = 0
    records = []
    for index in indices:
        spectrum = spectra[index]
        a, b = spectrum["low_multiplicity"], spectrum["high_multiplicity"]
        p, q, D = (spectrum["primitive_low"], spectrum["primitive_high"],
                   spectrum["denominator"])
        assert q < D
        types = [tuple(row) for row in spectrum["tight_row_types"]]
        assert all(p * u + q * v == D and 1 <= u + v <= a + b - 3 for u, v in types)
        assert all(u + v >= 2 for u, v in types)
        compositions = [(s, 5 - s) for s in range(max(0, 5 - b), min(a, 5) + 1)
                        if all(u > a - s or v > b - (5 - s) for u, v in types)]
        gate_record = gate["records"][index]
        assert gate_record["frozen_spectrum_index"] == index
        if compositions:
            assert gate_record["transversal"]["minimum"] == 5
            assert [list(pair) for pair in compositions] == (
                gate_record["transversal"]["minimum_class_compositions"])
        else:
            assert gate_record["transversal"]["minimum"] > 5
        tests = []
        for s, t in compositions:
            composition_count += 1
            by_class = {}
            minima = {}
            for owner_class in ("low", "high"):
                available = [(u, v) for u, v in types if
                             (u <= a - 1 if owner_class == "low" else v <= b - 1)]
                assert available
                row_records = []
                for u, v in available:
                    probabilities = coefficient(a, b, s, t, u, v, owner_class)
                    independently, count = direct_coefficient(a, b, s, t, u, v, owner_class)
                    assert probabilities == independently
                    coefficients_checked += 1
                    explicit_subsets_checked += count
                    value = sum(probabilities[d] * score(d) for d in range(1, 5))
                    row_records.append({"type": [u, v],
                                        "owner_selected_internal_degree_probabilities": [
                                            str(x) for x in probabilities],
                                        "expected_branch_score": str(value)})
                minimum = min(F(r["expected_branch_score"]) for r in row_records)
                minima[owner_class] = minimum
                by_class[owner_class] = {
                    "all_loopless_row_types": row_records,
                    "minimum": str(minimum),
                    "minimizing_types": [r["type"] for r in row_records
                                        if F(r["expected_branch_score"]) == minimum]}
            lower = a * minima["low"] + b * minima["high"]
            tests.append({"transversal_composition": [s, t], "owner_class": by_class,
                          "lower_bound": str(lower), "upper_bound": "2",
                          "excluded": lower > 2})
        excluded = any(t["excluded"] for t in tests)
        witness = next((t["transversal_composition"] for t in tests if t["excluded"]), None)
        records.append({"frozen_spectrum_index": index,
                        "parameter": {"a": a, "b": b, "p": p, "q": q, "D": D},
                        "objective": spectrum["objective"],
                        "minimum_transversal": gate_record["transversal"]["minimum"],
                        "tests": tests, "excluded": excluded,
                        "first_excluding_composition": witness})
    rejected = [r["frozen_spectrum_index"] for r in records if r["excluded"]]
    passing = [r["frozen_spectrum_index"] for r in records if not r["excluded"]]
    expected_rejected = [
        15, 21, 53, 56, 63, 65, 70, 75, 85, 124, 134,
        138, 150, 153, 156, 163, 170, 175, 183, 190, 200,
        206, 239, 263, 268, 285, 298, 302, 307, 320, 324,
        328, 331]
    assert rejected == expected_rejected
    assert len(passing) == 48
    assert all(F(spectra[i]["objective"]) <= 3 for i in rejected)
    no_five = sum(not r["tests"] for r in records)
    assert no_five == 25
    return {
        "scope": "Frozen 81 remaining two-weight minimum-order strict-threshold core spectra; "
                 "girth >=4, order <=10, tau <10/3. Each rejection excludes all row "
                 "assignments in that complete domain, without needing invertibility.",
        "input_spectrum_count": len(indices), "excluded_spectrum_count": len(rejected),
        "remaining_spectrum_count": len(passing), "excluded_spectrum_indices": rejected,
        "remaining_spectrum_indices": passing,
        "remaining_benchmark_only_spectra": sum(F(spectra[i]["objective"]) > 3 for i in passing),
        "remaining_with_no_universal_five_set": no_five,
        "remaining_with_universal_five_set": len(passing) - no_five,
        "remaining_transversal_histogram": dict(sorted(Counter(
            gate["records"][i]["transversal"]["minimum"] for i in passing).items())),
        "universal_five_compositions_checked": composition_count,
        "rational_coefficients_independently_checked": coefficients_checked,
        "explicit_column_subsets_in_coefficient_controls": explicit_subsets_checked,
        "target_solver_calls": 0, "target_adjacency_assignments_enumerated": 0,
        "row_count_histograms_enumerated": 0,
        "passing_spectra_are_only_necessary_survivors": True,
        "records": records, "controls": controls(),
        "source_sha256": {name: digest(name) for name in (
            "direction_realization_structure.py", "direction_realization_structure.md",
            "direction_spectrum_combined.py", "direction_spectrum_combined.json",
            "direction_core_search.py", "direction_core_search.md", "direction_core_search.json",
            "direction_spectrum_gate.py", "direction_spectrum_gate.md", "direction_spectrum_gate.json")}
    }


if __name__ == "__main__":
    result = report()
    (HERE / "direction_realization_structure.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("records", "controls", "source_sha256",
                                     "remaining_spectrum_indices")}, indent=2))
