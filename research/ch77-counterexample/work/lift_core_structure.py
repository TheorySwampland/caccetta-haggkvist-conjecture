"""Exhaustive local permutation audit for the five/six-sheet core obstruction."""

from __future__ import annotations

import argparse
import hashlib
from itertools import permutations
import json
from pathlib import Path
import platform
import time


def compose(p, q):
    """Apply q first and p second."""
    return tuple(p[q[i]] for i in range(len(p)))


def deranged(p):
    return all(i != value for i, value in enumerate(p))


def power(p, exponent):
    result = tuple(range(len(p)))
    for _ in range(exponent):
        result = compose(p, result)
    return result


def full_cycle(p):
    seen = set()
    current = 0
    while current not in seen:
        seen.add(current)
        current = p[current]
    return current == 0 and len(seen) == len(p)


def audit(q):
    assert q in (5, 6)
    choices = list(permutations(range(q)))
    power_survivors = choices
    power_counts = []
    for j in range(1, q // 2 + 1):
        power_survivors = [b for b in power_survivors if deranged(power(b, j))]
        power_counts.append({"return_repetitions": j, "walk_length": 3 * j,
                             "surviving_permutations": len(power_survivors)})
    assert set(power_survivors) == {b for b in choices if full_cycle(b)}
    pair_counts = [0] * 4
    final_count = 0
    pre_final_classes = {"b": 0, "b_squared": 0, "other": 0}
    per_b = []
    for b in power_survivors:
        powers = [power(b, k) for k in range(4)]
        candidates = choices
        local_counts = []
        for k, bk in enumerate(powers):
            candidates = [c for c in candidates if deranged(compose(bk, c))]
            local_counts.append(len(candidates))
            pair_counts[k] += len(candidates)
        if q == 5:
            assert candidates == [b]
        else:
            assert set(candidates) == {b, power(b, 2)}
        for c in candidates:
            if c == b:
                pre_final_classes["b"] += 1
            elif c == power(b, 2):
                pre_final_classes["b_squared"] += 1
            else:
                pre_final_classes["other"] += 1
        if q == 6:
            candidates = [c for c in candidates if deranged(power(c, 3))]
        assert candidates == [b]
        final_count += len(candidates)
        per_b.append({"b": list(b), "stage_counts": local_counts,
                      "final_c": [list(c) for c in candidates]})
    assert final_count == len(power_survivors)
    return {"sheets": q, "excluded_girth_lower_bound": 14,
            "original_route_required_girth": 14 if q == 5 else 16,
            "all_permutations": len(choices), "b_power_filter": power_counts,
            "b_full_cycles": len(power_survivors),
            "local_pairs_audited": len(power_survivors) * len(choices),
            "mixed_return_stage_counts": [
                {"k": k, "walk_length": 4 + 3 * k, "surviving_pairs": count}
                for k, count in enumerate(pair_counts)],
            "after_mixed_return_classification": pre_final_classes,
            "extra_filter": "c^3 has no fixed point (length 12)" if q == 6 else None,
            "final_surviving_pairs": final_count,
            "all_final_survivors_have_c_equal_b": True,
            "per_b": per_b}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = time.perf_counter()
    result = {"scope": "Complete local permutation audit, not enumeration of lift assignments",
              "python": platform.python_version(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "audit": [audit(q) for q in (5, 6)],
              "elapsed_seconds": time.perf_counter() - start}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"passed": True, "elapsed_seconds": result["elapsed_seconds"],
                      "audit": [{k: v for k, v in record.items() if k != "per_b"}
                                for record in result["audit"]]}, indent=2))


if __name__ == "__main__":
    main()
