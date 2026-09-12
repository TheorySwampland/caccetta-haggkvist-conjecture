"""Exact Eulerian bipartite orientation control and published-bound substitution."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from verify import verify_graph_data
from verify_weighted import verify_weighted_data
from weighted_verify import check_certificate


def run():
    started = time.monotonic()
    # One hand-written orientation, not a scanned or optimized family.
    forward = [[0, 1, 2], [0, 1, 2], [0, 3, 4],
               [1, 3, 5], [2, 4, 5], [3, 4, 5]]
    m, d = 6, 3
    graph = [[m + v for v in row] for row in forward]
    graph.extend([[u for u in range(m) if v not in forward[u]] for v in range(m)])
    n = 2 * m
    assert all(len(row) == d and len(set(row)) == d for row in graph)
    assert all(sum(v in row for row in graph) == d for v in range(n))
    assert all((m + v in graph[u]) != (u in graph[m + v]) for u in range(m) for v in range(m))
    assert all((u < m) != (v < m) for u, row in enumerate(graph) for v in row)
    certificate = {"demand": 1, "lower_weight": 0, "optimum": "4",
                   "primal": ["1/3"] * n, "dual": ["1/3"] * n}
    assert check_certificate(graph, certificate) == "4"
    verified = verify_graph_data({"n": n, "r": d, "adjacency": graph})
    assert verified["valid_graph"] and verified["algorithms_agree"] and verified["bfs_girth"] == 4
    weighted = verify_weighted_data({"n": n, "adjacency": graph, "weights": [1] * n,
                                     "r": d, "target_n": n, "girth": 4})
    assert weighted["valid_construction"] and weighted["meets_required_girth"]
    assert not weighted["is_counterexample"]
    cycles = [[0, 6, 3, 9, 0], [0, 6, 3, 7, 2, 9, 0]]
    assert all(all(v in graph[u] for u, v in zip(cycle, cycle[1:])) for cycle in cycles)
    for source in range(n):
        reached = {source}
        for _ in range(n):
            reached |= {v for u in list(reached) for v in graph[u]}
        assert len(reached) == n
    twins = [[v for v in range(n) if graph[v] == graph[u]] for u in range(n)]
    assert twins[0] == twins[1] == [0, 1]
    assert all(twins[u] == [u] for u in range(2, n))
    k = m // d
    alpha = Fraction(d, m)
    assert alpha > Fraction(1, k + 1)
    assert 2 * k <= Fraction(n, d)
    # The integer boundary is strict in the theorem's required direction.
    assert Fraction(m, d).denominator == 1 and alpha == Fraction(1, k)
    root = Path(__file__).parent
    return {"verified": True,
            "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in
                              ("direction_external_mechanism.py", "direction_external_mechanism.pdf",
                               "verify.py", "verify_weighted.py", "weighted_verify.py")},
            "source": {"authors": ["Paul Seymour", "Sophie Spirkl"],
                       "title": "Short directed cycles in bipartite digraphs",
                       "revision_date_on_pdf": "2019-10-05", "access_date": "2026-09-12",
                       "url": "https://web.math.princeton.edu/~pds/papers/bipch/paper.pdf",
                       "theorem": "4.2", "printed_pages": [5, 6], "zero_based_pdf_pages": [6, 7],
                       "claim": "Exact indegree alpha times opposite-part size, at least that outdegree, alpha>1/(k+1), implies girth<=2k"},
            "mechanism": "Eulerian orientations of even-regular undirected bipartite graphs",
            "general_substitution": {"part_sizes": "m,m", "indegree_and_outdegree": "d",
                                     "fractional_optimum": "2*m/d", "k": "floor(m/d)",
                                     "strict_theorem_condition": "d/m > 1/(floor(m/d)+1)",
                                     "girth_bound": "g <= 2*floor(m/d) <= tau"},
            "control": {"forward_rectangle": forward, "n": n, "adjacency": graph,
                        "part_sizes": [m, m], "exact_indegree": d, "exact_outdegree": d,
                        "fractional_covering": certificate, "graph_verification": verified,
                        "weighted_verification": weighted, "cycle_witnesses": cycles,
                        "strongly_connected": True, "outgoing_twin_classes_by_vertex": twins,
                        "not_vertex_transitive": True,
                        "positive_integer_weights": [1] * n, "denominator": d,
                        "expanded_order": n, "expanded_minimum_outdegree": d,
                        "fractional_gap_to_girth_minus_one": "1", "integer_slack": 3,
                        "theorem_k": k, "theorem_alpha": str(alpha),
                        "theorem_alpha_strict_lower_bound": str(Fraction(1, k + 1)),
                        "benchmark_improvement": False},
            "solver_calls": 0, "target_search_calls": 0, "graph_scan_calls": 0,
            "scope": "Excludes regular bipartite graphs and full positive-weight blowups; arbitrary support deletion or irregular orientations are not excluded by this application",
            "diagnostic_seconds": round(time.monotonic() - started, 6)}


if __name__ == "__main__":
    result = run()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": True, "control_girth": 4, "control_tau": "4",
                      "theorem_girth_bound": result["general_substitution"]["girth_bound"],
                      "diagnostic_seconds": result["diagnostic_seconds"]}, indent=2))
