"""Check the path witnesses used in row_obstruction.md.

This verifies restricted row-repair obstructions, not exclusion of all CH77 graphs.
Run from the unit directory with the cache variables in README.md:
    uv run work/row_obstruction.py --output work/row_obstruction.json
"""

from __future__ import annotations

import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import platform


def fixed_distance(n: int, r: int, free: set[int], source: int) -> dict[int, int]:
    """BFS with every free row emptied; other rows retain steps 1 through r."""
    distance = {source: 0}
    queue = deque([source])
    while queue:
        vertex = queue.popleft()
        if vertex in free:
            continue
        for step in range(1, r + 1):
            target = (vertex + step) % n
            if target not in distance:
                distance[target] = distance[vertex] + 1
                queue.append(target)
    return distance


def first_deficit_path(n: int, r: int, source: int, target: int) -> list[int]:
    """First use a step in 1..r, then only r-steps to the target."""
    delta = (target - source) % n
    assert delta
    length = (delta + r - 1) // r
    first = delta - (length - 1) * r
    path = [source, (source + first) % n]
    for _ in range(length - 1):
        path.append((path[-1] + r) % n)
    assert path[-1] == target
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    argument = parser.parse_args()
    n, r, threshold = 77, 7, 11
    cycle = [[residue + r * j for j in range(threshold)] for residue in range(r)]
    assert sorted(vertex for row in cycle for vertex in row) == list(range(n))
    for row in cycle:
        assert all((row[(j + 1) % threshold] - row[j]) % n == r for j in range(threshold))

    # All endpoint pairs required by the arbitrary-seven-row proof. The residue
    # assertion makes these paths valid for every transversal of the +7 cycles.
    witness_count = 0
    for target in range(n):
        for delta in range(1, 71):
            source = (target - delta) % n
            path = first_deficit_path(n, r, source, target)
            assert len(path) - 1 <= 10
            assert len(set(path)) == len(path)
            assert all(1 <= (b - a) % n <= r for a, b in zip(path, path[1:]))
            assert all(vertex % r == target % r and vertex != target for vertex in path[1:-1])
            witness_count += 1

    interval_record = []
    distance_count = 0
    for size in range(7, 14):
        free = set(range(size))
        fixed = set(range(n)) - free
        table = {source: fixed_distance(n, r, free, source) for source in fixed}
        outside_capacity = []
        for target in range(r):
            for source in sorted(fixed):
                expected = (n + target - source + r - 1) // r
                assert table[source][target] == expected
                path = first_deficit_path(n, r, source, target)
                assert all(vertex in fixed for vertex in path[:-1])
                assert len(path) - 1 == expected
                distance_count += 1
            allowed = sorted(source for source in fixed if table[source][target] >= threshold)
            assert allowed == list(range(size, max(size, target + r)))
            outside_capacity.append(len(allowed))
            assert size - r + len(allowed) <= r - 1
        interval_record.append({
            "free_interval_size": size,
            "first_seven_outside_capacity": outside_capacity,
            "first_seven_sink_total_capacity_bound": [size - r + count for count in outside_capacity],
        })

    # Guard the boundary of the formula: later free vertices are not reachable
    # from any fixed row in this interval example.
    larger_free = set(range(8))
    assert all(7 not in fixed_distance(n, r, larger_free, source) for source in range(8, n))

    # Relabel C78 minus vertex 0 by old_label - 1. For suffix size at least
    # seven, its fixed rows equal C77's: none of their edges can wrap.
    deleted78 = {
        old - 1: {(old + step) % 78 - 1 for step in range(1, 8) if (old + step) % 78 != 0}
        for old in range(1, 78)
    }
    circulant77 = {vertex: {(vertex + step) % 77 for step in range(1, 8)} for vertex in range(77)}
    identical_fixed_row_count = 0
    for size in range(7, 78):
        for vertex in range(77 - size):
            assert deleted78[vertex] == circulant77[vertex] == set(range(vertex + 1, vertex + 8))
            identical_fixed_row_count += 1
    fixed_deficient_count = []
    for size in range(7):
        deficient = [vertex for vertex in range(77 - size) if len(deleted78[vertex]) < 7]
        assert deficient == list(range(70, 77 - size))
        fixed_deficient_count.append(len(deficient))
    result = {
        "scope": "outgoing-row replacement of C77(1,...,7): arbitrary at most seven rows or a consecutive interval of at most thirteen rows; deleted-C78 repair of at most thirteen final rows via suffix equivalence",
        "counterexample_found": False,
        "unrestricted_ch77_excluded": False,
        "python_version": platform.python_version(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "plus_seven_cycle_partition": cycle,
        "arbitrary_transversal_path_witness_count": witness_count,
        "interval_fixed_distance_check_count": distance_count,
        "interval": interval_record,
        "formula_scope_guard": {"free_interval_size": 8, "later_free_target": 7, "fixed_sources_without_return": 69},
        "deleted78_suffix_equivalence": {
            "old_to_new_label": "old_label - 1",
            "checked_free_suffix_size_min": 7,
            "checked_free_suffix_size_max": 77,
            "identical_fixed_row_check_count": identical_fixed_row_count,
            "fixed_deficient_count_by_suffix_size_0_through_6": fixed_deficient_count,
            "excluded_final_free_row_count_max": 13,
        },
    }
    serialized = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if argument.output:
        argument.output.write_text(serialized, encoding="utf-8")
    print(serialized, end="")


if __name__ == "__main__":
    main()
