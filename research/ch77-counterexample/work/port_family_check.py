"""Independent finite coverage check for the complete projective port exclusion.

Enumerates sorted visit profiles with exact multinomial multiplicities, and
uses recursive capacity optimization rather than the contributors' forward
dynamic programs. No ownership assignment or solver is used.
"""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, combinations_with_replacement
from math import factorial
from pathlib import Path
import json
import time


HERE = Path(__file__).resolve().parent
ORDERS = (3, 3, 3, 4, 4, 4, 4, 4)


def multiplicity(values):
    result = factorial(len(values))
    for count in Counter(values).values():
        result //= factorial(count)
    return result


def parameters(visits):
    sizes = tuple(q * q + q + 1 for q in ORDERS)
    zero = tuple((d, q + 1, 1, 0)[c] for q, d, c in zip(ORDERS, sizes, visits))
    lower = tuple((0, 0, q * q - q - 1, d - 3)[c]
                  for q, d, c in zip(ORDERS, sizes, visits))
    heads = sum((0, 0, q * q - q, d - 3)[c]
                for q, d, c in zip(ORDERS, sizes, visits))
    triples = sum((q - 1) ** 2 for q, c in zip(ORDERS, visits) if c == 3)
    enhanced = sum(q * (q - 1) for q, c in zip(ORDERS, visits) if c == 3)
    return sizes, zero, lower, heads, triples, enhanced


def boundary_choices(visits):
    return [(i, j, ORDERS[i] ** 2 - (3 if visits[j] == 3 else ORDERS[j] + 2))
            for i in range(8) if visits[i] == 1
            for j in range(8) if visits[j] >= 2]


def maximum_capacity(total, options):
    """Independent suffix recursion; impossible totals have value -1."""
    @cache
    def optimum(index, remaining):
        if index == len(options):
            return 0 if remaining == 0 else -1
        best = -1
        for amount, contribution in options[index]:
            if amount <= remaining:
                rest = optimum(index + 1, remaining - amount)
                if rest >= 0:
                    best = max(best, contribution + rest)
        return best

    return optimum(0, total)


def multihead_capacity(visits):
    sizes, zero, lower, heads, triples, enhanced = parameters(visits)
    options = []
    for q, d, c in zip(ORDERS, sizes, visits):
        cap = (d, q + 1, 2, 0)[c]
        table = []
        for h in range(cap + 1):
            if c == 0:
                value = d if h == 0 else q + 1 if h == 1 else int(h <= q + 1)
            elif c == 1:
                value = q + 1 if h == 0 else int(h == 1)
            else:
                value = int(c == 2 and h == 0)
            table.append((h, value))
        options.append(tuple(table))
    return maximum_capacity(heads, tuple(options))


def terminal_capacity(visits):
    sizes, zero, lower, heads, triples, enhanced = parameters(visits)
    branches = []
    for single, following, demand in boundary_choices(visits):
        options = []
        for i, (q, d, c) in enumerate(zip(ORDERS, sizes, visits)):
            least = max(lower[i], demand if i == single else 0)
            table = []
            for r in range(least, d - c + 1):
                image_cap = 0 if r < q * q else 1 if r < d - 1 else q + 1 if r == d - 1 else d
                table.append((r, min(zero[i], image_cap)))
            options.append(tuple(table))
        branches.append({"single_type": single, "next_type": following,
                         "forced_single_avoiding_owners": demand,
                         "eligible_row_upper_bound": maximum_capacity(sum(zero), tuple(options))})
    assert branches, "The five final profiles all have a single-to-multiple boundary"
    return max(b["eligible_row_upper_bound"] for b in branches), branches


def check_local_geometry(data):
    records = []
    for block in data["local_block"]:
        q = block["q"]
        d = q * q + q + 1
        universe = (1 << d) - 1
        lines = [sum(1 << v for v in line) for line in block["incidence_lines"]]
        assert len(lines) == len(set(lines)) == d
        assert all(line.bit_count() == q + 1 for line in lines)
        assert all((a & b).bit_count() == 1 for a, b in combinations(lines, 2))
        pairs = triangles = 0
        for p, r in combinations(range(d), 2):
            pair = (1 << p) | (1 << r)
            containing = [line for line in lines if line & pair == pair]
            assert len(containing) == 1
            assert sum(line & pair == 0 for line in lines) == q * q - q
            pairs += 1
        for triple in combinations(range(d), 3):
            mask = sum(1 << v for v in triple)
            if any(line & mask == mask for line in lines):
                continue
            sides = [line for line in lines if (mask & ~line).bit_count() == 1]
            assert len(sides) == 3
            assert sides[0] & sides[1] & sides[2] == 0
            assert (universe & ~(sides[0] | sides[1] | sides[2])).bit_count() == (q - 1) ** 2
            assert sum((mask & ~line).bit_count() >= 2 for line in lines) == d - 3
            triangles += 1
        records.append({"field_order": q, "point_pairs": pairs, "noncollinear_triples": triangles})
    return records


def run():
    start = time.monotonic()
    data = json.loads((HERE / "direction_alternative.json").read_text())
    assert data["proposed_family"]["block_types"] == list(ORDERS)
    local = check_local_geometry(data)
    stage = {name: Counter() for name in ("all", "basic", "boundary", "symmetric", "head_capacity", "terminal")}
    total_profiles = 0
    prior_records = []
    final_records = []
    for small in combinations_with_replacement(range(4), 3):
        for large in combinations_with_replacement(range(4), 5):
            visits = small + large
            mult = multiplicity(small) * multiplicity(large)
            total_profiles += mult
            g = sum(visits)
            sizes, zero, lower, heads, triples, enhanced = parameters(visits)
            # The preceding analytic argument covers all g>=15. Recheck its
            # entire finite cost range independently as well.
            if g >= 15:
                assert sum(lower) > sum(zero)
            if not 12 <= g <= 14:
                continue
            stage["all"][g] += mult
            if sum(lower) > sum(zero):
                continue
            stage["basic"][g] += mult
            boundary = boundary_choices(visits)
            extra = min((value for _, _, value in boundary), default=0)
            if sum(lower) + extra > sum(zero):
                continue
            stage["boundary"][g] += mult
            capacity = multihead_capacity(visits)
            symmetric = 2 * max(0, heads - sum(zero)) <= visits.count(2)
            prior_records.append({"visits": list(visits), "multiplicity": mult,
                                  "all_multihead_capacity": capacity,
                                  "enhanced_avoiding_demand": enhanced,
                                  "symmetric_exception_pass": symmetric})
            if symmetric:
                stage["symmetric"][g] += mult
            if not symmetric or capacity < enhanced:
                continue
            stage["head_capacity"][g] += mult
            assert g == 12
            maximum, branches = terminal_capacity(visits)
            final_records.append({"visits": list(visits), "multiplicity": mult,
                                  "cycle_avoiding_row_total": sum(zero),
                                  "triple_entry_demand": triples,
                                  "maximum_full_neighborhood_row_capacity": maximum,
                                  "all_boundary_cases": branches})
            if maximum >= triples:
                stage["terminal"][g] += mult
    assert total_profiles == 4 ** 8
    assert len(prior_records) == 37 and len(final_records) == 5
    expected = {"all": [8092, 7728, 6728], "basic": [4186, 1178, 80],
                "boundary": [2143, 360, 50], "symmetric": [2043, 360, 50],
                "head_capacity": [195, 0, 0], "terminal": [0, 0, 0]}
    assert {key: [value[g] for g in (12, 13, 14)] for key, value in stage.items()} == expected
    assert [r["triple_entry_demand"] for r in final_records] == [17, 8, 8, 12, 12]
    assert [r["maximum_full_neighborhood_row_capacity"] for r in final_records] == [6, 1, 1, 6, 5]
    assert all(r["maximum_full_neighborhood_row_capacity"] < r["triple_entry_demand"] for r in final_records)
    return {"verified": True,
            "source_sha256": {name: sha256((HERE / name).read_bytes()).hexdigest()
                              for name in ("port_family_check.py", "direction_alternative.json")},
            "local_geometry": local, "labeled_visit_vectors_covered": total_profiles,
            "stage_counts_by_girth_12_13_14": expected,
            "all_prior_classes": prior_records, "terminal_classes": final_records,
            "universal_girth_upper_bound": 11,
            "fixed_projective_family_counterexample_target_excluded": True,
            "unrestricted_CH_excluded": False,
            "solver_calls": 0, "ownership_assignments_enumerated": 0,
            "scope": "Complete row-bijective ownership of the exact three q3 and five q4 complement blocks. No claim for changed blocks or arbitrary support deletion.",
            "seconds": round(time.monotonic() - start, 6)}


if __name__ == "__main__":
    result = run()
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("verified", "stage_counts_by_girth_12_13_14", "universal_girth_upper_bound", "seconds")}, indent=2))
