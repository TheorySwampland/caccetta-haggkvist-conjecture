"""Exact support projection, tight subsystem and finite transversal proof."""

from collections import Counter, deque
from fractions import Fraction as F
import argparse
import hashlib
import json
from math import lcm
from pathlib import Path
import platform
import time


def rank(matrix):
    a = [[F(v) for v in row] for row in matrix]
    pivot = 0
    for col in range(len(a[0])):
        found = next((i for i in range(pivot, len(a)) if a[i][col]), None)
        if found is None:
            continue
        a[pivot], a[found] = a[found], a[pivot]
        scalar = a[pivot][col]
        a[pivot] = [v / scalar for v in a[pivot]]
        for i in range(pivot + 1, len(a)):
            scalar = a[i][col]
            if scalar:
                a[i] = [v - scalar * w for v, w in zip(a[i], a[pivot])]
        pivot += 1
    return pivot


def no_hitting_proof(rows, n, budget):
    """A complete branching tree, with only an explicit coverage-count prune."""
    cover = [sum(1 << i for i, row in enumerate(rows) if v in row) for v in range(n)]
    nodes = []

    def visit(rem, left):
        node_id = len(nodes)
        node = {"remaining_rows": hex(rem), "budget": left}
        nodes.append(node)
        assert rem, "An unexpectedly feasible transversal was reached"
        if left == 0:
            node["reason"] = "zero_budget"
            return node_id
        maximum = max((c & rem).bit_count() for c in cover)
        if rem.bit_count() > left * maximum:
            node.update(reason="coverage_bound", maximum_covered_by_one_column=maximum)
            return node_id
        row_id = min((i for i in range(len(rows)) if rem >> i & 1),
                     key=lambda i: (len(rows[i]), i))
        candidates = sorted(rows[row_id], key=lambda v: (-(cover[v] & rem).bit_count(), v))
        node.update(reason="branch", chosen_row=row_id, branches=[])
        for v in candidates:
            child = visit(rem & ~cover[v], left - 1)
            node["branches"].append({"column": v, "child": child})
        return node_id

    root = visit((1 << len(rows)) - 1, budget)
    return {"budget": budget, "root": root, "nodes": nodes,
            "node_count": len(nodes),
            "reason_count": dict(Counter(node["reason"] for node in nodes))}


def verify_no_hitting_proof(rows, n, proof):
    """Verify the saved tree by direct set operations, without running its search."""
    nodes, seen = proof["nodes"], set()

    def check(node_id, remaining, budget):
        assert node_id not in seen
        seen.add(node_id)
        node = nodes[node_id]
        assert int(node["remaining_rows"], 16) == sum(1 << i for i in remaining)
        assert node["budget"] == budget and remaining
        if node["reason"] == "zero_budget":
            assert budget == 0
        elif node["reason"] == "coverage_bound":
            maximum = max(sum(v in rows[i] for i in remaining) for v in range(n))
            assert node["maximum_covered_by_one_column"] == maximum
            assert len(remaining) > budget * maximum
        else:
            assert node["reason"] == "branch" and budget > 0
            i = node["chosen_row"]
            assert i in remaining
            assert sorted(b["column"] for b in node["branches"]) == sorted(rows[i])
            for branch in node["branches"]:
                v = branch["column"]
                check(branch["child"], {j for j in remaining if v not in rows[j]}, budget - 1)
    check(proof["root"], set(range(len(rows))), proof["budget"])
    assert seen == set(range(len(nodes)))


def maximum_disjoint(rows):
    compatible = [sum(1 << j for j, b in enumerate(rows) if i != j and not set(a) & set(b))
                  for i, a in enumerate(rows)]
    best, calls = [], 0

    def visit(candidates, chosen):
        nonlocal best, calls
        calls += 1
        if len(chosen) + candidates.bit_count() <= len(best):
            return
        while candidates:
            bit = candidates & -candidates
            i = bit.bit_length() - 1
            candidates ^= bit
            new = chosen + [i]
            if len(new) > len(best):
                best = new
            visit(candidates & compatible[i], new)
    visit((1 << len(rows)) - 1, [])
    return {"maximum": len(best), "witness_row_indices": best, "recursive_calls": calls}


def matching_control(rows):
    n = len(rows)
    owner = [-1] * n

    def augment(i, seen):
        for u in range(n):
            if u in rows[i] or u in seen:
                continue
            seen.add(u)
            if owner[u] < 0 or augment(owner[u], seen):
                owner[u] = i
                return True
        return False
    assert all(augment(i, set()) for i in range(n))
    assert sorted(owner) == list(range(n))
    adj = [rows[i] for i in owner]
    assert all(u not in row for u, row in enumerate(adj))
    best = n + 1
    for root in range(n):
        distance = [-1] * n
        distance[root] = 0
        todo = deque([root])
        while todo:
            u = todo.popleft()
            for v in adj[u]:
                if v == root:
                    best = min(best, distance[u] + 1)
                if distance[v] < 0:
                    distance[v] = distance[u] + 1
                    todo.append(v)
    return {"local_owner_to_local_row": owner, "adjacency": adj, "girth": best}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("direction_constructive_result.json"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = time.perf_counter()
    raw = args.input.read_bytes()
    source = json.loads(raw)["main_diagnostic"][0]
    original = source["set_system"]
    certificate = source["fractional_domination"]
    x, y = [list(map(F, certificate[key])) for key in ("primal", "dual")]
    assert len(original) == len(x) == len(y) == 48
    assert all(v >= 0 for v in x + y)
    assert all(sum(x[v] for v in row) >= 1 for row in original)
    assert all(sum(y[i] for i, row in enumerate(original) if v in row) <= 1 for v in range(48))
    assert sum(x) == sum(y) == F(1105, 147)
    support = [v for v, weight in enumerate(x) if weight > 0]
    lookup = {v: j for j, v in enumerate(support)}
    projected = [sorted(lookup[v] for v in row if v in lookup) for row in original]
    assert len(support) == 29 and len({tuple(row) for row in projected}) == 48
    inclusions = [[i, j] for i, a in enumerate(projected) for j, b in enumerate(projected)
                  if i != j and set(a) <= set(b)]
    assert inclusions == [[6, 42], [14, 41], [29, 1]]
    tight = [i for i, row in enumerate(original) if sum(x[v] for v in row) == 1]
    assert tight == [i for i, weight in enumerate(y) if weight > 0] and len(tight) == 29
    rows = [projected[i] for i in tight]
    tx, ty = [x[v] for v in support], [y[i] for i in tight]
    assert min(tx) > 0 and min(ty) > 0
    assert all(sum(tx[v] for v in row) == 1 for row in rows)
    assert all(sum(ty[i] for i, row in enumerate(rows) if v in row) == 1 for v in range(29))
    matrix_rank = rank([[int(v in row) for v in range(29)] for row in rows])
    assert matrix_rank == 29
    denominator = lcm(*(v.denominator for v in tx))
    weights = [int(v * denominator) for v in tx]
    assert denominator == 441 and sum(weights) == 3315
    assert all(sum(weights[v] for v in row) == 441 for row in rows)
    proof = no_hitting_proof(rows, 29, 8)
    verify_no_hitting_proof(rows, 29, proof)
    transversal_original = [10, 12, 17, 20, 21, 38, 44, 45, 47]
    transversal = [lookup[v] for v in transversal_original]
    assert all(set(row) & set(transversal) for row in projected)
    intersections = [set(row) & set(transversal) for row in projected]
    critical_sizes = dict(Counter(map(len, intersections)))
    critical_heads = [sum(hit == {v} for hit in intersections) for v in transversal]
    assert critical_sizes == {1: 29, 2: 15, 3: 4}
    assert critical_heads == [4, 3, 5, 3, 3, 4, 2, 3, 2]
    packing_all, packing_tight = maximum_disjoint(projected), maximum_disjoint(rows)
    assert packing_all["maximum"] == 7 and packing_tight["maximum"] == 6
    maximum_row = max(map(len, projected))
    maximum_column = max(sum(v in row for row in projected) for v in range(29))
    assert (maximum_row, maximum_column) == (6, 10) and maximum_row + maximum_column <= 29
    result = {"scope": "Support projection and contained tight subsystem; no ownership target search",
              "python": platform.python_version(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "input_file": args.input.name, "input_sha256": hashlib.sha256(raw).hexdigest(),
              "positive_column_map": support, "projected_rows_local_columns": projected,
              "projected_distinct_row_count": 48,
              "projected_row_size_distribution": dict(Counter(map(len, projected))),
              "projected_column_count_distribution": dict(Counter(sum(v in row for row in projected) for v in range(29))),
              "proper_row_inclusions_original_indices": inclusions,
              "tight_row_map": tight, "tight_rows_local_columns": rows,
              "tight_primal": list(map(str, tx)), "tight_dual": list(map(str, ty)),
              "tight_optimum": str(sum(tx)), "tight_incidence_rank": matrix_rank,
              "tight_row_size_distribution": dict(Counter(map(len, rows))),
              "tight_column_count_distribution": dict(Counter(sum(v in row for row in rows) for v in range(29))),
              "integer_weights": weights, "integer_demand": denominator, "expanded_n": sum(weights),
              "transversal_number": 9, "transversal_local_columns": transversal,
              "transversal_original_columns": transversal_original,
              "critical_transversal_intersection_distribution": critical_sizes,
              "critical_transversal_singleton_head_counts": critical_heads,
              "critical_transversal_head_to_original_rows": {
                  str(support[v]): [i for i, hit in enumerate(intersections) if hit == {v}]
                  for v in transversal},
              "no_transversal_at_most_8_proof": proof,
              "packing_all_projected_rows": packing_all, "packing_tight_rows": packing_tight,
              "universal_loopless_matching_bounds": {"owners": 29, "maximum_row_size": maximum_row,
                                                      "maximum_original_column_count": maximum_column},
              "loopless_tight_control": matching_control(rows),
              "elapsed_seconds": time.perf_counter() - start}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"passed": True, "tight_rank": matrix_rank, "optimum": str(sum(tx)),
                      "hitting_proof_nodes": proof["node_count"], "proof_reasons": proof["reason_count"],
                      "packing": [packing_all["maximum"], packing_tight["maximum"]],
                      "control_girth": result["loopless_tight_control"]["girth"],
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
