"""Exact arithmetic checks for the three-extra-step bound proof.

This is a small state enumeration over numeric high-step words, not a graph
search or a certificate that the remaining graph families are empty.
"""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from math import gcd
from pathlib import Path


HERE = Path(__file__).resolve().parent


def iteration(n: int, bound: int) -> list[dict[str, int]]:
    rows = []
    while True:
        k = min(11, (49 - bound) // 4)
        assert 1 <= k <= 11
        assert 4 * k + bound <= 49
        after = min(bound, n - 38 - 3 * k)
        rows.append({"input": bound, "k": k, "output": after})
        if after == bound:
            return rows
        bound = after


def first_crossing(n: int, maximum: int) -> dict:
    """Enumerate all numeric step words until excess first reaches n-44."""
    threshold = n - 44
    assert 7 <= maximum <= n - 41
    frontier = Counter({maximum - 4: 1})
    overshoots: Counter[tuple[int, int, int, int]] = Counter()
    closing_words = 0
    visited_states = 1
    transitions = 0
    for length in range(2, 12):
        following: Counter[int] = Counter()
        for prior_excess, multiplicity in frontier.items():
            assert prior_excess < threshold
            prior_advance = 4 * (length - 1) + prior_excess
            for step in range(7, maximum + 1):
                transitions += 1
                excess = prior_excess + step - 4
                if excess < threshold:
                    following[excess] += multiplicity
                    continue
                advance = prior_advance + step
                assert advance >= n - 4 * (11 - length)
                if advance <= n:
                    closing_words += multiplicity
                else:
                    slack = prior_advance - maximum - 7 * (length - 2)
                    assert slack >= 0
                    overshoots[length, prior_advance, step, slack] += multiplicity
        frontier = following
        visited_states += len(frontier)
        if not frontier:
            break
    assert not frontier, "The selected maximum class must cross by eleven."
    return {
        "n": n,
        "maximum": maximum,
        "visited_states": visited_states,
        "transitions": transitions,
        "closing_numeric_words": closing_words,
        "overshooting_numeric_words": sum(overshoots.values()),
        "overshoot_states": [
            {
                "length": key[0],
                "prefix_advance": key[1],
                "crossing_step": key[2],
                "intermediate_excess_above_seven": key[3],
                "numeric_word_count": count,
            }
            for key, count in sorted(overshoots.items())
        ],
    }


def additive_orbit(n: int, step: int) -> set[int]:
    orbit = {0}
    current = step % n
    while current:
        assert current not in orbit
        orbit.add(current)
        current = (current + step) % n
    assert orbit == set(range(0, n, gcd(n, step)))
    return orbit


def check_propagation() -> list[dict]:
    rows = []
    # Direct propagation has an actual forced low row in the maximum coset.
    for n, maximum, step, low_offset in [
        (77, 18, 60, 18),
        (78, 22, 57, 36),
        (77, 14, 64, 14),
        (78, 18, 61, 18),
    ]:
        orbit = additive_orbit(n, step)
        assert low_offset % n in orbit
        rows.append({
            "n": n,
            "maximum": maximum,
            "propagation_step": step,
            "gcd": gcd(n, step),
            "forced_low_offset": low_offset,
            "contradiction": "The forced low row lies in the maximum orbit.",
        })

    # Bridge one of the forced h=7 rows using its additional step five or six.
    for n, maximum, sevens, bridge, target, prefix_length, low_offset, high_offset in [
        (77, 15, 6, 6, 63, 8, 15, 64),
        (78, 19, 5, 6, 60, 7, 19, 61),
        (78, 16, 6, 5, 63, 8, 30, None),
    ]:
        assert maximum + 7 * sevens + bridge == target
        assert 1 + sevens + 1 == prefix_length
        assert bridge in (5, 6)
        assert n - target == maximum - 1
        # Every putative nonmaximum value at the target produces a simple
        # positive-lift cycle after taking it and fixed steps of size at most4.
        cycle_lengths = []
        for value in range(7, maximum):
            remaining = n - target - value
            assert remaining >= 0
            completion = [4] * (remaining // 4)
            if remaining % 4:
                completion.append(remaining % 4)
            word = [maximum] + [7] * sevens + [bridge, value] + completion
            assert sum(word) == n
            assert len(word) <= 11
            position = 0
            residues = {0}
            for increment in word[:-1]:
                assert increment > 0
                position += increment
                assert 0 < position < n
                assert position % n not in residues
                residues.add(position % n)
            cycle_lengths.append(len(word))
        orbit = additive_orbit(n, target)
        if high_offset is None:
            assert low_offset in orbit
            contradiction = "The forced low row lies in the maximum orbit."
        else:
            shifted_orbit = {(value + high_offset) % n for value in orbit}
            assert low_offset in shifted_orbit
            contradiction = "A forced low row lies in the forced high shifted orbit."
        rows.append({
            "n": n,
            "maximum": maximum,
            "propagation_step": target,
            "gcd": gcd(n, target),
            "bridge_step": bridge,
            "bridge_prefix_length": prefix_length,
            "tested_nonmaximum_target_values": list(range(7, maximum)),
            "resulting_cycle_lengths": cycle_lengths,
            "forced_low_offset": low_offset,
            "forced_high_offset": high_offset,
            "contradiction": contradiction,
        })
    return rows


def report() -> dict:
    uniform = {str(n): iteration(n, n - 41) for n in (77, 78)}
    assert [row["output"] for row in uniform["77"]] == [30, 27, 24, 21, 18, 18]
    assert [row["output"] for row in uniform["78"]] == [31, 28, 25, 22, 22]

    expected = {
        (77, 18): {(8, 60, 18, 0)},
        (77, 15): {(9, 64, 14, 0), (9, 64, 15, 0)},
        (77, 14): {(9, 64, 14, 1)},
        (78, 22): {(7, 57, 22, 0)},
        (78, 19): {(8, 61, 18, 0), (8, 61, 19, 0)},
        (78, 18): {(8, 61, 18, 1)},
        (78, 16): {(9, 65, 14, 0), (9, 65, 15, 0), (9, 65, 16, 0)},
    }
    cases = []
    for (n, maximum), required_states in expected.items():
        case = first_crossing(n, maximum)
        actual_states = {
            (row["length"], row["prefix_advance"], row["crossing_step"],
             row["intermediate_excess_above_seven"])
            for row in case["overshoot_states"]
        }
        assert actual_states == required_states
        bound = 1 + (n - 40 - maximum + 2) // 3
        assert 4 * (bound - 1) + maximum <= 49
        assert all(state[0] == bound for state in actual_states)
        cases.append(case)

    later_iterations = [
        {"n": n, **iteration(n, maximum)[0]}
        for n, maximum in [(77, 17), (77, 13), (78, 21), (78, 17)]
    ]
    assert [row["output"] for row in later_iterations] == [15, 12, 19, 16]
    propagation = check_propagation()
    return {
        "schema_version": 1,
        "scope": "Arithmetic validation of a necessary domain bound; no graph search.",
        "source_sha256": {
            name: sha256((HERE / name).read_bytes()).hexdigest()
            for name in [
                "three_extension_structure.md",
                "three_extension_structure_maximum.md",
                "three_extension_structure_maximum.py",
            ]
        },
        "uniform_iterations": uniform,
        "maximum_cases": cases,
        "later_iterations": later_iterations,
        "propagation_checks": propagation,
        "total_first_crossing_states": sum(row["visited_states"] for row in cases),
        "total_numeric_transitions": sum(row["transitions"] for row in cases),
        "total_bridged_nonmaximum_values": sum(
            len(row.get("tested_nonmaximum_target_values", [])) for row in propagation
        ),
        "final_bounds": {"77": 12, "78": 15},
        "status": "all arithmetic assertions passed",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write the full exact report to this path.")
    args = parser.parse_args()
    result = report()
    if args.output is not None:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
