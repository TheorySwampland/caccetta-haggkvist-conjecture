"""No-SAT semantic diagnostic for cyclic exteriors of weighted anchored bases."""

from collections import deque
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from circulant_fractional import recognize_support
from fractional_search import covering_certificate, induced, saturate
from sat_weighted import WeightedEncoding, topological_relabel
from verify import canonical_adjacency_sha256, verify_graph_data
from verify_weighted import verify_weighted_data
from weighted_verify import check_certificate


class MulticycleEncoding(WeightedEncoding):
    def __init__(self, cycle_count, demand, budget):
        super().__init__(12 * cycle_count, demand, budget, 12, topological=False)
        self.forced_cycles = [list(range(12 * c, 12 * (c + 1))) for c in range(cycle_count)]

    def clauses(self):
        yield from super().clauses()
        for cycle in self.forced_cycles[1:]:
            for i, u in enumerate(cycle):
                yield (self.edges[u, cycle[(i + 1) % 12]],)


def control(cycle_count):
    graph = [[12 * (u // 12) + (u + 1) % 12] for u in range(12 * cycle_count)]
    for c in range(cycle_count - 1):
        a, b = 12 * c, 12 * (c + 1)
        graph[a].append(b)
        graph[b].append(a + 1)
    graph = [sorted(row) for row in graph]
    weights = [7] * len(graph)
    x, y = [Fraction(1)] * len(graph), [Fraction(1)] * len(graph)
    for c in range(cycle_count):
        weights[12 * c + 1] = 1
        x[12 * c + 1] = 0
        y[12 * c] = 0
    weights[12 * (cycle_count - 1) + 1] = 6
    x[12 * (cycle_count - 1) + 1] = 1
    y[12 * (cycle_count - 1)] = 1
    certificate = {"demand": 1, "lower_weight": 0, "optimum": str(sum(x)),
                   "primal": list(map(str, x)), "dual": list(map(str, y))}
    check_certificate(graph, certificate)
    return graph, weights, certificate


def distances(graph, source, allowed):
    found = {source: 0}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if v in allowed and v not in found:
                found[v] = found[u] + 1
                queue.append(v)
    return found


def semantic_model(encoding, graph, weights):
    template = encoding.template
    original = {variable: v in graph[u] for (u, v), variable in template.edges.items()}
    outside = set(template.outside)
    exterior_distance = {u: distances(graph, u, outside) for u in outside}
    for length, level in template.outside_reach.items():
        for (u, v), variable in level.items():
            original[variable] = v in exterior_distance[u] and exterior_distance[u][v] <= length
    for length, level in template.prefix.items():
        for (j, v), variable in level.items():
            original[variable] = any(x in outside and v in exterior_distance[x]
                                     and exterior_distance[x][v] <= length for x in graph[j])
    values = {encoding.remap[old]: value for old, value in original.items()}
    values.update({variable: weights[v] >= threshold for (v, threshold), variable in encoding.weights.items()})
    values.update({variable: values[encoding.edges[u, v]] and values[encoding.weights[v, threshold]]
                   for (u, v, threshold), variable in encoding.conjunctions.items()})
    def truth(literal):
        if type(literal) is bool:
            return literal
        return values[literal] if literal > 0 else not values[-literal]
    for z, a, b, x in encoding.counter:
        values[z] = truth(a) or (truth(b) and truth(x))
    assert set(values) == set(range(1, encoding.variables + 1))
    clause_count, violations = 0, []
    for clause in encoding.clauses():
        if not any(truth(literal) for literal in clause):
            violations.append(clause_count)
        clause_count += 1
    model = "s SATISFIABLE\nv " + " ".join(str(v if values[v] else -v) for v in range(1, encoding.variables + 1)) + " 0\n"
    return model, clause_count, violations


def main():
    root = Path(__file__).parent
    started = time.monotonic()
    result = {"solver_calls": 0, "control": [], "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
              for name in ("weighted_multicycle.py", "sat_weighted.py", "sat_anchor.py", "sat_search.py",
                           "fractional_search.py", "circulant_fractional.py", "weighted_probe.py",
                           "weighted_verify.py", "verify.py", "verify_weighted.py")}}
    assert WeightedEncoding(23, 1, 23, 12).topological
    assert not WeightedEncoding(24, 1, 24, 12).topological
    try:
        WeightedEncoding(24, 1, 24, 12, topological=True)
    except ValueError:
        result["unsafe_topological_override_rejected"] = True
    else:
        raise AssertionError("cyclic exterior must not receive a topological normalization")
    for cycle_count in (2, 3):
        graph, weights, certificate = control(cycle_count)
        encoding = MulticycleEncoding(cycle_count, 7, sum(weights))
        model, clauses, violations = semantic_model(encoding, graph, weights)
        assert not violations
        decoded, decoded_weights = encoding.decode(model)
        assert decoded == graph and decoded_weights == weights
        graph_check = verify_graph_data({"n": len(graph), "r": min(map(len, graph)), "adjacency": graph})
        assert graph_check["algorithms_agree"] and graph_check["bfs_girth"] == 12
        weighted = verify_weighted_data({"n": len(graph), "adjacency": graph, "weights": weights,
                                         "r": 7, "target_n": sum(weights), "girth": 12})
        assert weighted["satisfies_declared_model"] and not weighted["is_counterexample"]
        try:
            topological_relabel(graph, 12)
        except ValueError:
            pass
        else:
            raise AssertionError("control exterior must be cyclic")
        # A chord in the last exterior cycle must be rejected by actual exterior reach clauses.
        bad = [row[:] for row in graph]
        u = len(graph) - 12
        bad[u].append(u + 2)
        _, _, bad_violations = semantic_model(encoding, bad, weights)
        bad_check = verify_graph_data({"n": len(bad), "r": min(map(len, bad)), "adjacency": bad})
        assert bad_violations and bad_check["algorithms_agree"] and bad_check["bfs_girth"] == 11
        mixed_cycle = [0, 12] + list(range(1, 12)) + [0]
        assert len(mixed_cycle) - 1 == 13 and all(v in graph[u] for u, v in zip(mixed_cycle, mixed_cycle[1:]))
        result["control"].append({"cycle_count": cycle_count, "adjacency": graph, "weights": weights,
                                  "fractional_domination": certificate, "graph_verification": graph_check,
                                  "weighted_verification": weighted, "mixed_cycle_13": mixed_cycle,
                                  "encoding": encoding.metadata(), "forced_cycles": encoding.forced_cycles,
                                  "clause_count": clauses, "all_clauses_satisfied": True,
                                  "complete_model_sha256": hashlib.sha256(model.encode()).hexdigest(),
                                  "exterior_chord_regression": {"added_arc": [u, u + 2], "girth": 11,
                                      "violated_clause_count": len(bad_violations)}})
    seed_graph = result["control"][0]["adjacency"]
    graph, replay = saturate(seed_graph, 240712)
    graph_check = verify_graph_data({"n": 24, "r": min(map(len, graph)), "adjacency": graph})
    assert graph_check["algorithms_agree"] and graph_check["bfs_girth"] == 12
    certificate = covering_certificate(graph)
    check_certificate(graph, certificate)
    x = list(map(Fraction, certificate["primal"]))
    support = [v for v in range(24) if x[v] > 0]
    supported = induced(graph, support)
    mapping = recognize_support(graph, support, x)
    tau = Fraction(certificate["optimum"])
    result["one_saturation_diagnostic"] = {"seed": 240712, "adjacency": graph,
        "graph_verification": graph_check, "fractional_domination": certificate,
        "primal_support": support, "support_adjacency": supported,
        "recognized_circulant_support": mapping, **replay,
        "novelty_gate_passes": tau < 12 and mapping is None,
        "benchmark_improvement": tau < Fraction(78, 7)}
    target = MulticycleEncoding(2, 7, 77)
    result["proposed_target"] = {"encoding": target.metadata(), "forced_cycles": target.forced_cycles,
                                 "clause_count": sum(1 for _ in target.clauses()), "solver_called": False,
                                 "scope": "All cross arcs and weights free, with two disjoint chordless12cycles covering the24vertices; cyclic-exterior branch only."}
    result["elapsed_seconds_after_sage_setup"] = round(time.monotonic() - started, 6)
    assert result["elapsed_seconds_after_sage_setup"] < 20
    (root / "weighted_multicycle_result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"seconds": result["elapsed_seconds_after_sage_setup"], "solver_calls": 0,
                      "control_orders": [24, 36], "saturated_tau": str(tau),
                      "recognized_support": mapping, "novelty_gate": result["one_saturation_diagnostic"]["novelty_gate_passes"],
                      "target": result["proposed_target"]["encoding"],
                      "target_clauses": result["proposed_target"]["clause_count"]}, indent=2))


if __name__ == "__main__":
    main()
