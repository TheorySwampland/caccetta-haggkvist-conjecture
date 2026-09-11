"""Exact finite controls for partial-ownership path and matching pruning.

Uses only the standard library. No target graph search or SAT solver is run.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def graph_of(rows: list[set[int]], ownership: dict[int, int]) -> list[set[int]]:
    assert len(set(ownership.values())) == len(ownership)
    assert set(ownership).issubset(range(len(rows)))
    assert set(ownership.values()).issubset(range(len(rows)))
    return [rows[ownership[u]].copy() if u in ownership else set()
            for u in range(len(rows))]


def girth_oracle(graph: list[set[int]]) -> int | None:
    """Enumerate simple cycles directly, with the minimum vertex first."""
    for length in range(1, len(graph) + 1):
        for vertices in combinations(range(len(graph)), length):
            for tail in permutations(vertices[1:]):
                cycle = (vertices[0],) + tail
                if all(cycle[(i + 1) % length] in graph[cycle[i]]
                       for i in range(length)):
                    return length
    return None


def safe_graph(graph: list[set[int]], target_girth: int) -> bool:
    girth = girth_oracle(graph)
    return girth is None or girth >= target_girth


def return_paths(graph: list[set[int]], target: int, horizon: int) -> dict[int, list[int]]:
    incoming = [set() for _ in graph]
    for source, row in enumerate(graph):
        for vertex in row:
            incoming[vertex].add(source)
    paths = {target: [target]}
    queue = deque([target])
    while queue:
        vertex = queue.popleft()
        if len(paths[vertex]) - 1 == horizon:
            continue
        for source in sorted(incoming[vertex]):
            if source not in paths:
                paths[source] = [source] + paths[vertex]
                queue.append(source)
    return paths


def safe_domains(rows: list[set[int]], ownership: dict[int, int], target_girth: int) -> tuple[dict, dict]:
    assert target_girth >= 2
    graph = graph_of(rows, ownership)
    unused = sorted(set(range(len(rows))) - set(ownership.values()))
    domains, excluded = {}, {}
    for owner in sorted(set(range(len(rows))) - set(ownership)):
        paths = return_paths(graph, owner, target_girth - 2)
        domains[owner] = []
        for row in unused:
            starts = rows[row] & paths.keys()
            if starts:
                excluded[owner, row] = paths[min(starts)]
            else:
                domains[owner].append(row)
    return domains, excluded


def matching_or_hall(domains: dict[int, list[int]]) -> dict:
    right_matching = {}

    def augment(owner: int, visited: set[int]) -> bool:
        for row in domains[owner]:
            if row in visited:
                continue
            visited.add(row)
            if row not in right_matching or augment(right_matching[row], visited):
                right_matching[row] = owner
                return True
        return False

    for owner in sorted(domains):
        augment(owner, set())
    left_matching = {owner: row for row, owner in right_matching.items()}
    assert len(left_matching) == len(right_matching)
    if len(left_matching) == len(domains):
        return {"matching": left_matching, "hall": None}
    reached_left = set(domains) - set(left_matching)
    reached_right = set()
    queue = deque(sorted(reached_left))
    while queue:
        owner = queue.popleft()
        for row in domains[owner]:
            reached_right.add(row)
            assert row in right_matching  # Otherwise an augmenting path exists.
            matched_owner = right_matching[row]
            if matched_owner not in reached_left:
                reached_left.add(matched_owner)
                queue.append(matched_owner)
    assert reached_right == set().union(*(set(domains[u]) for u in reached_left))
    assert len(reached_right) < len(reached_left)
    return {"matching": left_matching,
            "hall": {"owners": sorted(reached_left), "rows": sorted(reached_right)}}


def hall_certificate(rows: list[set[int]], ownership: dict[int, int], target_girth: int,
                     owners: list[int], allowed_superset: list[int], excluded: dict) -> dict:
    unused = set(range(len(rows))) - set(ownership.values())
    certificate = {
        "owners": owners,
        "safe_row_superset": allowed_superset,
        "forbidden_pair_return_paths": [
            {"owner": owner, "row": row, "path": excluded[owner, row]}
            for owner in owners for row in sorted(unused - set(allowed_superset))
        ],
    }
    check_hall_certificate(rows, ownership, target_girth, certificate)
    return certificate


def check_hall_certificate(rows: list[set[int]], ownership: dict[int, int], target_girth: int,
                           certificate: dict) -> None:
    graph = graph_of(rows, ownership)
    unowned = set(range(len(rows))) - set(ownership)
    unused = set(range(len(rows))) - set(ownership.values())
    owners = certificate["owners"]
    allowed = certificate["safe_row_superset"]
    assert len(set(owners)) == len(owners) and set(owners).issubset(unowned)
    assert len(set(allowed)) == len(allowed) and set(allowed).issubset(unused)
    assert len(allowed) < len(owners)
    expected = {(u, row) for u in owners for row in unused - set(allowed)}
    witnessed = set()
    for record in certificate["forbidden_pair_return_paths"]:
        owner, row, path = record["owner"], record["row"], record["path"]
        assert (owner, row) in expected and (owner, row) not in witnessed
        assert path and path[0] in rows[row] and path[-1] == owner
        assert len(path) == len(set(path)) and len(path) - 1 <= target_girth - 2
        assert all(v in graph[u] for u, v in zip(path, path[1:]))
        witnessed.add((owner, row))
    assert witnessed == expected


def minimum_transversal(rows: list[set[int]]) -> tuple[int, list[int]]:
    for size in range(len(rows) + 1):
        for vertices in combinations(range(len(rows)), size):
            if all(set(vertices) & row for row in rows):
                return size, list(vertices)
    raise AssertionError("Nonempty finite rows must have a transversal.")


def isolated_control(rows: list[set[int]]) -> list[dict]:
    witnesses = []
    for size in (1, 2):
        for vertices in combinations(range(len(rows)), size):
            for assigned_rows in permutations(range(len(rows)), size):
                ownership = dict(zip(vertices, assigned_rows))
                induced = [row & set(vertices) for row in graph_of(rows, ownership)]
                if girth_oracle(induced) is None:
                    witnesses.append({"vertices": list(vertices), "ownership": ownership})
                    break
            else:
                raise AssertionError(vertices)
    return witnesses


def fixture(rows: list[set[int]], partial: dict[int, int], positive: list[int],
            loopless_extension: list[int], hall_owners: list[int], hall_rows: list[int]) -> dict:
    target_girth = 3
    assert girth_oracle(graph_of(rows, partial)) is None
    domains, excluded = safe_domains(rows, partial, target_girth)
    assert all(domains.values())
    matching = matching_or_hall(domains)
    assert matching["hall"] is not None
    certificate = hall_certificate(rows, partial, target_girth, hall_owners, hall_rows, excluded)
    assert girth_oracle(graph_of(rows, dict(enumerate(positive)))) == 3
    extension = dict(enumerate(loopless_extension))
    assert all(extension[u] == row for u, row in partial.items())
    assert girth_oracle(graph_of(rows, extension)) == 2
    assert all(u not in rows[extension[u]] for u in range(len(rows)))
    transversal_size, transversal = minimum_transversal(rows)
    assert transversal_size == 3
    histogram, prefix_histogram = Counter(), Counter()
    for assignment in permutations(range(len(rows))):
        girth = girth_oracle(graph_of(rows, dict(enumerate(assignment))))
        histogram[str(girth)] += 1
        if all(assignment[u] == row for u, row in partial.items()):
            prefix_histogram[str(girth)] += 1
    assert set(prefix_histogram).issubset({"1", "2"})
    return {
        "incidence_rows": [sorted(row) for row in rows],
        "target_girth": target_girth,
        "partial_ownership": partial,
        "partial_graph_girth": None,
        "safe_domains": domains,
        "maximum_safe_matching": matching["matching"],
        "hall_certificate": certificate,
        "positive_full_ownership": positive,
        "positive_full_girth": 3,
        "loopless_extension_of_rejected_prefix": loopless_extension,
        "loopless_extension_girth": 2,
        "minimum_transversal_size": transversal_size,
        "minimum_transversal": transversal,
        "isolated_small_set_acyclic_assignment": isolated_control(rows),
        "all_full_ownership_girth_histogram": dict(histogram),
        "prefix_extension_girth_histogram": dict(prefix_histogram),
    }


def exhaustive_four_vertex_check(rows: list[set[int]]) -> dict:
    counts = Counter()
    for target_girth in range(2, 6):
        for fixed_size in range(5):
            for owners in combinations(range(4), fixed_size):
                for assigned_rows in permutations(range(4), fixed_size):
                    partial = dict(zip(owners, assigned_rows))
                    counts["partial_target_pairs"] += 1
                    if not safe_graph(graph_of(rows, partial), target_girth):
                        continue
                    counts["admissible_partial_target_pairs"] += 1
                    domains, excluded = safe_domains(rows, partial, target_girth)
                    unused = sorted(set(range(4)) - set(assigned_rows))
                    for owner in domains:
                        for row in unused:
                            enlarged = dict(partial) | {owner: row}
                            oracle_safe = safe_graph(graph_of(rows, enlarged), target_girth)
                            assert (row in domains[owner]) == oracle_safe
                            counts["single_row_safety_comparisons"] += 1
                    matching = matching_or_hall(domains)
                    safe_matchings, valid_completions = 0, 0
                    for assignment in permutations(unused):
                        if all(row in domains[u] for u, row in zip(domains, assignment)):
                            safe_matchings += 1
                        full = dict(partial) | dict(zip(domains, assignment))
                        valid_completions += safe_graph(graph_of(rows, full), target_girth)
                        counts["full_completion_oracle_checks"] += 1
                    assert (matching["hall"] is None) == (safe_matchings > 0)
                    if matching["hall"] is not None:
                        assert valid_completions == 0
                        witness = matching["hall"]
                        hall_certificate(rows, partial, target_girth, witness["owners"],
                                         witness["rows"], excluded)
                        counts["hall_certificate_checks"] += 1
                    elif not valid_completions:
                        counts["matching_passes_without_valid_completion"] += 1
    assert counts["partial_target_pairs"] == 836
    return dict(counts)


def report() -> dict:
    rows4 = [{1, 3}, {0}, {0}, {2}]
    principal = fixture(rows4, {0: 0, 2: 1}, [3, 1, 0, 2], [0, 2, 1, 3], [1, 3], [3])
    strong_rows = [{1, 2, 3}, {4}, {4}, {0}, {0}, {0}]
    nonsingleton = fixture(strong_rows, {0: 0}, [1, 3, 4, 5, 0, 2], list(range(6)),
                          [1, 2, 3], [1, 2])
    assert nonsingleton["safe_domains"] == {1: [1, 2], 2: [1, 2], 3: [1, 2],
                                            4: [3, 4, 5], 5: [1, 2, 3, 4, 5]}
    reverse = {row: [owner for owner, domain in nonsingleton["safe_domains"].items()
                     if row in domain] for row in range(1, 6)}
    assert min(map(len, nonsingleton["safe_domains"].values())) == 2
    assert min(map(len, reverse.values())) == 2
    nonsingleton["reverse_safe_domains"] = reverse
    assert principal["safe_domains"] == {1: [3], 3: [3]}
    return {
        "schema_version": 1,
        "source_sha256": {name: sha256((HERE / name).read_bytes()).hexdigest()
                          for name in ["partial_owner_structure.md", "partial_owner_structure.py"]},
        "four_vertex_control": principal,
        "nonsingleton_six_vertex_control": nonsingleton,
        "four_vertex_exhaustive_semantics": exhaustive_four_vertex_check(rows4),
        "scope": "Exact partial-branch pruning and finite controls. Both incidence systems admit target-girth ownerships; no full-family exclusion follows from rejecting their specified prefixes.",
        "status": "all exact assertions passed",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = report()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"],
                      "nonsingleton_domains": result["nonsingleton_six_vertex_control"]["safe_domains"],
                      "semantics": result["four_vertex_exhaustive_semantics"]}, indent=2))
