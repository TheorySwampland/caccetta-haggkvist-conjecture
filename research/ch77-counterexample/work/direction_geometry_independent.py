"""Independent arithmetic and graph acceptance for the fixed W(3,4) diagnostic.

This checker imports no construction/search code. It validates the complete
incidence relation by orthogonal point pairs and forms arcs by line ranks.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from verify import verify_graph_data


MULTIPLICATION = (
    (0, 0, 0, 0),
    (0, 1, 2, 3),
    (0, 2, 3, 1),
    (0, 3, 1, 2),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def symplectic(x, y):
    m = MULTIPLICATION
    return m[x[0]][y[1]] ^ m[x[1]][y[0]] ^ m[x[2]][y[3]] ^ m[x[3]][y[2]]


def geometry(model):
    points = [tuple(p) for p in model["points"]]
    expected = [p for p in product(range(4), repeat=4)
                if any(p) and next(x for x in p if x) == 1]
    require(points == expected and len(points) == 85, "Point representatives differ")
    lines = [tuple(line) for line in model["lines"]]
    require(lines == sorted(set(lines)) and len(lines) == 85, "Line order/count differs")
    multiplicities = Counter()
    incidences = Counter()
    for line in lines:
        require(len(line) == 5 and tuple(sorted(set(line))) == line, "Invalid line")
        require(all(type(v) is int and 0 <= v < 85 for v in line), "Invalid point ID")
        incidences.update(line)
        multiplicities.update(combinations(line, 2))
    require(set(incidences) == set(range(85)) and set(incidences.values()) == {5},
            "Point incidence count differs")
    orthogonal = {(u, v) for u, v in combinations(range(85), 2)
                  if symplectic(points[u], points[v]) == 0}
    require(len(orthogonal) == 850, "Orthogonal pair count differs")
    require(set(multiplicities) == orthogonal and set(multiplicities.values()) == {1},
            "Lines do not partition all orthogonal pairs")
    return points, lines


def coloring(lines, matchings):
    require(len(matchings) == 5, "Need five color matchings")
    for color, matching in enumerate(matchings):
        require(len(matching) == 85 and sorted(matching) == list(range(85)),
                "Color matching is not a permutation")
        require(all(p in lines[line] for p, line in enumerate(matching)),
                "Matching uses a nonincidence")
    require(all(len({matchings[c][p] for c in range(5)}) == 5 for p in range(85)),
            "Repeated incidence at a point")
    ranks = [{p: c for c, matching in enumerate(matchings)
              for p in range(85) if matching[p] == line}
             for line in range(85)]
    require(all(len(rank) == 5 and set(rank.values()) == set(range(5))
                for rank in ranks), "Line coloring differs")
    graph = [set() for _ in range(85)]
    labels = {}
    for line, rank in enumerate(ranks):
        ordered = sorted(rank, key=rank.get)
        for i, u in enumerate(ordered):
            for v in ordered[i + 1:]:
                require((u, v) not in labels, "Arc occurs on two lines")
                graph[u].add(v)
                labels[u, v] = {"line": line, "colors": [rank[u], rank[v]]}
    return [sorted(row) for row in graph], labels


def pair_cycles(matchings):
    # Traverse alternating point -> line -> point incidences directly.
    inverse = [{line: p for p, line in enumerate(f)} for f in matchings]
    result = []
    lengths = []
    for i, j in combinations(range(5), 2):
        unseen = set(range(85))
        cycles = []
        while unseen:
            first = min(unseen)
            cycle = []
            p = first
            while p in unseen:
                unseen.remove(p)
                cycle.append(p)
                p = inverse[j][matchings[i][p]]
            require(p == first, "Alternating incidence walk did not close")
            cycles.append(cycle)
        cycles.sort()
        lengths.extend(map(len, cycles))
        result.append({"colors": [i, j], "cycles": cycles,
                       "lengths": sorted(map(len, cycles))})
    score = [min(10, min(lengths)),
             -sum((10 - length) ** 2 for length in lengths if length < 10),
             -sum(length < 10 for length in lengths)]
    return result, score


def components(graph):
    # Mutual reachability by independent set traversal, without graph helpers.
    reach = []
    for root in range(len(graph)):
        seen, pending = {root}, [root]
        while pending:
            u = pending.pop()
            for v in graph[u]:
                if v not in seen:
                    seen.add(v)
                    pending.append(v)
        reach.append(seen)
    unseen, parts = set(range(len(graph))), []
    while unseen:
        root = min(unseen)
        part = sorted(v for v in unseen if v in reach[root] and root in reach[v])
        unseen.difference_update(part)
        parts.append(part)
    return parts


def graph_check(lines, matchings, graph_data, graph_path):
    adjacency, arc_labels = coloring(lines, matchings)
    require(graph_data["adjacency"] == adjacency, "Saved graph differs from line ranks")
    require(graph_data["n"] == 85 and graph_data["r"] == 10, "Parameters differ")
    incoming = Counter(v for row in adjacency for v in row)
    require(set(map(len, adjacency)) == {10}
            and set(incoming.values()) == {10} and len(incoming) == 85,
            "Graph is not regular of both degrees ten")
    accepted = verify_graph_data(graph_data, raw_sha256=digest(graph_path))
    require(accepted["algorithms_agree"], "BFS and Boolean girths differ")
    require(accepted["bfs_girth"] >= 4 and accepted["digon_count"] == 0,
            "Geometric triangle control failed")
    cycles, score = pair_cycles(matchings)
    g = accepted["bfs_girth"]
    witness = accepted["bfs_shortest_cycle"]
    witness_labels = [arc_labels[u, v] for u, v in zip(witness, witness[1:])]
    colors_used = sorted({c for edge in witness_labels for c in edge["colors"]})
    parts = components(adjacency)
    # Exact matching uniform primal and dual; no optimizer or support choice.
    mass = Fraction(85, 10)
    require(all(sum(Fraction(1, 10) for _ in row) == 1 for row in adjacency),
            "Uniform primal failed")
    require(all(Fraction(incoming[v], 10) == 1 for v in range(85)),
            "Uniform dual failed")
    return {
        "graph": accepted,
        "matching_cycles": cycles,
        "score": score,
        "gate_pass": score[0] == 10,
        "scc": parts,
        "ordinary_cover": str(mass),
        "positive_uniform_primal_and_dual": True,
        "support_optimization_performed": False,
        "primitive_full_graph": {"n": 85, "r": 10, "girth": g},
        "mass_gap": str(mass - (g - 1)),
        "integer_slack": 85 - 10 * (g - 1),
        "critical_reference": {"n": 10 * (g - 1) + 1, "r": 10,
                               "girth": g, "cover": str(Fraction(10 * (g - 1) + 1, 10))},
        "shortest_cycle_line_labels": witness_labels,
        "shortest_cycle_colors": colors_used,
        "shortest_cycle_uses_multiple_incidence_colors": len(colors_used) > 2,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--graph", required=True, type=Path)
    parser.add_argument("--coloring", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    started = perf_counter()
    model = json.loads(args.model.read_text())
    graph = json.loads(args.graph.read_text())
    matching_data = json.loads(args.coloring.read_text())
    matchings = matching_data["matchings"]
    require(matching_data["adjacency"] == graph["adjacency"],
            "Candidate and exported graph differ")
    require(matching_data["provenance"]["model_sha256"] == digest(args.model),
            "Candidate model binding differs")
    require(matching_data["provenance"]["code_sha256"] ==
            digest(Path(__file__).with_name("direction_geometry.py")),
            "Candidate construction source binding differs")
    _, lines = geometry(model)
    result = graph_check(lines, matchings, graph, args.graph)
    analysis = matching_data["analysis"]
    require(analysis["directed_girth"] == result["graph"]["bfs_girth"]
            and analysis["pair_cycle_score"] == result["score"]
            and analysis["pair_cycle_gate_passed"] == result["gate_pass"],
            "Reported candidate return metric differs")
    require(analysis["shortest_directed_cycle"] == result["graph"]["bfs_shortest_cycle"],
            "Reported shortest cycle differs")
    for recorded, checked in zip(analysis["pair_cycle"], result["matching_cycles"]):
        require(recorded["pair"] == checked["colors"]
                and recorded["cycles"] == checked["cycles"]
                and sorted(recorded["lengths"]) == checked["lengths"],
                "Reported two-color cycle decomposition differs")
    result.update({
        "schema_version": 1,
        "status": "verified",
        "checker_seconds": perf_counter() - started,
        "source_sha256": {Path(__file__).name: digest(__file__),
                          "verify.py": digest(Path(__file__).with_name("verify.py"))},
        "input_sha256": {str(p): digest(p) for p in (args.model, args.graph, args.coloring)},
        "independent_method": "Field multiplication table; complete orthogonal-pair incidence check; line-rank adjacency; alternating incidence cycles; independent BFS/Boolean graph verifier; mutual reachability; exact uniform primal/dual.",
    })
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "girth": result["graph"]["bfs_girth"],
                      "score": result["score"], "scc_sizes": list(map(len, result["scc"])),
                      "counterexample": result["graph"]["is_counterexample"]}))


if __name__ == "__main__":
    main()
