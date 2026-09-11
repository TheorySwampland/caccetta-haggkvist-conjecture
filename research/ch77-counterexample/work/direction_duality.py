"""A noncirculant-source incidence control for row-ownership search.

Generate four independently regular random blocks, certify an exact unique
full-support covering optimum, and construct a loopless ownership control.
No target-girth assignment search is performed here.
"""

from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import random


HERE = Path(__file__).resolve().parent


def regular_block(order: int, degree: int, rng: random.Random) -> list[set[int]]:
    rows = [set() for _ in range(order)]
    for _ in range(degree):
        while True:
            permutation = list(range(order))
            rng.shuffle(permutation)
            if all(permutation[row] not in rows[row] for row in range(order)):
                break
        for row, column in enumerate(permutation):
            rows[row].add(column)
    assert all(len(row) == degree for row in rows)
    assert all(sum(column in row for row in rows) == degree for column in range(order))
    return rows


def determinant_mod(matrix: list[list[int]], prime: int = 101) -> tuple[int, int]:
    data = [row[:] for row in matrix]
    n = len(data)
    determinant, rank = 1, 0
    for column in range(n):
        pivot = next((row for row in range(rank, n) if data[row][column] % prime), None)
        if pivot is None:
            return 0, rank
        if pivot != rank:
            data[rank], data[pivot] = data[pivot], data[rank]
            determinant = -determinant
        value = data[rank][column] % prime
        determinant = determinant * value % prime
        inverse = pow(value, -1, prime)
        for row in range(rank + 1, n):
            factor = data[row][column] * inverse % prime
            for later in range(column, n):
                data[row][later] = (data[row][later] - factor * data[rank][later]) % prime
        rank += 1
    return determinant % prime, rank


def loopless_ownership(rows: list[set[int]]) -> list[int]:
    n = len(rows)
    owner = [-1] * n
    assignment = [-1] * n

    def augment(vertex: int, seen: set[int]) -> bool:
        for row in range(n):
            if vertex in rows[row] or row in seen:
                continue
            seen.add(row)
            if owner[row] == -1 or augment(owner[row], seen):
                owner[row] = vertex
                assignment[vertex] = row
                return True
        return False

    assert all(augment(vertex, set()) for vertex in range(n))
    assert sorted(assignment) == list(range(n))
    assert all(vertex not in rows[assignment[vertex]] for vertex in range(n))
    return assignment


def girth(graph: list[set[int]]) -> int:
    n = len(graph)
    best = n + 1
    for start in range(n):
        distance = [-1] * n
        distance[start] = 0
        queue = deque([start])
        while queue:
            vertex = queue.popleft()
            if distance[vertex] + 1 >= best:
                continue
            for target in graph[vertex]:
                if target == start:
                    best = min(best, distance[vertex] + 1)
                elif distance[target] == -1:
                    distance[target] = distance[vertex] + 1
                    queue.append(target)
    assert best <= n
    return best


def generate(seed: int = 20260912, half: int = 25) -> dict:
    rng = random.Random(seed)
    attempts = 0
    while True:
        attempts += 1
        blocks = [[regular_block(half, degree, rng) for degree in pattern]
                  for pattern in ((1, 3), (3, 2))]
        rows = [
            blocks[group][0][row] | {half + column for column in blocks[group][1][row]}
            for group in range(2) for row in range(half)
        ]
        matrix = [[int(column in row) for column in range(2 * half)] for row in rows]
        determinant, rank = determinant_mod(matrix)
        if determinant:
            break
        assert attempts < 100
    n = 2 * half
    weight = [1] * half + [2] * half
    assert all(sum(weight[column] for column in row) == 7 for row in rows)
    assert all(sum(weight[row] for row in range(n) if column in rows[row]) == 7
               for column in range(n))
    assert rank == n
    assert all(len(rows[row]) == (4 if row < half else 5) for row in range(n))

    ownership = loopless_ownership(rows)
    graph = [rows[index] for index in ownership]
    dual_weight = [weight[index] for index in ownership]
    assert all(sum(weight[target] for target in row) == 7 for row in graph)
    assert all(sum(dual_weight[source] for source in range(n) if target in graph[source]) == 7
               for target in range(n))

    uncovered = set(range(n))
    transversal = []
    while uncovered:
        target = max(range(n), key=lambda vertex: (sum(vertex in rows[row] for row in uncovered), -vertex))
        assert target not in transversal
        transversal.append(target)
        uncovered = {row for row in uncovered if target not in rows[row]}
    assert all(set(transversal) & row for row in rows)

    payload = json.dumps([sorted(row) for row in rows], separators=(",", ":")).encode()
    return {
        "schema_version": 1,
        "seed": seed,
        "half_order": half,
        "generation_attempts": attempts,
        "construction": "Independent regular permutation-union blocks of degrees [[1,3],[3,2]].",
        "set_system": [sorted(row) for row in rows],
        "incidence_sha256": sha256(payload).hexdigest(),
        "column_weight": weight,
        "row_dual_weight": weight,
        "demand": 7,
        "expanded_order": sum(weight),
        "target_girth": 12,
        "exact_covering_optimum": str(Fraction(sum(weight), 7)),
        "optimal_primal": [str(Fraction(value, 7)) for value in weight],
        "optimal_dual": [str(Fraction(value, 7)) for value in weight],
        "least_primal_denominator": 7,
        "rank_certificate": {"prime": 101, "rank": rank, "determinant_mod_prime": determinant},
        "unique_full_support_optimum": True,
        "loopless_control": {
            "row_assignment": ownership,
            "girth": girth(graph),
            "primal_and_permuted_dual_checked": True,
            "scope": "Loopless control only; no target-girth assignment search.",
        },
        "greedy_transversal": sorted(transversal),
        "greedy_transversal_size": len(transversal),
        "small_transversal_status": "Not decided: a greedy upper bound is not a minimum certificate.",
        "source_sha256": {Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = generate()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in {"set_system", "column_weight", "row_dual_weight",
                                     "optimal_primal", "optimal_dual", "loopless_control"}}, indent=2))
