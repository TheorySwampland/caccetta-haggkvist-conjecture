"""Exact port-routing controls and parameter gates; no target wiring search."""

from fractions import Fraction
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import time

from verify import verify_graph_data
from verify_weighted import verify_weighted_data
from weighted_verify import check_certificate


def add(a, b, q):
    return (a + b) % 3 if q == 3 else a ^ b


def multiply(a, b, q):
    if q == 3:
        return a * b % 3
    value = 0
    while b:
        if b & 1:
            value ^= a
        b >>= 1
        a <<= 1
        if a & 4:
            a ^= 7  # a^2+a+1=0 in GF(4).
    return value


def geometry(q):
    assert q in (3, 4)
    # Canonical nonzero vectors: their first nonzero coordinate equals1.
    points = [v for v in product(range(q), repeat=3) if any(v)
              and next(x for x in v if x) == 1]
    lines = []
    for normal in points:
        row = []
        for i, point in enumerate(points):
            dot = 0
            for a, b in zip(normal, point):
                dot = add(dot, multiply(a, b, q), q)
            if dot == 0:
                row.append(i)
        lines.append(row)
    d, degree = q * q + q + 1, q * q
    assert len(points) == d and all(len(line) == q + 1 for line in lines)
    assert all(sum(v in line for line in lines) == q + 1 for v in range(d))
    assert all(len(set(lines[i]) & set(lines[j])) == 1 for i in range(d) for j in range(i))
    assert all(sum(a in line and b in line for line in lines) == 1 for a, b in combinations(range(d), 2))
    rows = [[v for v in range(d) if v not in line] for line in lines]
    assert all(len(row) == degree for row in rows)
    assert all((j in rows[i]) == (i in rows[j]) for i in range(d) for j in range(d))
    assert all(len(set(rows[i]) & set(rows[j])) == (degree if i == j else degree - q)
               for i in range(d) for j in range(d))
    # A hitting set for complement rows is a point set contained in no line.
    assert all(any(not set(choice) & set(row) for row in rows)
               for size in (1, 2) for choice in combinations(range(d), size))
    transversal = next(list(choice) for choice in combinations(range(d), 3)
                       if all(set(choice) & set(row) for row in rows))
    through_first = [i for i, line in enumerate(lines) if 0 in line]
    profile = [0, degree] + [d - 1] * q + [d] * (d - q - 1)
    assert len(profile) == d + 1
    witnesses = [[]]
    for k in range(1, d + 1):
        selected = [0] if k == 1 else through_first[:k] if k <= q + 1 else list(range(k))
        union = sorted({v for i in selected for v in rows[i]})
        assert len(selected) == k and len(union) == profile[k]
        witnesses.append({"selected_rows": selected, "union_columns": union})
    return {"q": q, "dimension": d, "degree": degree, "point_vectors": points,
            "incidence_lines": lines, "complement_rows": rows,
            "fractional_covering_optimum": str(Fraction(d, degree)),
            "primal": [str(Fraction(1, degree))] * d,
            "dual": [str(Fraction(1, degree))] * d,
            "gram_diagonal": degree, "gram_off_diagonal": degree - q,
            "gram_eigenvalue_constant": degree * degree, "gram_eigenvalue_orthogonal": q,
            "minimum_transversal": 3, "transversal": transversal,
            "minimum_incoming_and_outgoing_union_profile": profile,
            "profile_attainment": witnesses}


def minimum_union_profile(blocks):
    dp = {0: (0, [])}
    for block in blocks:
        updated = {}
        for old_size, (old_value, allocation) in dp.items():
            for k, value in enumerate(block["minimum_incoming_and_outgoing_union_profile"]):
                total = old_size + k
                candidate = (old_value + value, allocation + [k])
                if total not in updated or candidate < updated[total]:
                    updated[total] = candidate
        dp = updated
    return [{"size": k, "minimum_union": dp[k][0], "block_allocation": dp[k][1]} for k in sorted(dp)]


def run():
    started = time.monotonic()
    local = {q: geometry(q) for q in (3, 4)}
    types = [3] * 3 + [4] * 5
    blocks = [local[q] for q in types]
    offsets, rows, x, integer_weights, transversal = [], [], [], [], []
    for block in blocks:
        offset = len(rows)
        offsets.append(offset)
        rows.extend([[offset + v for v in row] for row in block["complement_rows"]])
        x.extend([Fraction(1, block["degree"])] * block["dimension"])
        integer_weights.extend([144 // block["degree"]] * block["dimension"])
        transversal.extend(offset + v for v in block["transversal"])
    assert len(rows) == 144 and len(integer_weights) == 144
    assert all(sum(integer_weights[v] for v in row) == 144 for row in rows)
    assert sum(integer_weights) == 1569 and sum(x) == Fraction(523, 48) < 11
    assert all(sum(x[v] for v in row) == 1 for row in rows)
    assert all(sum(x[i] for i, row in enumerate(rows) if v in row) == 1 for v in range(144))
    normalized_frobenius_squared = sum(x[v] ** 2 for row in rows for v in row)
    assert normalized_frobenius_squared == Fraction(523, 48)
    assert normalized_frobenius_squared == 8 + Fraction(36, 27) + Fraction(100, 64)
    assert len(transversal) == 24 and all(set(transversal) & set(row) for row in rows)
    profile = minimum_union_profile(blocks)
    assert profile[9]["minimum_union"] == profile[13]["minimum_union"] == 13
    assert profile[21]["minimum_union"] == 21
    ball = [0]
    for _ in range(11):
        ball.append(profile[ball[-1] + 1]["minimum_union"])
    assert ball == [0, 9, 13, 21, 26, 34, 39, 42, 47, 55, 60, 63]
    collision_maximum = max(ball[a] + ball[b] for a in range(12) for b in range(12 - a))
    collision_pairs = [[a, b] for a in range(12) for b in range(12 - a)
                       if ball[a] + ball[b] == collision_maximum]
    assert collision_maximum == 73 and collision_pairs == [[5, 6], [6, 5]]
    counts = [[0] * 8 for _ in range(8)]
    for i, j in combinations(range(3), 2):
        counts[i][j] = counts[j][i] = 2
    for i in range(3):
        for j in range(5):
            counts[i][j + 3] = counts[j + 3][i] = 1 if i == j else 2
    for i, j in combinations(range(3, 8), 2):
        counts[i][j] = counts[j][i] = 3 if (i, j) == (6, 7) else 4
    sizes = [b["dimension"] for b in blocks]
    assert [sum(row) for row in counts] == sizes
    assert [sum(row[j] for row in counts) for j in range(8)] == sizes
    assert all(counts[i][i] <= 2 for i in range(8))
    for i, j in combinations(range(8), 2):
        a, b = counts[i][j], counts[j][i]
        t_i, t_j = types[i] + 1, types[j] + 1
        assert a * max(0, b - t_j) + b * max(0, a - t_i) <= a * b
        assert not (a >= t_i + 1 and b >= t_j + 1 and t_i + t_j + 2 < 12)
    # The four-line obstruction uses only intersections of distinct lines.
    distributions = [c for c in product(range(5), repeat=4) if sum(k * (k - 1) // 2 for k in c) <= 6]
    assert max(map(sum, distributions)) == 9
    # Three internal owners at target girth4 would require a linear
    # incidence pattern whose off-diagonal complement is acyclic.
    pairs = [(i, j) for i in range(3) for j in range(3) if i != j]
    linear_three_patterns = 0
    for bits in product((0, 1), repeat=6):
        incidence = [[int(i == j) for j in range(3)] for i in range(3)]
        for (i, j), value in zip(pairs, bits):
            incidence[i][j] = value
        if any(sum(incidence[i][v] * incidence[j][v] for v in range(3)) > 1
               for i, j in combinations(range(3), 2)):
            continue
        linear_three_patterns += 1
        short = any(not incidence[i][j] and not incidence[j][i] for i, j in combinations(range(3), 2))
        short |= all(not incidence[i][j] for i, j in ((0, 1), (1, 2), (2, 0)))
        short |= all(not incidence[i][j] for i, j in ((0, 2), (2, 1), (1, 0)))
        assert short
    two_equal_block_bounds = []
    for q in (3, 4):
        d, degree = local[q]["dimension"], local[q]["degree"]
        minimum_diagonal_from_no_digons = 2 * degree - d
        assert minimum_diagonal_from_no_digons > 3
        two_equal_block_bounds.append({"q": q, "required_diagonal_lower_bound": minimum_diagonal_from_no_digons,
                                       "projective_diagonal_upper_bound": 3})
    # A hand-written routing control; no permutation scan is performed.
    control_rows = [[1], [0], [3, 4], [2, 4], [2, 3]]
    ownership = [3, 4, 2, 1, 0]
    graph = [control_rows[i] for i in ownership]
    assert graph == [[2, 4], [2, 3], [3, 4], [0], [1]]
    primal = [Fraction(1)] * 2 + [Fraction(1, 2)] * 3
    dual = [primal[i] for i in ownership]
    certificate = {"demand": 1, "lower_weight": 0, "optimum": "7/2",
                   "primal": list(map(str, primal)), "dual": list(map(str, dual))}
    assert check_certificate(graph, certificate) == "7/2"
    verified = verify_graph_data({"n": 5, "r": 1, "adjacency": graph})
    assert verified["algorithms_agree"] and verified["bfs_girth"] == 3
    cycles = [[0, 2, 3, 0], [0, 4, 1, 3, 0]]
    assert all(all(v in graph[u] for u, v in zip(cycle, cycle[1:])) for cycle in cycles)
    for source in range(5):
        reached = {source}
        for _ in range(5):
            reached |= {v for u in list(reached) for v in graph[u]}
        assert len(reached) == 5
    weighted = verify_weighted_data({"n": 5, "adjacency": graph, "weights": [2, 2, 1, 1, 1],
                                     "r": 2, "target_n": 7, "girth": 3})
    assert weighted["valid_construction"] and weighted["meets_required_girth"] and not weighted["is_counterexample"]
    root = Path(__file__).parent
    result = {"verified": True, "solver_calls": 0, "target_wiring_search_calls": 0,
              "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in
                                ("direction_alternative.py", "verify.py", "verify_weighted.py", "weighted_verify.py")},
              "local_block": list(local.values()),
              "proposed_family": {"block_types": types, "block_sizes": sizes, "block_offsets": offsets,
                                  "incidence_rows": rows, "fractional_optimum": "523/48",
                                  "primal_before_wiring": list(map(str, x)), "dual_before_wiring": list(map(str, x)),
                                  "unique_full_positive_optimum": True, "least_primal_denominator": 144,
                                  "integer_column_weights": integer_weights, "expanded_order": 1569,
                                  "expanded_outdegree": 144, "target_girth": 12, "ch_threshold": 11,
                                  "outdegree_profile_under_any_wiring": {"9": 39, "16": 105},
                                  "minimum_transversal": 24, "transversal_witness": transversal,
                                  "minimum_incoming_and_outgoing_union_profile": profile,
                                  "positive_ball_lower_bounds_under_target_girth": ball,
                                  "opposite_ball_collision_screen": {"radius_sum_bound": 11,
                                                                      "maximum_lower_bound_sum": collision_maximum,
                                                                      "maximizing_radius_pairs": collision_pairs,
                                                                      "available_nonroot_vertices": 143,
                                                                      "rejects_family": False},
                                  "singular_values": [{"value": "9", "multiplicity": 3},
                                                      {"value": "16", "multiplicity": 5},
                                                      {"value": "sqrt(3)", "multiplicity": 36},
                                                      {"value": "2", "multiplicity": 100}],
                                  "normalized_moment_gate": {
                                      "matrix": "T = A diag(x) = P B diag(x)",
                                      "doubly_stochastic_for_every_wiring": True,
                                      "singular_values": [{"value": "1", "multiplicity": 8},
                                                          {"value": "sqrt(3)/9", "multiplicity": 36},
                                                          {"value": "1/8", "multiplicity": 100}],
                                      "frobenius_norm_squared": str(normalized_frobenius_squared),
                                      "required_zero_trace_powers": list(range(1, 12)),
                                      "normal_iff_whole_equal_type_block_wiring": True,
                                      "target_requires_nonnormal_matrix": True,
                                      "status": "Necessary conditions only; no contradiction for the full family derived"},
                                  "balanced_type_flow_gate_control": counts,
                                  "type_flow_control_is_not_a_girth_witness": True,
                                  "no_target_ownership_selected": True},
              "projective_short_cycle_gate": {"maximum_four_by_four_incidence_ones": 9,
                                              "no_digon_implies_diagonal_type_count_at_most": 3,
                                              "girth_at_least_four_implies_diagonal_type_count_at_most": 2,
                                              "linear_three_owner_patterns_checked": linear_three_patterns,
                                              "two_equal_block_exclusion": two_equal_block_bounds,
                                              "two_mixed_block_diagonal_difference": 8,
                                              "whole_block_wiring_forces_equal_size_permutation": True,
                                              "whole_block_cycle_girth": "cycle length for length>=2; a loopless fixed block has girth2",
                                              "whole_block_wiring_not_a_target_route": True,
                                              "no_arcs_between_strong_components": True,
                                              "strong_components_are_unions_of_whole_output_blocks": True,
                                              "component_girth_bound_for_s_blocks": "3*s - 1",
                                              "target_minimum_blocks_per_component": 5,
                                              "eight_block_target_requires_strong_connectivity": True},
              "small_control": {"incidence_rows": control_rows, "block_sizes": [2, 3],
                                "row_ownership": ownership, "adjacency": graph,
                                "fractional_domination": certificate, "graph_verification": verified,
                                "weighted_verification": weighted, "strongly_connected": True,
                                "cycle_witness": cycles, "girth_exceeds_block_count": True,
                                "fractional_gap_to_girth_minus_one": "3/2",
                                "scope": "Routing/LP control only, with worse covering than previously verified girth-three examples."},
              "scope": "One new block-local routing family with exact necessary gates; no feasible target wiring or counterexample claimed.",
              "diagnostic_seconds": round(time.monotonic() - started, 6)}
    assert result["diagnostic_seconds"] < 5
    return result


if __name__ == "__main__":
    result = run()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": True, "solver_calls": 0, "target_wiring_search_calls": 0,
                      "proposed_fractional_optimum": result["proposed_family"]["fractional_optimum"],
                      "minimum_transversal": result["proposed_family"]["minimum_transversal"],
                      "small_control_girth": 3, "small_control_tau": "7/2",
                      "diagnostic_seconds": result["diagnostic_seconds"]}, indent=2))
