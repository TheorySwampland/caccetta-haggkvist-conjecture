"""Exact arithmetic and finite controls for the critical-four proof; no solver."""

from collections import Counter
from fractions import Fraction
import hashlib
from itertools import combinations, product
import json
from math import gcd
from pathlib import Path


HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def arithmetic_cases():
    answer = []
    for b in range(1, 7):
        for q in range(2, 4):
            for p in range(1, q):
                if gcd(p, q) != 1:
                    continue
                for t in range(p, (b - 1) // 2 + 1):
                    D = p + q * t
                    tau = Fraction(4 * p + b * q, D)
                    if tau < Fraction(10, 3):
                        answer.append({"b": b, "p": p, "q": q, "t": t,
                                       "D": D, "tau": str(tau)})
    assert [(r["b"], r["p"], r["q"], r["t"]) for r in answer] == [
        (3, 1, 3, 1), (5, 1, 2, 2), (5, 1, 3, 2),
        (5, 2, 3, 2), (6, 1, 2, 2), (6, 1, 3, 2), (6, 2, 3, 2)]
    return answer


def entry_pair(head):
    return {(head - 2) % 4, (head - 1) % 4}


def return_controls():
    windows = 0
    for imask in range(16):
        I = {v for v in range(4) if imask >> v & 1}
        for bmask in range(1, 16):
            B = {v for v in range(4) if bmask >> v & 1}
            # Two new arcs plus the forward C4 return must have length >=4.
            safe = all(2 + (i - h) % 4 >= 4 for i in I for h in B)
            if safe:
                assert len(I) <= 2
                if len(I) == 2:
                    assert len(B) == 1 and I == entry_pair(next(iter(B)))
                if len(B) >= 3:
                    assert not I
            windows += 1
    two_head_patterns = []
    for heads in product(range(4), repeat=2):
        degree = [sum(i in entry_pair(h) for h in heads) for i in range(4)]
        if degree == [1] * 4:
            assert (heads[0] - heads[1]) % 4 == 2
            assert heads[1] in entry_pair(heads[0])
            two_head_patterns.append(list(heads))
    four_head_patterns = []
    for heads in product(range(4), repeat=4):
        degree = [sum(i in entry_pair(h) for h in heads) for i in range(4)]
        if degree != [2] * 4:
            continue
        for u, h in enumerate(heads):
            allowed = [v for v, j in enumerate(heads) if v != u and j not in entry_pair(h)]
            assert len(allowed) == 1
        common = set(range(4))
        for h in heads:
            common &= {h, (h + 1) % 4}
        assert not common
        four_head_patterns.append(list(heads))
    three_double_two_single_patterns = []
    for heads in product(range(4), repeat=3):
        for singles in product(range(4), repeat=2):
            degree = [sum(i in entry_pair(h) for h in heads) + singles.count(i)
                      for i in range(4)]
            if degree == [2] * 4:
                assert singles[0] % 2 != singles[1] % 2
                assert singles[0] != singles[1]
                three_double_two_single_patterns.append(
                    {"double_heads": list(heads), "single_entries": list(singles)})
    return {"entry_head_mask_cases": windows,
            "two_double_patterns_checked": 4 ** 2,
            "two_double_balanced_patterns": two_head_patterns,
            "four_double_patterns_checked": 4 ** 4,
            "four_double_balanced_patterns": four_head_patterns,
            "three_double_two_single_patterns_checked": 4 ** 5,
            "three_double_two_single_balanced_patterns": three_double_two_single_patterns}


def five_vertex_control():
    pairs = list(combinations(range(5), 2))
    histogram = Counter()
    cases = 0
    for absent in [None] + list(range(len(pairs))):
        present = [pair for i, pair in enumerate(pairs) if i != absent]
        for directions in product(range(2), repeat=len(present)):
            rows = [set() for _ in range(5)]
            for (u, v), reverse in zip(present, directions):
                if reverse:
                    u, v = v, u
                rows[u].add(v)
            positive = all(rows)
            triangle = any(u in rows[w] for u in range(5)
                           for v in rows[u] for w in rows[v])
            assert not positive or triangle
            histogram[f"positive_outdegree={positive},triangle={triangle}"] += 1
            cases += 1
    assert cases == 6144
    return {"oriented_graphs_with_at_least_nine_arcs": cases,
            "histogram": dict(sorted(histogram.items())),
            "positive_outdegree_triangle_free": 0}


def report():
    catalogue_path = HERE / "direction_core_search.json"
    gate_path = HERE / "direction_spectrum_gate.json"
    catalogue = json.loads(catalogue_path.read_text())
    gate = json.loads(gate_path.read_text())
    for source in (catalogue, gate):
        for name, sha in source["source_sha256"].items():
            assert digest(HERE / name) == sha, name
    spectra = catalogue["surviving_spectra"]
    assert len(spectra) == 336
    arithmetic = arithmetic_cases()
    allowed_arithmetic = {(r["b"], r["p"], r["q"], r["t"]) for r in arithmetic}
    gate_by_index = {r["frozen_spectrum_index"]: r for r in gate["records"]}
    records = []
    reasons = Counter()
    low_details = Counter()
    unexcluded = []
    for index, spectrum in enumerate(spectra):
        a = spectrum["low_multiplicity"]
        b = spectrum["high_multiplicity"]
        p = spectrum["primitive_low"]
        q = spectrum["primitive_high"]
        D = spectrum["denominator"]
        types = [tuple(pair) for pair in spectrum["tight_row_types"]]
        transversals = [(s + t, s, t) for s in range(a + 1) for t in range(b + 1)
                        if all(u > a - s or v > b - t for u, v in types)]
        minimum = min(t[0] for t in transversals)
        compositions = [[s, t] for size, s, t in transversals if size == minimum]
        assert minimum == gate_by_index[index]["transversal"]["minimum"]
        assert compositions == gate_by_index[index]["transversal"]["minimum_class_compositions"]
        if minimum != 4:
            if minimum > 4:
                unexcluded.append(index)
            continue
        record = {"frozen_spectrum_index": index,
                  "parameter": {"a": a, "b": b, "p": p, "q": q, "D": D},
                  "all_four_transversal_compositions": compositions}
        if any(0 < s < 4 for s, t in compositions):
            reason = "mixed_composition"
            record["witness_composition"] = next(pair for pair in compositions if 0 < pair[0] < 4)
        elif any((s == 4 and a > 4) or (t == 4 and b > 4) for s, t in compositions):
            reason = "class_larger_than_four"
            record["witness_composition"] = next(
                pair for pair in compositions if (pair[0] == 4 and a > 4) or (pair[1] == 4 and b > 4))
        elif any(t == 4 for s, t in compositions):
            reason = "full_high_class"
            assert b == 4
        else:
            reason = "full_low_class"
            assert a == 4 and compositions == [[4, 0]]
            if D < p or (D - p) % q or ((1, (D - p) // q) not in types):
                detail = "no_cycle_owner_row"
            else:
                t = (D - p) // q
                record["outside_heads_per_cycle_owner"] = t
                other = [pair for pair in types if pair != (1, t)]
                assert other
                assert q <= 3 and t >= p
                if 4 * t > 2 * (b - 1):
                    detail = "alternative_owner_entry_capacity"
                else:
                    assert (b, p, q, t) in allowed_arithmetic
                    if b == 3:
                        detail = "two_opposite_double_entries"
                    elif b == 5:
                        detail = "four_double_entries"
                    else:
                        assert b == 6
                        detail = "five_normal_owner_cycle"
            record["low_class_exclusion"] = detail
            low_details[detail] += 1
        record["exclusion"] = reason
        reasons[reason] += 1
        records.append(record)
    assert len(records) == 127
    assert len(unexcluded) == 88
    assert dict(reasons) == {"mixed_composition": 90, "class_larger_than_four": 12,
                            "full_high_class": 16, "full_low_class": 9}
    return {
        "scope": "Minimum-order unrestricted threshold core; at most ten vertices; girth >=4; "
                 "nonsingular adjacency; exactly two positive tight cover values; tau <10/3; "
                 "complete tight row domain with size at most n-3.",
        "target_solver_calls": 0, "target_row_assignment_enumerations": 0,
        "input_spectrum_count": len(spectra),
        "critical_four_excluded": len(records),
        "exclusion_histogram": dict(sorted(reasons.items())),
        "full_low_class_exclusion_histogram": dict(sorted(low_details.items())),
        "arithmetic_cases": arithmetic, "records": records,
        "earlier_transversal_at_most_three_exclusions": 121,
        "combined_excluded_spectra": 248,
        "remaining_spectrum_count": len(unexcluded),
        "remaining_spectrum_indices": unexcluded,
        "remaining_benchmark_only_spectra": sum(
            Fraction(spectra[i]["objective"]) > 3 for i in unexcluded),
        "remaining_labeled_row_choice_product_sum": sum(
            spectra[i]["labeled_row_choice_product"] for i in unexcluded),
        "return_controls": return_controls(), "five_vertex_control": five_vertex_control(),
        "source_sha256": {name: digest(HERE / name) for name in (
            "direction_spectrum_structure.py", "direction_spectrum_structure.md",
            "direction_spectrum_gate.py", "direction_spectrum_gate.md", "direction_spectrum_gate.json",
            "direction_core_search.py", "direction_core_search.md", "direction_core_search.json")}
    }


if __name__ == "__main__":
    result = report()
    (HERE / "direction_spectrum_structure.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("records", "return_controls", "remaining_spectrum_indices",
                                     "source_sha256", "arithmetic_cases")}, indent=2))
