"""Eight-state asynchronous source-flip control; no target graph search."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from verify import verify_graph_data
from weighted_verify import check_certificate


def run():
    started = time.monotonic()
    h = 4
    edges = [(0, 1), (1, 2), (2, 3)]
    tree_flows = [3, 2, 1]
    incident_masks = [sum(1 << e for e, edge in enumerate(edges) if u in edge) for u in range(h)]

    def sources(state):
        incoming = [0] * h
        for e, (u, v) in enumerate(edges):
            incoming[v if state & (1 << e) else u] += 1
        return [u for u in range(h) if incoming[u] == 0]

    # A tree has exactly these eight acyclic orientations. Enumerate the
    # definition of one fixed control, not a collection of candidate graphs.
    graph = []
    moves = []
    for state in range(1 << len(edges)):
        legal = sources(state)
        assert legal
        outgoing = [(u, state ^ incident_masks[u]) for u in legal]
        assert len({target for _, target in outgoing}) == len(outgoing)
        assert all(target != state for _, target in outgoing)
        moves.append(outgoing)
        graph.append(sorted(target for _, target in outgoing))
    assert graph == [[4], [0, 5], [1, 6], [2, 7], [2], [3, 4], [5], [6]]
    phase = [sum(flow for e, flow in enumerate(tree_flows) if state & (1 << e)) % h
             for state in range(len(graph))]
    assert phase == [0, 3, 2, 1, 1, 0, 3, 2]
    assert all((phase[v] - phase[u]) % h == 1 for u, row in enumerate(graph) for v in row)

    edge_cycles = []
    for state, outgoing in enumerate(moves):
        for first, _ in outgoing:
            current = state
            unflipped = set(range(h))
            cycle = [state]
            fired = []
            while unflipped:
                legal = sorted(unflipped & set(sources(current)))
                assert legal
                u = first if not fired else legal[0]
                assert u in legal
                current ^= incident_masks[u]
                fired.append(u)
                unflipped.remove(u)
                cycle.append(current)
            assert current == state and len(set(cycle[:-1])) == h
            assert all(v in graph[u] for u, v in zip(cycle, cycle[1:]))
            edge_cycles.append({"state_cycle": cycle, "fired_vertices": fired})

    certificate = {"demand": 1, "lower_weight": 0, "optimum": "4",
                   "primal": ["0", "0", "1", "0", "1", "1", "1", "0"],
                   "dual": ["1", "0", "0", "0", "1", "0", "1", "1"]}
    assert check_certificate(graph, certificate) == "4"
    verified = verify_graph_data({"n": 8, "r": 1, "adjacency": graph})
    assert verified["valid_graph"] and verified["algorithms_agree"] and verified["bfs_girth"] == h
    for source in range(8):
        reached = {source}
        for _ in range(8):
            reached |= {v for u in list(reached) for v in graph[u]}
        assert len(reached) == 8
    support = [u for u, value in enumerate(certificate["primal"]) if Fraction(value) > 0]
    relabel = {u: i for i, u in enumerate(support)}
    support_graph = [[relabel[v] for v in graph[u] if v in relabel] for u in support]
    support_verified = verify_graph_data({"n": 4, "r": 1, "adjacency": support_graph})
    assert support_verified["valid_graph"] and support_verified["algorithms_agree"]
    assert support_verified["bfs_girth"] == 4
    root = Path(__file__).parent
    return {"verified": True,
            "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in
                              ("direction_new_mechanism.py", "verify.py", "weighted_verify.py")},
            "mechanism": "Source-to-sink flips of acyclic orientations of a connected undirected graph",
            "general_full_component_gate": "g=h and tau>=h, where h is the underlying vertex count",
            "control": {"underlying_vertices": h, "underlying_edges": edges,
                        "reference_tree_flows": tree_flows,
                        "orientation_states": list(range(8)), "adjacency": graph,
                        "legal_moves": moves, "phase": phase, "cycle_through_each_arc": edge_cycles,
                        "fractional_covering": certificate, "graph_verification": verified,
                        "strongly_connected": True, "fractional_gap_to_girth_minus_one": "1",
                        "positive_optimal_support": support, "support_adjacency": support_graph,
                        "support_verification": support_verified, "support_expansion_order": 4,
                        "support_expansion_outdegree": 1, "support_integer_slack": 1,
                        "all_original_row_demands_checked": True, "benchmark_improvement": False},
            "solver_calls": 0, "target_search_calls": 0, "candidate_family_scan_calls": 0,
            "scope": "Complete state components and positive expansions excluded; arbitrary state deletion not claimed excluded or selected",
            "diagnostic_seconds": round(time.monotonic() - started, 6)}


if __name__ == "__main__":
    result = run()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": True, "control_states": 8, "girth": 4,
                      "fractional_optimum": "4", "diagnostic_seconds": result["diagnostic_seconds"]}, indent=2))
