"""One retained T5 and its exact attachment budgets; no candidate enumeration."""

import argparse
from collections import deque
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import time

from direction_extremal import build, determinant


def shortest_cycle(graph):
    answer = None
    for root in range(len(graph)):
        distance = {root: 0}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == root:
                    length = distance[u] + 1
                    answer = length if answer is None else min(answer, length)
                elif v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    return answer


def report():
    started = time.monotonic()
    root = Path(__file__).parent
    old = json.loads((root / "direction_extremal.json").read_text())
    old_source_hash = sha256((root / "direction_extremal.py").read_bytes()).hexdigest()
    assert old["source_sha256"] == old_source_hash
    assert old["primary_source"]["local_pdf_sha256"] == sha256(
        (root / "direction_extremal_source.pdf").read_bytes()).hexdigest()
    graph = build()[2]
    assert graph == old["adjacency"]
    n = len(graph)
    assert n == 64
    rows = [set(row) for row in graph]
    assert all(len(row) == len(set(row)) == 21 and u not in row
               and all(0 <= v < n and u not in rows[v] for v in row)
               for u, row in enumerate(graph))
    assert all(sum(v in row for row in rows) == 21 for v in range(n))
    x = y = [Fraction(1, 21)] * n
    row_sums = [sum(x[v] for v in row) for row in rows]
    column_sums = [sum(y[u] for u in range(n) if v in rows[u]) for v in range(n)]
    assert row_sums == column_sums == [1] * n
    tau = sum(x)
    assert tau == sum(y) == Fraction(old["exact_tau"]) == Fraction(64, 21)
    assert Fraction(3) < tau < Fraction(16, 5)
    assert list(map(str, x)) == old["primal"] == old["dual"]
    girth = shortest_cycle(graph)
    assert girth == old["bfs_girth"] == 4
    det = determinant([[int(v in rows[u]) for v in range(n)] for u in range(n)])
    assert det == old["adjacency_determinant"] == -8610509061

    tournament = list(range(5))
    assert all((tournament[j] in rows[tournament[i]]) == (i < j)
               for i in range(5) for j in range(5))
    outside = list(range(5, n))
    entry = {v: {i + 1 for i, t in enumerate(tournament) if v in rows[t]}
             for v in outside}
    head = {v: {i + 1 for i, t in enumerate(tournament) if t in rows[v]}
            for v in outside}
    attachments = []
    for v in outside:
        assert not entry[v] & head[v]
        if entry[v] and head[v]:
            assert max(entry[v]) < min(head[v])
        attachments.append({"vertex": v, "entry_positions": sorted(entry[v]),
                            "head_positions": sorted(head[v])})
    checked_arcs = [[v, w] for v in outside for w in graph[v] if w in entry]
    assert all(not head[w] & entry[v] for v, w in checked_arcs)
    budgets = []
    for i, t in enumerate(tournament):
        reached = sorted(v for v in outside if i + 1 in entry[v])
        incoming = sorted(v for v in outside if i + 1 in head[v])
        outgoing_mass = sum(x[v] for v in reached)
        incoming_mass = sum(y[v] for v in incoming)
        assert outgoing_mass == 1 - sum(x[s] for s in tournament[i + 1:])
        assert incoming_mass == 1 - sum(y[s] for s in tournament[:i])
        assert outgoing_mass == Fraction(17 + i, 21)
        assert incoming_mass == Fraction(21 - i, 21)
        budgets.append({"tournament_position": i + 1, "vertex": t,
                        "external_outneighbors": reached,
                        "external_predecessors": incoming,
                        "external_primal_mass": str(outgoing_mass),
                        "external_dual_mass": str(incoming_mass)})
    assert all(Fraction(budgets[i + 1]["external_primal_mass"])
               - Fraction(budgets[i]["external_primal_mass"]) == x[tournament[i + 1]]
               for i in range(4))
    assert all(Fraction(budgets[i]["external_dual_mass"])
               - Fraction(budgets[i + 1]["external_dual_mass"]) == y[tournament[i]]
               for i in range(4))

    source_pdf = root / "direction_transitive_source.pdf"
    assert source_pdf.read_bytes().startswith(b"%PDF-")
    assert sha256(source_pdf.read_bytes()).hexdigest() == (
        "1323152475ccd8328199f9a8381c2e684b866512a66c6df71fc1694ae8eba012")
    names = ["direction_transitive.md", "direction_transitive.py",
             "direction_transitive_source.pdf", "direction_extremal.md",
             "direction_extremal.py", "direction_extremal.json",
             "direction_extremal_source.pdf", "direction_pattern_weighted.md"]
    return {
        "verified": True,
        "primary_theorem": {
            "author": "Andrzej Grzesik",
            "title": "On the Caccetta-Haggkvist Conjecture with a Forbidden Transitive Tournament",
            "journal": "Electronic Journal of Combinatorics 24(2) (2017), P2.19",
            "published": "2017-05-05", "submitted": "2016-02-18", "accepted": "2017-04-21",
            "url": "https://www.combinatorics.org/ojs/index.php/eljc/article/download/v24i2p19/pdf",
            "theorem": 6, "printed_page": 4, "pdf_pages": 8,
            "pdf_bytes": source_pdf.stat().st_size,
            "statement": "Every oriented graph on n vertices with no directed triangle and no transitive T5 has minimum outdegree at most 5n/16.",
            "printed_statement_visually_checked": True,
            "published_flag_certificate_replayed": False,
        },
        "weighted_transfer": {
            "lower_bound": "16/5",
            "hypotheses": "Nonempty oriented directed-triangle-free T5-free graph with no empty outgoing row.",
            "support_implication": "Every feasible cover of total strictly below 16/5 retains a transitive T5 on its positive support.",
            "equality_forces_T5": False,
            "applies_to_CH77_threshold_11": False,
        },
        "fixed_control": {
            "source_file": "direction_extremal.json", "adjacency": graph,
            "n": n, "indegree": 21, "outdegree": 21, "girth": girth,
            "primal": list(map(str, x)), "dual": list(map(str, y)),
            "primal_row_sums": list(map(str, row_sums)),
            "dual_column_sums": list(map(str, column_sums)),
            "exact_tau": str(tau), "adjacency_determinant": det,
            "unique_positive_optimum": True,
            "positive_support": list(range(n)), "primitive_denominator": 21,
            "primitive_integer_weights": [1] * n,
            "fractional_gap": str(tau - 3), "integer_slack": n - 3 * 21,
            "counterexample": False,
            "known_construction_scope": "Existing heterogeneous Razborov-class extremal control; T5 presence alone is not escape evidence.",
            "ordered_T5_vertices": tournament, "tournament_arc_count": 10,
            "outside_attachments": attachments, "outside_arc_count_checked": len(checked_arcs),
            "external_budgets": budgets,
        },
        "source_sha256": {name: sha256((root / name).read_bytes()).hexdigest()
                          for name in names},
        "solver_calls": 0, "attachment_assignments_enumerated": 0,
        "candidate_graph_scan_calls": 0,
        "seconds": round(time.monotonic() - started, 6),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = report()
    if args.check:
        saved = json.loads(Path(__file__).with_suffix(".json").read_text())
        assert {k: v for k, v in result.items() if k != "seconds"} == {
            k: v for k, v in saved.items() if k != "seconds"}
    else:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": True, "seconds": result["seconds"],
                      "fixed_control_tau": result["fixed_control"]["exact_tau"],
                      "T5_vertices": result["fixed_control"]["ordered_T5_vertices"],
                      "outside_arcs_checked": result["fixed_control"]["outside_arc_count_checked"]}))
