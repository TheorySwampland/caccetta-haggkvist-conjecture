"""Independent full graph, rational certificate and saturation replay audit."""

from collections import Counter, deque
from fractions import Fraction
import hashlib
import json
from math import lcm
from pathlib import Path
import random

from verify import canonical_adjacency_sha256, verify_graph_data
from weighted_verify import check_certificate


def base():
    return [sorted((u + j) % 78 for j in range(1, 8)) for u in range(78)]


def split(mask):
    assert type(mask) is int and 0 <= mask < 63
    original = [71] + [72 + bit for bit in range(6) if mask & 2**bit]
    clone = [u for u in range(71, 78) if u not in original]
    graph = base() + [list(range(1, 8))]
    for u in clone:
        graph[u] = sorted(78 if v == 0 else v for v in graph[u])
    return graph, original, clone


def distances(graph, start):
    found = [None] * len(graph)
    found[start] = 0
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if found[v] is None:
                found[v] = found[u] + 1
                queue.append(v)
    return found


def safe(graph, u, v):
    length = distances(graph, v)[u]
    return length is None or length >= 11


def check_strong(graph):
    assert all(value is not None for value in distances(graph, 0))
    reverse = [[] for _ in graph]
    for u, row in enumerate(graph):
        for v in row:
            reverse[v].append(u)
    assert all(value is not None for value in distances(reverse, 0))


def audit():
    root = Path(__file__).parent
    path = root / "vertex_split_result.json"
    result = json.loads(path.read_text())
    for name, digest in result["source_sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    records = result["record"]
    checked = []
    for index, item in enumerate(records):
        graph, n = item["adjacency"], item["vertex_count"]
        assert n == len(graph) and n in (78, 79)
        assert graph == [sorted(row) for row in graph]
        assert canonical_adjacency_sha256(graph) == item["adjacency_sha256"]
        degree = min(map(len, graph))
        assert degree == item["minimum_outdegree"] >= 7
        assert max(map(len, graph)) == item["maximum_outdegree"]
        assert sum(map(len, graph)) == item["arc_count"]
        verified = verify_graph_data({"n": n, "r": degree, "adjacency": graph})
        assert verified == item["independent_verification"]
        assert verified["algorithms_agree"] and verified["bfs_girth"] == item["girth"] == 12
        check_strong(graph)
        assert item["strongly_connected"] is True
        projection = [u if u < 78 else 0 for u in range(n)]
        base_rows = base()
        broken = [[u, v] for u, row in enumerate(graph) for v in row
                  if projection[v] not in base_rows[projection[u]]]
        assert broken == item["arcs_breaking_collapse_homomorphism"]
        certificate = item["fractional_domination"]
        assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
        tau = Fraction(check_certificate(graph, certificate))
        x, y = [list(map(Fraction, certificate[key])) for key in ("primal", "dual")]
        for u, row in enumerate(graph):
            assert y[u] * (sum(x[v] for v in row) - 1) == 0
        for v in range(n):
            assert x[v] * (1 - sum(y[u] for u, row in enumerate(graph) if v in row)) == 0
        support = [u for u in range(n) if x[u] > 0]
        assert support == item["primal_support"]
        label = {v: u for u, v in enumerate(support)}
        local = [[label[v] for v in graph[u] if v in label] for u in support]
        assert all(local) and canonical_adjacency_sha256(local) == item["support_adjacency_sha256"]
        support_check = verify_graph_data({"n": len(local), "r": min(map(len, local)), "adjacency": local})
        assert support_check["algorithms_agree"] and support_check["bfs_girth"] == item["support_girth"] == 12
        q = lcm(*(value.denominator for value in x))
        assert q == item["least_primal_denominator"]
        assert sorted({str(value) for value in x if value > 0}) == item["positive_primal_value"]
        mapping = item["recognized_circulant_support"]
        assert mapping is not None
        d, size, order = (mapping[key] for key in ("degree", "vertex_count", "cyclic_order_original_vertex"))
        assert d in (6, 7) and size == len(support) == 11 * d + 1 and sorted(order) == support
        assert all(x[v] == Fraction(1, d) for v in support)
        for i, u in enumerate(order):
            assert set(graph[u]) & set(support) == {order[(i + j) % size] for j in range(1, d + 1)}
        uniform = {"demand": 1, "lower_weight": 0, "primal": [str(Fraction(1, d))] * size,
                   "dual": [str(Fraction(1, d))] * size, "optimum": str(Fraction(size, d))}
        assert Fraction(check_certificate(local, uniform)) == tau
        assert item["beats_78_over_7"] == (tau < Fraction(78, 7))
        assert item["qualifies"] == (tau <= max(item["girth"], item["support_girth"]) - 1)
        assert not item["qualifies"] and not item["beats_78_over_7"]
        checked.append({"record": index, "label": item["label"], "tau": str(tau),
                        "arc_count": item["arc_count"], "q": q, "support_degree": d,
                        "collapse_breaking_arc_count": len(broken)})
    order = [0, 21, 42, 62] + [mask for mask in range(63) if mask not in (0, 21, 42, 62)]
    assert result["partition_order"] == order and sorted(order) == list(range(63))
    schedule = [("baseline", None, None)]
    for mask in order:
        schedule.extend([("split_seed", mask, None), ("saturation", mask, 0), ("saturation", mask, 1)])
    available, by_hash, sources, saturated = 0, {}, {}, set()
    seed_masks, replayed_adds, duplicates, forced_distances = [], 0, 0, []
    for event, scheduled in zip(result["trace"], schedule):
        operation, mask, ordering = scheduled
        assert event["operation"] == operation
        if operation == "baseline":
            graph = base()
        elif operation == "split_seed":
            assert event["mask"] == mask
            graph, original, clone = split(mask)
            assert event["original_incoming_tail"] == original
            assert event["clone_incoming_tail"] == clone and clone and 71 in original
            assert all(len(row) == 7 for row in graph)
            seed_masks.append(mask)
        else:
            assert event["mask"] == mask and event["ordering"] == ordering
            source = sources[mask]
            assert event["source_record"] == source
            graph = [row[:] for row in records[source]["adjacency"]]
            assert graph == split(mask)[0]
            seed = result["seed"] + 2 * order.index(mask) + ordering
            assert event["seed"] == seed and event["split_vertices_first"] == (ordering == 0)
            assert event["forced_arc"] == [78, 8] and 8 not in graph[78]
            length = distances(graph, 8)[78]
            assert length is not None and length >= 11
            forced_distances.append(length)
            graph[78].append(8)
            graph[78].sort()
            forced = verify_graph_data({"n": 79, "r": 7, "adjacency": graph})
            assert forced["algorithms_agree"] and forced["bfs_girth"] == event["forced_completion_girth"] >= 12
            distances_before = [distances(graph, v) for v in range(79)]
            candidates = [(u, v) for u in range(79) for v in range(79) if u != v and v not in graph[u]
                          and (distances_before[v][u] is None or distances_before[v][u] >= 11)]
            assert len(candidates) == event["initial_safe_arc_count_after_forced_arc"]
            rng = random.Random(seed)
            rng.shuffle(candidates)
            if ordering == 0:
                candidates.sort(key=lambda edge: edge[0] not in (0, 78))
            added = [[78, 8]]
            for u, v in candidates:
                if safe(graph, u, v):
                    assert u != v and v not in graph[u]
                    graph[u].append(v)
                    added.append([u, v])
            graph = [sorted(row) for row in graph]
            assert added == event["added_arc"]
            replayed_adds += len(added)
            final_distances = [distances(graph, v) for v in range(79)]
            assert all(final_distances[v][u] is not None and final_distances[v][u] <= 10
                       for u in range(79) for v in range(79) if u != v and v not in graph[u])
            assert [78, 8] in records[event["record"]]["arcs_breaking_collapse_homomorphism"]
        index, digest = event["record"], canonical_adjacency_sha256(graph)
        assert graph == records[index]["adjacency"]
        if event["duplicate"]:
            assert by_hash[digest] == index
            duplicates += 1
        else:
            assert digest not in by_hash and index == available
            assert event["label"] == records[index]["label"]
            by_hash[digest] = index
            available += 1
        if operation == "split_seed":
            sources[mask] = index
            assert records[index]["arcs_breaking_collapse_homomorphism"] == []
            assert Fraction(records[index]["fractional_domination"]["optimum"]) > Fraction(78, 7)
        elif operation == "saturation":
            saturated.add(index)
    assert len(result["trace"]) <= len(schedule) and available == len(records) == 15
    assert saturated == set(result["saturated_record"]) and len(saturated) == 8
    assert result["stop_reason"] == "known_support_plateau"
    assert result["best_record"] == min(range(len(records)), key=lambda i: Fraction(records[i]["fractional_domination"]["optimum"]))
    assert result["counterexample"] is None and len(records) <= result["distinct_graph_limit"]
    saturated_counts = Counter(records[i]["fractional_domination"]["optimum"] for i in saturated)
    return {"verified": True, "result_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "verifier_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "record": checked, "seed_masks": seed_masks, "trace_entries": len(result["trace"]),
            "saturation_trace_count": sum(event["operation"] == "saturation" for event in result["trace"]),
            "distinct_saturated_graph_count": len(saturated), "duplicate_trace_count": duplicates,
            "replayed_arc_additions": replayed_adds, "forced_return_distance": forced_distances,
            "saturated_tau_distribution": dict(saturated_counts), "all_saturations_maximal": True,
            "best_tau": records[result["best_record"]]["fractional_domination"]["optimum"],
            "complete_seed_and_saturation_replay": True, "counterexample": False,
            "scope": "All 15 persisted graph/LP certificates, full support maps and 18 trace entries; no claim about untested partitions or saturation orders."}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_name("vertex_split_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "record"}, indent=2))
