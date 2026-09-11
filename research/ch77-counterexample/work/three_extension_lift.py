"""Small arithmetic and last-step exception check for three-extra reduction.

The prefix bounds overapproximate graph traces; no labeled graph is enumerated.
"""

from __future__ import annotations

import argparse
import hashlib
from itertools import combinations
import json
from math import gcd
from pathlib import Path
import time


def exceptions(n, maximum):
    threshold = n - 44
    bound = 1 + (threshold - maximum + 6) // 3
    found = []
    for length in range(2, bound + 1):
        least = maximum + 7 * (length - 2)
        greatest = min(maximum * (length - 1), 4 * (length - 1) + threshold - 1)
        for prefix in range(least, greatest + 1):
            low = n - 4 * (11 - length) - prefix
            high = n - prefix
            for extras in combinations(range(5, maximum + 1), 3):
                if prefix + max(extras) - 4 * length < threshold:
                    continue
                if not any(low <= step <= high for step in extras):
                    found.append([length, prefix, list(extras)])
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("work/three_extension_lift_result.json"))
    args = parser.parse_args()
    started = time.monotonic()
    tables = {}
    for n in (77, 78):
        threshold = n - 44
        rows = []
        for maximum in range(7, n - 40):
            bound = 1 + (threshold - maximum + 6) // 3
            assert maximum - 4 <= threshold - 1
            excluded = bound <= 11 and 4 * bound + maximum <= 51
            rows.append([maximum, bound, 4 * bound + maximum, excluded])
        tables[str(n)] = rows
    survivors = {n: [row[0] for row in rows if not row[3]] for n, rows in tables.items()}
    assert survivors == {"77": [8, 9, 12], "78": [7, 8, 9, 10, 12, 13, 16]}
    exceptional = {"77_max12": exceptions(77, 12), "78_max16": exceptions(78, 16)}
    assert exceptional == {"77_max12": [[10, 68, [10, 11, 12]]],
                           "78_max16": [[9, 65, [14, 15, 16]]]}
    residues = sorted({(16 + 7 * j) % 13 for j in range(7)})
    assert set(residues) | {(-x) % 13 for x in residues} == set(range(1, 13))
    assert gcd(68, 77) == 1 and gcd(65, 78) == 13
    result = {"status": "all_checks_pass", "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "maximum_tables_columns": ["maximum", "length_bound", "4K+m", "excluded_by_three_choices"],
              "maximum_tables": tables, "survivors_before_translation": survivors,
              "exceptional_terminal_states": exceptional,
              "max16_forced_max7_residues_mod13": residues,
              "scope": "Arithmetic maximum bounds and all three-element last-step choices under overapproximated prefix bounds; not graph enumeration.",
              "elapsed_seconds": time.monotonic() - started}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "maximum_cases": sum(map(len, tables.values())),
                      "survivors_before_translation": survivors,
                      "exceptional_terminal_states": exceptional,
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
