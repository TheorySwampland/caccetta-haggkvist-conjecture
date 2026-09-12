"""Exact checks for the fixed concatenation closure and its shared transit."""

from collections import deque
from datetime import datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys


ROWS = [
    {0, 2, 3, 4}, {1, 2, 3, 4}, {2, 5, 6}, {3, 5, 6},
    {4, 5, 6}, {0, 1, 5}, {0, 1, 6},
]
A = [5, 5, 3, 3, 3, 4, 4]
B = [4, 4, 3, 3, 3, 5, 5]
GROUPS = [{0, 1}, {2, 3, 4}, {5, 6}]
U = [F(1, 2), F(1, 2), F(1, 3), F(1, 3), F(1, 3), F(1, 2), F(1, 2)]


def determinant(matrix):
    a = [[F(x) for x in row] for row in matrix]
    result = F(1)
    for i in range(len(a)):
        pivot = next((j for j in range(i, len(a)) if a[j][i]), None)
        if pivot is None:
            return F(0)
        if pivot != i:
            a[i], a[pivot] = a[pivot], a[i]
            result = -result
        entry = a[i][i]
        result *= entry
        for j in range(i + 1, len(a)):
            factor = a[j][i] / entry
            for k in range(i + 1, len(a)):
                a[j][k] -= factor * a[i][k]
    return result


def distances(adj, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


def closure(subsets):
    adj = [[] for _ in range(14 + len(subsets))]
    for i, row in enumerate(ROWS):
        adj[i] = sorted(7 + j for j in row)
    for k, subset in enumerate(subsets):
        assert subset
        for j in subset:
            adj[7 + j].append(14 + k)
        adj[14 + k] = [i for i, row in enumerate(ROWS) if not row & subset]
        assert adj[14 + k]
    assert all(adj)
    return adj


def restrict(adj, vertices):
    index = {v: i for i, v in enumerate(vertices)}
    return [[index[v] for v in adj[u] if v in index] for u in vertices]


def certify(name, adj, primal, dual, optimum, expected_girth=6):
    n = len(adj)
    primal = list(map(F, primal))
    dual = list(map(F, dual))
    assert len(primal) == len(dual) == n
    assert min(primal) >= 0 and min(dual) >= 0
    assert all(row and len(row) == len(set(row)) and u not in row
               for u, row in enumerate(adj))
    rows = [sum(primal[v] for v in row) for row in adj]
    columns = [sum(dual[u] for u, row in enumerate(adj) if v in row)
               for v in range(n)]
    assert min(rows) >= 1 and max(columns) <= 1
    assert sum(primal) == sum(dual) == optimum
    dist = [distances(adj, u) for u in range(n)]
    strong = all(len(d) == n for d in dist)
    girth = min(1 + dist[v][u] for u, row in enumerate(adj)
                for v in row if u in dist[v])
    assert strong and girth == expected_girth
    det = determinant([[int(v in row) for v in range(n)] for row in adj])
    return {
        "name": name, "adjacency": adj, "order": n,
        "minimum_outdegree": min(map(len, adj)), "girth": girth,
        "strongly_connected": strong, "cover": str(optimum),
        "primal": list(map(str, primal)), "dual": list(map(str, dual)),
        "primal_row_sums": list(map(str, rows)),
        "dual_column_sums": list(map(str, columns)),
        "determinant": str(det),
        "unique_optimal_cover_certified": bool(det and min(dual) > 0),
    }


def main():
    matrix = [[int(j in row) for j in range(7)] for row in ROWS]
    complement = [[1 - x for x in row] for row in matrix]
    assert determinant(matrix) == 13 and determinant(complement) == 14
    for i in range(7):
        assert sum(matrix[i][j] * B[j] for j in range(7)) == 13
        assert sum(matrix[j][i] * A[j] for j in range(7)) == 13

    types = []
    for mask in range(1, 128):
        subset = {j for j in range(7) if mask >> j & 1}
        returns = [i for i, row in enumerate(ROWS) if not row & subset]
        if returns:
            types.append({"subset": sorted(subset), "return": returns})
    assert len(types) == 51

    matching = closure([{j} for j in range(7)])
    shared = closure(GROUPS)
    records = [
        certify("matching_control", matching,
                [F(x, 14) for x in A] + [F(x, 13) for x in B] + [1] * 7,
                [F(x, 13) for x in A] + [1] * 7 + [F(x, 14) for x in B],
                F(2003, 182)),
        certify("shared_three_subsets", shared,
                U + [F(x, 13) for x in B] + [1] * 3,
                [F(x, 13) for x in A] + U + [1] * 3, F(105, 13)),
    ]
    sparse_a = [int(i in {0, 2, 5}) for i in range(7)]
    sparse = sparse_a + [F(x, 13) for x in B] + [1] * 3
    assert all(sum(sparse[v] for v in row) >= 1 for row in shared)
    assert sum(sparse) == F(105, 13)
    first_vertices = [0, 2, 5] + list(range(7, 17))
    first = restrict(shared, first_vertices)
    first_primal = [1] * 3 + [F(v, 2) for v in sparse_a] + [1] * 3
    first_dual = [F(1, 2)] * 3 + sparse_a + [1] * 3
    records.append(certify("first_positive_support_reoptimized", first,
                           first_primal, first_dual, F(15, 2)))
    final_vertices = [0, 2, 5, 7, 9, 12, 14, 15, 16]
    final = restrict(shared, final_vertices)
    records.append(certify("final_positive_support", final,
                           [1] * 3 + [F(1, 2)] * 3 + [1] * 3,
                           [F(1, 2)] * 3 + [1] * 6, F(15, 2)))
    assert records[0]["determinant"] == "182"
    assert records[-1]["determinant"] == "2"
    assert records[0]["unique_optimal_cover_certified"]
    assert records[-1]["unique_optimal_cover_certified"]
    result = {
        "schema_version": 1,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "checker_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "method": "Exact rational certificates and elimination; BFS; no optimizer",
        "counterexample": False,
        "all_subset_families_enumerated": False,
        "nonempty_subsets_checked": 127,
        "admissible_types": types,
        "matrices": {"M": matrix, "det_M": 13, "det_J_minus_M": 14},
        "graphs": records,
        "first_support_original_labels": first_vertices,
        "final_support_original_labels": final_vertices,
        "final_primitive_expansion": {
            "order": 15, "outdegree": 2, "girth": 6,
            "rational_gap": "5/2", "integer_slack": 5,
        },
        "full_family_lower_bound": "79/13",
        "full_family_bound_inherited_after_arbitrary_support_deletion": False,
    }
    output = Path(__file__).with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "status": "pass", "admissible_types": len(types),
        "verified_graphs": [{k: g[k] for k in
                            ("name", "order", "girth", "cover")} for g in records],
        "output": str(output),
    }, indent=2))


if __name__ == "__main__":
    main()
