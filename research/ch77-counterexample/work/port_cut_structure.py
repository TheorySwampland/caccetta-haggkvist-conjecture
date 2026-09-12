"""Exact local controls for excluding the two shortest-cycle length14 forms."""

import argparse
from collections import Counter
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import time


def audit():
    started = time.monotonic()
    root = Path(__file__).parent
    inputs = {name: (root / name).read_bytes() for name in
              ("direction_alternative.json", "port_geometry.json")}
    data = json.loads(inputs["direction_alternative.json"])
    previous = json.loads(inputs["port_geometry.json"])
    window_controls = 0
    for g in range(4, 25):
        windows = [{(b - k) % g for k in (1, 2, 3)} for b in range(g)]
        for a, b in combinations(range(g), 2):
            assert len(windows[a] & windows[b]) <= 2
            window_controls += 1
    local = {}
    for block in data["local_block"]:
        q = block["q"]
        d = q * q + q + 1
        lines = list(map(set, block["incidence_lines"]))
        points = set(range(d))
        triple_count, pair_count = 0, 0
        for selected in combinations(range(d), 3):
            cycle = set(selected)
            if any(cycle <= line for line in lines):
                continue
            pred_lines = [next(line for line in lines if cycle - {v} <= line and v not in line)
                          for v in selected]
            entry = Counter(sum(v not in line for line in pred_lines) for v in points - cycle)
            assert entry == {2: 3 * (q - 1), 3: (q - 1) ** 2}
            unused_lines = [line for line in lines if line not in pred_lines]
            assert len(unused_lines) == d - 3
            assert all(len(cycle - line) >= 2 for line in unused_lines)
            triple_count += 1
        for a, b in combinations(range(d), 2):
            cycle_line = next(line for line in lines if {a, b} <= line)
            predecessors_a = [line for line in lines if b in line and a not in line]
            predecessors_b = [line for line in lines if a in line and b not in line]
            for first, second in product(predecessors_a, predecessors_b):
                zero_entry = first & second
                assert len(zero_entry) == 1
                assert zero_entry.isdisjoint(cycle_line)
                pair_count += 1
        local[q] = {"q": q, "noncollinear_triple_controls": triple_count,
                    "doubled_block_zero_entry_controls": pair_count,
                    "unused_tripled_rows": d - 3,
                    "three_entry_owners_per_tripled_block": (q - 1) ** 2}
    forms = []
    for form in previous["fourteen_visit_classes"]:
        visits = form["q3"] + form["q4"]
        orders = [3] * 3 + [4] * 5
        assert sum(visits) == 14
        assert visits.count(2) == 1 and visits.count(3) == 4
        assert sum(q * q + q + 1 for q, c in zip(orders, visits) if c == 0) == 63
        assert all(q == 4 for q, c in zip(orders, visits) if c == 0)
        unused = sum(q * q + q - 2 for q, c in zip(orders, visits) if c == 3)
        three_entry = sum((q - 1) ** 2 for q, c in zip(orders, visits) if c == 3)
        h_in_unvisited = unused - 1
        minimum_h_per_unvisited_block = h_in_unvisited - 42
        assert minimum_h_per_unvisited_block >= 2
        rows_per_unvisited_block = 0 if minimum_h_per_unvisited_block > 5 else 1
        eligible_rows = 3 * rows_per_unvisited_block + 1
        assert three_entry > eligible_rows
        forms.append({"q3": form["q3"], "q4": form["q4"],
                      "unused_tripled_row_owners": unused,
                      "outside_unvisited_owner_capacity": 1,
                      "minimum_H_in_unvisited": h_in_unvisited,
                      "minimum_H_in_each_unvisited_block": minimum_h_per_unvisited_block,
                      "three_entry_owners": three_entry,
                      "eligible_rows_per_unvisited_block_upper_bound": rows_per_unvisited_block,
                      "total_eligible_rows_upper_bound": eligible_rows,
                      "excluded": True})
    assert [(f["unused_tripled_row_owners"], f["three_entry_owners"],
             f["total_eligible_rows_upper_bound"]) for f in forms] == [(56, 26, 1), (48, 21, 4)]
    return {"verified": True,
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "input_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in inputs.items()},
            "length_three_window_pair_controls": window_controls,
            "local_geometry_controls": list(local.values()),
            "fourteen_forms": forms,
            "universal_family_girth_upper_bound": 13,
            "unexcluded_target_girths_by_this_note": [12, 13],
            "ownership_trials": 0, "solver_calls": 0,
            "scope": "Both previously exhaustive girth14 visit forms excluded; no g12/g13 exclusion claimed.",
            "seconds": round(time.monotonic() - started, 6)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    result = audit()
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": True, "forms_excluded": 2,
                      "universal_girth_upper_bound": 13, "seconds": result["seconds"]}, indent=2))
