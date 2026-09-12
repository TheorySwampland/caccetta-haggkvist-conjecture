"""Exact type-count countercontrol and projective return-bound recurrence.

The default diagnostic uses only integer arithmetic. The optional Sage model
reconstructs the weaker relaxation that produced the frozen countercontrol;
it does not assign a single projective row to a graph owner.
"""

import argparse
import hashlib
from itertools import combinations, permutations
import json
from pathlib import Path
import time


TYPES = [3] * 3 + [4] * 5
COUNTS = [
    [2, 2, 5, 2, 1, 0, 1, 0],
    [2, 2, 2, 2, 2, 1, 0, 2],
    [0, 0, 0, 7, 0, 0, 6, 0],
    [0, 7, 2, 2, 2, 0, 6, 2],
    [9, 2, 2, 2, 2, 2, 2, 0],
    [0, 0, 0, 2, 13, 2, 2, 2],
    [0, 0, 0, 2, 0, 2, 2, 15],
    [0, 0, 2, 2, 1, 14, 2, 0],
]


def cycles(order=8):
    """Every simple directed type cycle, modulo rotation only."""
    for length in range(2, order + 1):
        for subset in combinations(range(order), length):
            for rest in permutations(subset[1:]):
                yield (subset[0],) + rest


def next_bound(reached, capacity, excluded_size):
    if reached == 0:
        return 0
    if reached == 1:
        return max(0, capacity - excluded_size)
    if reached <= excluded_size:
        return max(0, capacity - 1)
    return capacity


def screen(counts):
    sizes = [q * q + q + 1 for q in TYPES]
    assert len(counts) == 8 and all(len(row) == 8 for row in counts)
    assert all(isinstance(n, int) and n >= 0 for row in counts for n in row)
    assert list(map(sum, counts)) == sizes
    assert [sum(counts[i][j] for i in range(8)) for j in range(8)] == sizes
    assert all(counts[i][i] <= 2 for i in range(8))
    for i, j in combinations(range(8), 2):
        a, b = counts[i][j], counts[j][i]
        ti, tj = TYPES[i] + 1, TYPES[j] + 1
        assert a * max(0, b - tj) + b * max(0, a - ti) <= a * b
        assert not (a >= ti + 1 and b >= tj + 1 and ti + tj + 2 < 12)

    totals = {k: 0 for k in range(2, 9)}
    failures = []
    for cycle in cycles():
        k = len(cycle)
        totals[k] += 1
        pools = [counts[cycle[i]][cycle[(i + 1) % k]] for i in range(k)]
        # These are the deliberately weaker constraints used by the model.
        assert not (k <= 3 and min(pools) >= 3)
        assert not (k <= 5 and min(pools) >= 3 and max(pools) >= 4)
        assert not (k >= 3 and all(pools[i] >= TYPES[cycle[i]] + 3 for i in range(k)))
        if not all(pools):
            continue
        for start in range(k):
            reached = 1
            bounds = [reached]
            for step in range(1, k + 1):
                j = (start + step) % k
                reached = next_bound(reached, pools[j], TYPES[cycle[j]] + 1)
                bounds.append(reached)
            if reached == pools[start]:
                failures.append({"cycle": list(cycle), "pool_sizes": pools,
                                 "start_position": start, "return_bounds": bounds})
                break
    assert totals == {2: 28, 3: 112, 4: 420, 5: 1344, 6: 3360, 7: 5760, 8: 5040}
    return totals, failures


def solve_weaker_relaxation():
    """Optional provenance model; requires Sage and an external time limit."""
    from sage.all import MixedIntegerLinearProgram

    sizes = [q * q + q + 1 for q in TYPES]
    model = MixedIntegerLinearProgram(maximization=False, solver="GLPK")
    count = model.new_variable(integer=True, nonnegative=True)
    heavy = model.new_variable(binary=True)
    four = model.new_variable(binary=True)
    dense = model.new_variable(binary=True)
    for i in range(8):
        for j in range(8):
            if i == j:
                model.add_constraint(count[i, j], max=2)
            else:
                cap = min(sizes[i], sizes[j])
                model.add_constraint(count[i, j], max=cap)
                for indicator, threshold in ((heavy, 3), (four, 4), (dense, TYPES[i] + 3)):
                    model.add_constraint(count[i, j] - threshold * indicator[i, j], min=0)
                    model.add_constraint(count[i, j] - (cap - threshold + 1) * indicator[i, j],
                                         max=threshold - 1)
        model.add_constraint(sum(count[i, j] for j in range(8)), min=sizes[i], max=sizes[i])
        model.add_constraint(sum(count[j, i] for j in range(8)), min=sizes[i], max=sizes[i])
    for cycle in cycles():
        k = len(cycle)
        edges = list(zip(cycle, cycle[1:] + cycle[:1]))
        if k <= 3:
            model.add_constraint(sum(heavy[e] for e in edges), max=k - 1)
        elif k <= 5:
            for edge in edges:
                model.add_constraint(four[edge] + sum(heavy[e] for e in edges if e != edge), max=k - 1)
        if k >= 3:
            model.add_constraint(sum(dense[e] for e in edges), max=k - 1)
    model.set_objective(0)
    model.solver_parameter("tm_lim_simplex", 10000)
    start = time.monotonic()
    model.solve()
    values = model.get_values(count)
    result = [[round(values[i, j]) for j in range(8)] for i in range(8)]
    return {"status": "unverified_count_candidate", "matrix": result,
            "solver_seconds": time.monotonic() - start}


def run():
    start = time.monotonic()
    totals, failures = screen(COUNTS)
    assert len(failures) == 75
    assert failures[0] == {"cycle": [4, 5], "pool_sizes": [2, 13],
                           "start_position": 0, "return_bounds": [1, 8, 2]}
    # The one-step bound is monotone in the reached count, including empty pools.
    for capacity in range(22):
        for excluded in (4, 5):
            values = [next_bound(b, capacity, excluded) for b in range(22)]
            assert values == sorted(values)
            assert all(0 <= value <= capacity for value in values)
    source = Path(__file__)
    return {"verified": True, "source_sha256": {source.name: hashlib.sha256(source.read_bytes()).hexdigest()},
            "block_types": TYPES, "count_matrix": COUNTS,
            "directed_cycles_by_length": totals, "weaker_count_constraints_pass": True,
            "projective_return_constraints_pass": False,
            "forced_short_type_cycle_certificates": failures,
            "forced_digon": failures[0],
            "provenance": {"method": "One Sage 10.9 GLPK integer feasibility solve on the weaker count relaxation",
                           "solver_seconds": 0.43744187499396503,
                           "external_deadline_seconds": 25,
                           "setup_failures_before_solve": 2,
                           "target_wirings_assigned": 0,
                           "target_graph_solver_calls": 0,
                           "count_solver_calls": 1,
                           "solver_status_used_as_proof": False},
            "scope": "A countercontrol for insufficient count gates; every port realization of this matrix has a digon. No full-family exclusion.",
            "diagnostic_seconds": round(time.monotonic() - start, 6)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--solve-count-relaxation", action="store_true")
    args = parser.parse_args()
    result = solve_weaker_relaxation() if args.solve_count_relaxation else run()
    if not args.solve_count_relaxation:
        Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result if args.solve_count_relaxation else
                     {"verified": result["verified"], "forced_digon": result["forced_digon"],
                      "diagnostic_seconds": result["diagnostic_seconds"]}, indent=2))
