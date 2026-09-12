"""Exact finite state-elimination controls; no solver or historical import."""

from __future__ import annotations

import argparse
from collections import deque
from datetime import datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import platform
import signal
import time


HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "direction_state_calibration.md"
Q = [{1, 4}, {2, 4}, {0, 4}, {0, 1, 2}, {3}]
QX = [F(a, 3) for a in (1, 1, 1, 3, 2)]
QY = [F(a, 3) for a in (1, 1, 1, 2, 3)]


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def labels(mask, n):
    return [i for i in range(n) if mask >> i & 1]


def induced(rows, vertices):
    index = {v: i for i, v in enumerate(vertices)}
    return [{index[w] for w in rows[v] if w in index} for v in vertices]


def serialized(rows):
    return [sorted(row) for row in rows]


def graph_hash(rows):
    return sha256(json.dumps(serialized(rows), separators=(",", ":")).encode()).hexdigest()


def bfs_girth(rows):
    answer = None
    for root in range(len(rows)):
        distance = {root: 0}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in rows[u]:
                if v == root:
                    value = distance[u] + 1
                    answer = value if answer is None else min(answer, value)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return answer


def boolean_girth(rows):
    n = len(rows)
    powers = [sum(1 << v for v in row) for row in rows]
    for length in range(1, n + 1):
        if any(powers[i] >> i & 1 for i in range(n)):
            return length
        powers = [
            sum(1 << v for v in set().union(*(rows[u] for u in labels(mask, n))))
            for mask in powers
        ]
    return None


def girth(rows):
    a, b = bfs_girth(rows), boolean_girth(rows)
    check(a == b, "BFS/Boolean girth disagreement")
    return a


def certificate(rows, x, y):
    check(len(rows) == len(x) == len(y), "certificate dimension")
    check(all(v >= 0 for v in x + y), "negative certificate")
    check(all(sum(x[v] for v in row) >= 1 for row in rows), "primal load")
    check(all(sum(y[u] for u, row in enumerate(rows) if v in row) <= 1
              for v in range(len(rows))), "dual load")
    check(sum(x) == sum(y), "primal/dual mass disagreement")
    return F(sum(x))


def integral_certificate(rows):
    """Independent primal enumeration and disjoint-row dual enumeration."""
    n = len(rows)
    cover = None
    for size in range(n + 1):
        for chosen in combinations(range(n), size):
            if all(row.intersection(chosen) for row in rows):
                cover = chosen
                break
        if cover is not None:
            break
    packing = None
    for size in range(n, -1, -1):
        for chosen in combinations(range(n), size):
            union = set().union(*(rows[u] for u in chosen))
            if len(union) == sum(len(rows[u]) for u in chosen):
                packing = chosen
                break
        if packing is not None:
            break
    check(cover is not None and len(cover) == len(packing), "nonintegral covering instance")
    x = [F(i in cover) for i in range(n)]
    y = [F(i in packing) for i in range(n)]
    certificate(rows, x, y)
    return x, y


def graph_record(rows, x, y):
    value = certificate(rows, x, y)
    g = girth(rows)
    check(g is not None, "expected cyclic graph")
    return {"adjacency": serialized(rows), "sha256": graph_hash(rows),
            "order": len(rows), "arc_count": sum(map(len, rows)),
            "minimum_outdegree": min(map(len, rows)), "girth": g,
            "primal": list(map(str, x)), "dual": list(map(str, y)),
            "cover": str(value), "gap": str(value - g + 1)}


def envelope(rows, full_certificate=None):
    records = []
    for mask in range(1 << len(rows)):
        if mask == 0:
            continue  # The empty mask is examined and excluded by definition.
        vertices = labels(mask, len(rows))
        sub = induced(rows, vertices)
        if not all(sub):
            continue
        if mask == (1 << len(rows)) - 1 and full_certificate is not None:
            x, y = full_certificate
        else:
            x, y = integral_certificate(sub)
        tau = certificate(sub, x, y)
        g = girth(sub)
        check(g is not None, "sinkless subgraph must be cyclic")
        records.append({"mask": mask, "vertices": vertices, "girth": g,
                        "cover": str(tau), "gap": str(tau - g + 1),
                        "primal": list(map(str, x)), "dual": list(map(str, y))})
    best = min(F(row["gap"]) for row in records)
    return {"masks_examined": 1 << len(rows), "viable_count": len(records),
            "best_gap": str(best),
            "best_masks": [row["mask"] for row in records if F(row["gap"]) == best],
            "certificate": records}


def matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b)))
             for j in range(len(b[0]))] for i in range(len(a))]


def matrix(rows):
    return [[int(j in row) for j in range(len(rows))] for row in rows]


def amalgamation():
    child = [{(i + 1) % 7, (i + 2) % 7} for i in range(7)]
    parent = [{2}, {3}, {3, 4}, {4, 5}, {5, 6}, {6, 7}, {7, 0, 1}, {0, 1, 2}]
    origins = [0, 0, 1, 2, 3, 4, 5, 6]
    left = [[int(j in {origins[v] for v in row}) for j in range(7)] for row in parent]
    right = [[int(origins[j] == i) for j in range(8)] for i in range(7)]
    a, c = matrix(parent), matrix(child)
    check(matmul(left, right) == a, "parent rectangular factorization")
    check(matmul(right, left) == c, "child rectangular factorization")
    ap, cp, traces = a, c, []
    for k in range(1, 9):
        ta, tc = sum(ap[i][i] for i in range(8)), sum(cp[i][i] for i in range(7))
        check(ta == tc, "trace mismatch")
        traces.append(ta)
        ap, cp = matmul(ap, a), matmul(cp, c)
    px, py = integral_certificate(parent)
    cx = cy = [F(1, 2)] * 7
    pe, ce = envelope(parent), envelope(child, (cx, cy))
    check(pe["best_gap"] == "1" and ce["best_gap"] == "1/2", "amalgamation envelope")
    return {"parent": graph_record(parent, px, py), "child": graph_record(child, cx, cy),
            "left_factor": left, "right_factor": right, "trace_power_1_to_8": traces,
            "parent_envelope": pe, "child_envelope": ce}


def serial(base_rows, lengths, x, y):
    chains, count = [], 0
    for length in lengths:
        chains.append(list(range(count, count + length)))
        count += length
    rows, sx, sy = [set() for _ in range(count)], [F(1)] * count, [F(1)] * count
    for v, chain in enumerate(chains):
        for a, b in zip(chain, chain[1:]):
            rows[a].add(b)
        rows[chain[-1]] = {chains[w][0] for w in base_rows[v]}
        sx[chain[0]], sy[chain[-1]] = x[v], y[v]
    check(certificate(rows, sx, sy) == sum(lengths) - len(lengths) + sum(x), "serial mass")
    return rows, sx, sy


def first_return(rows, deleted):
    retained = [v for v in range(len(rows)) if v not in deleted]
    index = {v: i for i, v in enumerate(retained)}
    result = []
    for u in retained:
        endpoints, visited, queue = set(), set(), list(rows[u])
        while queue:
            v = queue.pop()
            if v in deleted:
                if v not in visited:
                    visited.add(v)
                    queue.extend(rows[v])
            else:
                endpoints.add(index[v])
        result.append(endpoints)
    return retained, result


def boolean_elimination(rows, deleted):
    reach = [set(row) for row in rows]
    for k in sorted(deleted):
        for i in range(len(rows)):
            if k in reach[i]:
                reach[i] |= reach[k]
    return induced(reach, [v for v in range(len(rows)) if v not in deleted])


def strong(rows):
    for root in range(len(rows)):
        seen, queue = {root}, [root]
        while queue:
            for v in rows[queue.pop()]:
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
        if len(seen) != len(rows):
            return False
    return True


def dag_suppression():
    parent, px, py = serial(Q, [3] * 5, QX, QY)
    deleted = {3 * v + i for v in range(5) for i in (1, 2)}
    check(girth(induced(parent, sorted(deleted))) is None, "transit subgraph not acyclic")
    retained, child = first_return(parent, deleted)
    check(child == Q == boolean_elimination(parent, deleted), "DAG closure differs from Q")
    check([px[v] for v in retained] == QX, "restricted primal")
    check(girth(parent) == 9 and certificate(parent, px, py) == F(38, 3), "serial parent")
    check(girth(Q) == 3 and certificate(Q, QX, QY) == F(8, 3), "known Q")
    cycle = [{1}, {2}, {0}]
    _, loop = first_return(cycle, {1, 2})
    check(loop == [{0}] == boolean_elimination(cycle, {1, 2}) and girth(loop) == 1,
          "loop-retention control")

    patterns = {}
    for mask in range(1 << 15):
        removed = set(labels(mask, 15))
        if any(parent[v] & removed for v in removed):
            continue
        chains = [[3 * v + i for i in range(3) if 3 * v + i not in removed] for v in range(5)]
        lengths = tuple(map(len, chains))
        check(all(lengths) and lengths[3] + lengths[4] >= 3, "independent length constraint")
        remaining, actual = first_return(parent, removed)
        expected, x, y = serial(Q, lengths, QX, QY)
        check(remaining == sum(chains, []) and actual == expected, "independent serial identity")
        check(actual == boolean_elimination(parent, removed), "independent Boolean closure")
        tau = certificate(actual, x, y)
        g = girth(actual)
        check(tau >= g + F(2, 3), "full independent suppression bound")
        key = ",".join(map(str, lengths))
        if key not in patterns:
            patterns[key] = {"lengths": lengths, "girth": g, "cover": str(tau),
                             "sha256": graph_hash(actual), "deleted_masks": []}
        patterns[key]["deleted_masks"].append(mask)

    components = []
    for mask in range(1, 32):
        vertices = labels(mask, 5)
        rows = induced(Q, vertices)
        if not all(rows) or not strong(rows):
            continue
        if mask == 31:
            x, y, kind = QX, QY, "full"
        else:
            x, y = integral_certificate(rows)
            if len(rows) == 3 and all(len(row) == 1 for row in rows):
                kind = "triangle"
            else:
                check(len(rows) == 4 and {3, 4}.issubset(vertices), "proper base classification")
                kind = "four_vertex_gate"
        components.append({"mask": mask, "vertices": vertices, "kind": kind,
                           "record": graph_record(rows, x, y), "rows": rows, "x": x, "y": y})

    expanded = []
    admissible = 0
    for lengths in product(range(1, 4), repeat=5):
        if lengths[3] + lengths[4] < 3:
            continue
        admissible += 1
        for component in components:
            picked = [lengths[v] for v in component["vertices"]]
            rows, x, y = serial(component["rows"], picked, component["x"], component["y"])
            tau, g = certificate(rows, x, y), girth(rows)
            check(tau >= g, "terminal component bound")
            if component["kind"] == "full":
                check(tau >= g + F(2, 3), "full serial bound")
            elif component["kind"] == "triangle":
                check(tau == g == sum(picked), "serial triangle formula")
            else:
                core = [v for v in component["vertices"] if v < 3]
                check(tau == sum(picked) - 1, "four-vertex gate cover")
                check(g == lengths[3] + lengths[4] + min(lengths[v] for v in core),
                      "four-vertex gate girth")
            expanded.append({"lengths": lengths, "base_mask": component["mask"],
                             "cover": str(tau), "girth": g})
    check(admissible == 216, "length domain count")
    for component in components:
        for key in ("rows", "x", "y"):
            component.pop(key)
    # Empty independent deletion and the expanded 012 triangle attain gap one.
    cycle_vertices = list(range(9))
    cycle_rows = induced(parent, cycle_vertices)
    cycle_x = cycle_y = [F(1)] * 9
    check(certificate(cycle_rows, cycle_x, cycle_y) == girth(cycle_rows) == 9,
          "independent induced envelope attainment")
    return {"parent": graph_record(parent, px, py), "child": graph_record(Q, QX, QY),
            "dag_deleted": sorted(deleted), "retained": retained,
            "deleted_induced_adjacency": serialized(induced(parent, sorted(deleted))),
            "loop_control": {"adjacency": serialized(loop), "girth": 1},
            "independent_masks_examined": 32768,
            "independent_deletion_count": sum(len(p["deleted_masks"]) for p in patterns.values()),
            "realized_length_pattern_count": len(patterns), "pattern": patterns,
            "strong_cyclic_base_component": components,
            "length_vectors_examined": 243, "admissible_length_vectors": admissible,
            "component_checks": expanded,
            "support_scope": "All viable induced supports follow from the reviewed terminal-SCC proof; not enumerated individually.",
            "best_independent_suppression_induced_gap": "1",
            "attaining_parent_vertices": cycle_vertices,
            "attaining_graph": graph_record(cycle_rows, cycle_x, cycle_y),
            "dag_child_gap": "2/3", "improvement": "1/3"}


def alarm_handler(signum, frame):
    raise TimeoutError("sixty-second calibration limit")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=HERE / "direction_state_calibration.json")
    args = parser.parse_args()
    check(not args.output.exists(), "refusing to overwrite existing result")
    check(platform.python_version() == "3.13.2", "requires pinned Python 3.13.2")
    started = time.monotonic()
    signal.signal(signal.SIGALRM, alarm_handler)
    signal.setitimer(signal.ITIMER_REAL, 60)
    result = {"schema_version": 1, "started_utc": datetime.now(timezone.utc).isoformat(),
              "python": platform.python_version(), "limit_seconds": 60,
              "source_sha256": digest(Path(__file__)), "protocol_sha256": digest(PROTOCOL),
              "solver_calls": 0, "optimizer_calls": 0, "target_search_calls": 0}
    try:
        result["amalgamation"] = amalgamation()
        result["dag_suppression"] = dag_suppression()
        result["status"] = "ACCEPTED"
    except Exception as error:
        result["status"] = "INCOMPLETE_OR_FAILED"
        result["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        result["elapsed_seconds"] = time.monotonic() - started
        result["finished_utc"] = datetime.now(timezone.utc).isoformat()
        with args.output.open("x") as output:
            json.dump(result, output, indent=2, sort_keys=True)
            output.write("\n")
    print(json.dumps({"status": result["status"], "elapsed_seconds": result["elapsed_seconds"],
                      "parent_viable": result["amalgamation"]["parent_envelope"]["viable_count"],
                      "child_viable": result["amalgamation"]["child_envelope"]["viable_count"],
                      "independent_deletions": result["dag_suppression"]["independent_deletion_count"],
                      "length_patterns": result["dag_suppression"]["realized_length_pattern_count"],
                      "component_checks": len(result["dag_suppression"]["component_checks"])}))


if __name__ == "__main__":
    main()
