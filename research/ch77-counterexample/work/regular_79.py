"""Exact fractional search in the 79-vertex seven/eight row family."""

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
from fractional_search import covering_certificate, induced
from verify import bfs_shortest_cycle, canonical_adjacency_sha256, verify_graph_data
from weighted_probe import blow_up
from weighted_verify import check_certificate


N = 79


def graph_of(pattern):
    selected = set(pattern)
    return [sorted([(u + step) % N for step in range(1, 7)]
                   + [(u + (8 if u in selected else 7)) % N]) for u in range(N)]


def canonical_pattern(pattern):
    values = sorted(set(pattern))
    if not values:
        return [], 0
    candidates = [(tuple(sorted((u - shift) % N for u in values)), shift) for shift in values]
    normalized, shift = min(candidates)
    return list(normalized), shift


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=791107)
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--patterns", type=int, default=20)
    parser.add_argument("--proposals", type=int, default=2000)
    args = parser.parse_args()
    root = Path(__file__).parent
    started = time.monotonic()  # Sage/module initialization precedes the budget.
    records, trace, seen = [], [], {}
    best, current, candidate = None, None, None
    benchmark = Fraction(78, 7)
    stop_reason = "proposal_limit"

    def evaluate(pattern, label):
        nonlocal best, candidate
        graph = graph_of(pattern)
        verified = verify_graph_data({"n": N, "r": 7, "adjacency": graph})
        assert verified["algorithms_agree"] and verified["bfs_girth"] >= 12
        assert all(len(row) == 7 for row in graph)
        certificate = covering_certificate(graph)
        assert certificate["demand"] == 1 and certificate["lower_weight"] == 0
        tau = Fraction(check_certificate(graph, certificate))
        primal = list(map(Fraction, certificate["primal"]))
        support = [v for v in range(N) if primal[v] > 0]
        support_graph = induced(graph, support)
        support_verified = verify_graph_data({"n": len(support), "r": min(map(len, support_graph)),
                                              "adjacency": support_graph})
        assert support_verified["algorithms_agree"]
        q = lcm(*(x.denominator for x in primal))
        indegree = [sum(v in row for row in graph) for v in range(N)]
        support_map = recognize_support(graph, support, primal)
        index = len(records)
        item = {"label": label, "pattern": pattern, "adjacency": graph,
                "adjacency_sha256": canonical_adjacency_sha256(graph), "indegree": indegree,
                "unequal_indegree": len(set(indegree)) > 1, "girth": verified["bfs_girth"],
                "independent_verification": verified, "fractional_domination": certificate,
                "primal_support": support, "support_girth": support_verified["bfs_girth"],
                "support_adjacency_sha256": canonical_adjacency_sha256(support_graph),
                "least_primal_denominator": q,
                "positive_primal_value": sorted({str(x) for x in primal if x}),
                "recognized_circulant_support": support_map,
                "beats_79_over_7": tau < Fraction(79, 7), "beats_78_over_7": tau < benchmark,
                "qualifies": tau <= max(verified["bfs_girth"], support_verified["bfs_girth"]) - 1}
        records.append(item)
        seen[tuple(pattern)] = index
        if best is None or tau < Fraction(records[best]["fractional_domination"]["optimum"]):
            best = index
        print(json.dumps({"record": index, "pattern": pattern, "tau": str(tau),
                          "q": q, "recognized_support": support_map,
                          "beats_78_over_7": item["beats_78_over_7"]}), flush=True)
        if item["qualifies"]:
            weight = [int(primal[v] * q) for v in support]
            expanded = blow_up(support_graph, weight)
            data = {"n": len(expanded), "r": q, "adjacency": expanded,
                    "base_record": index, "base_support": support, "weight": weight}
            check = verify_graph_data(data)
            assert check["is_counterexample"]
            path = root / "regular_79_counterexample.json"
            path.write_text(json.dumps(data, indent=2) + "\n")
            candidate = {"record": index, "file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                         "independent_verification": check}
        return index

    current = evaluate([], "baseline_c79")
    assert records[0]["fractional_domination"]["optimum"] == "79/7"
    trace.append({"operation": "initial", "pattern": [], "record": current})
    current = evaluate([0], "single_switch")
    assert Fraction(records[1]["fractional_domination"]["optimum"]) < Fraction(79, 7)
    trace.append({"operation": "single_switch", "source_record": 0,
                  "toggle": [0], "pattern": [0], "record": current, "accepted_to_chain": True})
    for iteration in range(args.proposals):
        if candidate is not None:
            stop_reason = "verified_counterexample"
            break
        if len(records) >= args.patterns:
            stop_reason = "distinct_pattern_limit"
            break
        if time.monotonic() - started >= args.seconds:
            stop_reason = "time_limit"
            break
        rng = random.Random(args.seed + iteration)
        source = rng.randrange(len(records)) if iteration % 5 == 4 else current
        count = (1, 2, 3, 4)[iteration % 4]
        toggles = sorted(rng.sample(range(N), count))
        raw = set(records[source]["pattern"]) ^ set(toggles)
        pattern, rotation = canonical_pattern(raw)
        event = {"operation": "toggle", "iteration": iteration, "seed": args.seed + iteration,
                 "source_record": source, "toggle": toggles, "rotation": rotation, "pattern": pattern}
        graph = graph_of(pattern)
        cycle = bfs_shortest_cycle(graph)
        assert cycle is not None
        if len(cycle) - 1 < 12:
            event.update({"status": "short_cycle_rejected", "short_cycle": cycle})
            trace.append(event)
            continue
        if tuple(pattern) in seen:
            index = seen[tuple(pattern)]
            event.update({"status": "duplicate_valid", "record": index})
        else:
            index = evaluate(pattern, f"toggle_{iteration}")
            event.update({"status": "new_valid", "record": index})
        tau = Fraction(records[index]["fractional_domination"]["optimum"])
        current_tau = Fraction(records[current]["fractional_domination"]["optimum"])
        draw = rng.random()
        accepted = tau <= current_tau or draw < 0.15
        event.update({"chain_before": current, "acceptance_draw": draw, "accepted_to_chain": accepted})
        if accepted:
            current = index
        trace.append(event)
        # The baseline is a control; test novelty among changed patterns only.
        changed = records[1:]
        if len(changed) >= 8 and all(item["recognized_circulant_support"] is not None
                                    and item["recognized_circulant_support"]["degree"] <= 6
                                    and not item["beats_78_over_7"] for item in changed):
            stop_reason = "known_support_plateau"
            break
    result = {"seed": args.seed, "seconds_limit_after_sage_setup": args.seconds,
              "distinct_pattern_limit": args.patterns, "proposal_limit": args.proposals,
              "elapsed_seconds_after_sage_setup": round(time.monotonic() - started, 6),
              "stop_reason": stop_reason, "benchmark": "78/7", "baseline_benchmark": "79/7",
              "mother_threshold_at_girth_12": "11", "sage_version": version(),
              "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                                for name in ("regular_79.py", "circulant_fractional.py", "fractional_search.py",
                                             "weighted_probe.py", "weighted_verify.py", "verify.py")},
              "record": records, "trace": trace, "best_record": best,
              "current_record": current, "counterexample": candidate,
              "scope": "Bounded search in the order-79 family with steps 1..6 fixed and one step 7/8 choice per row; rotations canonicalized; no global exclusion."}
    path = root / "regular_79_result.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"records": len(records), "trace_entries": len(trace), "stop_reason": stop_reason,
                      "elapsed": result["elapsed_seconds_after_sage_setup"],
                      "best_tau": records[best]["fractional_domination"]["optimum"]}), flush=True)


if __name__ == "__main__":
    main()
