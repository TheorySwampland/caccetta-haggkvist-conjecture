"""Bounded four-outsider attachment probe; not a complete graph enumeration.

From the unit directory with README cache exports:
    uv run work/weighted_four_probe.py --output work/weighted_four_probe_result.json
"""

import argparse
from collections import deque
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
import random
import time

from weighted_three import bits, competition, graph_girth, interval_subset, small_cover


def distance_table(edges):
    result = []
    for source in range(4):
        distance = {source: 0}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for a, v in edges:
                if a == u and v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
        result.append(distance)
    return result


def dag_class():
    position = list(combinations(range(4), 2))
    representative = {}
    for selected in range(1 << len(position)):
        edges = tuple(edge for bit, edge in enumerate(position) if selected & (1 << bit))
        key = min(
            tuple(sorted((renaming[u], renaming[v]) for u, v in edges))
            for renaming in permutations(range(4))
        )
        representative.setdefault(key, edges)
    return list(representative.values())


def prepare(g, edges):
    distance = distance_table(edges)
    source = {u for u in range(4) if all(v != u for _, v in edges)}
    sink = {u for u in range(4) if all(v != u for v, _ in edges)}
    length = [min(distance[z][w] + 2 for w in sink if w in distance[z]) for z in range(4)]
    anchor = max(source, key=lambda z: (length[z], -z))
    candidate = [
        interval_subset(g, length[z], empty=z not in source, normalized=z == anchor)
        for z in range(4)
    ]
    constraints = []
    for w in range(4):
        constraints.append([(z, distance[z][w] + 2) for z in range(4) if w in distance[z]])
    forward = {}
    universe = (1 << g) - 1
    for mask in set().union(*map(set, candidate)):
        for limit in range(2, 6):
            permitted = universe
            for v in bits(mask):
                permitted &= sum(1 << ((v + step) % g) for step in range(1, limit + 1))
            forward[mask, limit] = permitted
    size = 1
    for values in candidate:
        size *= len(values)
    return {
        "edge": edges, "distance": distance, "sink": sink,
        "window": length, "anchor": anchor, "candidate": candidate,
        "constraints": constraints, "forward": forward, "entry_family_size": size,
    }


def probe_type(g, data, rng, deadline, trial_limit, graph_limit):
    seen = set()
    graph_count = 0
    defect = None
    girth_checked = 0
    stopped_by = "trial_limit"
    for trial in range(trial_limit):
        if time.monotonic() >= deadline:
            stopped_by = "runtime_limit"
            break
        entry = tuple(rng.choice(values) for values in data["candidate"])
        if entry in seen:
            continue
        seen.add(entry)
        exits = [(1 << g) - 1] * 4
        for w, constraints in enumerate(data["constraints"]):
            for z, limit in constraints:
                exits[w] &= data["forward"][entry[z], limit]
        if any(exits[w] == 0 for w in data["sink"]):
            continue
        graph_count += 1
        row = [1 << ((v + 1) % g) for v in range(g)] + exits[:]
        for z, mask in enumerate(entry):
            for v in bits(mask):
                row[v] |= 1 << (g + z)
        for z, w in data["edge"]:
            row[g + z] |= 1 << (g + w)
        cover = small_cover(competition(row), 4)
        if cover is None:
            assert graph_girth(row) == g
            defect = {
                "entry": entry, "exit": exits,
                "adjacency": [list(bits(mask)) for mask in row],
                "girth": g,
                "claim": "No12pairwise-disjoint outgoing neighborhoods; no fractional conclusion",
            }
            stopped_by = "packing_defect"
            break
        selected = [u for u in range(g + 4) if not (cover >> u & 1)]
        assert len(selected) >= g
        for i, u in enumerate(selected):
            assert all(row[u] & row[v] == 0 for v in selected[i + 1:])
        if girth_checked < 3:
            assert graph_girth(row) == g
            girth_checked += 1
        if graph_count >= graph_limit:
            stopped_by = "graph_limit"
            break
        if len(seen) == data["entry_family_size"]:
            stopped_by = "all_entry_families_seen"
            break
    return {
        "outside_arc": data["edge"], "window_length": data["window"],
        "rotation_anchor": data["anchor"],
        "candidate_count": list(map(len, data["candidate"])),
        "full_entry_family_size": data["entry_family_size"],
        "unique_entry_family_sampled": len(seen),
        "compatible_graph_sampled": graph_count,
        "sample_girth_check": girth_checked,
        "stopped_by": stopped_by,
        "packing_defect": defect,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--seconds", type=float, default=28)
    parser.add_argument("--seed", type=int, default=20260911)
    parser.add_argument("--trial-limit", type=int, default=20000)
    parser.add_argument("--graph-limit", type=int, default=400)
    args = parser.parse_args()
    assert 0 < args.seconds <= 28
    started = time.monotonic()
    deadline = started + args.seconds
    data = [prepare(12, edges) for edges in dag_class()]
    data.sort(key=lambda item: (-max(item["window"]), -item["entry_family_size"]))
    rng = random.Random(args.seed)
    records = []
    for item in data:
        if time.monotonic() >= deadline:
            break
        record = probe_type(12, item, rng, deadline, args.trial_limit, args.graph_limit)
        records.append(record)
        print(json.dumps({
            "outside_arc": record["outside_arc"],
            "graph_sample": record["compatible_graph_sampled"],
            "stop": record["stopped_by"],
            "packing_defect": record["packing_defect"] is not None,
        }), flush=True)
        if record["packing_defect"] is not None:
            break
    result = {
        "scope": "Bounded sampling of maximal compatible attachments to a12-cycle with4outsiders",
        "cycle_length": 12, "outside_vertex_count": 4,
        "dag_class_count": len(data),
        "all_class_entry_family_size": sum(item["entry_family_size"] for item in data),
        "largest_class_entry_family_size": max(item["entry_family_size"] for item in data),
        "seed": args.seed, "runtime_budget_seconds": args.seconds,
        "runtime_seconds": time.monotonic() - started,
        "trial_limit_per_class": args.trial_limit, "compatible_graph_limit_per_class": args.graph_limit,
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "structural_helper_sha256": sha256(Path(__file__).with_name("weighted_three.py").read_bytes()).hexdigest(),
        "dag": records,
        "packing_defect_found": any(item["packing_defect"] is not None for item in records),
        "full_enumeration_performed": False,
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "dag_class_count": result["dag_class_count"],
        "all_class_entry_family_size": result["all_class_entry_family_size"],
        "classes_sampled": len(records),
        "entry_family_sampled": sum(item["unique_entry_family_sampled"] for item in records),
        "graph_sampled": sum(item["compatible_graph_sampled"] for item in records),
        "runtime_seconds": result["runtime_seconds"],
        "packing_defect_found": result["packing_defect_found"],
    }), flush=True)


if __name__ == "__main__":
    main()
