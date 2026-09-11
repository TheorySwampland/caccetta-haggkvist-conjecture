"""Reproduce the deleted-circulant obstruction using only Python's standard library.

Run from the unit directory with the cache variables in README.md:
    uv run work/structure_check.py --output work/structure_result.json

This checks a restricted family, not all CH77 graphs.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import platform


def circulant(n: int, r: int) -> dict[int, set[int]]:
    return {u: {(u + step) % n for step in range(1, r + 1)} for u in range(n)}


def distance(graph: dict[int, set[int]], source: int) -> dict[int, int]:
    found = {source: 0}
    queue = deque([source])
    while queue:
        vertex = queue.popleft()
        for target in graph[vertex]:
            if target not in found:
                found[target] = found[vertex] + 1
                queue.append(target)
    return found


def all_distance(graph: dict[int, set[int]]) -> dict[int, dict[int, int]]:
    return {source: distance(graph, source) for source in graph}


def girth(graph: dict[int, set[int]]) -> int:
    table = all_distance(graph)
    return min(1 + table[v][u] for u in graph for v in graph[u] if u in table[v])


def safe_missing_arc(graph: dict[int, set[int]]) -> list[tuple[int, int]]:
    table = all_distance(graph)
    return [
        (u, v)
        for u in graph
        for v in graph
        if u != v and v not in graph[u] and table[v].get(u, 10**9) >= 11
    ]


def short_closed_walk_length(graph: dict[int, set[int]]) -> list[int]:
    """Independent Boolean relation powers, with no distance calls."""
    vertex = sorted(graph)
    position = {v: i for i, v in enumerate(vertex)}
    adjacency = [sum(1 << position[w] for w in graph[v]) for v in vertex]
    power = adjacency[:]
    bad_length = []
    for length in range(1, 13):
        if any(row & (1 << i) for i, row in enumerate(power)):
            bad_length.append(length)
        next_power = []
        for row in power:
            result = 0
            while row:
                bit = row & -row
                result |= adjacency[bit.bit_length() - 1]
                row -= bit
            next_power.append(result)
        power = next_power
    return bad_length


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    argument = parser.parse_args()
    full = circulant(78, 7)
    base = {u: neighbor - {0} for u, neighbor in full.items() if u != 0}
    table = all_distance(base)
    checked_pair = 0
    for v in base:
        for u in base:
            delta = (u - v) % 78
            exceptional = (
                delta > 0 and delta % 7 == 0 and v > u and (78 - v) % 7 == 0
            )
            expected = (delta + 6) // 7 + int(exceptional)
            assert table[v][u] == expected, (v, u, table[v][u], expected)
            checked_pair += 1

    safe = safe_missing_arc(base)
    assert safe == [(7 * j, 7 * j + 8) for j in range(1, 10)]
    deficient = [u for u in base if len(base[u]) == 6]
    assert deficient == list(range(71, 78))
    maximal = {u: set(neighbor) for u, neighbor in base.items()}
    for u, v in safe:
        maximal[u].add(v)
    checked_potential_arc = 0
    for u, neighbor in maximal.items():
        for v in neighbor:
            increment = (v - u) % 78 + int(u % 7 == 1) - int(v % 7 == 1)
            assert 0 <= increment <= 7, (u, v, increment)
            checked_potential_arc += 1

    # An outgoing-edge deletion at x cannot remove a simple return path y -> x.
    # Thus all girth-preserving one-edge swaps in one row of base use a safe arc.
    swap_record = []
    for x, y in safe:
        for old_target in sorted(base[x]):
            mutated = {u: set(neighbor) for u, neighbor in base.items()}
            mutated[x].remove(old_target)
            mutated[x].add(y)
            assert girth(mutated) >= 12
            enabled = [(u, v) for u, v in safe_missing_arc(mutated) if u in deficient]
            assert not enabled, (x, old_target, y, enabled)
            swap_record.append({"removed": [x, old_target], "added": [x, y], "enabled": enabled})

    result = {
        "scope": "C78(1,...,7) minus vertex 0; additions and one-row single-edge swaps only",
        "python_version": platform.python_version(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "full_circulant_girth": girth(full),
        "base_vertex_count": len(base),
        "base_arc_count": sum(map(len, base.values())),
        "base_outdegree_histogram": dict(sorted(Counter(map(len, base.values())).items())),
        "base_girth": girth(base),
        "base_closed_walk_length_up_to_12": short_closed_walk_length(base),
        "distance_formula_checked_ordered_pair": checked_pair,
        "deficient_vertex": deficient,
        "safe_missing_arc": safe,
        "maximal_supergraph_arc_count": sum(map(len, maximal.values())),
        "maximal_supergraph_girth": girth(maximal),
        "maximal_supergraph_closed_walk_length_up_to_12": short_closed_walk_length(maximal),
        "checked_potential_arc": checked_potential_arc,
        "single_row_swap_count": len(swap_record),
        "single_row_swap": swap_record,
        "counterexample_found": False,
    }
    assert result["full_circulant_girth"] == result["base_girth"] == 12
    assert result["maximal_supergraph_girth"] == 12
    assert result["base_closed_walk_length_up_to_12"] == [12]
    assert result["maximal_supergraph_closed_walk_length_up_to_12"] == [12]
    assert len(swap_record) == 63
    serialized = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if argument.output:
        argument.output.write_text(serialized, encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "single_row_swap"}, sort_keys=True))


if __name__ == "__main__":
    main()
