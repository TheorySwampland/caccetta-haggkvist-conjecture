"""Exact finite-state check of the greedy excess threshold lemma.

This checks every allowed extra-step sequence up to its first threshold crossing,
using states (length, excess), without enumerating labeled digraphs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import time


def check(n, maximum):
    threshold = n - 66
    last_length = threshold - maximum + 7
    assert 7 <= maximum <= n - 61 and last_length <= 11
    active = {(1, maximum - 6): 1}
    terminal = {}
    visited = 0
    while active:
        following = {}
        for (length, excess), multiplicity in sorted(active.items()):
            visited += 1
            assert length <= last_length
            if excess >= threshold:
                advance = 6 * length + excess
                assert advance <= n
                fixed_steps = (n - advance + 5) // 6
                assert length + fixed_steps <= 11
                terminal[length, excess] = terminal.get((length, excess), 0) + multiplicity
                continue
            for step in range(7, maximum + 1):
                key = (length + 1, excess + step - 6)
                following[key] = following.get(key, 0) + multiplicity
        active = following
    return {"n": n, "maximum": maximum, "threshold": threshold,
            "length_bound": last_length, "visited_states": visited,
            "terminating_words": sum(terminal.values()),
            "terminal_states": [[k, h, count] for (k, h), count in sorted(terminal.items())],
            "max_cycle_length": max(k + (n - 6 * k - h + 5) // 6 for k, h in terminal)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("work/step_extension_lift_result.json"))
    args = parser.parse_args()
    started = time.monotonic()
    cases = [check(n, m) for n, lower in ((77, 7), (78, 9)) for m in range(lower, n - 60)]
    # The excluded m=8 branch really exceeds the one-lap bound; record a precise
    # boundary trace instead of claiming this threshold lemma handles that case.
    boundary = [8] + [7] * 9 + [8]
    assert sum(boundary) == 79 and sum(s - 6 for s in boundary[:-1]) == 11
    assert sum(s - 6 for s in boundary) == 13
    result = {"status": "all_threshold_cases_pass", "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "cases": cases, "scope": "All integer step words beginning at maximum, stopped at first excess threshold crossing; not labeled graph enumeration.",
              "n78_max8_boundary_word": boundary,
              "n78_max8_scope": "Threshold lemma alone fails; use the separate reviewed seven/eight rigidity theorem.",
              "elapsed_seconds": time.monotonic() - started}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "cases": len(cases),
                      "visited_states": sum(c["visited_states"] for c in cases),
                      "terminal_states": sum(len(c["terminal_states"]) for c in cases),
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
