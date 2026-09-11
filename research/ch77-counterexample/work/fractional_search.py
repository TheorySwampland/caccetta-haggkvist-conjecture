"""Bounded search of asymmetric bases using exact fractional covering.

Run with Sage via uv. Every inserted arc is rechecked against current directed
return distances. Fixed seeds reproduce the proposal sequence; a wall-clock
limit can stop at an earlier completed evaluation.
"""

from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction
import hashlib
import json
from math import exp, lcm
from pathlib import Path
import random
import time

from sage.all import MixedIntegerLinearProgram, version

from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_probe import blow_up, lp_certificate
from weighted_verify import check_certificate, check_graph


def covering_certificate(graph):
    """Use the existing exact helper, handling a vacuous dual column locally."""
    n = len(graph)
    incoming = [[v for v in range(n) if u in graph[v]] for u in range(n)]
    if all(incoming):
        return lp_certificate(graph, 1, 0)
    # A zero-indegree column imposes only 0 <= 1 in the dual. The existing
    # helper passes Python True to Sage in this case; skip that tautology,
    # while preserving every original primal row constraint.
    primal = MixedIntegerLinearProgram(maximization=False, solver="PPL")
    x = primal.new_variable(nonnegative=True)
    primal.set_objective(sum(x[v] for v in range(n)))
    for row in graph:
        primal.add_constraint(sum(x[u] for u in row) >= 1)
    primal.solve()
    weights = [Fraction(str(primal.get_values(x[v]))) for v in range(n)]
    dual = MixedIntegerLinearProgram(maximization=True, solver="PPL")
    y = dual.new_variable(nonnegative=True)
    dual.set_objective(sum(y[v] for v in range(n)))
    for column in incoming:
        if column:
            dual.add_constraint(sum(y[v] for v in column) <= 1)
    dual.solve()
    dual_weights = [Fraction(str(dual.get_values(y[v]))) for v in range(n)]
    result = {"demand": 1, "lower_weight": 0, "optimum": str(sum(weights)),
              "primal": list(map(str, weights)), "dual": list(map(str, dual_weights)),
              "certificate_checked_with": "fractions.Fraction"}
    check_certificate(graph, result)
    return result


def normalize(graph):
    return [sorted(row) for row in graph]


def distance(graph, source, target=None):
    result = [len(graph) + 1] * len(graph)
    result[source] = 0
    queue = deque([source])
    while queue:
        vertex = queue.popleft()
        if target is not None and vertex == target:
            return result[target]
        if result[vertex] >= 10:
            continue
        for neighbor in graph[vertex]:
            if result[neighbor] > len(graph):
                result[neighbor] = result[vertex] + 1
                queue.append(neighbor)
    return result if target is None else result[target]


def saturate(graph, seed, certificate=None):
    graph = [row[:] for row in graph]
    n = len(graph)
    distances = [distance(graph, source) for source in range(n)]
    candidates = [(u, v) for u in range(n) for v in range(n)
                  if u != v and v not in graph[u] and distances[v][u] >= 11]
    generator = random.Random(seed)
    generator.shuffle(candidates)
    if certificate is not None:
        primal = list(map(Fraction, certificate["primal"]))
        dual = list(map(Fraction, certificate["dual"]))
        # Stable sort preserves the seeded random order among equal scores.
        candidates.sort(key=lambda edge: dual[edge[0]] * primal[edge[1]], reverse=True)
    inserted = []
    for source, target in candidates:
        # Earlier insertions can invalidate another formerly safe arc.
        if distance(graph, target, source) >= 11:
            graph[source].append(target)
            inserted.append([source, target])
    return normalize(graph), {"initial_safe_arc_count": len(candidates),
                              "inserted_arc": inserted,
                              "order": "dual_primal_priority" if certificate is not None else "random"}


def induced(graph, support):
    relabel = {vertex: label for label, vertex in enumerate(support)}
    return [[relabel[target] for target in graph[source] if target in relabel] for source in support]


def short_return_path(graph, source, target):
    parent = {source: None}
    queue = deque([(source, 0)])
    while queue:
        vertex, length = queue.popleft()
        if vertex == target:
            path = []
            while parent[vertex] is not None:
                path.append((parent[vertex], vertex))
                vertex = parent[vertex]
            return path
        if length == 10:
            continue
        for neighbor in graph[vertex]:
            if neighbor not in parent:
                parent[neighbor] = vertex
                queue.append((neighbor, length + 1))
    return []


def weighted_ejection(graph, certificate, generator):
    graph = [row[:] for row in graph]
    primal = list(map(Fraction, certificate["primal"]))
    dual = list(map(Fraction, certificate["dual"]))
    choices = [(u, v) for u in range(len(graph)) for v in range(len(graph))
               if u != v and v not in graph[u] and dual[u] * primal[v] > 0]
    if not choices:
        return graph, [], None
    sampled = generator.sample(choices, min(24, len(choices)))
    u, v = max(sampled, key=lambda edge: dual[edge[0]] * primal[edge[1]])
    original = [row[:] for row in graph]
    removed = []
    while True:
        path = short_return_path(graph, v, u)
        if not path:
            graph[u].append(v)
            return graph, removed, [u, v]
        choices = [edge for edge in path if len(graph[edge[0]]) > 1]
        if not choices or len(removed) == 8:
            return original, [], None
        generator.shuffle(choices)
        a, b = min(choices, key=lambda edge: dual[edge[0]] * primal[edge[1]])
        graph[a].remove(b)
        removed.append([a, b])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seconds", type=float, default=120)
    parser.add_argument("--seed", type=int, default=770901)
    parser.add_argument("--mutations", type=int, default=600)
    args = parser.parse_args()
    started = time.monotonic()
    root = Path(__file__).parent
    source_path = root / "weighted_result.json"
    source_bytes = source_path.read_bytes()
    previous = json.loads(source_bytes)
    records = []
    trace = []
    by_hash = {}
    best = None
    candidate_verification = None
    timed_out = False
    regression_graph = [[(vertex + 1) % 12] for vertex in range(12)] + [[0]]
    regression_certificate = covering_certificate(regression_graph)
    assert regression_certificate["optimum"] == "12"
    assert Fraction(regression_certificate["primal"][-1]) == 0

    def evaluate(graph, label, metadata):
        nonlocal best, candidate_verification, timed_out
        if time.monotonic() - started >= args.seconds:
            timed_out = True
            return None
        graph = normalize(graph)
        digest = canonical_adjacency_sha256(graph)
        if digest in by_hash:
            identifier = by_hash[digest]
            trace.append({"label": label, "record": identifier, "duplicate": True, **metadata})
            return identifier
        graph_girth = check_graph(graph)
        assert graph_girth >= 12 and min(map(len, graph)) >= 1
        certificate = covering_certificate(graph)
        tau = Fraction(check_certificate(graph, certificate))
        identifier = len(records)
        record = {
            "label": label, "adjacency": graph, "adjacency_sha256": digest,
            "vertex_count": len(graph), "arc_count": sum(map(len, graph)),
            "minimum_outdegree": min(map(len, graph)), "maximum_outdegree": max(map(len, graph)),
            "girth": graph_girth, "fractional_domination": certificate,
        }
        records.append(record)
        by_hash[digest] = identifier
        trace.append({"label": label, "record": identifier, "duplicate": False, **metadata})
        if best is None or (tau, -record["arc_count"]) < (Fraction(records[best]["fractional_domination"]["optimum"]), -records[best]["arc_count"]):
            best = identifier
        print(json.dumps({"record": identifier, "label": label, "n": len(graph),
                          "arcs": record["arc_count"], "tau": str(tau),
                          "best_tau": records[best]["fractional_domination"]["optimum"]}), flush=True)
        if tau <= graph_girth - 1:
            fractions = list(map(Fraction, certificate["primal"]))
            support = [u for u, weight in enumerate(fractions) if weight > 0]
            denominator = lcm(*(fractions[u].denominator for u in support))
            weights = [int(fractions[u] * denominator) for u in support]
            expanded = blow_up(induced(graph, support), weights)
            data = {"n": len(expanded), "r": denominator, "adjacency": expanded,
                    "base_adjacency_sha256": digest, "support": support, "weights": weights}
            candidate_path = root / "fractional_search_counterexample.json"
            candidate_path.write_text(json.dumps(data, indent=2) + "\n")
            candidate_verification = verify_graph_data(data)
            assert candidate_verification["is_counterexample"]
            candidate_verification["file"] = str(candidate_path)
        return identifier

    families = []
    for base_name in ("deleted78", "heuristic_ejection_best"):
        old = next(item for item in previous["baseline"] if item["name"] == base_name)
        graph = normalize(old["adjacency"])
        families.append((base_name, graph))
        support = [u for u, value in enumerate(old["fractional_domination"]["primal"])
                   if Fraction(value) > 0]
        families.append((base_name + "_support", induced(graph, support)))

    incumbents = []
    for family_index, (family_name, graph) in enumerate(families):
        incumbent = evaluate(graph, family_name + "_initial", {"operation": "initial"})
        if incumbent is None:
            break
        initial_record = incumbent
        for order_index in range(4):
            seed = args.seed + family_index * 100 + order_index
            certificate = records[incumbent]["fractional_domination"] if order_index % 2 else None
            # Initial graph and incumbent can differ after saturation, so use
            # the incumbent graph whenever its certificate guides the order.
            source = records[incumbent]["adjacency"] if certificate is not None else graph
            proposal, details = saturate(source, seed, certificate)
            result = evaluate(proposal, family_name + "_saturate_" + str(order_index),
                              {"operation": "saturate", "seed": seed,
                               "source_record": incumbent if certificate is not None else initial_record,
                               **details})
            if result is None:
                break
            if Fraction(records[result]["fractional_domination"]["optimum"]) <= Fraction(records[incumbent]["fractional_domination"]["optimum"]):
                incumbent = result
        incumbents.append(incumbent)
        if timed_out or candidate_verification is not None:
            break

    # Mutate each family, keeping its own best rather than abandoning all
    # higher-tau families immediately. There is no maximum-outdegree cap.
    for iteration in range(args.mutations):
        if timed_out or candidate_verification is not None or len(incumbents) < len(families):
            break
        family_index = iteration % len(families)
        source_id = incumbents[family_index]
        source = [row[:] for row in records[source_id]["adjacency"]]
        generator = random.Random(args.seed + 1000 + iteration)
        deleted_arcs = []
        deleted_vertex = None
        proposal_arc = None
        operation = "delete_then_saturate"
        if iteration // len(families) % 2 == 0:
            operation = "eject_then_saturate"
            source, deleted_arcs, proposal_arc = weighted_ejection(
                source, records[source_id]["fractional_domination"], generator)
        elif iteration % 8 == 7 and len(source) > 15:
            eligible = [v for v in range(len(source))
                        if all(len(row) > 1 or v not in row for row in source)]
            if eligible:
                deleted_vertex = generator.choice(eligible)
                source = induced(source, [v for v in range(len(source)) if v != deleted_vertex])
        else:
            amount = (1, 3, 7, 14)[iteration // len(families) % 4]
            edges = [(u, v) for u, row in enumerate(source) for v in row]
            generator.shuffle(edges)
            for u, v in edges:
                if len(source[u]) > 1:
                    source[u].remove(v)
                    deleted_arcs.append([u, v])
                    if len(deleted_arcs) == amount:
                        break
        proposal, details = saturate(source, args.seed + 2000 + iteration)
        result = evaluate(proposal, families[family_index][0] + "_mutation_" + str(iteration),
                          {"operation": operation, "source_record": source_id,
                           "seed": args.seed + 2000 + iteration, "deleted_arc": deleted_arcs,
                           "deleted_vertex": deleted_vertex, "proposal_arc": proposal_arc, **details})
        if result is None:
            break
        change = (Fraction(records[result]["fractional_domination"]["optimum"])
                  - Fraction(records[source_id]["fractional_domination"]["optimum"]))
        temperature = 0.05 - 0.042 * (iteration % 64) / 63
        accepted = change <= 0 or generator.random() < exp(-float(change) / temperature)
        trace[-1]["accepted_to_chain"] = accepted
        if accepted:
            incumbents[family_index] = result

    result = {
        "schema_version": 1, "seed": args.seed, "time_limit_seconds": args.seconds,
        "mutation_limit": args.mutations,
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "stopped_at_time_limit": timed_out, "sage_version": version(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "lp_helper_sha256": hashlib.sha256((root / "weighted_probe.py").read_bytes()).hexdigest(),
        "source_snapshot_file": source_path.name,
        "source_snapshot_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "target_tau": "11", "required_girth": 12,
        "record": records, "trace": trace, "best_record": best,
        "family_incumbent": incumbents, "counterexample_found": candidate_verification is not None,
        "counterexample_verification": candidate_verification,
        "zero_indegree_regression": {
            "adjacency": regression_graph, "zero_indegree_vertex": 12,
            "fractional_domination": regression_certificate,
            "reason": "A 12-cycle plus an indegree-zero vertex pointing to cycle vertex 0; all 13 primal rows are retained.",
        },
        "scope": "Four seed graphs, four saturation orders per seed graph, and bounded random deletion/dual-primal ejection with annealing on exact tau; no global exclusion.",
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": str(args.output), "unique_evaluations": len(records),
                      "proposal_count": len(trace), "best_tau": records[best]["fractional_domination"]["optimum"],
                      "stopped_at_time_limit": timed_out, "counterexample_found": result["counterexample_found"]}), flush=True)


if __name__ == "__main__":
    main()
