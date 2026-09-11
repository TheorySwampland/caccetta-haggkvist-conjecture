"""Construct exact equal primal/dual vectors for single-split completions.

The mathematical theorem assumes all seed arcs are retained and girth>=12.
This checker tests the vectors directly, including every zero-weight column.
It performs neither an LP solve nor a search over graph completions.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
COPIES = {0, 78}
ORDINARY = set(range(1, 78))
TAILS = set(range(71, 78))
SIX_SUPPORT = set(range(79)) - set(range(0, 71, 7)) - {78}
assert len(SIX_SUPPORT) == 67 and TAILS.issubset(SIX_SUPPORT)


def graph_hash(graph: list[list[int]]) -> str:
    data = json.dumps([sorted(row) for row in graph], separators=(",", ":")).encode()
    return sha256(data).hexdigest()


def split_seed(mask: int) -> list[list[int]]:
    assert 0 <= mask < 63
    graph = [set((vertex + step) % 78 for step in range(1, 8))
             for vertex in range(78)] + [set(range(1, 8))]
    for tail in range(72, 78):
        if not mask & (1 << (tail - 72)):
            graph[tail].remove(0)
            graph[tail].add(78)
    return [sorted(row) for row in graph]


def directed_girth(graph: list[list[int]]) -> int | None:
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
    return best if best <= n else None


def certificate(graph: list[list[int]]) -> dict:
    """Return a checked support/denominator representation of equal vectors.

    Girth is a theorem hypothesis, not silently assumed by the arithmetic
    check: the resulting vectors are checked against the complete graph.
    """
    if len(graph) != 79:
        raise ValueError("The target family has exactly 79 vertices.")
    rows = [set(row) for row in graph]
    for vertex, row in enumerate(graph):
        assert len(row) == len(rows[vertex]) and vertex not in rows[vertex]
        assert all(isinstance(target, int) and 0 <= target < 79 for target in row)

    # Check the weak arc-location conclusion and all retained ordinary arcs.
    for vertex in ORDINARY:
        fixed = {(vertex + step) % 78 for step in range(1, 8)} - {0}
        assert fixed.issubset(rows[vertex])
        if vertex in TAILS:
            assert rows[vertex].issubset(fixed | COPIES)
            assert rows[vertex] & COPIES
        else:
            assert rows[vertex] == fixed
    assert all(set(range(1, 8)).issubset(rows[copy]) for copy in COPIES)

    incoming = {copy: {tail for tail in TAILS if copy in rows[tail]}
                for copy in COPIES}
    full = sorted(copy for copy in COPIES if incoming[copy] == TAILS)
    chosen_copy = None
    if not full:
        support = SIX_SUPPORT.copy()
        denominator = 6
    else:
        eligible = [copy for copy in full
                    if len(full) == 1 or (78 - copy) not in rows[copy]]
        if not eligible:
            raise ValueError("Both full copies have outgoing cross arcs: a two-cycle.")
        chosen_copy = eligible[0]
        support = ORDINARY | {chosen_copy}
        denominator = 7
        # The proof obtains this exact induced circulant from girth. Check it
        # directly before relying on its seven incoming and outgoing arcs.
        for vertex in support:
            cyclic_label = 0 if vertex == chosen_copy else vertex
            expected = {(cyclic_label + step) % 78 for step in range(1, 8)}
            if 0 in expected:
                expected.remove(0)
                expected.add(chosen_copy)
            assert rows[vertex] & support == expected

    primal_numerators = [len(row & support) for row in rows]
    dual_numerators = [sum(target in rows[vertex] for vertex in support)
                       for target in range(79)]
    assert min(primal_numerators) >= denominator
    assert max(dual_numerators) <= denominator
    objective = Fraction(len(support), denominator)
    assert objective == (Fraction(78, 7) if full else Fraction(67, 6))
    assert objective >= Fraction(78, 7)
    return {
        "adjacency_sha256": graph_hash(graph),
        "demand": 1,
        "lower_weight": 0,
        "full_copy": full,
        "incoming_original_tail_count": {str(copy): len(incoming[copy])
                                         for copy in sorted(COPIES)},
        "chosen_full_copy": chosen_copy,
        "primal_and_dual_positive_support": sorted(support),
        "common_positive_weight": str(Fraction(1, denominator)),
        "objective": str(objective),
        "minimum_primal_row_numerator": min(primal_numerators),
        "maximum_dual_column_numerator": max(dual_numerators),
        "denominator": denominator,
        "all_79_rows_and_columns_checked": True,
    }


def check_fixture(graph: list[list[int]], label: str, mask: int) -> dict:
    seed = split_seed(mask)
    assert all(set(before).issubset(after) for before, after in zip(seed, graph))
    assert directed_girth(graph) == 12
    result = certificate(graph)
    result.update({"label": label, "retained_seed_mask": mask, "girth": 12})
    return result


def report() -> dict:
    seeds = [check_fixture(split_seed(mask), f"canonical_seed_{mask}", mask)
             for mask in range(63)]
    assert all(row["objective"] == "67/6" for row in seeds)

    stored = json.loads((HERE / "vertex_split_result.json").read_text())
    examples = []
    for record in stored["record"]:
        if len(record["adjacency"]) != 79:
            continue
        label = record["label"]
        mask = int(label.split("_")[2] if label.startswith("split_seed_")
                   else label.split("_")[1])
        result = check_fixture(record["adjacency"], label, mask)
        assert result["adjacency_sha256"] == record["adjacency_sha256"]
        assert result["objective"] == record["fractional_domination"]["optimum"]
        examples.append(result)
    assert len(examples) == 14

    full_graph = [set(row) for row in split_seed(0)]
    for tail in TAILS:
        full_graph[tail].update(COPIES)
    controls = []
    for label, arc, expected_choice in [
        ("both_full_no_cross", None, 0),
        ("both_full_0_to_78", (0, 78), 78),
        ("both_full_78_to_0", (78, 0), 0),
    ]:
        graph = [row.copy() for row in full_graph]
        if arc is not None:
            graph[arc[0]].add(arc[1])
        result = check_fixture([sorted(row) for row in graph], label, 0)
        assert result["full_copy"] == [0, 78]
        assert result["chosen_full_copy"] == expected_choice
        controls.append(result)

    invalid = [row.copy() for row in full_graph]
    invalid[0].add(78)
    invalid[78].add(0)
    invalid = [sorted(row) for row in invalid]
    assert directed_girth(invalid) == 2
    try:
        certificate(invalid)
    except ValueError as error:
        rejection = str(error)
    else:
        raise AssertionError("The two-cross-arc control must be rejected.")

    return {
        "schema_version": 1,
        "scope": "Direct certificates on fixtures; universal completion coverage is proved in the note.",
        "source_sha256": {
            name: sha256((HERE / name).read_bytes()).hexdigest()
            for name in ["split_extension_dual.md", "split_extension_dual.py",
                         "vertex_split_result.json"]
        },
        "canonical_seed_count": len(seeds),
        "stored_split_record_count": len(examples),
        "both_full_control_count": len(controls),
        "valid_fixture_count": len(seeds) + len(examples) + len(controls),
        "stored_objective_histogram": dict(Counter(row["objective"] for row in examples)),
        "canonical_seed": seeds,
        "stored_split_record": examples,
        "both_full_control": controls,
        "negative_control": {"girth": 2, "certificate_rejected": True, "reason": rejection},
        "status": "all direct certificate and fixture assertions passed",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write the complete exact report.")
    args = parser.parse_args()
    result = report()
    if args.output is not None:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in {"canonical_seed", "stored_split_record", "both_full_control"}},
                     indent=2))
