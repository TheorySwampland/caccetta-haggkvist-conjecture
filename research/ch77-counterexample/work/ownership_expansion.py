"""Exact incidence-expansion certificate bounding every frozen50 ownership's girth."""

from __future__ import annotations

import argparse
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from pathlib import Path
import platform
import time


def union_profile(rows):
    masks = [sum(1 << v for v in row) for row in rows]
    result = []
    for size in range(1, 5):
        minimum, witness, tested = len(rows) + 1, None, 0
        for indices in combinations(range(len(rows)), size):
            union = 0
            for i in indices:
                union |= masks[i]
            tested += 1
            count = union.bit_count()
            if count < minimum:
                minimum, witness = count, list(indices)
        assert tested == comb(len(rows), size)
        result.append({"size": size, "minimum_union": minimum,
                       "witness_indices": witness, "subsets_tested": tested})
    return result


def leading_minors(matrix):
    """Fraction-free elimination, without pivoting or row swaps."""
    a = [row[:] for row in matrix]
    previous, minors = 1, []
    for k in range(len(a)):
        pivot = a[k][k]
        assert pivot > 0
        minors.append(pivot)
        for i in range(k + 1, len(a)):
            for j in range(k + 1, len(a)):
                value, remainder = divmod(a[i][j] * pivot - a[i][k] * a[k][j], previous)
                assert remainder == 0
                a[i][j] = value
        for i in range(k + 1, len(a)):
            a[i][k] = 0
        previous = pivot
    return minors


def verify_positive_by_schur(matrix, minors):
    """Independent rational Schur-complement check of the stored minor sequence."""
    a = [[F(value) for value in row] for row in matrix]
    previous_minor = 1
    for k in range(len(a)):
        pivot = a[k][k]
        assert pivot == F(minors[k], previous_minor) and pivot > 0
        for i in range(k + 1, len(a)):
            for j in range(i, len(a)):
                value = a[i][j] - a[i][k] * a[k][j] / pivot
                a[i][j] = a[j][i] = value
        previous_minor = minors[k]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("direction_duality_result.json"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = time.perf_counter()
    raw = args.input.read_bytes()
    data = json.loads(raw)
    rows = data["set_system"]
    assert len(rows) == 50
    assert all(row == sorted(set(row)) and all(0 <= v < 50 for v in row) for row in rows)
    incidence_hash = sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
    assert incidence_hash == data["incidence_sha256"]
    assert incidence_hash == "e2c15191e2e9758b73255a5bc1bc7fde798169d081dc39e2cb40dab6bf4388ec"
    columns = [[i for i, row in enumerate(rows) if v in row] for v in range(50)]
    quotient = [[1, 3], [3, 2]]
    for i, row in enumerate(rows):
        assert [sum(v // 25 == j for v in row) for j in range(2)] == quotient[i // 25]
    for v, column in enumerate(columns):
        assert [sum(i // 25 == j for i in column) for j in range(2)] == [quotient[j][v // 25] for j in range(2)]
    row_profile, column_profile = union_profile(rows), union_profile(columns)
    assert [r["minimum_union"] for r in row_profile] == [4, 6, 8, 10]
    assert [r["minimum_union"] for r in column_profile] == [4, 6, 8, 10]
    basis = [(i, 24) for i in range(24)] + [(i, 49) for i in range(25, 49)]
    gram = [[int(i == j) + int(a == b) for j, (_, b) in enumerate(basis)]
            for i, (_, a) in enumerate(basis)]
    image = [[int(v in row) - int(anchor in row) for v, anchor in basis] for row in rows]
    image_gram = [[sum(row[i] * row[j] for row in image) for j in range(48)] for i in range(48)]
    psd_matrix = [[27 * gram[i][j] - 2 * image_gram[i][j] for j in range(48)] for i in range(48)]
    assert all(psd_matrix[i][j] == psd_matrix[j][i] for i in range(48) for j in range(48))
    minors = leading_minors(psd_matrix)
    verify_positive_by_schur(psd_matrix, minors)
    cardinality = []
    for size in range(1, 51):
        cases = []
        for a in range(max(0, size - 25), min(size, 25) + 1):
            b = size - a
            numerator = 50 * (4 * a + 5 * b) ** 2
            denominator = 2 * (10 * a * a + 18 * a * b + 13 * b * b) + 27 * (25 * size - a * a - b * b)
            assert denominator > 0
            bound = (numerator + denominator - 1) // denominator
            cases.append({"a": a, "b": b, "ratio_numerator": numerator,
                          "ratio_denominator": denominator, "union_lower_bound": bound})
        cardinality.append({"size": size, "spectral_lower_bound": min(c["union_lower_bound"] for c in cases),
                            "all_class_count_cases": cases})
    envelopes = []
    for profile in (row_profile, column_profile):
        envelope = [0]
        for record in cardinality:
            size = record["size"]
            exact_small = profile[size - 1]["minimum_union"] if size <= 4 else 0
            envelope.append(max(envelope[-1], record["spectral_lower_bound"], exact_small))
        envelopes.append(envelope)
    balls = []
    for envelope in envelopes:
        sequence = [0]
        for radius in range(1, 6):
            sequence.append(envelope[sequence[-1] + 1])
        assert sequence == [0, 4, 10, 15, 20, 26]
        balls.append(sequence)
    assert balls[0][5] + balls[1][5] == 52 > 49
    result = {"scope": "Every row permutation of this exact50 incidence has directed girth at most10",
              "python": platform.python_version(),
              "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "input_file": args.input.name, "input_sha256": sha256(raw).hexdigest(),
              "incidence_sha256": incidence_hash, "set_system": rows,
              "block_size": 25, "block_degree_matrix": quotient,
              "row_union_profile": row_profile, "column_union_profile": column_profile,
              "exact_subsets_tested": sum(r["subsets_tested"] for p in (row_profile, column_profile) for r in p),
              "complement_basis_column_minus_anchor": [list(pair) for pair in basis],
              "complement_squared_norm_bound": "27/2",
              "psd_matrix_27G_minus_2C": psd_matrix,
              "positive_leading_principal_minors": minors,
              "independent_rational_schur_check": True,
              "all_cardinality_bounds": cardinality,
              "row_union_monotone_lower_envelope": envelopes[0],
              "column_union_monotone_lower_envelope": envelopes[1],
              "positive_outball_lower_bounds": balls[0],
              "positive_inball_lower_bounds": balls[1],
              "collision_radii": [5, 5], "positive_ball_sum": 52,
              "available_nonroot_vertices": 49, "universal_girth_upper_bound": 10,
              "elapsed_seconds": time.perf_counter() - started}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"passed": True, "subsets_tested": result["exact_subsets_tested"],
                      "positive_minor_count": len(minors), "norm_squared_bound": "27/2",
                      "positive_ball_sequence": balls[0], "girth_upper_bound": 10,
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
