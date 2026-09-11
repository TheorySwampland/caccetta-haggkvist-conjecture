"""Exact local restrictions for four extras beyond fixed cyclic steps 1,2,3.

No graph search is performed. The report stores every minimal incoming pair
and triple obstruction, and checks their formulas by direct domain masks.
"""

from __future__ import annotations

import argparse
from collections import deque
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def domain(n: int) -> tuple[int, ...]:
    assert n in (77, 78)
    return tuple(range(4, n - 30))


def allowed_after_incoming(n: int, incoming: int) -> int:
    """Bit t is set exactly when incoming+t avoids the two-edge return band."""
    assert incoming in domain(n)
    return sum(1 << step for step in domain(n)
               if not n - 27 <= incoming + step <= n)


def incoming_representative(steps: tuple[int, ...]) -> tuple[int, ...]:
    low = [step for step in steps if step <= 31]
    high = [step for step in steps if step >= 32]
    representatives = ([max(low)] if low else [])
    if high:
        representatives.extend((min(high), max(high)))
    return tuple(sorted(set(representatives)))


def obstruction_formula(n: int) -> tuple[list[tuple[int, ...]], list[tuple[int, ...]]]:
    upper = n - 31
    pairs = [
        (small, large)
        for small in range(upper - 31, 32)
        for large in range(upper - 3, upper + 1)
    ] + [
        (small, large)
        for small in range(32, 35)
        for large in range(small + upper - 34, upper + 1)
    ]
    triples = [
        (low, middle, high)
        for low in range(4, upper - 31)
        for high in range(upper - 3, upper + 1)
        for middle in range(high - upper + 35, low + high - upper + 32)
    ]
    assert len(pairs) == len(set(pairs))
    assert len(triples) == len(set(triples))
    return sorted(pairs), sorted(triples)


def two_extra_kernel(n: int, first: int, separation: int, second: int) -> bool:
    """Two extras, separated by fixed-step paths, force a cycle of length<=11."""
    residual = n - first - second
    gap = separation - first
    if not 0 <= gap <= residual <= 27:
        return False
    if residual <= 25:
        return True
    if residual == 26:
        return gap % 3 != 1
    return gap % 3 == 0


def check_order(n: int) -> dict:
    steps = domain(n)
    upper = n - 31
    full = sum(1 << step for step in steps)
    masks = {step: allowed_after_incoming(n, step) for step in steps}

    def remaining(incoming: tuple[int, ...]) -> int:
        mask = full
        for step in incoming:
            mask &= masks[step]
        return mask

    for incoming in steps:
        formula = {
            outgoing for outgoing in steps
            if outgoing <= n - 28 - incoming or outgoing >= n + 1 - incoming
        }
        assert masks[incoming] == sum(1 << outgoing for outgoing in formula)
        assert len(formula) == upper - incoming + max(0, incoming - 31)
        assert len(formula) >= 4

    pair_formula, triple_formula = obstruction_formula(n)
    pairs = {
        pair for pair in combinations(steps, 2)
        if remaining(pair).bit_count() < 4
    }
    triples = {
        triple for triple in combinations(steps, 3)
        if all(pair not in pairs for pair in combinations(triple, 2))
        and remaining(triple).bit_count() < 4
    }
    assert pairs == set(pair_formula)
    assert triples == set(triple_formula)
    assert (len(pairs), len(triples)) == ((74, 264) if n == 77 else (70, 312))

    # A configuration specifies the largest low incoming step and the least
    # and greatest high incoming steps. Checking its maximal containing set
    # against its representatives covers every subset with those extrema.
    configurations = 0
    low_choices = [None] + list(range(4, 32))
    high_choices = [None] + [
        (least, greatest)
        for least in range(32, upper + 1)
        for greatest in range(least, upper + 1)
    ]
    for low, high in product(low_choices, high_choices):
        maximal_set = tuple(
            (list(range(4, low + 1)) if low is not None else [])
            + (list(range(high[0], high[1] + 1)) if high is not None else [])
        )
        representatives = incoming_representative(maximal_set)
        assert len(representatives) <= 3
        assert remaining(maximal_set) == remaining(representatives)
        if remaining(maximal_set).bit_count() < 4:
            assert any(set(pattern).issubset(representatives)
                       for pattern in pair_formula + triple_formula)
        configurations += 1
    assert configurations == (3509 if n == 77 else 3973)

    # Independently obtain all backbone distances using unweighted BFS.
    distances = [-1] * n
    distances[0] = 0
    queue = deque([0])
    while queue:
        vertex = queue.popleft()
        for step in (1, 2, 3):
            target = (vertex + step) % n
            if distances[target] == -1:
                distances[target] = distances[vertex] + 1
                queue.append(target)
    kernel = []
    kernel_checks = 0
    for first, second, separation in product(steps, steps, range(n)):
        alpha = (separation - first) % n
        beta = (-separation - second) % n
        direct = 2 + distances[alpha] + distances[beta] <= 11
        claimed = two_extra_kernel(n, first, separation, second)
        assert direct == claimed
        if direct:
            kernel.append((first, separation, second))
        kernel_checks += 1
    kernel_set = set(kernel)
    assert all((second, (-separation) % n, first) in kernel_set
               for first, separation, second in kernel)
    kernel_bytes = json.dumps(sorted(kernel), separators=(",", ":")).encode()
    assert n * len(kernel) % 2 == 0

    return {
        "n": n,
        "extra_domain": [4, upper],
        "minimal_incoming_pairs": [list(pair) for pair in sorted(pairs)],
        "minimal_incoming_triples": [list(triple) for triple in sorted(triples)],
        "pair_count": len(pairs),
        "triple_count": len(triples),
        "translated_incoming_clause_count": n * (len(pairs) + len(triples)),
        "representative_configurations_checked": configurations,
        "two_extra_kernel_cases_checked": kernel_checks,
        "ordered_two_extra_kernel_size": len(kernel),
        "two_extra_kernel_sha256": sha256(kernel_bytes).hexdigest(),
        "translated_distinct_two_extra_clause_count": n * len(kernel) // 2,
    }


def check_relabel_control(n: int) -> dict:
    if n == 77:
        permutation = [(2 * vertex) % n for vertex in range(n)]
    else:
        permutation = [
            (4 * (vertex // 2) + vertex % 2) % n
            for vertex in range(n)
        ]
    assert sorted(permutation) == list(range(n))
    inverse = [0] * n
    for vertex, label in enumerate(permutation):
        inverse[label] = vertex
    extra_rows = []
    incoming = [set() for _ in range(n)]
    for vertex, label in enumerate(permutation):
        forward = {(inverse[(label + step) % n] - vertex) % n
                   for step in range(1, 8)}
        assert len(forward) == 7 and {1, 2, 3}.issubset(forward)
        extras = forward - {1, 2, 3}
        assert len(extras) == 4 and extras.issubset(domain(n))
        extra_rows.append(extras)
        for step in extras:
            incoming[(vertex + step) % n].add(step)
    for vertex in range(n):
        mask = sum(1 << step for step in domain(n))
        for step in incoming[vertex]:
            mask &= allowed_after_incoming(n, step)
        assert all(mask & (1 << step) for step in extra_rows[vertex])
    return {
        "n": n,
        "maximum_extra_step": max(max(row) for row in extra_rows),
        "distinct_extra_rows": [list(row) for row in sorted({tuple(sorted(row))
                                                            for row in extra_rows})],
        "local_incoming_test": "passed",
        "scope": "Relabeled standard circulant control; no girth assertion from this local test.",
    }


def report() -> dict:
    return {
        "schema_version": 1,
        "scope": "Complete one-row feasibility for consecutive-extra return restrictions; not full girth feasibility.",
        "source_sha256": {
            name: sha256((HERE / name).read_bytes()).hexdigest()
            for name in ["four_extension_structure.md", "four_extension_structure.py"]
        },
        "orders": [check_order(n) for n in (77, 78)],
        "relabel_controls": [check_relabel_control(n) for n in (77, 78)],
        "status": "all assertions passed",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write the full report to this file.")
    args = parser.parse_args()
    result = report()
    if args.output is not None:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "status": result["status"],
        "orders": [
            {key: value for key, value in order.items()
             if key not in {"minimal_incoming_pairs", "minimal_incoming_triples"}}
            for order in result["orders"]
        ],
        "relabel_controls": result["relabel_controls"],
    }, indent=2))
