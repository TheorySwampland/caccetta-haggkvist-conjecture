"""Terminal full-row capacity check for five shortest-cycle profiles."""

from itertools import combinations
import hashlib
import json
from pathlib import Path
import time


Q = (3, 3, 3, 4, 4, 4, 4, 4)
EXPECTED = [
    ((2, 3, 3, 0, 0, 0, 1, 3), 60, 69, 17, 6),
    ((2, 3, 3, 0, 0, 1, 1, 2), 90, 54, 8, 1),
    ((2, 3, 3, 0, 1, 1, 1, 1), 15, 42, 8, 1),
    ((3, 3, 3, 0, 0, 0, 1, 2), 20, 69, 12, 6),
    ((3, 3, 3, 0, 0, 1, 1, 1), 10, 57, 12, 5),
]


def zero_rows(q, c):
    return (q * q + q + 1, q + 1, 1, 0)[c]


def forced_owners(q, c):
    return q * q - q - 1 if c == 2 else q * q + q - 2 if c == 3 else 0


def full_row_upper(q, c, r):
    d = q * q + q + 1
    generic = 0 if r < q * q else 1 if r < d - 1 else q + 1 if r == d - 1 else d
    return min(zero_rows(q, c), generic)


def boundary_lower(q_source, q_target, c_target):
    assert c_target in (2, 3)
    return q_source * q_source - q_target - 2 if c_target == 2 else q_source * q_source - 3


def count_capacity(visits, source, target):
    total = sum(zero_rows(q, c) for q, c in zip(Q, visits))
    lower = [forced_owners(q, c) for q, c in zip(Q, visits)]
    upper = [q * q + q + 1 - c for q, c in zip(Q, visits)]
    boundary = boundary_lower(Q[source], Q[target], visits[target])
    lower[source] = max(lower[source], boundary)
    states = {0: (0, ())}
    layers = [[0]]
    for q, c, lo, hi in zip(Q, visits, lower, upper):
        following = {}
        for used, (score, counts) in states.items():
            for r in range(lo, min(hi, total - used) + 1):
                candidate = (score + full_row_upper(q, c, r), counts + (r,))
                old = following.get(used + r)
                if old is None or candidate[0] > old[0] or (candidate[0] == old[0] and candidate[1] < old[1]):
                    following[used + r] = candidate
        states = following
        layers.append([states[s][0] if s in states else None for s in range(max(states, default=-1) + 1)])
    solution = states.get(total)
    value, counts = solution if solution is not None else (None, None)
    if counts is not None:
        assert sum(counts) == total
        assert all(a <= x <= b for a, x, b in zip(lower, counts, upper))
        assert sum(full_row_upper(q, c, r) for q, c, r in zip(Q, visits, counts)) == value
    return {"singleton_source_block": source, "multiple_target_block": target,
            "boundary_forced_avoiding_owners": boundary,
            "owner_count_lower_bounds": lower, "owner_count_upper_bounds": upper,
            "maximum_full_rows": value,
            "maximizing_count_allocation": list(counts) if counts is not None else None,
            "complete_dp_layers": layers}


def local_control(block):
    q = block["q"]
    d = q * q + q + 1
    points = set(range(d))
    lines = list(map(set, block["incidence_lines"]))
    rows = [points - line for line in lines]
    assert all(len(row) == q * q for row in rows)
    assert all(len(a | b) == d - 1 for a, b in combinations(rows, 2))
    assert all(sum(p not in row for row in rows) == q + 1 for p in points)
    triangle = next(set(t) for t in combinations(points, 3) if not any(set(t) <= line for line in lines))
    cycle_sets = [set(), {0}, {0, 1}, triangle]
    controls = []
    for c, cycle in enumerate(cycle_sets):
        outside = points - cycle
        for r in range(d - c + 1):
            allowed_rows = [row for row in rows if row.isdisjoint(cycle)]
            if r >= q * q and allowed_rows:
                chosen = set(allowed_rows[0])
                chosen.update(sorted(outside - chosen)[:r - len(chosen)])
            else:
                chosen = set(sorted(outside)[:r])
            assert len(chosen) == r
            actual = sum(row <= chosen for row in rows)
            assert actual == full_row_upper(q, c, r)
            controls.append({"cycle_count": c, "owner_count": r,
                             "full_rows": actual, "cycle_points": sorted(cycle),
                             "chosen_owner_points": sorted(chosen)})
    return {"q": q, "distinct_row_union_pairs": d * (d - 1) // 2,
            "local_capacity_controls": controls}


def report():
    root = Path(__file__).parent
    source = root / "port_return_structure.json"
    prior = json.loads(source.read_text())
    assert prior["verified"]
    assert prior["source_sha256"] == hashlib.sha256((root / "port_return_structure.py").read_bytes()).hexdigest()
    assert prior["note_sha256"] == hashlib.sha256((root / "port_return_structure.md").read_bytes()).hexdigest()
    surviving = [r for r in prior["complete_prior_symmetry_classes"] if r["strongest_pass"]]
    assert [(tuple(r["q3_visits"] + r["q4_visits"]), r["labeled_multiplicity"]) for r in surviving] == [
        (visits, multiplicity) for visits, multiplicity, _, _, _ in EXPECTED]
    records = []
    for visits, multiplicity, expected_z, expected_e, expected_capacity in EXPECTED:
        assert sum(visits) == 12
        z = sum(zero_rows(q, c) for q, c in zip(Q, visits))
        demand = sum((q - 1) ** 2 for q, c in zip(Q, visits) if c == 3)
        branches = [count_capacity(visits, j, k)
                    for j, c in enumerate(visits) if c == 1
                    for k, c_next in enumerate(visits) if c_next >= 2]
        assert branches
        capacities = [b["maximum_full_rows"] for b in branches if b["maximum_full_rows"] is not None]
        maximum = max(capacities, default=None)
        assert (z, demand, maximum) == (expected_z, expected_e, expected_capacity)
        assert maximum < demand
        records.append({"q3_visits": list(visits[:3]), "q4_visits": list(visits[3:]),
                        "labeled_multiplicity": multiplicity,
                        "cycle_avoiding_row_count": z,
                        "true_three_entry_owner_demand": demand,
                        "maximum_full_rows_over_all_boundaries": maximum,
                        "all_boundary_branches": branches,
                        "excluded": True})
    windows = []
    for g in (12, 13, 14):
        possible = 0
        tested = 0
        for entries in combinations(range(g), 3):
            allowed = set.intersection(*[{(a + step) % g for step in (1, 2, 3)} for a in entries])
            assert len(allowed) <= 1
            if allowed:
                head = next(iter(allowed))
                assert (head - 1) % g in entries
                assert set(entries) == {(head - step) % g for step in (1, 2, 3)}
                possible += 1
            tested += 1
        assert possible == g
        windows.append({"girth": g, "entry_triples_checked": tested,
                        "singleton_common_head_cases": possible})
    return {
        "verified": True,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "note_sha256": hashlib.sha256(Path(__file__).with_suffix(".md").read_bytes()).hexdigest(),
        "prior_result_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "prior_source_sha256": prior["source_sha256"], "prior_note_sha256": prior["note_sha256"],
        "incidence_projection_sha256": prior["incidence_projection_sha256"],
        "local_geometry_controls": [local_control(b) for b in prior["incidence_projection"]["local_block"]],
        "three_entry_return_controls": windows,
        "all_surviving_profile_classes": records,
        "profile_classes_excluded": len(records),
        "labeled_profiles_excluded": sum(r["labeled_multiplicity"] for r in records),
        "boundary_branches_checked": sum(len(r["all_boundary_branches"]) for r in records),
        "universal_girth_upper_bound": 11,
        "complete_projective_family_counterexample_excluded": True,
        "ownership_search_calls": 0, "solver_calls": 0,
        "scope": "Every complete bijective wiring of the fixed three order-13 and five order-21 projective-complement blocks; no claim on other families or the conjecture.",
    }


if __name__ == "__main__":
    started = time.monotonic()
    result = report()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": result["verified"], "profile_classes_excluded": result["profile_classes_excluded"],
                      "labeled_profiles_excluded": result["labeled_profiles_excluded"],
                      "boundary_branches_checked": result["boundary_branches_checked"],
                      "capacity_maxima": [r["maximum_full_rows_over_all_boundaries"] for r in result["all_surviving_profile_classes"]],
                      "seconds": round(time.monotonic() - started, 6)}, indent=2))
