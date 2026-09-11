"""Bounded exact-cover search from new cycle families, with a packing stop."""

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

from fractional_search import covering_certificate, distance, induced, normalize, saturate, short_return_path
from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_probe import blow_up
from weighted_verify import check_certificate, check_graph


def disjoint_cycle(lengths):
    graph = []
    offset = 0
    for length in lengths:
        graph.extend([[offset + (vertex + 1) % length] for vertex in range(length)])
        offset += length
    return graph


def seed_graphs(seed):
    generator = random.Random(seed)
    outside = disjoint_cycle([12])
    for vertex in range(12, 24):
        outside.append(sorted(generator.sample(range(vertex), generator.randint(1, 3))))
    return [
        ("two_disjoint_12_cycles", disjoint_cycle([12, 12])),
        ("three_disjoint_12_cycles", disjoint_cycle([12, 12, 12])),
        ("disjoint_12_and_13_cycles", disjoint_cycle([12, 13])),
        ("cycle_12_with_12_acyclic_outsiders", outside),
    ]


def coordinated_ejection(original, certificate, seed):
    """Force two candidate arcs, permitting zero rows until the repair ends."""
    graph = [row[:] for row in original]
    generator = random.Random(seed)
    primal = list(map(Fraction, certificate["primal"]))
    dual = list(map(Fraction, certificate["dual"]))
    edits = []
    deletions = 0

    def insert_after_cut(u, v):
        nonlocal deletions
        while True:
            path = short_return_path(graph, v, u)
            if not path:
                graph[u].append(v)
                edits.append(["add", u, v])
                return True
            if deletions == 16:
                return False
            generator.shuffle(path)
            # Unlike the previous search, degree-one tails are eligible.
            a, b = min(path, key=lambda edge: dual[edge[0]] * primal[edge[1]])
            graph[a].remove(b)
            edits.append(["remove", a, b])
            deletions += 1

    for _ in range(2):
        choices = [(u, v) for u in range(len(graph)) for v in range(len(graph))
                   if u != v and v not in graph[u] and dual[u] * primal[v] > 0]
        if not choices:
            return normalize(original), [], {"accepted_repair": False, "reason": "no_weighted_candidate",
                                            "discarded_edit": edits}
        sampled = generator.sample(choices, min(32, len(choices)))
        u, v = max(sampled, key=lambda edge: dual[edge[0]] * primal[edge[1]])
        if not insert_after_cut(u, v):
            return normalize(original), [], {"accepted_repair": False, "reason": "deletion_limit",
                                            "discarded_edit": edits}
    for _ in range(24):
        empty = [u for u, row in enumerate(graph) if not row]
        if not empty:
            return normalize(graph), edits, {"accepted_repair": True, "reason": None,
                                            "discarded_edit": []}
        u = generator.choice(empty)
        safe = [v for v in range(len(graph)) if u != v and distance(graph, v, u) >= 11]
        if safe:
            generator.shuffle(safe)
            v = max(safe, key=lambda target: primal[target])
            graph[u].append(v)
            edits.append(["add", u, v])
        else:
            choices = [v for v in range(len(graph)) if v != u]
            generator.shuffle(choices)
            v = max(choices, key=lambda target: primal[target])
            if not insert_after_cut(u, v):
                break
    return normalize(original), [], {"accepted_repair": False, "reason": "repair_limit",
                                    "discarded_edit": edits}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=771201)
    parser.add_argument("--seconds", type=float, default=90)
    parser.add_argument("--mutation-limit", type=int, default=64)
    args = parser.parse_args()
    root = Path(__file__).parent
    started = time.monotonic()
    records, trace = [], []
    by_hash = {}
    best = None
    stopped_at_time = False
    candidate = None

    def score(record):
        return (Fraction(record["fractional_domination"]["optimum"]),
                -int(record["least_primal_denominator"] >= 7),
                -len(record["positive_primal_value"]),
                -record["least_primal_denominator"], -record["arc_count"])

    def evaluate(graph, label, metadata):
        nonlocal best, candidate, stopped_at_time
        if time.monotonic() - started >= args.seconds:
            stopped_at_time = True
            return None
        graph = normalize(graph)
        digest = canonical_adjacency_sha256(graph)
        if digest in by_hash:
            index = by_hash[digest]
            trace.append({"label": label, "record": index, "duplicate": True, **metadata})
            return index
        girth = check_graph(graph)
        assert girth >= 12 and min(map(len, graph)) > 0
        certificate = covering_certificate(graph)
        assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
        tau = Fraction(check_certificate(graph, certificate))
        primal = list(map(Fraction, certificate["primal"]))
        dual = list(map(Fraction, certificate["dual"]))
        support = [u for u, weight in enumerate(primal) if weight > 0]
        denominator = lcm(*(primal[u].denominator for u in support))
        support_graph = induced(graph, support)
        support_girth = check_graph(support_graph)
        index = len(records)
        record = {
            "label": label, "adjacency": graph, "adjacency_sha256": digest,
            "vertex_count": len(graph), "arc_count": sum(map(len, graph)),
            "minimum_outdegree": min(map(len, graph)), "maximum_outdegree": max(map(len, graph)),
            "girth": girth, "fractional_domination": certificate,
            "least_primal_denominator": denominator,
            "positive_primal_value": sorted(set(str(primal[u]) for u in support)),
            "primal_support": support, "support_girth": support_girth,
            "integral_dual_row": [u for u, weight in enumerate(dual) if weight == 1]
                                if all(weight in (0, 1) for weight in dual) else None,
        }
        records.append(record)
        by_hash[digest] = index
        trace.append({"label": label, "record": index, "duplicate": False, **metadata})
        if best is None or score(record) < score(records[best]):
            best = index
        print(json.dumps({"record": index, "label": label, "n": len(graph),
                          "arcs": record["arc_count"], "tau": str(tau),
                          "least_denominator": denominator,
                          "positive_value_count": len(record["positive_primal_value"])}), flush=True)
        # Check both the full base and the actual positive support.
        if tau <= max(girth, support_girth) - 1:
            weights = [int(primal[u] * denominator) for u in support]
            expanded = blow_up(support_graph, weights)
            data = {"n": len(expanded), "r": denominator, "adjacency": expanded,
                    "base_adjacency_sha256": digest, "support": support, "weight": weights}
            report = verify_graph_data(data)
            assert report["is_counterexample"]
            path = root / "new_fractional_counterexample.json"
            path.write_text(json.dumps(data, indent=2) + "\n")
            candidate = {"record": index, "file": path.name, "verification": report}
        return index

    seeds = seed_graphs(args.seed)
    current = []
    saturated_seed_records = []
    for family, (name, graph) in enumerate(seeds):
        initial = evaluate(graph, name + "_initial", {"operation": "initial", "family": family})
        if initial is None:
            break
        incumbent = initial
        for order in range(2):
            seed = args.seed + 100 * family + order
            proposal, details = saturate(graph, seed)
            result = evaluate(proposal, name + "_saturate_" + str(order),
                              {"operation": "saturate", "source_record": initial,
                               "seed": seed, **details})
            if result is None:
                break
            saturated_seed_records.append(result)
            if score(records[result]) <= score(records[incumbent]):
                incumbent = result
        current.append(incumbent)
        if candidate or stopped_at_time:
            break
    packing_gate = len(saturated_seed_records) == 8 and all(
        records[index]["fractional_domination"]["optimum"] == "12"
        and records[index]["integral_dual_row"] is not None
        and len(records[index]["integral_dual_row"]) == 12
        for index in saturated_seed_records)
    print(json.dumps({"initial_packing_gate": packing_gate,
                      "next_mechanism": "coordinated_two_arc_ejection_allowing_temporary_empty_rows"}), flush=True)
    early_packing_stop = False
    mutation_records = []
    for iteration in range(args.mutation_limit):
        if candidate or stopped_at_time or len(current) < len(seeds):
            break
        family = iteration % len(seeds)
        source = current[family]
        seed = args.seed + 1000 + iteration
        proposal, edits, repair = coordinated_ejection(
            records[source]["adjacency"], records[source]["fractional_domination"], seed)
        proposal, saturation = saturate(proposal, seed + 1000)
        result = evaluate(proposal, seeds[family][0] + "_coordinated_" + str(iteration),
                          {"operation": "coordinated_ejection", "source_record": source,
                           "seed": seed, "edit": edits, **repair, **saturation})
        if result is None:
            break
        mutation_records.append(result)
        accepted = score(records[result]) <= score(records[source])
        trace[-1]["accepted_to_chain"] = accepted
        if accepted:
            current[family] = result
        # One short batch tests the mechanism change. Do not spend the whole
        # allowance repeating the same certified packing and denominator.
        if packing_gate and iteration == 31 and all(
            records[index]["fractional_domination"]["optimum"] == "12"
            and records[index]["integral_dual_row"] is not None
            and len(records[index]["integral_dual_row"]) == 12
            and records[index]["least_primal_denominator"] < 7
            and len(records[index]["positive_primal_value"]) == 1
            for index in mutation_records):
            early_packing_stop = True
            break
    result = {
        "schema_version": 1, "seed": args.seed, "seconds_limit": args.seconds,
        "mutation_limit": args.mutation_limit, "elapsed_seconds": round(time.monotonic() - started, 6),
        "stopped_at_time_limit": stopped_at_time, "stopped_after_packing_retest": early_packing_stop,
        "initial_packing_gate": packing_gate, "sage_version": version(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "helper_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                          for name in ("fractional_search.py", "weighted_probe.py")},
        "seed_graph": [{"name": name, "adjacency": graph} for name, graph in seeds],
        "record": records, "trace": trace, "best_record": best,
        "saturated_seed_record": saturated_seed_records, "mutation_record": mutation_records,
        "family_current_record": current, "counterexample": candidate,
        "scope": "New initial cycle families, two saturation orders each, then bounded coordinated ejection; no family-wide exclusion.",
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output), "unique_graphs": len(records),
                      "proposals": len(trace), "best_tau": records[best]["fractional_domination"]["optimum"],
                      "packing_stop": early_packing_stop, "counterexample_found": bool(candidate)}), flush=True)


if __name__ == "__main__":
    main()
