"""Exact shortest-cycle return capacities; no solver or ownership search."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product
import hashlib
import json
from pathlib import Path
import time


Q = (3, 3, 3, 4, 4, 4, 4, 4)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def zero_entry(q, c):
    return (q * q + q + 1, q + 1, 1, 0)[c]


def eligible(q, c, h):
    if c == 0:
        return q * q + q + 1 if h == 0 else q + 1 if h == 1 else int(h <= q + 1)
    if c == 1:
        return q + 1 if h == 0 else int(h == 1)
    return int(c == 2 and h == 0)


def local_geometry(block):
    q = block["q"]
    d = q * q + q + 1
    points = set(range(d))
    lines = list(map(set, block["incidence_lines"]))
    assert len(lines) == d
    assert all(len(line) == q + 1 for line in lines)
    assert all(len(a & b) == 1 for a, b in combinations(lines, 2))
    assert all(sum(p in line for line in lines) == q + 1 for p in points)
    assert all(sum({p, r} <= line for line in lines) == 1 for p, r in combinations(points, 2))

    # At c=0 each proposed upper bound is attained separately; this is not
    # a simultaneous realization of any eight-block DP allocation.
    empty_cycle_controls = []
    for h in range(d + 1):
        chosen = set(sorted(lines[0])[:h]) if h <= q + 1 else set(range(h))
        if h == 0:
            chosen = set()
        assert len(chosen) == h
        count = sum(chosen <= line for line in lines)
        assert count == eligible(q, 0, h)
        empty_cycle_controls.append({"h": h, "eligible_rows": count, "heads": sorted(chosen)})

    single_controls = 0
    for p in points:
        for predecessor_line in lines:
            if p in predecessor_line:
                continue
            ordered = sorted(predecessor_line)
            for mask in range(1 << len(ordered)):
                chosen = {ordered[j] for j in range(len(ordered)) if mask >> j & 1}
                actual = sum(chosen | {p} <= line for line in lines)
                assert actual == eligible(q, 1, len(chosen))
                single_controls += 1

    pair_controls = 0
    positive_entry_candidates = 0
    for p, r in combinations(points, 2):
        cycle = {p, r}
        pair_line = next(line for line in lines if cycle <= line)
        assert sum(cycle.isdisjoint(line) for line in lines) == q * q - q
        first = [line for line in lines if r in line and p not in line]
        second = [line for line in lines if p in line and r not in line]
        for lp, lr in product(first, second):
            common = lp & lr
            assert len(common) == 1 and common.isdisjoint(pair_line)
            # With p immediately before r, an exceptional H owner lies on
            # lr, outside lp and outside the cycle, hence off pair_line.
            candidates = lr - lp - cycle
            assert len(candidates) == q - 1
            assert candidates.isdisjoint(pair_line)
            for chosen in [set(), common] + [s for u in candidates for s in [{u}, common | {u}]]:
                assert sum(cycle | chosen <= line for line in lines) == eligible(q, 2, len(chosen))
            pair_controls += 1
            positive_entry_candidates += len(candidates)

    triple_controls = 0
    for triple in combinations(points, 3):
        cycle = set(triple)
        if any(cycle <= line for line in lines):
            continue
        sides = [next(line for line in lines if cycle - {p} <= line and p not in line) for p in triple]
        assert not set.intersection(*sides)
        counts = Counter(sum(u not in side for side in sides) for u in points - cycle)
        assert counts == {2: 3 * (q - 1), 3: (q - 1) ** 2}
        for pair in combinations(range(3), 2):
            assert sum({j for j, side in enumerate(sides) if u not in side} == set(pair)
                       for u in points - cycle) == q - 1
        assert sum(len(cycle - line) >= 2 for line in lines) == d - 3
        assert all(line in sides for line in lines if len(cycle - line) == 1)
        triple_controls += 1

    return {
        "q": q,
        "empty_cycle_local_maximum_controls": empty_cycle_controls,
        "single_cycle_subset_controls": single_controls,
        "pair_predecessor_line_controls": pair_controls,
        "off_pair_line_positive_entry_candidates": positive_entry_candidates,
        "noncollinear_triangle_controls": triple_controls,
        "zero_entry_capacities": [zero_entry(q, c) for c in range(4)],
        "all_multiple_head_owner_capacities": [d, q + 1, 2, 0],
        "multiple_head_row_counts": [0, 0, q * q - q, d - 3],
        "eligible_row_table": [[eligible(q, c, h) for h in range((2 if c == 2 else zero_entry(q, c)) + 1)]
                               for c in range(4)],
    }


def window_controls():
    result = []
    for g in (12, 13, 14):
        pairs = triples = nonconsecutive = 0
        for a, b in combinations(range(g), 2):
            short_a = {(a + j) % g for j in (1, 2)}
            short_b = {(b + j) % g for j in (1, 2)}
            assert len(short_a & short_b) <= 1
            pairs += 1
            if (a - b) % g not in (1, g - 1):
                long_a = {(a + j) % g for j in (1, 2, 3)}
                long_b = {(b + j) % g for j in (1, 2, 3)}
                assert len(long_a & long_b) <= 1
                nonconsecutive += 1
        for starts in combinations(range(g), 3):
            windows = [{(a + j) % g for j in (1, 2, 3)} for a in starts]
            assert len(set.intersection(*windows)) <= 1
            adjacent = sum((a - b) % g in (1, g - 1) for a, b in combinations(starts, 2))
            assert adjacent <= 2
            triples += 1
        result.append({"girth": g, "two_entry_windows": pairs,
                       "three_entry_windows": triples,
                       "nonconsecutive_two_entry_windows": nonconsecutive})
    return result


@lru_cache(None)
def capacity(visits, include_doubled):
    target = sum(q * q + q - 2 if c == 3 else q * q - q if c == 2 and include_doubled else 0
                 for q, c in zip(Q, visits))
    dp = {0: (0, ())}
    layers = [[0]]
    for q, c in zip(Q, visits):
        cap = 2 if c == 2 and include_doubled else zero_entry(q, c)
        following = {}
        for count, (score, allocation) in dp.items():
            for h in range(min(cap, target - count) + 1):
                trial = (score + eligible(q, c, h), allocation + (h,))
                old = following.get(count + h)
                if old is None or trial[0] > old[0] or (trial[0] == old[0] and trial[1] < old[1]):
                    following[count + h] = trial
        dp = following
        layers.append([dp[s][0] if s in dp else None for s in range(max(dp) + 1)])
    optimum = dp.get(target)
    if optimum is not None:
        value, allocation = optimum
        assert sum(allocation) == target
        assert sum(eligible(q, c, h) for q, c, h in zip(Q, visits, allocation)) == value
    else:
        value, allocation = None, None
    return {"head_owner_count": target, "maximum_eligible_rows": value,
            "maximizing_count_allocation": list(allocation) if allocation is not None else None,
            "complete_dp_layers": layers}


def profile_record(visits, multiplicity):
    z = sum(zero_entry(q, c) for q, c in zip(Q, visits))
    e = sum((q - 1) ** 2 for q, c in zip(Q, visits) if c == 3)
    improved = sum(q * (q - 1) for q, c in zip(Q, visits) if c == 3)
    legacy = capacity(visits, False)
    all_heads = capacity(visits, True)
    m = all_heads["head_owner_count"]
    symmetric = 2 * max(0, m - z) <= visits.count(2)
    value = all_heads["maximum_eligible_rows"]
    strong_pass = value is not None and improved <= value and symmetric
    return {
        "girth": sum(visits), "q3_visits": list(visits[:3]), "q4_visits": list(visits[3:]),
        "labeled_multiplicity": multiplicity, "cycle_avoiding_rows": z,
        "triple_entry_demand": e, "nonconsecutive_pair_demand": improved,
        "doubled_block_count": visits.count(2), "symmetric_exception_pass": symmetric,
        "tripled_rows_only_dp": legacy, "all_multiple_head_rows_dp": all_heads,
        "tripled_rows_only_pass": legacy["maximum_eligible_rows"] is not None and e <= legacy["maximum_eligible_rows"],
        "all_multiple_head_triple_entry_pass": value is not None and e <= value,
        "all_multiple_head_and_symmetric_pass": value is not None and e <= value and symmetric,
        "strongest_pass": strong_pass,
    }


def report():
    root = Path(__file__).parent
    base = json.loads((root / "direction_alternative.json").read_text())
    bound = {"local_block": [{"q": b["q"], "incidence_lines": b["incidence_lines"]}
                             for b in base["local_block"]],
             "block_types": base["proposed_family"]["block_types"]}
    assert bound["block_types"] == list(Q)
    local = [local_geometry(b) for b in bound["local_block"]]
    all_counts = Counter()
    basic_counts = Counter()
    boundary_counts = Counter()
    classes = Counter()
    for visits in product(range(4), repeat=8):
        g = sum(visits)
        if g not in (12, 13, 14):
            continue
        all_counts[g] += 1
        z = sum(zero_entry(q, c) for q, c in zip(Q, visits))
        forced = sum(q * q - q - 1 if c == 2 else q * q + q - 2 if c == 3 else 0
                     for q, c in zip(Q, visits))
        if forced > z:
            continue
        basic_counts[g] += 1
        boundary = [q * q - 3 if c_next == 3 else q * q - q_next - 2
                    for q, c in zip(Q, visits) if c == 1
                    for q_next, c_next in zip(Q, visits) if c_next >= 2]
        if forced + (min(boundary) if boundary else 0) > z:
            continue
        boundary_counts[g] += 1
        classes[tuple(sorted(visits[:3]) + sorted(visits[3:]))] += 1
    records = [profile_record(visits, mult) for visits, mult in sorted(classes.items())]
    assert len(records) == 37
    gates = ["tripled_rows_only_pass", "all_multiple_head_triple_entry_pass",
             "all_multiple_head_and_symmetric_pass", "strongest_pass"]
    expected = {12: [1513, 363, 353, 195], 13: [100, 0, 0, 0], 14: [0, 0, 0, 0]}
    counts = []
    for g in (12, 13, 14):
        actual = [sum(r["labeled_multiplicity"] for r in records if r["girth"] == g and r[key]) for key in gates]
        assert actual == expected[g]
        counts.append({"girth": g, "all_profiles": all_counts[g], "basic_capacity_pass": basic_counts[g],
                       "single_boundary_pass": boundary_counts[g], **dict(zip(gates, actual)),
                       "strongest_symmetry_classes": sum(r["girth"] == g and r["strongest_pass"] for r in records)})
    assert [r["single_boundary_pass"] for r in counts] == [2143, 360, 50]
    return {
        "verified": True,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "note_sha256": hashlib.sha256(Path(__file__).with_suffix(".md").read_bytes()).hexdigest(),
        "incidence_projection_sha256": digest(bound),
        "incidence_projection": bound,
        "local_geometry_controls": local,
        "return_window_controls": window_controls(),
        "profile_counts": counts,
        "complete_prior_symmetry_classes": records,
        "universal_girth_upper_bound": 12,
        "remaining_counterexample_girth": 12,
        "remaining_labeled_profiles": 195,
        "remaining_symmetry_classes": 5,
        "ownership_search_calls": 0,
        "solver_calls": 0,
        "scope": "Necessary conditions for complete 144-owner bijective wiring; DP feasibility is not a geometric or graph realization.",
    }


if __name__ == "__main__":
    started = time.monotonic()
    result = report()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": result["verified"], "profile_counts": result["profile_counts"],
                      "seconds": round(time.monotonic() - started, 6)}, indent=2))
