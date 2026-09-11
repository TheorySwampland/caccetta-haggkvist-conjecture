"""Exact arithmetic controls for direction_composition.md; no graph search."""

from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction as F
import hashlib
from itertools import permutations
import json
from pathlib import Path
import platform
import time


Q = [[1, 4], [2, 4], [0, 4], [0, 1, 2], [3]]
B = [[1, 4, 5, 6], [2, 4, 5, 6], [0, 4, 5, 6],
     [0, 1, 2], [3, 5], [3, 6], [3, 4]]
QX = [F(v, 3) for v in (1, 1, 1, 3, 2)]
QY = [F(v, 3) for v in (1, 1, 1, 2, 3)]
BX = [F(v, 9) for v in (3, 3, 3, 7, 2, 2, 2)]
BY = [F(v, 9) for v in (2, 2, 2, 7, 3, 3, 3)]


def girth(adj):
    best = len(adj) + 1
    for root in range(len(adj)):
        dist = [-1] * len(adj)
        dist[root] = 0
        todo = deque([root])
        while todo:
            u = todo.popleft()
            for v in adj[u]:
                if v == root:
                    best = min(best, dist[u] + 1)
                if dist[v] < 0:
                    dist[v] = dist[u] + 1
                    todo.append(v)
    return best if best <= len(adj) else None


def certificate(adj, x, y):
    n = len(adj)
    assert len(x) == len(y) == n
    assert all(xi >= 0 for xi in x) and all(yi >= 0 for yi in y)
    assert all(len(row) == len(set(row)) and u not in row
               and row and all(0 <= v < n for v in row)
               for u, row in enumerate(adj))
    rows = [sum(x[v] for v in row) for row in adj]
    cols = [sum(y[u] for u, row in enumerate(adj) if v in row)
            for v in range(n)]
    assert min(rows) >= 1 and max(cols) <= 1 and sum(x) == sum(y)
    return {"adjacency": adj, "n": n, "arcs": sum(map(len, adj)),
            "girth": girth(adj), "primal": list(map(str, x)),
            "dual": list(map(str, y)), "tau": str(sum(x)),
            "row_sums": list(map(str, rows)),
            "column_sums": list(map(str, cols))}


def tensor(a, b):
    m = len(b)
    return [[v * m + j for v in a[u] for j in b[i]]
            for u in range(len(a)) for i in range(m)]


def cycle(n):
    return [[(u + 1) % n] for u in range(n)]


def compose(p, q):
    """p after q."""
    return tuple(p[q[i]] for i in range(len(p)))


def one_cycle(p):
    seen = set()
    u = 0
    while u not in seen:
        seen.add(u)
        u = p[u]
    return len(seen) == len(p) and u == 0


def permutation_control(q):
    cycles = [p for p in permutations(range(q)) if one_cycle(p)]
    accepted = []
    for b in cycles:
        for c in cycles:
            product = compose(c, b)
            deranged = all(product[i] != i for i in range(q))
            if q in (3, 4):
                assert deranged == (b == c)
            if deranged:
                accepted.append([list(b), list(c)])
    return {"sheets": q, "full_cycles": len(cycles),
            "ordered_pairs_checked": len(cycles) ** 2,
            "deranged_products": accepted}


def lift_control():
    q = 3
    identity = tuple(range(q))
    perms = {(u, v): identity for u, row in enumerate(Q) for v in row}
    p, r = (1, 0, 2), (0, 2, 1)
    assert compose(p, r) != compose(r, p)
    perms[0, 1], perms[1, 2] = p, r
    adj = [[v * q + perms[u, v][i] for v in Q[u]]
           for u in range(len(Q)) for i in range(q)]
    result = certificate(adj, [x for x in QX for _ in range(q)],
                         [y for y in QY for _ in range(q)])
    result["purpose"] = "Explicit noncommuting lift control, not a candidate"
    assert result["tau"] == "8" and result["girth"] == 3
    return result


def substitution_control(t):
    c = t * (2 * t * t + 1) / (3 * t ** 3 + t + 1)
    b = 1 - c / t
    a = (1 - b / t) / 3
    x, y = [a, a, a, b, c], [a, a, a, c, b]
    assert min(x) > 0 and min(y) > 0
    assert all(sum(x[v] for v in Q[u]) + x[u] / t == 1
               for u in range(5))
    assert all(sum(y[u] for u in range(5) if v in Q[u]) + y[v] / t == 1
               for v in range(5))
    expected = 2 + (t - 2) * (2 * t * t - t + 1) / (3 * t ** 3 + t + 1)
    assert sum(x) == sum(y) == expected and 2 < expected < t
    return {"internal_tau": str(t), "result_tau": str(expected),
            "outer_primal": list(map(str, x)),
            "outer_dual": list(map(str, y))}


def ceiling(x):
    return -(-x.numerator // x.denominator)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = time.perf_counter()
    q_record = certificate(Q, QX, QY)
    b_record = certificate(B, BX, BY)
    assert (q_record["girth"], q_record["tau"]) == (3, "8/3")
    assert (b_record["girth"], b_record["tau"]) == (3, "22/9")
    for j in (4, 5, 6):
        vertices = [0, 1, 2, 3, j]
        inverse = {v: i for i, v in enumerate(vertices)}
        induced = [[inverse[v] for v in B[u] if v in inverse]
                   for u in vertices]
        assert induced == Q
    weight = [3, 3, 3, 7, 2, 2, 2]
    assert sum(weight) == 22
    assert all(sum(weight[v] for v in row) == 9 for row in B)
    t1 = certificate(tensor(Q, cycle(4)),
                     [x for x in QX for _ in range(4)],
                     [y for y in QY for _ in range(4)])
    t2 = certificate(tensor(cycle(2), cycle(3)), [F(1)] * 6, [F(1)] * 6)
    assert (t1["girth"], t1["tau"]) == (4, "32/3")
    assert (t2["girth"], t2["tau"]) == (6, "6")
    gates = []
    for name, g, t, d in (("circulant78", 12, F(78, 7), 7),
                         ("proper_split", 12, F(67, 6), 6),
                         ("published_Q", 3, F(8, 3), 3),
                         ("substituted_B", 3, F(22, 9), 9)):
        low = max(1, ceiling(1 / (g - t)))
        high = (F(2 * d - 3) / t).__floor__()
        gates.append({"name": name, "girth": g, "tau": str(t),
                      "denominator": d, "q_min": low, "q_max": high,
                      "eligible_sheets": list(range(low, high + 1))})
    assert gates[-1]["eligible_sheets"] == [2, 3, 4, 5, 6]
    small_bounds = {1: 3, 2: 4, 3: 7, 4: 9}
    candidates = []
    for q in range(1, 7):
        required = ceiling(F(22 * q, 9)) + 1
        core_bound = small_bounds.get(q, ceiling(F(8 * q, 3)))
        if q <= 4:
            assert core_bound < required
        else:
            assert core_bound == required
            candidates.append({"sheets": q, "required_girth": required,
                               "core_upper_girth": core_bound,
                               "expanded_n": 22 * q, "expanded_r": 9})
    recurrences = []
    t = F(8, 3)
    for _ in range(3):
        recurrences.append(substitution_control(t))
        t = F(recurrences[-1]["result_tau"])
    result = {"scope": "Exact arithmetic and finite permutation controls; no lift search",
              "python": platform.python_version(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "published_Q": q_record, "substituted_B": b_record,
              "B_integer_weights": weight, "tensor_controls": [t1, t2],
              "noncommuting_lift_control": lift_control(),
              "permutation_controls": [permutation_control(q) for q in (2, 3, 4)],
              "sheet_gates": gates, "untested_lift_targets": candidates,
              "homogeneous_substitution_controls": recurrences,
              "elapsed_seconds": time.perf_counter() - start}
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    print(json.dumps({"passed": True, "elapsed_seconds": result["elapsed_seconds"],
                      "untested_lift_targets": candidates}, indent=2))


if __name__ == "__main__":
    main()
