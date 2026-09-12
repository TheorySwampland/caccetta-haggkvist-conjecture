"""Independent exact acceptance of the one saved joint-parent control.

No graph generator or solver is invoked. Run from the research unit with
uv run python work/direction_convex_accept.py.
"""

from fractions import Fraction
from hashlib import sha256
import json
from math import gcd
from pathlib import Path

from verify import verify_graph_data


HERE = Path(__file__).resolve().parent


def main():
    source = HERE / "direction_convex_synthesis.json"
    data = json.loads(source.read_text())
    assert data["status"] == "SAT"
    parents = [entry["adjacency"] for entry in data["verification"]["parent"]]
    child = data["verification"]["child"]["adjacency"]
    assert len(parents) == 4
    reports = []
    for i, graph in enumerate(parents + [child]):
        degree = 6 if i < 4 else 7
        report = verify_graph_data({"n": 22, "r": degree, "adjacency": graph})
        assert report["valid_graph"] and report["algorithms_agree"]
        assert report["bfs_girth"] >= 4 and not report["is_counterexample"]
        if i < 4:
            assert len(graph[i]) == 6 and max(map(len, graph)) <= 8
        reports.append(report)
    assert all(
        (v in child[u]) == (sum(v in graph[u] for graph in parents) >= 3)
        for u in range(22) for v in range(22)
    )
    expected = [sorted((v - j) % 22 for j in range(1, 8)) for v in range(22)]
    assert child == expected
    primal = dual = [Fraction(1, 7)] * 22
    assert all(sum(primal[v] for v in row) == 1 for row in child)
    assert all(sum(dual[u] for u, row in enumerate(child) if v in row) == 1
               for v in range(22))
    assert sum(primal) == sum(dual) == Fraction(22, 7)
    # Positive optimal dual forces all rows tight; consecutive row differences
    # give x_v=x_(v-7). Coprimality forces the unique uniform optimum.
    assert gcd(22, 7) == 1
    child_edges = {(u, v) for u, row in enumerate(child) for v in row}
    difference = []
    for graph in parents:
        edges = {(u, v) for u, row in enumerate(graph) for v in row}
        difference.append({
            "child_arcs_missing_from_parent": len(child_edges - edges),
            "parent_arcs_outside_child": len(edges - child_edges),
        })
    result = {
        "verified": True,
        "source_sha256": {
            name: sha256((HERE / name).read_bytes()).hexdigest()
            for name in ("direction_convex_synthesis.json",
                         "direction_convex_accept.py", "verify.py")
        },
        "graph_verification": reports,
        "all_child_memberships_checked": True,
        "literal_circulant_identity": "N+(v)={v-j mod22:1<=j<=7}",
        "primal": list(map(str, primal)),
        "dual": list(map(str, dual)),
        "exact_cover": "22/7",
        "unique_optimum": True,
        "uniqueness_reason": "Positive dual forces tight rows; differences give x_v=x_(v-7), and gcd(22,7)=1.",
        "positive_support": list(range(22)),
        "primitive_expansion": {"n": 22, "r": 7, "girth": 4, "integer_slack": 1},
        "rational_gap": "1/7",
        "parent_difference": difference,
        "parent_cover_optimized": False,
        "lp_calls": 0,
        "target_solver_calls": 0,
        "counterexample": False,
        "new_extremal_benchmark": False,
        "scope": "Exact acceptance and identification of the one existing exported SAT control, without rerunning its solver.",
    }
    (HERE / "direction_convex_accept.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "verified": True, "graphs": len(reports), "cover": "22/7",
        "girth": 4, "known_circulant": True, "parent_difference": difference,
    }))


if __name__ == "__main__":
    main()
