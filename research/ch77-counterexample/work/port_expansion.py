"""Exact controls for simultaneous projective-port cycle bounds.

No target wiring search, solver call, or type-count feasibility search is made.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import argparse
import json
import time


HERE = Path(__file__).resolve().parent


def field_projection(data):
    return {
        "local_block": [{key: block[key] for key in
                         ["q", "dimension", "incidence_lines", "complement_rows"]}
                        for block in data["local_block"]],
        "block_types": data["proposed_family"]["block_types"],
        "block_offsets": data["proposed_family"]["block_offsets"],
        "balanced_type_flow_gate_control": data["proposed_family"]["balanced_type_flow_gate_control"],
    }


def geometry_check(block):
    q, n = block["q"], block["dimension"]
    lines = list(map(set, block["incidence_lines"]))
    rows = list(map(set, block["complement_rows"]))
    assert n == q * q + q + 1 and len(lines) == len(rows) == n
    assert len({tuple(sorted(line)) for line in lines}) == n
    assert all(len(line) == q + 1 for line in lines)
    assert all(rows[i] == set(range(n)) - lines[i] for i in range(n))
    assert all(len(a & b) == 1 for a, b in combinations(lines, 2))
    assert all(sum({a, b}.issubset(line) for line in lines) == 1
               for a, b in combinations(range(n), 2))
    counts = Counter()
    first_control = None
    for triple in combinations(range(n), 3):
        points = set(triple)
        if any(points.issubset(line) for line in lines):
            counts["collinear"] += 1
            continue
        counts["noncollinear"] += 1
        opposite_lines = []
        for head in triple:
            other = points - {head}
            choices = [i for i, line in enumerate(lines) if other.issubset(line)]
            assert len(choices) == 1
            row = choices[0]
            assert rows[row] & points == {head}
            opposite_lines.append(row)
        assert len(set(opposite_lines)) == 3
        if first_control is None:
            first_control = {"points": list(triple), "line_row_for_each_singleton_head": opposite_lines}
    assert counts == ({"collinear": 52, "noncollinear": 234} if q == 3
                      else {"collinear": 210, "noncollinear": 1120})
    return {"q": q, "line_pairs_checked": n * (n - 1) // 2,
            "triple_counts": dict(counts), "first_triangle_control": first_control}


def compose(a, b):
    return [sum(1 << v for v in range(3) if any(a[u] >> j & 1 and b[j] >> v & 1
                                              for j in range(3))) for u in range(3)]


def two_layer_check():
    # An omitted-row pair cannot contain two of the selected output points.
    omission = [pattern for pattern in product(range(8), repeat=3)
                if all((pattern[i] & pattern[j]).bit_count() <= 1
                       for i, j in combinations(range(3), 2))]
    assert len(omission) == 334
    allowed = [tuple(7 ^ row for row in pattern) for pattern in omission]
    histogram = Counter()
    for a, b in product(allowed, repeat=2):
        # Two transitions return to the first layer. Boolean powers detect
        # cycles of lengths2,4,6, independently of the sink-peeling proof.
        first = []
        for row in a:
            image = 0
            for j in range(3):
                if row >> j & 1:
                    image |= b[j]
            first.append(image)
        if any(first[i] >> i & 1 for i in range(3)):
            girth = 2
        else:
            second = compose(first, first)
            if any(second[i] >> i & 1 for i in range(3)):
                girth = 4
            else:
                third = compose(second, first)
                assert any(third[i] >> i & 1 for i in range(3))
                girth = 6
                assert all(row.bit_count() == 1 for row in a + b)
                assert all(sum(row >> i & 1 for row in a) == 1 for i in range(3))
                assert all(sum(row >> i & 1 for row in b) == 1 for i in range(3))
        histogram[girth] += 1
    assert sum(histogram.values()) == 111556 and histogram[6] == 12
    return {"abstract_local_patterns": len(omission), "ordered_pattern_pairs": 111556,
            "induced_girth_histogram": dict(histogram),
            "scope": "Complete two-layer control under pairwise omitted-row intersection at most one; not full target wiring enumeration."}


def four_point_check():
    records = []
    for bits in product((0, 1), repeat=4):
        sums = [sum(bits[i] for i in triple) for triple in combinations(range(4), 3)]
        assert sum(sums) == 3 * sum(bits)
        assert sums != [1] * 4
        records.append({"membership": list(bits), "four_triple_sums": sums})
    return records


def partial_cycle_control(projection, geometry_results, length):
    types, offsets = projection["block_types"], projection["block_offsets"]
    local = {block["q"]: block for block in projection["local_block"]}
    triangle = {result["q"]: result["first_triangle_control"] for result in geometry_results}
    owners = [offsets[i] + v for i in range(length) for v in triangle[types[i]]["points"]]
    ownership = {}
    induced = {}
    for layer in range(length):
        next_layer = (layer + 1) % length
        next_triangle = triangle[types[next_layer]]
        for position in range(3):
            next_position = (position + 1) % 3 if layer == length - 1 else position
            owner = offsets[layer] + triangle[types[layer]]["points"][position]
            local_row = next_triangle["line_row_for_each_singleton_head"][next_position]
            ownership[owner] = offsets[next_layer] + local_row
            neighborhood = {offsets[next_layer] + v for v in local[types[next_layer]]["complement_rows"][local_row]}
            expected = offsets[next_layer] + next_triangle["points"][next_position]
            assert neighborhood & set(owners) == {expected}
            induced[owner] = [expected]
    assert len(ownership) == len(set(ownership.values())) == 3 * length
    cycle = [offsets[layer] + triangle[types[layer]]["points"][position]
             for position in range(3) for layer in range(length)]
    assert len(cycle) == len(set(cycle)) == 3 * length
    assert all(induced[u] == [cycle[(i + 1) % len(cycle)]] for i, u in enumerate(cycle))
    return {"type_cycle": list(range(length)), "partial_ownership": ownership,
            "selected_owner_cycle": cycle, "partial_graph_girth": 3 * length,
            "scope": "All other owners remain unassigned sinks. An arbitrary complete extension may create shorter cycles."}


def report():
    started = time.perf_counter()
    source = HERE / "direction_alternative.json"
    projection = field_projection(json.loads(source.read_text()))
    geometry_results = [geometry_check(block) for block in projection["local_block"]]
    counts = projection["balanced_type_flow_gate_control"]
    sizes = [q * q + q + 1 for q in projection["block_types"]]
    assert [sum(row) for row in counts] == sizes
    assert [sum(row[j] for row in counts) for j in range(8)] == sizes
    assert counts[3][4] == counts[4][3] == 4
    controls = [partial_cycle_control(projection, geometry_results, length) for length in range(2, 6)]
    result = {
        "status": "all exact assertions passed",
        "source_sha256": {name: sha256((HERE / name).read_bytes()).hexdigest()
                          for name in ["port_expansion.md", "port_expansion.py"]},
        "input_binding": {"file": source.name, "field_projection": projection,
                          "field_projection_sha256": sha256(json.dumps(projection, sort_keys=True,
                                                                        separators=(",", ":")).encode()).hexdigest()},
        "geometry_checks": geometry_results,
        "two_layer_complete_control": two_layer_check(),
        "four_point_membership_checks": four_point_check(),
        "partial_three_sheet_cycle_controls": controls,
        "stored_count_control_exclusion": {
            "type_cycle": [3, 4], "flow_sizes": [4, 4],
            "every_realizing_wiring_has_girth_at_most": 4,
            "scope": "Excludes this stored type-count control, not every balanced count matrix or the full eight-block family."},
        "theorem_scope": "A simple type cycle with every flow at least3 forces girth at most3k. For k>=2, one flow at least4 improves the bound to2k. All row identities and owners remain present in the full wiring.",
        "target_solver_calls": 0, "target_wiring_search_calls": 0,
        "elapsed_seconds": time.perf_counter() - started,
    }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = report()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"],
                      "two_layer_complete_control": result["two_layer_complete_control"],
                      "stored_count_control_exclusion": result["stored_count_control_exclusion"],
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2))
