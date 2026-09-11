"""Split a circulant vertex, break the collapse map, and certify exact covers."""

from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path
import random
import time

from sage.all import version

from circulant_fractional import recognize_support
from fractional_search import covering_certificate, distance, induced
from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_probe import blow_up
from weighted_verify import check_certificate


def base_graph():
    return [sorted((u + step) % 78 for step in range(1, 8)) for u in range(78)]


def split_graph(mask):
    assert 0 <= mask < 63
    graph = base_graph() + [list(range(1, 8))]
    original_tails = [71] + [72 + bit for bit in range(6) if mask & (1 << bit)]
    clone_tails = [u for u in range(71, 78) if u not in original_tails]
    for u in clone_tails:
        graph[u].remove(0)
        graph[u].append(78)
        graph[u].sort()
    return graph, original_tails, clone_tails


def strongly_connected(graph):
    reverse = [[] for _ in graph]
    for u, row in enumerate(graph):
        for v in row:
            reverse[v].append(u)
    for adjacency in (graph, reverse):
        seen, queue = {0}, deque([0])
        while queue:
            for v in adjacency[queue.popleft()]:
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
        if len(seen) != len(graph):
            return False
    return True


def saturate_split(original, seed, split_first):
    graph = [row[:] for row in original]
    assert 8 not in graph[78] and distance(graph, 8, 78) >= 11
    graph[78].append(8)
    graph[78].sort()
    forced_check = verify_graph_data({"n": 79, "r": 7, "adjacency": graph})
    assert forced_check["algorithms_agree"] and forced_check["bfs_girth"] >= 12
    reach = [distance(graph, v) for v in range(79)]
    candidates = [(u, v) for u in range(79) for v in range(79)
                  if u != v and v not in graph[u] and reach[v][u] >= 11]
    rng = random.Random(seed)
    rng.shuffle(candidates)
    if split_first:
        candidates.sort(key=lambda arc: arc[0] not in (0, 78))
    added = [[78, 8]]
    for u, v in candidates:
        if distance(graph, v, u) >= 11:
            graph[u].append(v)
            added.append([u, v])
    graph = [sorted(row) for row in graph]
    return graph, {"seed": seed, "split_vertices_first": split_first,
                   "forced_arc": [78, 8], "forced_completion_girth": forced_check["bfs_girth"],
                   "initial_safe_arc_count_after_forced_arc": len(candidates), "added_arc": added}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=792001)
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--graphs", type=int, default=20)
    args = parser.parse_args()
    root = Path(__file__).parent
    started = time.monotonic()
    records, trace, by_hash = [], [], {}
    best, candidate = None, None
    stop_reason = "partition_exhaustion"
    saturated_records = set()

    def evaluate(graph, label, metadata):
        nonlocal best, candidate
        graph = [sorted(row) for row in graph]
        digest = canonical_adjacency_sha256(graph)
        if digest in by_hash:
            index = by_hash[digest]
            trace.append({"label": label, "record": index, "duplicate": True, **metadata})
            return index
        assert len(records) < args.graphs
        degree = min(map(len, graph))
        verified = verify_graph_data({"n": len(graph), "r": degree, "adjacency": graph})
        assert verified["algorithms_agree"] and verified["bfs_girth"] >= 12 and strongly_connected(graph)
        certificate = covering_certificate(graph)
        assert certificate["demand"] == 1 and certificate["lower_weight"] == 0
        tau = Fraction(check_certificate(graph, certificate))
        weights = list(map(Fraction, certificate["primal"]))
        support = [u for u in range(len(graph)) if weights[u] > 0]
        supported = induced(graph, support)
        support_check = verify_graph_data({"n": len(supported), "r": min(map(len, supported)), "adjacency": supported})
        assert support_check["algorithms_agree"]
        denominator = lcm(*(value.denominator for value in weights))
        projection = [u if u < 78 else 0 for u in range(len(graph))]
        base = base_graph()
        broken = [[u, v] for u, row in enumerate(graph) for v in row if projection[v] not in base[projection[u]]]
        index = len(records)
        item = {"label": label, "adjacency": graph, "adjacency_sha256": digest,
                "vertex_count": len(graph), "arc_count": sum(map(len, graph)),
                "minimum_outdegree": degree, "maximum_outdegree": max(map(len, graph)),
                "girth": verified["bfs_girth"], "independent_verification": verified,
                "strongly_connected": True, "arcs_breaking_collapse_homomorphism": broken,
                "fractional_domination": certificate, "primal_support": support,
                "support_girth": support_check["bfs_girth"],
                "support_adjacency_sha256": canonical_adjacency_sha256(supported),
                "least_primal_denominator": denominator,
                "positive_primal_value": sorted({str(value) for value in weights if value > 0}),
                "recognized_circulant_support": recognize_support(graph, support, weights),
                "beats_78_over_7": tau < Fraction(78, 7),
                "qualifies": tau <= max(verified["bfs_girth"], support_check["bfs_girth"]) - 1}
        records.append(item)
        by_hash[digest] = index
        trace.append({"label": label, "record": index, "duplicate": False, **metadata})
        if best is None or tau < Fraction(records[best]["fractional_domination"]["optimum"]):
            best = index
        print(json.dumps({"record": index, "label": label, "tau": str(tau), "arcs": item["arc_count"],
                          "q": denominator, "support_degree": item["recognized_circulant_support"]["degree"]
                          if item["recognized_circulant_support"] else None}), flush=True)
        if item["qualifies"]:
            weight = [int(weights[u] * denominator) for u in support]
            expanded = blow_up(supported, weight)
            data = {"n": len(expanded), "r": denominator, "adjacency": expanded,
                    "base_record": index, "support": support, "weight": weight}
            check = verify_graph_data(data)
            assert check["is_counterexample"]
            path = root / "vertex_split_counterexample.json"
            path.write_text(json.dumps(data, indent=2) + "\n")
            candidate = {"record": index, "file": path.name,
                         "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "independent_verification": check}
        return index

    evaluate(base_graph(), "base_c78", {"operation": "baseline"})
    assert records[0]["fractional_domination"]["optimum"] == "78/7"
    order = [0, 21, 42, 62] + [mask for mask in range(63) if mask not in (0, 21, 42, 62)]
    stopped = False
    for partition_index, mask in enumerate(order):
        if len(records) >= args.graphs or time.monotonic() - started >= args.seconds or candidate is not None:
            stop_reason = "graph_limit" if len(records) >= args.graphs else "verified_counterexample" if candidate else "time_limit"
            break
        graph, original, clone = split_graph(mask)
        source = evaluate(graph, f"split_seed_{mask}", {"operation": "split_seed", "mask": mask,
                           "original_incoming_tail": original, "clone_incoming_tail": clone})
        for ordering in range(2):
            if len(records) >= args.graphs or time.monotonic() - started >= args.seconds or candidate is not None:
                stop_reason = "graph_limit" if len(records) >= args.graphs else "verified_counterexample" if candidate else "time_limit"
                stopped = True
                break
            seed = args.seed + 2 * partition_index + ordering
            proposal, edits = saturate_split(graph, seed, ordering == 0)
            index = evaluate(proposal, f"saturated_{mask}_{ordering}",
                             {"operation": "saturation", "mask": mask, "source_record": source,
                              "ordering": ordering, **edits})
            saturated_records.add(index)
            if len(saturated_records) >= 8 and all(records[i]["recognized_circulant_support"] is not None
                                                and not records[i]["beats_78_over_7"] for i in saturated_records):
                stop_reason = "known_support_plateau"
                stopped = True
                break
        if stopped:
            break
    result = {"seed": args.seed, "seconds_limit_after_sage_setup": args.seconds,
              "distinct_graph_limit": args.graphs, "partition_order": order,
              "elapsed_seconds_after_sage_setup": round(time.monotonic() - started, 6),
              "stop_reason": stop_reason, "benchmark": "78/7", "mother_threshold_at_girth_12": "11",
              "sage_version": version(), "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                for name in ("vertex_split.py", "circulant_fractional.py", "fractional_search.py",
                             "weighted_probe.py", "weighted_verify.py", "verify.py")},
              "record": records, "trace": trace, "best_record": best,
              "saturated_record": sorted(saturated_records), "counterexample": candidate,
              "scope": "Bounded canonical incoming partitions of a single split C78 vertex followed by safe saturation in two deterministic orders; no exclusion of other splits or supersets."}
    (root / "vertex_split_result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"records": len(records), "traces": len(trace), "saturated_records": len(saturated_records),
                      "elapsed": result["elapsed_seconds_after_sage_setup"], "stop_reason": stop_reason,
                      "best_tau": records[best]["fractional_domination"]["optimum"]}), flush=True)


if __name__ == "__main__":
    main()
