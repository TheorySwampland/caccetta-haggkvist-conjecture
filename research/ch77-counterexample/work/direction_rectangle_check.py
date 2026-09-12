"""Independent exact checker for the frozen rectangle diagnostic; no optimizer."""

from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import platform
import signal
import sys
import time


HERE = Path(__file__).resolve().parent
TEMPLATE_SHA = "bf42c12f6e420f346705f3bdb15ba670f45d4a9e825139b6af3fd3dd8f840f05"


def digest(filename):
    return sha256(Path(filename).read_bytes()).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read(filename):
    return json.loads(Path(filename).read_text(), object_pairs_hook=unique_object)


def graph_rows(graph):
    assert type(graph) is list and graph
    n = len(graph)
    for u, row in enumerate(graph):
        assert type(row) is list
        assert all(type(v) is int and 0 <= v < n for v in row)
        assert row == sorted(set(row)) and u not in row
    return [set(row) for row in graph]


def floyd_girth(graph):
    """Compute return length through each arc from all-pairs path distances."""
    n = len(graph)
    unreachable = n + 1
    distance = [[unreachable] * n for _ in range(n)]
    for u, row in enumerate(graph):
        distance[u][u] = 0
        for v in row:
            distance[u][v] = 1
    for k in range(n):
        through = distance[k]
        for u in range(n):
            row = distance[u]
            first = row[k]
            if first == unreachable:
                continue
            for v in range(n):
                candidate = first + through[v]
                if candidate < row[v]:
                    row[v] = candidate
    returns = [1 + distance[v][u] for u, row in enumerate(graph)
               for v in row if distance[v][u] != unreachable]
    return min(returns) if returns else None


def normalized_constraint(row, variables):
    assert set(row) == {"terms", "lower", "upper"}
    coefficients = {}
    for term in row["terms"]:
        assert type(term) is list and len(term) == 2
        index, coefficient = term
        assert type(index) is int and 0 <= index < variables
        assert type(coefficient) is int and coefficient != 0
        assert index not in coefficients
        coefficients[index] = Fraction(coefficient)
    lower = None if row["lower"] is None else Fraction(row["lower"])
    upper = None if row["upper"] is None else Fraction(row["upper"])
    return coefficients, lower, upper


def check_assignment(rows, assignment):
    assert all(0 <= value <= 1 for value in assignment)
    for coefficients, lower, upper in rows:
        value = sum(coefficient * assignment[index]
                    for index, coefficient in coefficients.items())
        assert lower is None or value >= lower
        assert upper is None or value <= upper


def prepare_check():
    model_path = HERE / "direction_rectangle.model.json"
    template_path = HERE / "direction_tiling_launch.candidate.json"
    model, template = read(model_path), read(template_path)
    assert digest(template_path) == TEMPLATE_SHA == model["template_sha256"]
    for name, expected in model["source_sha256"].items():
        assert Path(name).name == name
        assert digest(HERE / name) == expected

    template_graph = template["adjacency"]
    outgoing = graph_rows(template_graph)
    n = len(outgoing)
    assert n == 24 and all(len(row) == 7 for row in outgoing)
    incoming = [{u for u in range(n) if v in outgoing[u]} for v in range(n)]
    assert all(len(column) == 7 for column in incoming)

    # Dual to production: enumerate nonempty TAIL subsets in incoming columns.
    maximal = set()
    for column in incoming:
        for size in range(1, len(column) + 1):
            for tails in combinations(sorted(column), size):
                heads = set(range(n))
                for u in tails:
                    heads.intersection_update(outgoing[u])
                closed_tails = set(range(n))
                for v in heads:
                    closed_tails.intersection_update(incoming[v])
                assert heads and closed_tails
                maximal.add((tuple(sorted(closed_tails)), tuple(sorted(heads))))
    stars = [(tuple(sorted(incoming[v])), (v,)) for v in range(n)]
    expected_rectangles = sorted(maximal | set(stars))
    rectangles = []
    for record in model["rectangles"]:
        assert set(record) == {"S", "T"}
        for side in (record["S"], record["T"]):
            assert type(side) is list and side == sorted(set(side)) and side
            assert all(type(v) is int and 0 <= v < n for v in side)
        rectangles.append((tuple(record["S"]), tuple(record["T"])))
    assert rectangles == expected_rectangles
    assert model["maximal_rectangle_count"] == len(maximal)
    m = len(rectangles)
    assert model["n"] == m and 1 <= m <= 1024
    for tails, heads in maximal:
        assert all(v in outgoing[u] for u in tails for v in heads)
        assert set(tails) == {u for u in range(n) if set(heads) <= outgoing[u]}
        assert set(heads) == {v for v in range(n) if set(tails) <= incoming[v]}

    graph = model["adjacency"]
    graph_rows(graph)
    assert len(graph) == m
    for i, (_, heads) in enumerate(rectangles):
        expected_row = [j for j, (tails, _) in enumerate(rectangles)
                        if any(v in tails for v in heads)]
        assert graph[i] == expected_row
    star_indices = [rectangles.index(star) for star in stars]
    assert model["star_indices"] == star_indices and len(set(star_indices)) == n
    for u, i in enumerate(star_indices):
        assert [v for v, j in enumerate(star_indices) if j in graph[i]] == template_graph[u]

    control = model["full_control"]
    primal = list(map(Fraction, control["primal"]))
    dual = list(map(Fraction, control["dual"]))
    assert len(primal) == len(dual) == m
    expected_weight = [Fraction(int(i in star_indices), 7) for i in range(m)]
    assert primal == dual == expected_weight
    assert sum(primal) == sum(dual) == Fraction(control["optimum"]) == Fraction(24, 7)
    assert all(sum(primal[j] for j in row) >= 1 for row in graph)
    assert all(sum(dual[i] for i in range(m) if j in graph[i]) <= 1 for j in range(m))

    assert model["variables"] == 2 * m and Fraction(model["budget"]) == Fraction(24, 7)
    rows = [normalized_constraint(row, 2 * m) for row in model["constraints"]]
    assert len(rows) == 2 * m + 2
    for i in range(m):
        assert rows[2 * i] == ({i: Fraction(-1), m + i: Fraction(1)}, None, Fraction(0))
        demand = {i: Fraction(-1)}
        demand.update({m + j: Fraction(1) for j in graph[i]})
        assert rows[2 * i + 1] == (demand, Fraction(0), None)
    assert rows[-2] == ({i: Fraction(1) for i in range(m)}, Fraction(1), None)
    assert rows[-1] == ({m + i: Fraction(1) for i in range(m)}, None, Fraction(24, 7))
    assignment = [Fraction(int(i in star_indices)) for i in range(m)] + primal
    check_assignment(rows, assignment)
    assert all(value in (0, 1) for value in assignment[:m])
    assert sum(assignment[m:]) == Fraction(24, 7)
    template_girth, rectangle_girth = floyd_girth(template_graph), floyd_girth(graph)
    assert template_girth == rectangle_girth == 4
    return {
        "status": "pass", "phase": "prepare", "optimizer_calls": 0,
        "model_sha256": digest(model_path), "template_sha256": digest(template_path),
        "production_source_sha256": model["source_sha256"],
        "maximal_rectangles": len(maximal), "states": m,
        "extra_column_stars": len(set(stars) - maximal),
        "arcs": sum(map(len, graph)), "constraints": len(rows),
        "enumeration": "all nonempty tail subsets of incoming columns, followed by dual closure",
        "control_primal_dual_mass": str(sum(primal)),
        "all_saved_constraint_coefficients_checked": True,
        "feasible_star_activation_assignment": list(map(str, assignment)),
        "objective_value": str(sum(assignment[m:])),
        "template_girth": template_girth, "rectangle_girth": rectangle_girth,
        "girth_algorithm": "Floyd-Warshall distances followed by minimum over arc returns",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare",))
    args = parser.parse_args()
    output = HERE / f"direction_rectangle_check.{args.phase}.json"
    if output.exists():
        raise FileExistsError("independent check record already exists")
    started = time.monotonic()
    signal.alarm(20)
    result = prepare_check()
    result.update({"checker_sha256": digest(__file__), "python_version": sys.version,
                   "platform": platform.platform(), "elapsed_seconds": time.monotonic() - started})
    temporary = output.with_name(output.name + ".tmp")
    temporary.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    os.replace(temporary, output)
    signal.alarm(0)
    print(json.dumps({key: result[key] for key in
                      ("status", "states", "maximal_rectangles", "arcs", "constraints",
                       "rectangle_girth", "control_primal_dual_mass", "elapsed_seconds")}))


if __name__ == "__main__":
    main()
