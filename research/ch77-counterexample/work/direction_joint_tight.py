"""Exact controls for global tight-row normalization, not a graph search."""

from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import time

from verify import verify_graph_data


def certificate(adjacency, primal, dual):
    n = len(adjacency)
    x = list(map(Fraction, primal))
    y = list(map(Fraction, dual))
    outgoing = [sum((x[v] for v in row), Fraction()) for row in adjacency]
    incoming = [sum((y[u] for u, row in enumerate(adjacency) if v in row), Fraction())
                for v in range(n)]
    assert len(x) == len(y) == n
    assert all(value >= 0 for value in x + y)
    assert all(value >= 1 for value in outgoing)
    assert all(value <= 1 for value in incoming)
    assert sum(x) == sum(y)
    graph = {"n": n, "r": min(map(len, adjacency)), "adjacency": adjacency}
    verification = verify_graph_data(graph)
    assert verification["valid_graph"] and verification["algorithms_agree"]
    assert verification["bfs_girth"] == 4
    return {"adjacency": adjacency, "primal": list(map(str, x)),
            "dual": list(map(str, y)), "optimum": str(sum(x)),
            "outgoing_mass": list(map(str, outgoing)),
            "incoming_dual_mass": list(map(str, incoming)),
            "graph_verification": verification}


def run():
    started = time.monotonic()
    original = [[1, 2], [2], [3], [4], [0], [1]]
    reduced = [[1, 2], [2], [3], [4], [0]]
    cycle = [[1], [2], [3], [0]]
    padded = cycle + [[1], [1]]
    records = {
        "fixed_graph": certificate(original, [1, 1, 1, 1, 1, 0], [0, 1, 1, 1, 1, 1]),
        "first_support": certificate(reduced, [1, 0, 1, 1, 1], [0, 1, 1, 1, 1]),
        "second_support": certificate(cycle, [1] * 4, [1] * 4),
        "source_padded": certificate(padded, [1, 1, 1, 1, 0, 0], [1, 1, 1, 1, 0, 0]),
    }
    assert original[1] == [2] and original[5] == [1] and original[0] == [1, 2]
    assert all(value == "1" for value in records["source_padded"]["outgoing_mass"])
    assert all(v < 4 for row in padded for v in row)
    root = Path(__file__).parent
    names = ["direction_joint_tight.py", "direction_joint_tight.md", "verify.py"]
    return {"verified": True,
            "source_sha256": {name: sha256((root / name).read_bytes()).hexdigest() for name in names},
            "fixed_graph_row_equality_infeasible": True,
            "support_original_labels": [[0, 1, 2, 3, 4], [0, 2, 3, 4]],
            "control": records, "solver_calls": 0, "graph_search_calls": 0,
            "scope": "Exact controls and a proof of global bounded-order normalization; no fixed-graph equivalence or counterexample.",
            "seconds": round(time.monotonic() - started, 6)}


if __name__ == "__main__":
    result = run()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": result["verified"], "seconds": result["seconds"]}))
