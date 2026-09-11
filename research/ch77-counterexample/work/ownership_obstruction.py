"""Check coupled sink demands and a bounded near-transversal diagnostic.

No graph SAT search or ownership pilot is rerun. The small control is fully
enumerated; the 50-row near-transversal experiment has a fixed 3,000 starts.
The later pair/union gate is exhaustive and reuses a checked size-12 premise.
"""

from __future__ import annotations

from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, permutations
import argparse
import json
from pathlib import Path
import random


HERE = Path(__file__).resolve().parent


def directed_girth(graph: list[set[int]]) -> int:
    best = len(graph) + 1
    for source in range(len(graph)):
        distance = [-1] * len(graph)
        distance[source] = 0
        queue = deque([source])
        while queue:
            vertex = queue.popleft()
            if distance[vertex] + 1 >= best:
                continue
            for target in graph[vertex]:
                if target == source:
                    best = distance[vertex] + 1
                elif distance[target] < 0:
                    distance[target] = distance[vertex] + 1
                    queue.append(target)
    return best


def sink_peeling(rows: list[set[int]], vertices: set[int]) -> dict[int, int] | None:
    remaining = vertices.copy()
    unused = set(range(len(rows)))
    ownership = {}
    while remaining:
        avoider = next((row for row in sorted(unused) if not rows[row] & remaining), None)
        if avoider is None:
            return None
        vertex = min(remaining)
        ownership[vertex] = avoider
        unused.remove(avoider)
        remaining.remove(vertex)
    assert len(set(ownership.values())) == len(vertices)
    graph = [set() for _ in rows]
    for vertex, row in ownership.items():
        graph[vertex] = rows[row] & vertices
    assert directed_girth(graph) == len(rows) + 1
    return ownership


def toy_check() -> dict:
    rows = [{4}, {0, 2}, {0, 3}, {1, 2}, {1, 3}]
    transversals = []
    for size in range(1, 6):
        transversals = [list(candidate) for candidate in combinations(range(5), size)
                        if all(set(candidate) & row for row in rows)]
        if transversals:
            break
    assert size == 3
    histogram = Counter()
    for assignment in permutations(range(5)):
        graph = [rows[row] for row in assignment]
        if any(vertex in graph[vertex] for vertex in range(5)):
            continue
        histogram[directed_girth(graph)] += 1
    assert histogram and set(histogram) == {2}
    subsets = [{0, 1}, {2, 3}]
    avoided = [{row for row in range(5) if not rows[row] & subset}
               for subset in subsets]
    assert avoided == [{0}, {0}]
    assert len(set.union(*avoided)) < len(subsets)
    isolated = []
    for candidate in combinations(range(5), 2):
        ownership = sink_peeling(rows, set(candidate))
        assert ownership is not None
        isolated.append({"vertices": list(candidate), "ownership": ownership})
    return {
        "incidence_rows": [sorted(row) for row in rows],
        "target_girth": 3,
        "minimum_transversal_size": 3,
        "minimum_transversal": transversals,
        "loopless_ownership_girth_histogram": dict(histogram),
        "hall_vertex_sets": [sorted(subset) for subset in subsets],
        "hall_avoided_row_sets": [sorted(subset) for subset in avoided],
        "all_ten_isolated_two_vertex_subsets_admit_acyclic_ownership": isolated,
        "scope": "Strictness control for general incidence systems, not a full-rank LP claim.",
    }


def block_check(rows: list[set[int]]) -> dict:
    assert len(rows) == 50
    assert all(len(row) == (4 if index < 25 else 5) for index, row in enumerate(rows))
    weights = [1] * 25 + [2] * 25
    assert all(sum(weights[vertex] for vertex in row) == 7 for row in rows)
    assert all(sum(weights[row] for row in range(50) if vertex in rows[row]) == 7
               for vertex in range(50))
    assert all(len(row & set(range(25))) == 1 for row in rows[:25])
    assert all(sum(vertex in row for row in rows[:25]) == 1 for vertex in range(25))
    assert all(len(row & set(range(25, 50))) == 3 for row in rows[:25])
    assert all(sum(vertex in row for row in rows[:25]) == 3 for vertex in range(25, 50))

    # Nodes 0..24 are first-class rows; nodes25..49 are second-class columns.
    adjacency = [set() for _ in range(50)]
    for row in range(25):
        for vertex in rows[row] & set(range(25, 50)):
            adjacency[row].add(vertex)
            adjacency[vertex].add(row)
    components = []
    unseen = set(range(50))
    while unseen:
        reached = {min(unseen)}
        queue = deque(reached)
        while queue:
            for target in adjacency[queue.popleft()] - reached:
                reached.add(target)
                queue.append(target)
        unseen -= reached
        components.append(sorted(reached))
    assert len(components) == 1

    closure_maximum = {}
    for size in range(4):
        maximum = 0
        for removed in combinations(range(25), size):
            removed_set = set(removed)
            columns = [vertex for vertex in range(50)
                       if {row for row in range(25) if vertex in rows[row]}.issubset(removed_set)]
            maximum = max(maximum, len(columns))
            assert len(columns) <= 2 * size
            if size:
                assert len(columns) <= 2 * size - 1
        closure_maximum[str(size)] = maximum
    return {
        "block_12_connected": True,
        "block_12_component": components,
        "maximum_columns_confined_to_first_class_rows": closure_maximum,
        "removed_row_subsets_checked": sum(1 for size in range(4)
                                           for _ in combinations(range(25), size)),
        "disjoint_sink_hall_cannot_fail_for_target_girth_at_most": 11,
        "possible_minimal_hall_failure_at_girth_12": [
            "Two disjoint eleven-sets whose combined avoided-row set has size one.",
            "Three disjoint eleven-sets whose combined avoided-row set has size two.",
        ],
    }


def near_transversal_check(rows: list[set[int]]) -> dict:
    cover = [sum(1 << row for row in range(50) if vertex in rows[row]) for vertex in range(50)]
    rng = random.Random(2026091301)
    found = {}
    best, best_set, best_avoided = 0, [], []
    for trial in range(3000):
        forbidden_row = trial % 50
        allowed = [vertex for vertex in range(50) if vertex not in rows[forbidden_row]]
        target = ((1 << 50) - 1) ^ (1 << forbidden_row)
        chosen, covered = [], 0
        for _ in range(11):
            gains = {vertex: (cover[vertex] & ~covered).bit_count()
                     for vertex in allowed if vertex not in chosen}
            gain = max(gains.values())
            vertex = rng.choice([vertex for vertex in gains if gains[vertex] == gain])
            chosen.append(vertex)
            covered |= cover[vertex]
        for _ in range(8):
            moves, gain = [], covered.bit_count()
            for old in chosen:
                base = 0
                for vertex in chosen:
                    if vertex != old:
                        base |= cover[vertex]
                for new in allowed:
                    if new in chosen:
                        continue
                    value = (base | cover[new]).bit_count()
                    if value > gain:
                        gain, moves = value, [(old, new, base | cover[new])]
                    elif value == gain:
                        moves.append((old, new, base | cover[new]))
            if not moves:
                break
            old, new, covered = rng.choice(moves)
            chosen.remove(old)
            chosen.append(new)
            if covered == target:
                break
        if covered.bit_count() > best:
            best = covered.bit_count()
            best_set = sorted(chosen)
            best_avoided = [row for row in range(50) if not covered & (1 << row)]
        if covered == target:
            found.setdefault(forbidden_row, set()).add(tuple(sorted(chosen)))
    assert best == 47 and not found
    assert len(best_set) == 11 and len(set(best_set)) == 11
    assert best_avoided == [row for row in range(50) if not rows[row] & set(best_set)]
    return {
        "seed": 2026091301,
        "restarts": 3000,
        "maximum_exchange_rounds_per_restart": 8,
        "maximum_covered_rows_observed": best,
        "best_vertex_set": best_set,
        "best_avoided_rows": best_avoided,
        "one_avoided_row_witnesses_found": 0,
        "status": "No obstruction found; bounded heuristic, not an infeasibility certificate.",
    }


def disjoint_pair_check(rows: list[set[int]]) -> dict:
    """Exclude all possible three-eleven-set Hall witnesses, not ownerships."""
    immediate, remaining = [], []
    intersecting = 0
    minimum_residual_histogram = Counter()
    union_checks = 0
    for first, second in combinations(range(50), 2):
        if rows[first] & rows[second]:
            intersecting += 1
            continue
        allowed = set(range(50)) - (rows[first] | rows[second])
        residual = {row: rows[row] & allowed for row in range(50)
                    if row not in (first, second)}
        minimum, witness = min((len(vertices), row)
                               for row, vertices in residual.items())
        if minimum < 3:
            minimum_residual_histogram[minimum] += 1
            immediate.append({
                "pair": [first, second],
                "deficient_row": witness,
                "residual_vertices": sorted(residual[witness]),
                "minimum_residual_size": minimum,
            })
            continue
        triples = [row for row, vertices in residual.items() if len(vertices) == 3]
        forced = set().union(*(residual[row] for row in triples))
        record = {
            "pair": [first, second],
            "residual_three_rows": triples,
            "forced_vertices": sorted(forced),
            "forced_vertex_count": len(forced),
            "candidate_union_checks": [],
        }
        if len(forced) > 33:
            record["rejection"] = "More than 33 vertices are forced into the union."
        else:
            for added in combinations(sorted(allowed - forced), 33 - len(forced)):
                selected = forced | set(added)
                assert len(selected) == 33 and selected.issubset(allowed)
                witnesses = [row for row, vertices in residual.items()
                             if len(vertices & selected) < 3]
                assert witnesses, (first, second, sorted(selected))
                witness = witnesses[0]
                record["candidate_union_checks"].append({
                    "added_vertices": list(added),
                    "deficient_row": witness,
                    "selected_residual_vertices": sorted(residual[witness] & selected),
                })
                union_checks += 1
            record["rejection"] = "Every possible 33-vertex union leaves a deficient row."
        remaining.append(record)
    assert intersecting == 363
    assert len(immediate) == 844 and len(remaining) == 18
    assert dict(minimum_residual_histogram) == {2: 621, 1: 213, 0: 10}
    assert sum(record["forced_vertex_count"] > 33 for record in remaining) == 4
    assert union_checks == 2561
    return {
        "unordered_row_pairs_checked": 1225,
        "intersecting_pairs_excluded_by_transversal_premise": intersecting,
        "disjoint_pairs_checked": len(immediate) + len(remaining),
        "pairs_rejected_by_residual_size": len(immediate),
        "minimum_residual_size_histogram": dict(minimum_residual_histogram),
        "residual_size_witness": immediate,
        "pairs_passing_residual_size": len(remaining),
        "pairs_rejected_by_forced_union_size": 4,
        "pairs_rejected_by_all_candidate_unions": 14,
        "candidate_unions_checked": union_checks,
        "forced_union_witness": remaining,
        "unresolved_pairs": [],
        "disjoint_sink_hall_cannot_fail_for_target_girth_at_most": 12,
        "scope": "Conditional on the checked no-transversal-at-most-12 premise and the block argument, every finite collection of pairwise disjoint nonempty vertex sets of size below 12 satisfies the avoided-row Hall inequality. This does not establish ownership feasibility.",
    }


def report() -> dict:
    source = HERE / "direction_duality_result.json"
    rows = [set(row) for row in json.loads(source.read_text())["set_system"]]
    transversal = json.loads((HERE / "ownership_transversal50.json").read_text())
    assert transversal["status"] == "unsat_proof_checked"
    assert transversal["encoding"]["maximum_transversal_size"] == 11
    assert [set(row) for row in transversal["incidence_rows"]] == rows
    assert transversal["input_binding"]["sha256"] == sha256(source.read_bytes()).hexdigest()
    stronger = json.loads((HERE / "critical_transversal_seed.json").read_text())
    assert stronger["status"] == "unsat_proof_checked"
    assert stronger["unsat_independently_checked"] is True
    assert stronger["encoding"]["maximum_transversal_size"] == 12
    assert stronger["encoding"]["allowed_columns"] == list(range(50))
    assert [set(row) for row in stronger["incidence_rows"]] == rows
    assert stronger["input_binding"]["sha256"] == sha256(source.read_bytes()).hexdigest()
    assert stronger["proof_check"]["returncode"] == 0
    assert "s VERIFIED" in stronger["proof_check"]["stdout_tail"]
    for field, digest in [("cnf_file", "cnf_archive_sha256"),
                          ("proof_file", "proof_archive_sha256")]:
        assert sha256((HERE / stronger[field]).read_bytes()).hexdigest() == stronger[digest]
    return {
        "schema_version": 2,
        "source_sha256": {
            name: sha256((HERE / name).read_bytes()).hexdigest()
            for name in ["ownership_obstruction.md", "ownership_obstruction.py",
                         "direction_duality_result.json", "ownership_transversal50.json",
                         "critical_transversal_seed.json", stronger["cnf_file"],
                         stronger["proof_file"]]
        },
        "toy": toy_check(),
        "frozen_50_block": block_check(rows),
        "near_transversal_diagnostic": near_transversal_check(rows),
        "stronger_transversal_premise": {
            "report": "critical_transversal_seed.json",
            "maximum_transversal_size_excluded": 12,
            "status": stronger["status"],
            "scope": "Existing independently checked proof reused; no SAT or proof-checker rerun.",
        },
        "frozen_50_disjoint_pair_gate": disjoint_pair_check(rows),
        "scope": "New necessary sink-consistency condition and its limits; no new ownership exclusion.",
        "status": "all exact assertions passed",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = report()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "status": result["status"],
        "toy_girth_histogram": result["toy"]["loopless_ownership_girth_histogram"],
        "closure_maximum": result["frozen_50_block"]["maximum_columns_confined_to_first_class_rows"],
        "near_transversal_diagnostic": result["near_transversal_diagnostic"],
        "pair_gate": {key: value for key, value in result["frozen_50_disjoint_pair_gate"].items()
                      if key not in ("residual_size_witness", "forced_union_witness")},
    }, indent=2))
