#!/usr/bin/env python3
"""Strict, independent verification of an exact directed-graph JSON object.

Run with ``uv run work/verify.py graph.json [--ch77] [--output report.json]``.
Required keys are n, r, adjacency; other metadata is permitted. Vertices are
0,...,n-1. A successful invocation exits 0 even when the graph is not a
counterexample; malformed input exits 2. Always inspect ``is_counterexample``.

The two cycle algorithms share only the validated adjacency data. The BFS
algorithm reconstructs a shortest simple cycle. The matrix algorithm uses
Boolean semiring powers, represented by arbitrary-precision integer bitsets;
bits are combined with OR, never with integer walk-count arithmetic.
"""

from __future__ import annotations

import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import sys
from typing import Any


class GraphValidationError(ValueError):
    """The supplied object does not define an admissible CH instance."""


def validate_graph_data(data: Any, *, ch77: bool = False) -> tuple[int, int, list[list[int]]]:
    """Validate before coercion; bool is deliberately not accepted as an int."""
    if type(data) is not dict:
        raise GraphValidationError("The top-level JSON value must be an object.")
    for key in ("n", "r", "adjacency"):
        if key not in data:
            raise GraphValidationError(f"Missing required key: {key}.")
    n, r, adjacency = data["n"], data["r"], data["adjacency"]
    if type(n) is not int or n < 2:
        raise GraphValidationError("n must be an integer at least 2 (not a boolean).")
    if type(r) is not int or not 1 <= r <= n - 1:
        raise GraphValidationError("r must be an integer with 1 <= r <= n-1 (not a boolean).")
    if type(adjacency) is not list or len(adjacency) != n:
        raise GraphValidationError("adjacency must be a list of exactly n rows.")
    for source, row in enumerate(adjacency):
        if type(row) is not list:
            raise GraphValidationError(f"Row {source} must be a list.")
        seen: set[int] = set()
        for target in row:
            if type(target) is not int or not 0 <= target < n:
                raise GraphValidationError(f"Row {source} contains a noninteger or out-of-range target.")
            if source == target:
                raise GraphValidationError(f"Row {source} contains a self-loop.")
            if target in seen:
                raise GraphValidationError(f"Row {source} contains duplicate target {target}.")
            seen.add(target)
        if len(row) < r:
            raise GraphValidationError(f"Row {source} has outdegree {len(row)}, below r={r}.")
    if ch77 and (n != 77 or r != 7 or any(len(row) != 7 for row in adjacency)):
        raise GraphValidationError("--ch77 requires n=77, r=7, and exactly 7 targets in every row.")
    return n, r, adjacency


def bfs_shortest_cycle(adjacency: list[list[int]]) -> list[int] | None:
    """Return a shortest directed cycle, repeating its first vertex at the end.

    For each root, BFS supplies shortest paths root -> u; an arc u -> root
    closes such a path. Taking the minimum over all roots gives the directed
    girth. Each BFS path is simple, so the returned closed path is a cycle.
    This helper also handles DAGs, though positive minimum degree forbids them.
    """
    n = len(adjacency)
    best: list[int] | None = None
    for root in range(n):
        distance = [-1] * n
        parent = [-1] * n
        distance[root] = 0
        queue = deque([root])
        while queue:
            source = queue.popleft()
            for target in adjacency[source]:
                if target == root:
                    length = distance[source] + 1
                    if best is None or length < len(best) - 1:
                        reverse_path = [source]
                        while reverse_path[-1] != root:
                            reverse_path.append(parent[reverse_path[-1]])
                        best = list(reversed(reverse_path)) + [root]
                elif distance[target] == -1:
                    distance[target] = distance[source] + 1
                    parent[target] = source
                    queue.append(target)
    return best


def boolean_matrix_girth(adjacency: list[list[int]], max_length: int | None = None) -> int | None:
    """Find the first positive Boolean power with a nonzero diagonal.

    A^k[i,j] records existence of a walk of exactly k arcs. The shortest
    positive closed walk is a simple cycle, and any cycle has length <= n.
    An optional max_length restricts the returned answer to that bound.
    """
    n = len(adjacency)
    if max_length is None:
        limit = n
    elif type(max_length) is not int or max_length < 0:
        raise ValueError("max_length must be a nonnegative integer or None.")
    else:
        limit = min(n, max_length)
    rows = []
    for neighbors in adjacency:
        mask = 0
        for target in neighbors:
            mask |= 1 << target
        rows.append(mask)
    power = [1 << vertex for vertex in range(n)]  # A^0 = identity.
    for length in range(1, limit + 1):
        next_power = []
        for row in power:
            product_row = 0
            while row:
                least_bit = row & -row
                product_row |= rows[least_bit.bit_length() - 1]
                row ^= least_bit
            next_power.append(product_row)
        power = next_power
        if any(row & (1 << vertex) for vertex, row in enumerate(power)):
            return length
    return None


def canonical_adjacency_sha256(adjacency: list[list[int]]) -> str:
    """Hash UTF-8 compact JSON of rows with targets sorted, without a newline.

    This digest preserves vertex labels, ignores within-row ordering, and
    excludes r and all metadata. The separate raw digest binds the full input.
    """
    payload = json.dumps([sorted(row) for row in adjacency], separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def verify_graph_data(data: Any, *, raw_sha256: str | None = None, ch77: bool = False) -> dict[str, Any]:
    """Return both independent results and the strict counterexample verdict."""
    n, r, adjacency = validate_graph_data(data, ch77=ch77)
    threshold = (n + r - 1) // r
    cycle = bfs_shortest_cycle(adjacency)
    bfs_girth = None if cycle is None else len(cycle) - 1
    matrix_girth = boolean_matrix_girth(adjacency)
    algorithms_agree = bfs_girth == matrix_girth
    # Positive minimum outdegree guarantees at least one directed cycle.
    cycle_exists = bfs_girth is not None and matrix_girth is not None
    no_short_cycle = cycle_exists and bfs_girth > threshold and matrix_girth > threshold
    degrees = [len(row) for row in adjacency]
    neighbor_sets = [set(row) for row in adjacency]
    digons = [[u, v] for u in range(n) for v in sorted(neighbor_sets[u]) if u < v and u in neighbor_sets[v]]
    ch77_parameters = n == 77 and r == 7 and all(degree == 7 for degree in degrees)
    ch77_counterexample = ch77_parameters and not digons and algorithms_agree and no_short_cycle
    is_counterexample = algorithms_agree and no_short_cycle and (not ch77 or ch77_counterexample)
    return {
        "schema_version": 1,
        "valid_graph": True,
        "mode": "ch77" if ch77 else "general_ch",
        "n": n,
        "r": r,
        "ch_threshold": threshold,
        "arc_count": sum(degrees),
        "outdegree": {"minimum": min(degrees), "maximum": max(degrees), "exactly_r": all(d == r for d in degrees)},
        "digon_count": len(digons),
        "digons": digons,
        "raw_file_sha256": raw_sha256,
        "canonical_adjacency_sha256": canonical_adjacency_sha256(adjacency),
        "bfs_girth": bfs_girth,
        "bfs_shortest_cycle": cycle,
        "boolean_matrix_girth": matrix_girth,
        "algorithms_agree": algorithms_agree,
        "positive_degree_cycle_exists": cycle_exists,
        "no_cycle_at_or_below_ch_threshold": no_short_cycle,
        "ch77_parameters_match": ch77_parameters,
        "is_ch77_counterexample": ch77_counterexample,
        "is_counterexample": is_counterexample,
        "verdict": "counterexample" if is_counterexample else "not_counterexample",
    }


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise GraphValidationError(f"Duplicate JSON object key: {key}.")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise GraphValidationError(f"Nonstandard JSON numeric constant: {value}.")


def verify_file(path: str | Path, *, ch77: bool = False) -> dict[str, Any]:
    raw = Path(path).read_bytes()
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object, parse_constant=_reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise GraphValidationError(f"Invalid UTF-8 JSON: {exc}") from exc
    result = verify_graph_data(data, raw_sha256=hashlib.sha256(raw).hexdigest(), ch77=ch77)
    result["input_file"] = str(path)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("--ch77", action="store_true", help="require n=77, r=7, and exact outdegree 7")
    parser.add_argument("--output", type=Path, help="also write the JSON report to this path")
    args = parser.parse_args(argv)
    if args.output is not None:
        same_path = args.output.resolve() == args.graph.resolve()
        same_file = args.output.exists() and args.graph.exists() and args.output.samefile(args.graph)
        if same_path or same_file:
            parser.error("--output must not overwrite the input graph")
    try:
        result = verify_file(args.graph, ch77=args.ch77)
    except (OSError, GraphValidationError) as exc:
        result = {"schema_version": 1, "valid_graph": False, "is_counterexample": False, "verdict": "invalid_input", "error": str(exc)}
        code = 2
    else:
        code = 0 if result["algorithms_agree"] and result["positive_degree_cycle_exists"] else 3
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        try:
            args.output.write_text(rendered, encoding="utf-8")
        except OSError as exc:
            print(f"Could not write report: {exc}", file=sys.stderr)
            return 2
    print(rendered, end="")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
