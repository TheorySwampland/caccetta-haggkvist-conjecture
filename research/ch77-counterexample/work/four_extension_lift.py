"""Bounded arithmetic audit of one/two-extra-arc obstructions and winding.

No graph search: exhaustive relative arc-pair arithmetic and two explicit controls.
"""

from __future__ import annotations

import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import time


def fixed_distances(n):
    distance = [-1] * n
    distance[0] = 0
    queue = deque([0])
    while queue:
        u = queue.popleft()
        for step in (1, 2, 3):
            v = (u + step) % n
            if distance[v] < 0:
                distance[v] = distance[u] + 1
                queue.append(v)
    return distance


def classified(n, d, s, t):
    if not s <= d <= n - t:
        return False
    remainder = n - s - t
    gap = d - s
    if remainder > 27:
        return False
    if remainder == 27:
        return gap % 3 == 0
    if remainder == 26:
        return gap % 3 != 1
    return True


def control(n):
    permutation = [(2 * u) % n for u in range(n)] if n == 77 else [
        (4 * (u // 2) + (u % 2)) % n for u in range(n)]
    assert len(set(permutation)) == n
    inverse = {v: u for u, v in enumerate(permutation)}
    adjacency = [sorted(inverse[(permutation[u] + j) % n] for j in range(1, 8)) for u in range(n)]
    extras = [[(v - u) % n for v in row if (v - u) % n > 3] for u, row in enumerate(adjacency)]
    assert all(len(row) == 4 for row in extras)
    edges = [sum(1 << v for v in row) for row in adjacency]
    reach = list(edges)
    girth = None
    for length in range(1, n + 1):
        if any(row & (1 << u) for u, row in enumerate(reach)):
            girth = length
            break
        following = []
        for mask in reach:
            out = 0
            while mask:
                bit = mask & -mask
                out |= edges[bit.bit_length() - 1]
                mask -= bit
            following.append(out)
        reach = following
    assert girth == (11 if n == 77 else 12)
    return adjacency, extras, girth


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("work/four_extension_lift_result.json"))
    args = parser.parse_args()
    started = time.monotonic()
    records = []
    for n in (77, 78):
        maximum = n - 31
        domain = range(4, maximum + 1)
        distance = fixed_distances(n)
        assert all(distance[d] == (d + 2) // 3 for d in range(n))
        forbidden = set()
        for d in range(n):
            for s in domain:
                for t in domain:
                    # Independent closed walk using the two arcs plus shortest
                    # fixed-step returns between their endpoints and tails.
                    by_distance = 2 + distance[(d - s) % n] + distance[(-d - t) % n] <= 11
                    by_classification = classified(n, d, s, t)
                    assert by_distance == by_classification
                    if by_classification:
                        forbidden.add((d, s, t))
        assert all(((n - d) % n, t, s) in forbidden for d, s, t in forbidden)
        adjacency, extras, girth = control(n)
        # Check all actual pairs directly, rather than relying on their residue
        # pattern or isomorphism assertion.
        violations = 0
        for u in range(n):
            for v in range(n):
                for s in extras[u]:
                    for t in extras[v]:
                        violations += ((v - u) % n, s, t) in forbidden
        assert violations == 0
        threshold = n - 33
        excluded_maxima = []
        for m in range(7, maximum + 1):
            bound = 1 + (threshold - m + 6) // 4
            if bound <= 11 and 3 * bound + m <= 40:
                excluded_maxima.append(m)
        assert excluded_maxima == ([7] if n == 77 else [])
        records.append({"n": n, "extra_domain": [4, maximum],
                        "relative_pair_tests": n * len(domain) ** 2,
                        "forbidden_ordered_relative_pairs": len(forbidden),
                        "distinct_translated_binary_clauses": n * len(forbidden) // 2,
                        "first_crossing_excluded_maxima": excluded_maxima,
                        "winding_upper_bound_by_extra_count": [(33 + j * (maximum - 3)) // n for j in range(12)],
                        "control_extra_patterns": sorted({tuple(sorted(row)) for row in extras}),
                        "control_girth": girth, "control_pair_violations": violations,
                        "control_adjacency_sha256": hashlib.sha256(json.dumps(adjacency, separators=(",", ":")).encode()).hexdigest()})
    witness = [(42 * j) % 77 for j in range(11)]
    adjacency, _, _ = control(77)
    assert len(set(witness)) == 11
    assert all(witness[(i + 1) % 11] in adjacency[u] for i, u in enumerate(witness))
    assert 11 * 42 == 6 * 77
    result = {"status": "all_checks_pass", "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "records": records, "n77_six_winding_eleven_cycle": witness,
              "scope": "Exact one/two-extra-arc local obstruction; passing these constraints does not certify girth at least12.",
              "elapsed_seconds": time.monotonic() - started}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
