"""Two-vertex splitting with dual-slack-prioritized safe saturation."""

from __future__ import annotations

import argparse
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
from vertex_split import base_graph, strongly_connected
from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_probe import blow_up
from weighted_verify import check_certificate


def split_seed(other, variant, seed):
    vertices = [0, other]
    projection = list(range(78)) + vertices
    raw = [[(projection[u] + j) % 78 for j in range(1, 8)] for u in range(80)]
    rng = random.Random(seed)
    routing = []
    destination = {}
    for i, head in enumerate(vertices):
        tails = [u for u in range(80) if head in raw[u]]
        remaining = tails[1:]
        rng.shuffle(remaining)
        amount = len(tails) // 2 if variant == 0 else (1 if i == 0 else len(tails) - 1)
        original = sorted([tails[0]] + remaining[:amount - 1])
        clone = sorted(remaining[amount - 1:])
        assert original and clone
        routing.append({"base_vertex": head, "clone_vertex": 78 + i,
                        "incoming_tail": tails, "original_incoming_tail": original,
                        "clone_incoming_tail": clone})
        for u in tails:
            destination[u, head] = head if u in original else 78 + i
    graph = [sorted(destination.get((u, v), v) for v in row) for u, row in enumerate(raw)]
    assert all(len(row) == 7 and len(set(row)) == 7 for row in graph)
    return graph, {"other_split_vertex": other, "variant": variant, "routing_seed": seed,
                   "split_vertex": vertices, "clone_vertex": [78, 79],
                   "projection": projection, "routing": routing}


def saturation(original, certificate, seed, mode):
    graph = [row[:] for row in original]
    y = list(map(Fraction, certificate["dual"]))
    x = list(map(Fraction, certificate["primal"]))
    load = [sum(y[u] for u, row in enumerate(graph) if v in row) for v in range(80)]
    assert all(value <= 1 for value in load)
    reach = [distance(graph, v) for v in range(80)]
    candidates = [(u, v) for u in range(80) for v in range(80)
                  if u != v and v not in graph[u] and reach[v][u] >= 11]
    rng = random.Random(seed)
    rng.shuffle(candidates)
    initial = [list(arc) for arc in candidates]
    decisions, added = [], []

    def priority(arc):
        u, v = arc
        excess = y[u] - (1 - load[v])
        invalidates_column = int(y[u] > 0 and excess > 0)
        return ((invalidates_column, excess, y[u] * x[v], y[u]) if mode == 0 else
                (invalidates_column, y[u] * x[v], excess, y[u]))

    while candidates:
        position = max(range(len(candidates)), key=lambda i: priority(candidates[i]))
        u, v = candidates.pop(position)
        slack = 1 - load[v]
        safe = distance(graph, v, u) >= 11
        before_feasible = all(value <= 1 for value in load)
        decisions.append({"arc": [u, v], "dual_tail": str(y[u]), "column_slack_before": str(slack),
                          "excess": str(y[u] - slack), "safe": safe,
                          "source_dual_feasible_before": before_feasible})
        if safe:
            graph[u].append(v)
            load[v] += y[u]
            added.append([u, v])
    return [sorted(row) for row in graph], {"saturation_seed": seed, "priority_mode": mode,
             "initial_candidate_order": initial, "candidate_decision": decisions,
             "added_arc": added, "source_dual_feasible_after": all(value <= 1 for value in load),
             "source_dual_final_column_load": list(map(str, load))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=802101)
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--graphs", type=int, default=20)
    args = parser.parse_args()
    root = Path(__file__).parent
    started = time.monotonic()
    records, trace, by_hash, saturated_records = [], [], {}, set()
    best, candidate = None, None
    stop_reason = "case_exhaustion"

    def evaluate(graph, label, metadata):
        nonlocal best, candidate
        digest = canonical_adjacency_sha256(graph)
        if digest in by_hash:
            index = by_hash[digest]
            trace.append({"label": label, "record": index, "duplicate": True, **metadata})
            return index
        assert len(records) < args.graphs
        degree = min(map(len, graph))
        check = verify_graph_data({"n": len(graph), "r": degree, "adjacency": graph})
        assert check["algorithms_agree"] and check["bfs_girth"] >= 12 and strongly_connected(graph)
        certificate = covering_certificate(graph)
        assert certificate["demand"] == 1 and certificate["lower_weight"] == 0
        tau = Fraction(check_certificate(graph, certificate))
        primal = list(map(Fraction, certificate["primal"]))
        support = [u for u, value in enumerate(primal) if value > 0]
        supported = induced(graph, support)
        support_check = verify_graph_data({"n": len(supported), "r": min(map(len, supported)), "adjacency": supported})
        assert support_check["algorithms_agree"]
        denominator = lcm(*(value.denominator for value in primal))
        index = len(records)
        item = {"label": label, "adjacency": graph, "adjacency_sha256": digest,
                "vertex_count": len(graph), "arc_count": sum(map(len, graph)),
                "minimum_outdegree": degree, "maximum_outdegree": max(map(len, graph)),
                "girth": check["bfs_girth"], "strongly_connected": True, "independent_verification": check,
                "fractional_domination": certificate, "primal_support": support,
                "support_girth": support_check["bfs_girth"],
                "support_adjacency_sha256": canonical_adjacency_sha256(supported),
                "least_primal_denominator": denominator,
                "positive_primal_value": sorted({str(value) for value in primal if value > 0}),
                "recognized_circulant_support": recognize_support(graph, support, primal),
                "beats_78_over_7": tau < Fraction(78, 7),
                "qualifies": tau <= max(check["bfs_girth"], support_check["bfs_girth"]) - 1}
        records.append(item)
        by_hash[digest] = index
        trace.append({"label": label, "record": index, "duplicate": False, **metadata})
        if best is None or tau < Fraction(records[best]["fractional_domination"]["optimum"]):
            best = index
        print(json.dumps({"record": index, "label": label, "tau": str(tau), "arcs": item["arc_count"],
                          "q": denominator, "support_degree": item["recognized_circulant_support"]["degree"]
                          if item["recognized_circulant_support"] else None}), flush=True)
        if item["qualifies"]:
            weight = [int(primal[u] * denominator) for u in support]
            expanded = blow_up(supported, weight)
            data = {"n": len(expanded), "r": denominator, "adjacency": expanded,
                    "base_record": index, "support": support, "weight": weight}
            verified = verify_graph_data(data)
            assert verified["is_counterexample"]
            path = root / "double_split_counterexample.json"
            path.write_text(json.dumps(data, indent=2) + "\n")
            candidate = {"record": index, "file": path.name, "independent_verification": verified}
        return index

    evaluate(base_graph(), "base_c78", {"operation": "baseline"})
    assert records[0]["fractional_domination"]["optimum"] == "78/7"
    cases = [(other, variant) for variant in (0, 1) for other in (7, 13, 39, 1)]
    stopped = False
    for case_index, (other, variant) in enumerate(cases):
        if len(records) >= args.graphs or time.monotonic() - started >= args.seconds or candidate:
            stop_reason = "graph_limit" if len(records) >= args.graphs else "verified_counterexample" if candidate else "time_limit"
            break
        seed = args.seed + 1000 + case_index
        graph, routing = split_seed(other, variant, seed)
        source = evaluate(graph, f"seed_{other}_{variant}", {"operation": "split_seed", "case_index": case_index, **routing})
        assert Fraction(records[source]["fractional_domination"]["optimum"]) >= Fraction(78, 7)
        for mode in range(2):
            if len(records) >= args.graphs or time.monotonic() - started >= args.seconds or candidate:
                stop_reason = "graph_limit" if len(records) >= args.graphs else "verified_counterexample" if candidate else "time_limit"
                stopped = True
                break
            proposal, decisions = saturation(graph, records[source]["fractional_domination"],
                                             args.seed + 2 * case_index + mode, mode)
            index = evaluate(proposal, f"saturated_{other}_{variant}_{mode}",
                             {"operation": "saturation", "case_index": case_index,
                              "source_record": source, **decisions})
            saturated_records.add(index)
            if len(saturated_records) >= 8 and all(records[i]["recognized_circulant_support"] is not None
                                                and not records[i]["beats_78_over_7"] for i in saturated_records):
                stop_reason = "known_support_plateau"
                stopped = True
                break
        if stopped:
            break
    result = {"seed": args.seed, "seconds_limit_after_sage_setup": args.seconds,
              "distinct_graph_limit": args.graphs, "case_order": [list(case) for case in cases],
              "elapsed_seconds_after_sage_setup": round(time.monotonic() - started, 6), "stop_reason": stop_reason,
              "benchmark": "78/7", "mother_threshold_at_girth_12": "11", "sage_version": version(),
              "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                for name in ("double_split.py", "vertex_split.py", "circulant_fractional.py", "fractional_search.py",
                             "weighted_probe.py", "weighted_verify.py", "verify.py")},
              "record": records, "trace": trace, "best_record": best,
              "saturated_record": sorted(saturated_records), "counterexample": candidate,
              "scope": "Bounded two-vertex splits of C78 with seeded routing and safe saturation ranked by the source optimal dual; no exclusion of other routing or additions."}
    (root / "double_split_result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"records": len(records), "trace_entries": len(trace), "saturated_records": len(saturated_records),
                      "elapsed": result["elapsed_seconds_after_sage_setup"], "stop_reason": stop_reason,
                      "best_tau": records[best]["fractional_domination"]["optimum"]}), flush=True)


if __name__ == "__main__":
    main()
