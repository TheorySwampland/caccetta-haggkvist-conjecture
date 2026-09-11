"""Exact critical-transversal ownership lemma and finite controls."""

from itertools import combinations, permutations, product
import json
from pathlib import Path

from sat_search import sha256
from verify import bfs_shortest_cycle, boolean_matrix_girth


def owner_domains(rows, transversals, target_girth):
    n = len(rows)
    covers = [set(t) for t in transversals]
    if target_girth < 2 or any(len(t) != target_girth or
                              any(not t.intersection(row) for row in rows) for t in covers):
        raise ValueError("require genuine transversals of the target girth size")
    return [[i for i, row in enumerate(rows) if u not in row and
             all(u not in t or len(t.intersection(row)) == 1 for t in covers)]
            for u in range(n)]


def matching_or_hall(domains):
    n = len(domains)
    row_owner = {}

    def augment(u, seen):
        for i in domains[u]:
            if i in seen:
                continue
            seen.add(i)
            if i not in row_owner or augment(row_owner[i], seen):
                row_owner[i] = u
                return True
        return False

    for u in range(n):
        augment(u, set())
    if len(row_owner) == n:
        assignment = [next(i for i, v in row_owner.items() if v == u) for u in range(n)]
        assert sorted(assignment) == list(range(n))
        return {"perfect_matching": assignment, "scope": "necessary domains only"}
    # Alternating reachability from all unmatched owners gives a Hall witness.
    left = set(range(n)) - set(row_owner.values())
    pending = list(left)
    while pending:
        u = pending.pop()
        for i in domains[u]:
            if i in row_owner and row_owner[i] not in left:
                left.add(row_owner[i])
                pending.append(row_owner[i])
    neighbors = {i for u in left for i in domains[u]}
    assert len(neighbors) < len(left)
    return {"hall_owner_set": sorted(left), "complete_neighbor_row_set": sorted(neighbors),
            "deficiency": len(left) - len(neighbors)}


def audit():
    n = 4
    options = [[list(c) for size in range(1, n) for c in combinations(
        [v for v in range(n) if v != u], size)] for u in range(n)]
    graphs, critical_cases = 0, 0
    for rows in product(*options):
        cycle = bfs_shortest_cycle(rows)
        girth = len(cycle) - 1
        assert boolean_matrix_girth(rows) == girth
        graphs += 1
        for g in range(2, n + 1):
            if girth < g:
                continue
            covers = [list(t) for t in combinations(range(n), g)
                      if all(set(t).intersection(row) for row in rows)]
            for t in covers:
                support = set(t)
                induced = [[t.index(v) for v in rows[u] if v in support] for u in t]
                assert all(len(row) == 1 for row in induced)
                assert boolean_matrix_girth(induced) == g
                critical_cases += 1
            domains = owner_domains(rows, covers, g)
            assert all(u in domains[u] for u in range(n))
    assert graphs == 2401
    toy = [[1], [0], [3], [0, 1, 2]]
    assert not any(all(set(t).intersection(row) for row in toy)
                   for size in [1, 2] for t in combinations(range(4), size))
    critical = [[0, 1, 3]]
    initial = owner_domains(toy, [], 3)
    assert 'perfect_matching' in matching_or_hall(initial)
    domains = owner_domains(toy, critical, 3)
    witness = matching_or_hall(domains)
    assert witness['deficiency'] > 0
    assignment_count, loopless_count, maximum_girth = 0, 0, 0
    for assignment in permutations(range(4)):
        assignment_count += 1
        graph = [toy[i] for i in assignment]
        if any(u in row for u, row in enumerate(graph)):
            continue
        loopless_count += 1
        g = boolean_matrix_girth(graph)
        maximum_girth = max(maximum_girth, g)
    assert maximum_girth == 2
    return {"scope": "General lemma plus exhaustive four-vertex controls; no 50-point ownership exclusion.",
            "loopless_graphs_with_no_empty_row_checked": graphs,
            "critical_transversal_instances_checked": critical_cases,
            "both_girth_algorithms_agreed": True,
            "strict_filter_control": {"incidence_rows": toy, "target_girth": 3,
                                      "no_transversal_of_size_at_most_two": True,
                                      "initial_domains": initial, "initial_matching": matching_or_hall(initial),
                                      "critical_transversals": critical, "filtered_domains": domains,
                                      "hall_witness": witness, "all_assignments_checked": assignment_count,
                                      "loopless_assignments": loopless_count, "maximum_girth": maximum_girth},
            "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                              ('critical_transversal.py', 'sat_search.py', 'verify.py')}}


if __name__ == '__main__':
    result = audit()
    Path(__file__).with_name('critical_transversal_result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
