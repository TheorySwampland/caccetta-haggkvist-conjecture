"""Exact two-instance projective dynamics diagnostic; no search or LP solver.

uv run work/direction_trial.py [--check]
Only t=1 and t=2 are dynamics instances. Two prescribed circulants serve as
comparison controls, never as retained construction seeds.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
from time import perf_counter

import verify
import verify_weighted
from weighted_verify import check_certificate


HERE = Path(__file__).resolve().parent
P = 13
INF = 13
F = ((0, 12), (1, 3))
GS = {1: ((1, 1), (1, 2)), 2: ((2, 1), (1, 1))}
IDENTITY = ((1, 0), (0, 1))


def multiply(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(2)) % P
                       for j in range(2)) for i in range(2))


def trace(a):
    return (a[0][0] + a[1][1]) % P


def determinant2(a):
    return (a[0][0] * a[1][1] - a[0][1] * a[1][0]) % P


def act(a, x):
    numerator, denominator = ((a[0][0], a[1][0]) if x == INF else
                              ((a[0][0] * x + a[0][1]) % P,
                               (a[1][0] * x + a[1][1]) % P))
    assert numerator or denominator
    return INF if denominator == 0 else numerator * pow(denominator, -1, P) % P


def permutation_cycles(permutation):
    assert sorted(permutation) == list(range(len(permutation)))
    unseen, cycles = set(range(len(permutation))), []
    while unseen:
        first, cycle = min(unseen), []
        current = first
        while current in unseen:
            unseen.remove(current)
            cycle.append(current)
            current = permutation[current]
        assert current == first
        cycles.append(cycle)
    return cycles


def reachability(graph):
    result = []
    for root in range(len(graph)):
        seen, stack = {root}, [root]
        while stack:
            for v in graph[stack.pop()]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        result.append(sorted(seen))
    return result


def determinant_integer(matrix):
    """Fraction-free elimination over Z, independent of permutation arguments."""
    a = [row[:] for row in matrix]
    sign, previous = 1, 1
    for k in range(len(a) - 1):
        pivot_row = next((i for i in range(k, len(a)) if a[i][k]), None)
        if pivot_row is None:
            return 0
        if pivot_row != k:
            a[k], a[pivot_row] = a[pivot_row], a[k]
            sign = -sign
        pivot = a[k][k]
        for i in range(k + 1, len(a)):
            for j in range(k + 1, len(a)):
                numerator = pivot * a[i][j] - a[i][k] * a[k][j]
                assert numerator % previous == 0
                a[i][j] = numerator // previous
            a[i][k] = 0
        previous = pivot
    return sign * a[-1][-1]


def short_cycles(graph, bound):
    """Enumerate simple directed cycles, each starting at its smallest vertex."""
    cycles = []
    for root in range(len(graph)):
        def extend(path):
            for v in graph[path[-1]]:
                if v == root:
                    cycles.append(path + [root])
                elif v > root and v not in path and len(path) < bound:
                    extend(path + [v])
        extend([root])
    return sorted(cycle for cycle in cycles if len(cycle) - 1 <= bound)


def regular_record(graph, degree):
    n = len(graph)
    assert all(len(row) == degree for row in graph)
    assert all(sum(v in row for row in graph) == degree for v in range(n))
    certificate = {"demand": 1, "lower_weight": 0, "optimum": str(Fraction(n, degree)),
                   "primal": [str(Fraction(1, degree))] * n,
                   "dual": [str(Fraction(1, degree))] * n}
    assert certificate["demand"] == 1 and certificate["lower_weight"] == 0
    check_certificate(graph, certificate)
    checked = verify.verify_graph_data({"n": n, "r": degree, "adjacency": graph})
    assert checked["valid_graph"] and checked["algorithms_agree"]
    assert not checked["is_counterexample"]
    return {"n": n, "r": degree, "adjacency": graph,
            "adjacency_sha256": verify.canonical_adjacency_sha256(graph),
            "ordinary_cover": certificate, "verification": checked,
            "n_over_r": str(Fraction(n, degree)),
            "rational_gap": str(Fraction(n, degree) - (checked["bfs_girth"] - 1)),
            "integer_slack": n - degree * (checked["bfs_girth"] - 1)}


def dynamics_record(t):
    g = GS[t]
    assert determinant2(F) == determinant2(g) == 1
    translation = ((1, t), (0, 1))
    inverse_translation = ((1, (-t) % P), (0, 1))
    assert multiply(multiply(translation, F), inverse_translation) == g
    f_perm = [act(F, x) for x in range(P + 1)]
    g_perm = [act(g, x) for x in range(P + 1)]
    inverse_f = [f_perm.index(x) for x in range(P + 1)]
    relative = [inverse_f[g_perm[x]] for x in range(P + 1)]
    map_cycles = {"f": permutation_cycles(f_perm), "g": permutation_cycles(g_perm),
                  "f_inverse_after_g": permutation_cycles(relative)}
    assert all([len(cycle) for cycle in value] == [7, 7] for value in map_cycles.values())
    inverse_f_matrix = ((3, 1), (12, 0))
    assert multiply(inverse_f_matrix, F) == IDENTITY
    relative_matrix = multiply(inverse_f_matrix, g)
    assert [act(relative_matrix, x) for x in range(P + 1)] == relative
    powers = {}
    for name, matrix in (("f", F), ("g", g), ("f_inverse_after_g", relative_matrix)):
        running, saved = IDENTITY, []
        for exponent in range(1, 8):
            running = multiply(matrix, running)
            saved.append(running)
            scalar = running[0][1] == running[1][0] == 0 and running[0][0] == running[1][1]
            assert scalar == (exponent == 7)
        powers[name] = saved

    graph = [sorted([f_perm[x], g_perm[x]]) for x in range(P + 1)]
    record = regular_record(graph, 2)
    reachable = reachability(graph)
    assert all(vertices == list(range(P + 1)) for vertices in reachable)
    f_orbit = next(cycle for cycle in map_cycles["f"] if INF in cycle)
    assert g_perm[INF] == t and t not in f_orbit
    a = [[int(v in row) for v in range(P + 1)] for row in graph]
    det = determinant_integer(a)
    assert abs(det) == 4
    girth = 3 if t == 1 else 4
    assert record["verification"]["bfs_girth"] == girth
    cycles = short_cycles(graph, 4)
    minimum_cycles = [cycle for cycle in cycles if len(cycle) - 1 == girth]
    assert len(minimum_cycles) == (2 if t == 1 else 3)
    incidence = [sum(v in cycle[:-1] for cycle in minimum_cycles) for v in range(P + 1)]
    assert min(incidence) < max(incidence)

    word_records = []
    for length in range(1, 5):
        for letters in product("fg", repeat=length):
            # Letters specify temporal order; column matrices therefore act
            # on the left of the previously accumulated product.
            matrix, image = IDENTITY, list(range(P + 1))
            for letter in letters:
                update = F if letter == "f" else g
                matrix = multiply(update, matrix)
                image = [act(update, x) for x in image]
            assert image == [act(matrix, x) for x in range(P + 1)]
            fixed = [x for x in range(P + 1) if image[x] == x]
            tr = trace(matrix)
            discriminant = (tr * tr - 4 * determinant2(matrix)) % P
            if length < girth:
                assert not fixed
            word_records.append({"word": "".join(letters), "matrix": matrix,
                                 "trace": tr, "discriminant": discriminant,
                                 "fixed_states": fixed})
    # Colored words and uncolored graph enumeration are independent checks.
    assert sum(len(item["fixed_states"]) for item in word_records if len(item["word"]) == girth) == girth * len(minimum_cycles)
    assert trace(multiply(F, g)) == (7 - t * t) % P
    assert trace(multiply(multiply(F, F), g)) == (3 * (6 - t * t)) % P
    if t == 2:
        assert trace(multiply(multiply(multiply(F, F), F), g)) == 2

    weighted = verify_weighted.verify_weighted_data({"adjacency": graph, "weights": [1] * (P + 1),
                                                   "r": 2, "target_n": P + 1, "girth": girth})
    assert weighted["valid_construction"] and weighted["satisfies_declared_model"]
    assert weighted["meets_required_girth"] and not weighted["is_counterexample"]
    assert weighted["graph"]["adjacency"] == graph
    record.update({"t": t, "state_labels": list(range(P)) + ["infinity"],
                   "f_matrix": F, "g_matrix": g, "f_permutation": f_perm, "g_permutation": g_perm,
                   "relative_matrix": relative_matrix, "map_cycles": map_cycles,
                   "projective_powers_1_through_7": powers,
                   "strongly_connected": True, "sccs": [list(range(P + 1))],
                   "reachable_vertices_from_each_state": reachable,
                   "cross_orbit_witness": {"source": INF, "target": t, "f_orbit_of_source": f_orbit},
                   "adjacency_determinant": det,
                   "unique_ordinary_optimum": True,
                   "uniqueness_reason": "The positive optimal dual forces every row tight; the adjacency determinant is nonzero.",
                   "positive_support": list(range(P + 1)),
                   "sink_scc_comparison": {"sole_scc_is_full_support": True, "girth": girth, "tau": "7"},
                   "cycles_through_length_4": cycles,
                   "shortest_cycle_count": len(minimum_cycles),
                   "shortest_cycle_incidence_by_state": incidence,
                   "vertex_transitive": False, "circulant": False,
                   "nontransitivity_reason": "Shortest-cycle incidence is not constant on the vertices.",
                   "all_words_through_length_4": word_records,
                   "primitive_expansion": {"least_denominator": 2, "positive_weight_values": ["1/2"],
                                           "n": 14, "r": 2, "weights": [1] * 14,
                                           "weighted_verification": weighted}})
    return record


def audit():
    control, candidate = dynamics_record(1), dynamics_record(2)
    same_degree = regular_record([[(v + j) % 14 for j in (1, 2)] for v in range(14)], 2)
    bounded_order = regular_record([[(v + j) % 13 for j in (1, 2, 3, 4)] for v in range(13)], 4)
    assert same_degree["verification"]["bfs_girth"] == 7
    assert bounded_order["verification"]["bfs_girth"] == 4
    sources = ["direction_trial.py", "verify.py", "weighted_verify.py", "verify_weighted.py"]
    result = {
        "schema_version": 1, "verified": True,
        "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in sources},
        "scope": {"dynamics_instances": [1, 2], "candidate_control_pairs": 1,
                  "finite_check_budget_seconds": 5, "solver_calls": 0, "random_trials": 0,
                  "parameter_scan": False, "automatic_followup": False,
                  "stopping_rule": "Check this literal pair and the two supplied comparisons once; retain all rows, the exact optimum and every SCC. Stop regardless of outcome."},
        "control": control, "candidate": candidate,
        "references": {"same_order_and_degree_C14_1_2": same_degree,
                       "girth_four_order_at_most_14_C13_1_2_3_4": bounded_order,
                       "historical_order_at_most_10_girth_four_tau": "10/3"},
        "comparison": {"delta_girth": 1, "delta_tau": "0", "delta_girth_minus_delta_tau": "1",
                       "full_support_and_sink_scc_effect_identical": True,
                       "same_n": 14, "same_r": 2, "candidate_rational_gap": "4",
                       "candidate_integer_slack": 8,
                       "girth_loss_to_same_order_and_degree_reference": 3,
                       "tau_excess_over_girth_four_order_14_reference": "15/4",
                       "counterexample_found": False, "benchmark_improvement": False,
                       "matched_return_interaction_effect": True,
                       "scaling_claim": False,
                       "scope_limit": "The r=2 case of CH is proved. This pair tests return-word interactions only; its gain does not authorize another parameter or higher-degree construction."}}
    # Normalize tuple matrices to the exact JSON representation for replay.
    return json.loads(json.dumps(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    result = audit()
    elapsed = perf_counter() - start
    assert elapsed <= 5, "The predeclared finite-check budget was exceeded."
    path = HERE / "direction_trial.json"
    if args.check:
        assert json.loads(path.read_text()) == result
    else:
        path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"verified": True, "elapsed_seconds": round(elapsed, 6),
                      "girths": [3, 4], "tau": ["7", "7"], "full_support": [14, 14],
                      "strong": [True, True], "benchmark_improvement": False,
                      "automatic_followup": False}, sort_keys=True))


if __name__ == "__main__":
    main()
