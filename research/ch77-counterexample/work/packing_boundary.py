"""Bounded complete small-girth tests for the outgoing-neighborhood packing question.

From the unit directory, with README cache exports:
    uv run work/packing_boundary.py --output work/packing_boundary_result.json

Only complete cases support an exclusion. A runtime cutoff is recorded explicitly.
"""

from collections import deque
from hashlib import sha256
from itertools import combinations, permutations
import argparse
import json
from pathlib import Path
import time


class Deadline(Exception):
    pass


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def rotate(mask, offset, g):
    return ((mask << offset) | (mask >> (g - offset))) & ((1 << g) - 1)


def dag_representative(k):
    forward = list(combinations(range(k), 2))
    representative = {}
    for mask in range(1 << len(forward)):
        edges = tuple(edge for bit, edge in enumerate(forward) if mask >> bit & 1)
        key = min(
            tuple(sorted((label[u], label[v]) for u, v in edges))
            for label in permutations(range(k))
        )
        representative.setdefault(key, edges)
    def rank(edges):
        graph = [{v for u, v in edges if u == z} for z in range(k)]
        sink = [z for z in range(k) if not graph[z]]
        distance = [shortest_path(graph, z) for z in range(k)]
        window = [min(distance[z][w] + 2 for w in sink if w in distance[z]) for z in range(k)]
        return (-max(window), len(edges), edges)
    return sorted(representative.values(), key=rank)


def shortest_path(graph, source):
    distance = {source: 0}
    todo = deque([source])
    while todo:
        u = todo.popleft()
        for v in graph[u]:
            if v not in distance:
                distance[v] = distance[u] + 1
                todo.append(v)
    return distance


def packing_cover(row, budget):
    n = len(row)
    neighbor = [0] * n
    for u in range(n):
        for v in range(u + 1, n):
            if row[u] & row[v]:
                neighbor[u] |= 1 << v
                neighbor[v] |= 1 << u
    def search(active, remaining):
        vertex = -1
        adjacent = 0
        for u in indices(active):
            here = neighbor[u] & active
            if here.bit_count() > adjacent.bit_count():
                vertex, adjacent = u, here
        if not adjacent:
            return 0
        if remaining == 0:
            return None
        other = (adjacent & -adjacent).bit_length() - 1
        for u in (vertex, other):
            found = search(active & ~(1 << u), remaining - 1)
            if found is not None:
                return found | (1 << u)
        return None
    return search((1 << n) - 1, budget)


def check_girth_and_packing(row):
    graph = [list(indices(mask)) for mask in row]
    n = len(graph)
    girth = n + 1
    for source in range(n):
        distance = shortest_path(graph, source)
        assert len(distance) == n
        for v in range(n):
            if source in graph[v]:
                girth = min(girth, distance[v] + 1)
    maximum = None
    witness = None
    for size in range(n, 0, -1):
        for chosen in combinations(range(n), size):
            if all(not row[u] & row[v] for u, v in combinations(chosen, 2)):
                maximum, witness = size, chosen
                break
        if maximum is not None:
            break
    return {"adjacency": graph, "girth": girth, "maximum_packing": maximum, "packing_witness": witness}


def one_dag(g, k, edges, deadline):
    outside = [{v for u, v in edges if u == z} for z in range(k)]
    distance = [shortest_path(outside, z) for z in range(k)]
    sources = {z for z in range(k) if all(v != z for _, v in edges)}
    sinks = {z for z in range(k) if not outside[z]}
    universe = (1 << g) - 1
    compatibility = {
        (limit, mask): sum(
            1 << j for j in range(g)
            if all(1 <= (j - i) % g <= limit for i in indices(mask))
        )
        for limit in range(2, k + 2) for mask in range(1 << g)
    }
    candidate = []
    for z in range(k):
        candidate.append([
            mask for mask in range(0 if z not in sources else 1, 1 << g)
            if all(compatibility[distance[z][w] + 2, mask] for w in sinks if w in distance[z])
        ])
    anchor = max(sources, key=lambda z: (len(candidate[z]), -z))
    candidate[anchor] = [
        mask for mask in candidate[anchor]
        if mask == min(rotate(mask, offset, g) for offset in range(g))
    ]
    order = sorted(range(k), key=lambda z: (z != anchor, len(candidate[z]), z))
    family_size = 1
    for values in candidate:
        family_size *= len(values)
    count = {"partial_assignment": 0, "maximal_graph": 0, "packing_certificate": 0}
    certificate_digest = sha256()
    entry = [0] * k
    defect = None

    def visit(depth, exits):
        nonlocal defect
        count["partial_assignment"] += 1
        if count["partial_assignment"] % 256 == 0 and time.monotonic() >= deadline:
            raise Deadline
        if depth == k:
            count["maximal_graph"] += 1
            row = [1 << ((v + 1) % g) for v in range(g)] + list(exits)
            for z, mask in enumerate(entry):
                for v in indices(mask):
                    row[v] |= 1 << (g + z)
            for z, w in edges:
                row[g + z] |= 1 << (g + w)
            cover = packing_cover(row, k)
            if cover is None:
                defect = check_girth_and_packing(row)
                assert defect["girth"] == g and defect["maximum_packing"] < g
                defect.update({"outside_arc": edges, "entry": entry[:], "exit": list(exits)})
                return True
            selected = [v for v in range(g + k) if not cover >> v & 1]
            assert len(selected) >= g
            assert all(not row[u] & row[v] for u, v in combinations(selected, 2))
            count["packing_certificate"] += 1
            certificate_digest.update(json.dumps([entry, exits, cover], separators=(",", ":")).encode())
            certificate_digest.update(b"\n")
            return False
        z = order[depth]
        for mask in candidate[z]:
            updated = list(exits)
            for w, length in distance[z].items():
                updated[w] &= compatibility[length + 2, mask]
            if any(updated[w] == 0 for w in sinks):
                continue
            entry[z] = mask
            if visit(depth + 1, updated):
                return True
        return False

    complete = True
    try:
        visit(0, [universe] * k)
    except Deadline:
        complete = False
    return {
        "outside_arc": edges, "rotation_anchor": anchor,
        "candidate_count": list(map(len, candidate)), "candidate_product": family_size,
        "assignment_order": order, "count": count,
        "complete": complete and defect is None,
        "packing_certificate_sha256": certificate_digest.hexdigest(),
        "packing_defect": defect,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-girth", type=int, default=6)
    parser.add_argument("--seconds", type=float, default=25)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    assert 3 <= args.max_girth <= 7
    assert 0 < args.seconds <= 25
    started = time.monotonic()
    deadline = started + args.seconds
    records = []
    stopped = False
    for g in range(3, args.max_girth + 1):
        for k in range(1, g - 1):
            representative = dag_representative(k)
            dags = []
            for edges in representative:
                if time.monotonic() >= deadline:
                    stopped = True
                    break
                record = one_dag(g, k, edges, deadline)
                dags.append(record)
                if not record["complete"]:
                    stopped = True
                    break
            case = {
                "girth": g, "order": g + k, "outside_count": k,
                "dag_class_count": len(representative), "dag": dags,
                "complete": not stopped and len(dags) == len(representative),
                "maximal_graph_count": sum(d["count"]["maximal_graph"] for d in dags),
            }
            records.append(case)
            print(json.dumps({key: value for key, value in case.items() if key != "dag"}), flush=True)
            if stopped:
                break
        if stopped:
            break
    result = {
        "scope": "SCdigraph packing condition, girth3throughrequestedmaximum, order<=2g−2; fixedshortestcycle attachments",
        "max_girth_requested": args.max_girth,
        "runtime_limit_seconds": args.seconds,
        "elapsed_seconds": time.monotonic() - started,
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "all_requested_cases_complete": not stopped,
        "case": records,
        "packing_defect_found": any(d["packing_defect"] is not None for case in records for d in case["dag"]),
        "cycle_only_case": "For n=g, chordlessness forces the directedcycle and its gdisjointsingleton neighborhoods.",
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "elapsed_seconds": result["elapsed_seconds"],
        "all_requested_cases_complete": result["all_requested_cases_complete"],
        "packing_defect_found": result["packing_defect_found"],
    }), flush=True)


if __name__ == "__main__":
    main()
