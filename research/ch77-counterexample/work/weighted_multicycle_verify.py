"""Independent Boolean closure, LP and no-SAT multicycle-control audit."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random

from sat_weighted import WeightedEncoding, topological_relabel
from vertex_split_verify import distances, check_strong, safe
from verify import canonical_adjacency_sha256, verify_graph_data
from verify_weighted import verify_weighted_data
from weighted_verify import check_certificate


def clauses(encoding, cycle_count):
    yield from encoding.clauses()
    for c in range(1, cycle_count):
        for i in range(12):
            yield (encoding.edges[12 * c + i, 12 * c + (i + 1) % 12],)


def full_model(encoding, graph, weights):
    template = encoding.template
    outside = list(template.outside)
    label = {v: i for i, v in enumerate(outside)}
    adjacency = [sum(1 << label[v] for v in graph[u] if v in label) for u in outside]
    identity = [1 << i for i in range(len(outside))]
    exact = identity
    cumulative = identity[:]
    reach = {0: cumulative[:]}
    for length in range(1, 10):
        product = []
        for row in exact:
            value = 0
            for i in range(len(outside)):
                if row >> i & 1:
                    value |= adjacency[i]
            product.append(value)
        exact = product
        cumulative = [a | b for a, b in zip(cumulative, exact)]
        reach[length] = cumulative[:]
    original = {variable: v in graph[u] for (u, v), variable in template.edges.items()}
    for length, level in template.outside_reach.items():
        for (u, v), variable in level.items():
            original[variable] = bool(reach[length][label[u]] >> label[v] & 1)
    for length, level in template.prefix.items():
        for (j, v), variable in level.items():
            original[variable] = any(bool(reach[length][label[x]] >> label[v] & 1)
                                     for x in graph[j] if x in label)
    values = {encoding.remap[key]: value for key, value in original.items()}
    values.update({variable: weights[v] >= t for (v, t), variable in encoding.weights.items()})
    for (u, v, t), variable in encoding.conjunctions.items():
        values[variable] = values[encoding.edges[u, v]] and values[encoding.weights[v, t]]
    def truth(literal):
        if type(literal) is bool:
            return literal
        return values[literal] if literal > 0 else not values[-literal]
    for z, a, b, x in encoding.counter:
        values[z] = truth(a) or (truth(b) and truth(x))
    assert set(values) == set(range(1, encoding.variables + 1))
    rejected = count = 0
    for clause in clauses(encoding, len(graph) // 12):
        rejected += not any(truth(literal) for literal in clause)
        count += 1
    model = "s SATISFIABLE\nv " + " ".join(str(v if values[v] else -v) for v in range(1, encoding.variables + 1)) + " 0\n"
    return model, count, rejected


def audit():
    root = Path(__file__).parent
    path = root / "weighted_multicycle_result.json"
    record = json.loads(path.read_text())
    for name, digest in record["source_sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    assert record["solver_calls"] == 0
    assert WeightedEncoding(23, 1, 23, 12).topological
    assert not WeightedEncoding(24, 1, 24, 12).topological
    try:
        WeightedEncoding(24, 1, 24, 12, topological=True)
    except ValueError:
        assert record["unsafe_topological_override_rejected"]
    else:
        raise AssertionError("unsafe exterior order was accepted")
    checked = []
    for item in record["control"]:
        c, graph, weights = item["cycle_count"], item["adjacency"], item["weights"]
        assert len(graph) == 12 * c
        expected = [[12 * (u // 12) + (u + 1) % 12] for u in range(12 * c)]
        for k in range(c - 1):
            expected[12 * k].append(12 * (k + 1))
            expected[12 * (k + 1)].append(12 * k + 1)
        assert graph == [sorted(row) for row in expected]
        check_strong(graph)
        verified = verify_graph_data({"n": len(graph), "r": min(map(len, graph)), "adjacency": graph})
        assert verified == item["graph_verification"] and verified["algorithms_agree"] and verified["bfs_girth"] == 12
        assert item["forced_cycles"] == [list(range(12 * k, 12 * (k + 1))) for k in range(c)]
        for cycle in item["forced_cycles"]:
            assert all(cycle[(i + 1) % 12] in graph[u] for i, u in enumerate(cycle))
        cycle13 = item["mixed_cycle_13"]
        assert len(cycle13) == 14 and cycle13[0] == cycle13[-1] and len(set(cycle13[:-1])) == 13
        assert all(v in graph[u] for u, v in zip(cycle13, cycle13[1:]))
        try:
            topological_relabel(graph, 12)
        except ValueError:
            pass
        else:
            raise AssertionError("cyclic exterior was topologically ordered")
        certificate = item["fractional_domination"]
        assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
        assert Fraction(check_certificate(graph, certificate)) == 11 * c + 1
        positive_certificate = {"demand": 7, "lower_weight": 1, "primal": list(map(str, weights)),
                                "dual": certificate["dual"], "optimum": str(sum(weights))}
        assert check_certificate(graph, positive_certificate) == str(78 * c + 5)
        expanded = verify_weighted_data({"n": len(graph), "adjacency": graph, "weights": weights,
                                         "r": 7, "target_n": sum(weights), "girth": 12})
        assert expanded == item["weighted_verification"] and expanded["satisfies_declared_model"]
        assert not expanded["is_counterexample"]
        encoding = WeightedEncoding(len(graph), 7, sum(weights), 12, topological=False)
        assert encoding.metadata() == item["encoding"]
        model, count, rejected = full_model(encoding, graph, weights)
        assert not rejected and count == item["clause_count"]
        assert hashlib.sha256(model.encode()).hexdigest() == item["complete_model_sha256"]
        assert encoding.decode(model) == (graph, weights)
        bad = [row[:] for row in graph]
        u, v = item["exterior_chord_regression"]["added_arc"]
        assert [u, v] == [len(graph) - 12, len(graph) - 10]
        bad[u].append(v)
        _, _, rejected = full_model(encoding, bad, weights)
        bad_check = verify_graph_data({"n": len(graph), "r": min(map(len, bad)), "adjacency": bad})
        assert bad_check["algorithms_agree"] and bad_check["bfs_girth"] == 11
        assert rejected == item["exterior_chord_regression"]["violated_clause_count"] > 0
        checked.append({"n": len(graph), "disjoint_12cycle_count": c, "strongly_connected": True,
                        "aperiodic_witness_lengths": [12, 13], "fractional_optimum": str(11 * c + 1),
                        "positive_demand7_optimum": str(78 * c + 5),
                        "positive_weight_certificate": positive_certificate,
                        "all_clauses_satisfied": True, "clause_count": count,
                        "exterior_11cycle_regression_rejected": True})
    item = record["one_saturation_diagnostic"]
    graph = [row[:] for row in record["control"][0]["adjacency"]]
    before = [distances(graph, v) for v in range(24)]
    candidates = [(u, v) for u in range(24) for v in range(24) if u != v and v not in graph[u]
                  and (before[v][u] is None or before[v][u] >= 11)]
    assert len(candidates) == item["initial_safe_arc_count"]
    random.Random(item["seed"]).shuffle(candidates)
    added = []
    for u, v in candidates:
        if safe(graph, u, v):
            graph[u].append(v)
            added.append([u, v])
    graph = [sorted(row) for row in graph]
    assert graph == item["adjacency"] and added == item["inserted_arc"]
    check_strong(graph)
    final_distance = [distances(graph, v) for v in range(24)]
    assert all(final_distance[v][u] is not None and final_distance[v][u] <= 10
               for u in range(24) for v in range(24) if u != v and v not in graph[u])
    verified = verify_graph_data({"n": 24, "r": min(map(len, graph)), "adjacency": graph})
    assert verified == item["graph_verification"] and verified["bfs_girth"] == 12
    certificate = item["fractional_domination"]
    assert Fraction(certificate["demand"]) == 1 and Fraction(certificate["lower_weight"]) == 0
    assert check_certificate(graph, certificate) == "13"
    x, y = [list(map(Fraction, certificate[key])) for key in ("primal", "dual")]
    assert set(x) <= {Fraction(0), Fraction(1)} and set(y) <= {Fraction(0), Fraction(1)}
    packing = [u for u, value in enumerate(y) if value == 1]
    assert len(packing) == 13
    assert all(not set(graph[u]) & set(graph[v]) for u in packing for v in packing if u < v)
    support = [u for u, value in enumerate(x) if value > 0]
    assert support == item["primal_support"]
    labels = {v: u for u, v in enumerate(support)}
    supported = [[labels[v] for v in graph[u] if v in labels] for u in support]
    assert supported == item["support_adjacency"]
    support_check = verify_graph_data({"n": len(supported), "r": min(map(len, supported)), "adjacency": supported})
    assert support_check["algorithms_agree"] and support_check["bfs_girth"] == 13
    assert not item["novelty_gate_passes"] and not item["benchmark_improvement"]
    target = WeightedEncoding(24, 7, 77, 12, topological=False)
    assert target.metadata() == record["proposed_target"]["encoding"]
    assert sum(1 for _ in clauses(target, 2)) == record["proposed_target"]["clause_count"]
    assert not target.fixed_rows and target.fixed_weights is None and not target.topological
    return {"verified": True, "result_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "verifier_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "solver_calls": 0, "control": checked, "saturation_added_arc_count": len(added),
            "saturation_fractional_optimum": "13", "saturation_packing_rows": packing,
            "saturation_support_girth": 13, "saturation_maximal": True,
            "novelty_gate_passes": False, "target_formula_rebuilt": True,
            "scope": "Control/negative-regression and one saturation diagnostic only; no target solver call or family exclusion."}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_name("weighted_multicycle_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "control"}, indent=2))
