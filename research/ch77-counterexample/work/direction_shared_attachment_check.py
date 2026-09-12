"""Independent exact check of the shared attachment diagnostic, without LPs."""

from collections import deque
from datetime import datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path
import sys


H = [[1, 2], [2, 3], [4, 5], [4, 5], [6, 7], [6, 7], [0, 1], [0, 1]]
GIRTH = 4


def distance_matrix(adj):
    result = []
    for start in range(len(adj)):
        dist = {start: 0}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        result.append(dist)
    return result


def attach(parents, entries):
    return [row + [8 + entries[v]] for v, row in enumerate(H)] + [
        [8 + (i + 1) % 4] + H[parent] for i, parent in enumerate(parents)
    ]


def check(adj, primal, dual, expected, expected_degree):
    n = len(adj)
    assert all(u not in row and len(row) == len(set(row)) for u, row in enumerate(adj))
    assert min(map(len, adj)) == expected_degree
    rows = [sum(primal[v] for v in row) for row in adj]
    columns = [sum(dual[u] for u, row in enumerate(adj) if v in row)
               for v in range(n)]
    assert min(rows) >= 1 and max(columns) <= 1
    assert sum(primal) == sum(dual) == expected
    d = distance_matrix(adj)
    assert all(len(row) == n for row in d)
    girth = min(1 + d[v][u] for u, row in enumerate(adj) for v in row)
    assert girth == 4
    return {
        "adjacency": adj, "order": n, "minimum_outdegree": expected_degree,
        "girth": girth, "strongly_connected": True, "cover": str(expected),
        "primal": list(map(str, primal)), "dual": list(map(str, dual)),
        "primal_row_sums": list(map(str, rows)),
        "dual_column_sums": list(map(str, columns)),
    }


def main():
    dist = distance_matrix(H)
    positive = [[dist[u][v] if u != v else min(1 + dist[w][u] for w in H[u])
                 for v in range(8)] for u in range(8)]

    def entries_for(parents):
        return [[a for a in range(4)
                 if all(1 + positive[parents[i]][x] + (i - a) % 4 >= 4
                        for i in range(4))]
                for x in range(8)]

    feasible_parents = assignments = 0
    for parents in product(range(8), repeat=4):
        sizes = [len(domain) for domain in entries_for(parents)]
        if all(sizes):
            feasible_parents += 1
            assignments += prod(sizes)
    assert (feasible_parents, assignments) == (960, 40064)

    base_primal = [F(int(i in {1, 2, 4, 6})) for i in range(8)]
    base = check(H, base_primal, base_primal, F(4), 2)
    control_f = [1, 2, 4, 6]
    control_a = [0, 0, 1, 2, 2, 3, 3, 0]
    control = attach(control_f, control_a)
    # Move each self-entry cycle owner's dual weight to its auxiliary row.
    control_dual = [F(0)] * 8 + [F(1)] * 4
    control_record = check(control, base_primal + [F(0)] * 4,
                           control_dual, F(4), 3)
    for x in range(8):
        assert x == control_f[control_a[x]] or control_f[control_a[x]] in H[x]

    candidate_f = [0, 0, 2, 4]
    candidate_a = [0, 2, 2, 2, 3, 3, 0, 0]
    domains = entries_for(candidate_f)
    assert domains == [[0, 1, 2], [2], [2], [2, 3], [3], [3], [0, 1], [0, 1]]
    assert prod(map(len, domains)) == 24
    candidate = attach(candidate_f, candidate_a)
    support = [8, 1, 2, 10, 4, 11, 6]
    weights = [F(1, 2) if i in support else F(0) for i in range(12)]
    candidate_record = check(candidate, weights, weights, F(7, 2), 3)
    inequalities = [[1 + positive[candidate_f[i]][x] + (i - candidate_a[x]) % 4
                     for x in range(8)] for i in range(4)]
    assert min(map(min, inequalities)) >= 4
    index = {v: i for i, v in enumerate(support)}
    restricted = [[index[v] for v in candidate[u] if v in index] for u in support]
    for i, row in enumerate(restricted):
        assert set(row) == {(i + 1) % 7, (i + 2) % 7}
    support_record = check(restricted, [F(1, 2)] * 7, [F(1, 2)] * 7, F(7, 2), 2)
    result = {
        "schema_version": 1, "checked_at": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "checker_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "counterexample": False,
        "method": "Independent exact rational certificates, BFS, and finite parent screen",
        "parent_tuples_checked": 4096,
        "feasible_parent_tuples": feasible_parents,
        "admissible_assignments_counted": assignments,
        "graphs_materialized": 4,
        "lp_or_target_solver_invocations": 0,
        "all_assignment_cover_optima_reverified": False,
        "control_parents": control_f, "control_entries": control_a,
        "candidate_parents": candidate_f, "candidate_entries": candidate_a,
        "candidate_entry_domains": domains,
        "candidate_return_inequalities": inequalities,
        "support_cyclic_order": support,
        "base": base, "control": control_record,
        "candidate": candidate_record, "positive_support": support_record,
    }
    output = Path(__file__).with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "status": "pass", "feasible_parents": feasible_parents,
        "counted_assignments": assignments,
        "candidate_cover": candidate_record["cover"],
        "support": "C7(1,2)", "output": str(output),
    }, indent=2))


if __name__ == "__main__":
    main()
