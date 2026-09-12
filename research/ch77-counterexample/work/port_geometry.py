"""Exact controls for shortest-cycle geometry; no ownership or solver search."""

from collections import Counter
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import time


def audit():
    started = time.monotonic()
    root = Path(__file__).parent
    frozen = root / "direction_alternative.json"
    data = json.loads(frozen.read_text())
    local = []
    for block in data["local_block"]:
        q = block["q"]
        d = q * q + q + 1
        lines = list(map(set, block["incidence_lines"]))
        points = set(range(d))
        assert len(lines) == d and all(len(line) == q + 1 for line in lines)
        assert all(len(a & b) == 1 for a, b in combinations(lines, 2))
        pair_controls = 0
        for p, r in combinations(range(d), 2):
            first = [line for line in lines if r in line and p not in line]
            second = [line for line in lines if p in line and r not in line]
            assert len(first) == len(second) == q
            assert sum({p, r} <= line for line in lines) == 1
            for a, b in product(first, second):
                common_targets = points - (a | b)
                assert len(common_targets) == q * q - q
                assert common_targets.isdisjoint({p, r})
                pair_controls += 1
        triple_controls = 0
        for triple in combinations(range(d), 3):
            chosen = set(triple)
            if any(chosen <= line for line in lines):
                continue
            predecessor_lines = []
            for p in triple:
                choices = [line for line in lines if chosen - {p} <= line and p not in line]
                assert len(choices) == 1
                predecessor_lines.append(choices[0])
            assert len({tuple(sorted(line)) for line in predecessor_lines}) == 3
            assert all(sum(v not in line for line in predecessor_lines) >= 2 for v in points - chosen)
            assert all(not chosen <= line for line in lines)
            # Every row with exactly one selected target is already one of
            # the three incoming cycle rows.
            assert all(line in predecessor_lines for line in lines if len(chosen - line) == 1)
            triple_controls += 1
        local.append({
            "q": q,
            "pair_controls": pair_controls,
            "noncollinear_triple_controls": triple_controls,
            "cycle_avoiding_row_counts": [d, q + 1, 1, 0],
            "forced_cycle_avoiding_owner_bounds": [0, 0, q * q - q - 1, d - 3],
            "capacity_costs": [0, q * q, 2 * q * q - 1, 2 * d - 3],
        })
    q_list = [3] * 3 + [4] * 5
    all_profiles, basic_pass, strengthened_pass = Counter(), Counter(), Counter()
    minimum_cost = {}
    classes_at_fourteen = set()
    for visits in product(range(4), repeat=8):
        length = sum(visits)
        zero_rows = sum(q * q + q + 1 if c == 0 else q + 1 if c == 1 else 1 if c == 2 else 0
                        for q, c in zip(q_list, visits))
        forced = sum(q * q - q - 1 if c == 2 else q * q + q - 2 if c == 3 else 0
                     for q, c in zip(q_list, visits))
        cost = 144 - zero_rows + forced
        minimum_cost[length] = min(cost, minimum_cost.get(length, cost))
        if length < 12:
            continue
        all_profiles[length] += 1
        if forced <= zero_rows:
            basic_pass[length] += 1
        boundary_costs = [q * q - 3 if c_next == 3 else q * q - q_next - 2
                          for q, c in zip(q_list, visits) if c == 1
                          for q_next, c_next in zip(q_list, visits) if c_next >= 2]
        extra = max(0, min(boundary_costs)) if boundary_costs else 0
        if forced + extra <= zero_rows:
            strengthened_pass[length] += 1
            if length == 14:
                classes_at_fourteen.add((tuple(sorted(visits[:3])), tuple(sorted(visits[3:]))))
    assert minimum_cost[15] == 147
    assert not any(basic_pass[g] for g in range(15, 25))
    assert dict((g, basic_pass[g]) for g in range(12, 15)) == {12: 4186, 13: 1178, 14: 80}
    assert dict((g, strengthened_pass[g]) for g in range(12, 15)) == {12: 2143, 13: 360, 14: 50}
    assert classes_at_fourteen == {
        ((2, 3, 3), (0, 0, 0, 3, 3)),
        ((3, 3, 3), (0, 0, 0, 2, 3)),
    }
    return {
        "verified": True,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "frozen_incidence_sha256": hashlib.sha256(frozen.read_bytes()).hexdigest(),
        "local_controls": local,
        "profile_counts": [{"cycle_length": g, "all": all_profiles[g],
                            "basic_capacity_survivors": basic_pass[g],
                            "single_boundary_survivors": strengthened_pass[g]}
                           for g in range(12, 25)],
        "minimum_capacity_cost": [{"cycle_length": g, "minimum": minimum_cost[g]} for g in range(25)],
        "fourteen_visit_classes": [{"q3": list(a), "q4": list(b)} for a, b in sorted(classes_at_fourteen)],
        "universal_girth_upper_bound": 14,
        "remaining_target_girths": [12, 13, 14],
        "ownership_trials": 0,
        "solver_calls": 0,
        "scope": "Necessary shortest-cycle conditions for every complete wiring; surviving profiles are not graph witnesses.",
        "seconds": round(time.monotonic() - started, 6),
    }


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
