"""Bounded fractional search beyond the fixed-order C78 benchmark 78/7."""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from math import exp, lcm
from pathlib import Path
import random
import time

from sage.all import version

from fractional_search import covering_certificate, distance, induced, normalize, saturate, short_return_path, weighted_ejection
from new_fractional import coordinated_ejection
from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_probe import blow_up
from weighted_verify import check_certificate, check_graph


def recognize_support(graph, support, primal):
    values = {primal[u] for u in support}
    if len(values) != 1:
        return None
    value = next(iter(values))
    inverse = 1 / value
    if inverse.denominator != 1:
        return None
    degree = int(inverse)
    size = len(support)
    if size != 11 * degree + 1:
        return None
    local = induced(graph, support)
    rows = list(map(set, local))
    if any(len(row) != degree for row in rows):
        return None
    if degree == 1:
        order = [0]
        while len(order) < size:
            nxt = local[order[-1]][0]
            if nxt in order:
                return None
            order.append(nxt)
    else:
        overlap = [[v for v in range(size) if u != v and len(rows[u] & rows[v]) == degree - 1]
                   for u in range(size)]
        if any(len(row) != 2 for row in overlap):
            return None
        order = [0, min(overlap[0])]
        while len(order) < size:
            choices = [v for v in overlap[order[-1]] if v != order[-2]]
            if len(choices) != 1 or choices[0] in order:
                return None
            order.append(choices[0])
    for sequence in (order, [order[0]] + list(reversed(order[1:]))):
        if all(rows[sequence[i]] == {sequence[(i + step) % size] for step in range(1, degree + 1)}
               for i in range(size)):
            return {"degree": degree, "vertex_count": size,
                    "cyclic_order_original_vertex": [support[u] for u in sequence]}
    return None


def boundary_ejection(original, certificate, seed):
    graph = [row[:] for row in original]
    generator = random.Random(seed)
    primal = list(map(Fraction, certificate["primal"]))
    dual = list(map(Fraction, certificate["dual"]))
    choices = [(u, v) for u in range(len(graph)) for v in range(len(graph))
               if u != v and v not in graph[u] and distance(graph, v, u) == 10]
    if not choices:
        return normalize(original), [], None
    sample = generator.sample(choices, min(32, len(choices)))
    u, v = max(sample, key=lambda edge: dual[edge[0]] * primal[edge[1]])
    removed = []
    while True:
        path = short_return_path(graph, v, u)
        if not path:
            graph[u].append(v)
            return normalize(graph), removed, [u, v]
        removable = [edge for edge in path if len(graph[edge[0]]) > 1]
        if not removable or len(removed) == 8:
            return normalize(original), [], None
        generator.shuffle(removable)
        a, b = min(removable, key=lambda edge: dual[edge[0]] * primal[edge[1]])
        graph[a].remove(b)
        removed.append([a, b])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--iterations", type=int, default=512)
    parser.add_argument("--seed", type=int, default=771801)
    args = parser.parse_args()
    root = Path(__file__).parent
    started = time.monotonic()
    records, trace = [], []
    by_hash = {}
    best = None
    candidate = None
    timed_out = False

    def score(item):
        return (Fraction(item["fractional_domination"]["optimum"]),
                -int(item["least_primal_denominator"] >= 7),
                -len(item["positive_primal_value"]),
                -item["least_primal_denominator"], -item["arc_count"])

    def evaluate(graph, label, metadata):
        nonlocal best, candidate, timed_out
        if time.monotonic() - started >= args.seconds:
            timed_out = True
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
        tau = Fraction(check_certificate(graph, certificate))
        primal = list(map(Fraction, certificate["primal"]))
        support = [u for u, value in enumerate(primal) if value > 0]
        denominator = lcm(*(primal[u].denominator for u in support))
        support_graph = induced(graph, support)
        support_girth = check_graph(support_graph)
        index = len(records)
        item = {
            "label": label, "adjacency": graph, "adjacency_sha256": digest,
            "vertex_count": len(graph), "arc_count": sum(map(len, graph)),
            "minimum_outdegree": min(map(len, graph)), "maximum_outdegree": max(map(len, graph)),
            "girth": girth, "fractional_domination": certificate,
            "primal_support": support, "support_girth": support_girth,
            "least_primal_denominator": denominator,
            "positive_primal_value": sorted(set(str(primal[u]) for u in support)),
            "recognized_circulant_support": recognize_support(graph, support, primal),
        }
        records.append(item)
        by_hash[digest] = index
        trace.append({"label": label, "record": index, "duplicate": False, **metadata})
        if best is None or score(item) < score(records[best]):
            best = index
        print(json.dumps({"record": index, "label": label, "n": len(graph),
                          "arcs": item["arc_count"], "tau": str(tau),
                          "denominator": denominator,
                          "recognized_support": item["recognized_circulant_support"] is not None}), flush=True)
        if tau <= max(girth, support_girth) - 1:
            weights = [int(primal[u] * denominator) for u in support]
            expanded = blow_up(support_graph, weights)
            data = {"n": len(expanded), "r": denominator, "adjacency": expanded,
                    "base_adjacency_sha256": digest, "support": support, "weight": weights}
            report = verify_graph_data(data)
            assert report["is_counterexample"]
            path = root / "circulant_fractional_counterexample.json"
            path.write_text(json.dumps(data, indent=2) + "\n")
            candidate = {"record": index, "file": path.name, "verification": report}
        return index

    full = [[(vertex + step) % 78 for step in range(1, 8)] for vertex in range(78)]
    current = evaluate(full, "full_c78", {"operation": "initial"})
    assert records[current]["fractional_domination"]["optimum"] == "78/7"
    novelty_stop = False
    mutation_count = 0
    for iteration in range(args.iterations):
        if timed_out or candidate is not None:
            break
        source = current
        graph = records[source]["adjacency"]
        certificate = records[source]["fractional_domination"]
        seed = args.seed + iteration
        generator = random.Random(seed)
        edits = []
        discarded = []
        if iteration % 4 == 0:
            proposal, removed, added = boundary_ejection(graph, certificate, seed)
            operation = "boundary_ejection"
            edits = [["remove", u, v] for u, v in removed]
            if added is not None:
                edits.append(["add", *added])
        elif iteration % 4 == 1:
            proposal, removed, added = weighted_ejection(graph, certificate, generator)
            operation = "weighted_ejection"
            edits = [["remove", u, v] for u, v in removed]
            if added is not None:
                edits.append(["add", *added])
        elif iteration % 4 == 2:
            proposal, edits, repair = coordinated_ejection(graph, certificate, seed)
            operation = "coordinated_ejection"
            discarded = repair["discarded_edit"]
        else:
            operation = "random_deletion"
            proposal = [row[:] for row in graph]
            edges = [(u, v) for u, row in enumerate(proposal) for v in row]
            generator.shuffle(edges)
            amount = (1, 3, 7, 14)[iteration // 4 % 4]
            for u, v in edges:
                if len(proposal[u]) > 1:
                    proposal[u].remove(v)
                    edits.append(["remove", u, v])
                    if len(edits) == amount:
                        break
        proposal, saturation = saturate(proposal, seed + 10000)
        result = evaluate(proposal, operation + "_" + str(iteration),
                          {"operation": operation, "source_record": source, "seed": seed,
                           "edit": edits, "discarded_edit": discarded, **saturation})
        if result is None:
            break
        mutation_count += 1
        delta = (Fraction(records[result]["fractional_domination"]["optimum"])
                 - Fraction(records[source]["fractional_domination"]["optimum"]))
        temperature = 0.02 - 0.015 * (iteration % 64) / 63
        accepted = delta <= 0 or generator.random() < exp(-float(delta) / temperature)
        trace[-1]["accepted_to_chain"] = accepted
        if accepted:
            current = result
        # Discarding zero-weight vertices changes the row set and receives
        # a fresh LP. Keep the larger chain on objective ties.
        if iteration % 16 == 15 and len(records[current]["primal_support"]) < records[current]["vertex_count"]:
            parent = current
            support = records[parent]["primal_support"]
            supported = induced(records[parent]["adjacency"], support)
            branch = evaluate(supported, "support_" + str(iteration),
                              {"operation": "support_restriction", "source_record": parent,
                               "support": support})
            if branch is None:
                break
            take_branch = Fraction(records[branch]["fractional_domination"]["optimum"]) < Fraction(records[parent]["fractional_domination"]["optimum"])
            trace[-1]["accepted_to_chain"] = take_branch
            if take_branch:
                current = branch
        if iteration == 127 and all(
            item["recognized_circulant_support"] is not None
            and Fraction(item["fractional_domination"]["optimum"]) >= Fraction(78, 7)
            for item in records):
            novelty_stop = True
            break
    result = {
        "schema_version": 1, "seed": args.seed, "seconds_limit": args.seconds,
        "iteration_limit": args.iterations, "completed_mutations": mutation_count,
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "stopped_at_time_limit": timed_out, "stopped_without_support_novelty": novelty_stop,
        "benchmark": "78/7", "counterexample_threshold_at_girth_12": "11",
        "sage_version": version(), "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "helper_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                          for name in ("fractional_search.py", "new_fractional.py", "weighted_probe.py")},
        "record": records, "trace": trace, "best_record": best,
        "current_record": current, "counterexample": candidate,
        "scope": "One fixed-order circulant seed followed by bounded asymmetric mutations and separately reoptimized support restrictions; no global exclusion.",
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output), "unique_graphs": len(records),
                      "completed_mutations": mutation_count,
                      "best_tau": records[best]["fractional_domination"]["optimum"],
                      "novelty_stop": novelty_stop, "timed_out": timed_out,
                      "counterexample_found": bool(candidate)}), flush=True)


if __name__ == "__main__":
    main()
