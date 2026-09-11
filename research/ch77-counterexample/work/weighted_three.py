"""Enumerate maximal cycle attachments for three outside vertices.

Run from the unit directory with README cache exports:
    uv run work/weighted_three.py --output work/weighted_three_result.json

This is a standard-library structural enumeration, not a weighted SAT encoder.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import time


DAG = {
    "empty": (),
    "one_arc": ((0, 1),),
    "out_star": ((0, 1), (0, 2)),
    "in_star": ((0, 2), (1, 2)),
    "chain": ((0, 1), (1, 2)),
    "transitive": ((0, 1), (0, 2), (1, 2)),
}


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def rotate(mask, offset, g):
    all_bits = (1 << g) - 1
    return ((mask << offset) | (mask >> (g - offset))) & all_bits


def interval_subset(g, length, empty=False, normalized=False):
    shape = [1 | (tail << 1) for tail in range(1 << (length - 1))]
    result = shape if normalized else [rotate(mask, offset, g) for offset in range(g) for mask in shape]
    assert len(set(result)) == len(result)
    if empty:
        result.append(0)
    return result


def outside_distance(edges):
    distance = [[0 if u == v else 99 for v in range(3)] for u in range(3)]
    for u, v in edges:
        distance[u][v] = 1
    for via in range(3):
        for u in range(3):
            for v in range(3):
                distance[u][v] = min(distance[u][v], distance[u][via] + distance[via][v])
    return distance


def maximal_graph(g, edges, entry, exit_mask):
    row = [1 << ((v + 1) % g) for v in range(g)] + list(exit_mask)
    for z, mask in enumerate(entry):
        for v in bits(mask):
            row[v] |= 1 << (g + z)
    for z, w in edges:
        row[g + z] |= 1 << (g + w)
    return row


def competition(row):
    neighbor = [0] * len(row)
    for u in range(len(row)):
        for v in range(u + 1, len(row)):
            if row[u] & row[v]:
                neighbor[u] |= 1 << v
                neighbor[v] |= 1 << u
    return neighbor


def small_cover(neighbor, budget):
    def branch(active, remaining):
        best = -1
        adjacent = 0
        for u in bits(active):
            here = neighbor[u] & active
            if here.bit_count() > adjacent.bit_count():
                best, adjacent = u, here
        if not adjacent:
            return 0
        if remaining == 0:
            return None
        v = (adjacent & -adjacent).bit_length() - 1
        for endpoint in (best, v):
            found = branch(active & ~(1 << endpoint), remaining - 1)
            if found is not None:
                return found | (1 << endpoint)
        return None
    return branch((1 << len(neighbor)) - 1, budget)


def graph_girth(row):
    n = len(row)
    result = n + 1
    for source in range(n):
        dist = {source: 0}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v in bits(row[u]):
                if v == source:
                    result = min(result, dist[u] + 1)
                elif v not in dist:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        assert len(dist) == n, "Enumerated graph must be strongly connected"
    return result


def enumerate_type(g, name, edges):
    all_bits = (1 << g) - 1
    distance = outside_distance(edges)
    sources = [z for z in range(3) if all(v != z for _, v in edges)]
    sinks = [z for z in range(3) if all(u != z for u, _ in edges)]
    assert sources[0] == 0
    length = [min(distance[z][w] + 2 for w in sinks if distance[z][w] < 99) for z in range(3)]
    candidate = [
        interval_subset(g, length[z], empty=z not in sources, normalized=z == 0)
        for z in range(3)
    ]
    forward = {}
    for limit in (2, 3, 4):
        for mask in set().union(*map(set, candidate)):
            permitted = all_bits
            for v in bits(mask):
                window = sum(1 << ((v + step) % g) for step in range(1, limit + 1))
                permitted &= window
            forward[limit, mask] = permitted
    count = Counter()
    digest = sha256()
    defect = []
    certificate = []
    for entry in product(*candidate):
        count["entry_family"] += 1
        exit_mask = [all_bits] * 3
        for w in range(3):
            for z in range(3):
                if distance[z][w] < 99:
                    exit_mask[w] &= forward[distance[z][w] + 2, entry[z]]
        if any(exit_mask[w] == 0 for w in sinks):
            continue
        count["maximal_graph"] += 1
        row = maximal_graph(g, edges, entry, exit_mask)
        assert graph_girth(row) == g
        cover = small_cover(competition(row), 3)
        if cover is None:
            count["packing_defect"] += 1
            defect.append({
                "entry": list(entry), "exit": exit_mask,
                "adjacency": [list(bits(mask)) for mask in row],
            })
        else:
            count["packing_certificate"] += 1
            kept = [u for u in range(g + 3) if not (cover >> u & 1)]
            assert len(kept) >= g
            for i, u in enumerate(kept):
                assert all(row[u] & row[v] == 0 for v in kept[i + 1:])
            digest.update(json.dumps([entry, exit_mask, cover], separators=(",", ":")).encode())
            digest.update(b"\n")
            certificate.append([list(entry), exit_mask, cover])
    return {
        "name": name, "outside_arc": edges, "window_length": length,
        "candidate_count": list(map(len, candidate)), "count": dict(count),
        "packing_certificate_sha256": digest.hexdigest(),
        "packing_certificate": certificate,
        "packing_defect": defect,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--girth", type=int, default=12)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    assert args.girth >= 9, "Unique normalized entry windows require a long cycle"
    started = time.monotonic()
    records = []
    for name, edges in DAG.items():
        record = enumerate_type(args.girth, name, edges)
        records.append(record)
        print(json.dumps({"name": name, **record["count"]}), flush=True)
    result = {
        "cycle_length": args.girth,
        "outside_vertex_count": 3,
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "runtime_seconds": time.monotonic() - started,
        "scope": "Six outsider DAG types; all normalized entry windows; maximal compatible exits",
        "dag": records,
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
