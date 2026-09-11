"""Bounded semantic controls only; never start a fifty-row ownership search."""

import hashlib
from itertools import permutations
import json
from pathlib import Path
import random
import time

from partial_owner_search import (accept_frozen_ownership, hall_certificate, matching_check,
                                  partial_graph, safe_domains, search, short_path)
from verify import verify_graph_data


PROPOSED_GATE = {
    "status": "proposal_only_requires_research_lead_review",
    "input": "direction_duality_result.json:set_system",
    "initial_assignment": "all fifty owners unassigned; no seed graph or prescribed cycle",
    "first_target_girth": 5,
    "ultimate_target_girth": 12,
    "comparison": [{"use_hall": False}, {"use_hall": True}],
    "common_seed": 5041203,
    "per_mode_node_limit": 2500,
    "per_mode_wall_seconds": 5,
    "maximum_total_search_seconds": 10,
    "success_gate": "A complete independently verified ownership with actual girth at least five, retaining all indexed rows and full exact covering certificates.",
    "no_automatic_escalation": True,
    "failure_scope": "Budget stops and rejected partial states exclude no ownership family.",
    "comparison_measure": "First complete girth, visited nodes, assigned depth, empty-domain and Hall rejections, matching calls, total elapsed time; same branching priorities.",
}


def simple_girth(graph):
    n = len(graph)
    best = n + 1
    for u, row in enumerate(graph):
        for v in row:
            path = short_path(graph, v, u, n - 1)
            if path is not None:
                best = min(best, len(path))
    return best


def domain_hash(domains):
    return hashlib.sha256(json.dumps(domains, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def audit():
    started = time.monotonic()
    root = Path(__file__).parent
    source_path = root / "direction_duality_result.json"
    known_path = root / "ownership_50_bound3.json"
    source = json.loads(source_path.read_text())
    known = json.loads(known_path.read_text())
    rows = source["set_system"]
    assignment = known["row_assignment"]
    assert rows == known["incidence_rows"] and len(rows) == 50
    assert known["input_binding"]["sha256"] == hashlib.sha256(source_path.read_bytes()).hexdigest()
    accepted = accept_frozen_ownership(source, assignment, 4)
    assert accepted["adjacency"] == known["adjacency"]
    assert accepted["graph_verification"] == known["independent_verification"]
    assert accepted["fractional_domination"]["optimum"] == "75/7"
    assert not accepted["weighted_verification"]["is_counterexample"]
    shuffled = list(range(50))
    random.Random(5041203).shuffle(shuffled)
    prefixes = []
    for order in (list(range(50)), shuffled):
        partial = [-1] * 50
        steps = []
        for count in range(51):
            domains = safe_domains(rows, partial, 4)
            matched = matching_check(domains)
            assert matched["perfect"]
            assert all(assignment[u] in domain for u, domain in domains.items())
            steps.append({"assigned_count": count, "domain_sha256": domain_hash(domains),
                          "allowed_pair_count": sum(map(len, domains.values())),
                          "minimum_domain_size": min(map(len, domains.values()), default=0),
                          "remaining_known_ownership_allowed": True, "matching_perfect": True})
            if count < 50:
                owner = order[count]
                partial[owner] = assignment[owner]
        assert partial == assignment
        prefixes.append({"owner_order": order, "prefix": steps})
    # The known graph's shortest 4-cycle is allowed at girth4 and forbidden
    # at girth5, before any target search is attempted.
    cycle = known["independent_verification"]["bfs_shortest_cycle"]
    assert len(cycle) == 5 and cycle[0] == cycle[-1]
    partial = [-1] * 50
    for u in cycle[:-2]:
        partial[u] = assignment[u]
    final_owner = cycle[-2]
    assert assignment[final_owner] in safe_domains(rows, partial, 4)[final_owner]
    assert assignment[final_owner] not in safe_domains(rows, partial, 5)[final_owner]
    path = short_path(partial_graph(rows, partial), cycle[0], final_owner, 3)
    assert path is not None and len(path) == 4
    negative = {"partial_assignment": partial, "owner": final_owner, "row": assignment[final_owner],
                "return_path": path, "allowed_at_girth4": True, "rejected_at_girth5": True}
    fixtures = [
        {"name": "four_row_strict_branch", "rows": [[1, 3], [0], [0], [2]],
         "partial_assignment": [0, -1, 1, -1], "positive_ownership": [3, 1, 0, 2],
         "loopless_completion_of_dead_prefix": [0, 2, 1, 3]},
        {"name": "six_row_strict_branch", "rows": [[2, 3], [2, 3], [4, 5], [4, 5], [0, 1], [0, 1]],
         "partial_assignment": [0, 2, -1, -1, -1, -1], "positive_ownership": list(range(6)),
         "loopless_completion_of_dead_prefix": [0, 2, 3, 4, 1, 5]},
        {"name": "nine_row_nonsingleton_branch", "rows": [[3, 4, 5]] * 3 + [[6, 7, 8]] * 3 + [[0, 1, 2]] * 3,
         "partial_assignment": [0, 3, -1, -1, -1, -1, -1, -1, -1], "positive_ownership": list(range(9)),
         "loopless_completion_of_dead_prefix": [0, 3, 4, 5, 6, 7, 1, 2, 8]},
        {"name": "six_row_two_sided_nonsingleton_branch", "rows": [[1, 2, 3], [4], [4], [0], [0], [0]],
         "partial_assignment": [0, -1, -1, -1, -1, -1], "positive_ownership": [1, 3, 4, 5, 0, 2],
         "loopless_completion_of_dead_prefix": list(range(6))},
    ]
    for fixture in fixtures:
        small_rows, partial = fixture["rows"], fixture["partial_assignment"]
        domains = safe_domains(small_rows, partial, 3)
        assert all(domains.values())
        matched = matching_check(domains)
        assert not matched["perfect"]
        certificate = hall_certificate(small_rows, partial, 3, domains, matched)
        unassigned = sorted(domains)
        unused = sorted(set(range(len(small_rows))) - set(partial))
        assert not any(all(row in domains[u] for u, row in zip(unassigned, choice))
                       for choice in permutations(unused))
        assert simple_girth(partial_graph(small_rows, partial)) > len(small_rows)
        positive = fixture["positive_ownership"]
        checked = verify_graph_data({"n": len(small_rows), "r": min(map(len, small_rows)),
                                     "adjacency": partial_graph(small_rows, positive)})
        assert checked["algorithms_agree"] and checked["bfs_girth"] == 3
        loopless = fixture["loopless_completion_of_dead_prefix"]
        assert sorted(loopless) == list(range(len(small_rows)))
        assert all(i < 0 or loopless[u] == i for u, i in enumerate(partial))
        assert all(u not in small_rows[i] for u, i in enumerate(loopless))
        fixture.update({"target_girth": 3, "safe_domains": domains, "matching": matched,
                        "hall_certificate": certificate, "positive_graph_verification": checked,
                        "loopless_completion_girth": simple_girth(partial_graph(small_rows, loopless))})
        if "nonsingleton" in fixture["name"]:
            assert min(map(len, domains.values())) >= 2
        if "two_sided" in fixture["name"]:
            assert all(sum(i in domain for domain in domains.values()) >= 2 for i in unused)
    # Search only tiny strictness controls, always from the empty state.
    tiny_search = []
    for use_hall in (False, True):
        outcome = search(fixtures[0]["rows"], 3, use_hall=use_hall,
                         seed=5041203, node_limit=1000, seconds=1)
        assert outcome["initial_assignment"] == [-1] * 4
        assert outcome["stop_reason"] == "complete_ownership"
        tiny_search.append(outcome)
    return {"verified": True, "target_search_calls": 0, "solver_calls": 0,
            "predeclared_proposal": PROPOSED_GATE,
            "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in
                              ("partial_owner_search.py", "partial_owner_search_control.py",
                               "verify.py", "verify_weighted.py", "weighted_verify.py")},
            "input_binding": {"file": source_path.name, "sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
                              "known_control_file": known_path.name,
                              "known_control_sha256": hashlib.sha256(known_path.read_bytes()).hexdigest()},
            "incidence_rows": rows, "known_ownership_control": accepted,
            "known_ownership_prefix_replay": prefixes, "known_four_cycle_threshold_control": negative,
            "strict_hall_fixture": fixtures, "tiny_from_empty_search_control": tiny_search,
            "scope": "Semantic controls and prepared search interface only; no fifty-row search or family exclusion.",
            "control_seconds": round(time.monotonic() - started, 6)}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_name("partial_owner_search_control.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified": True, "target_search_calls": 0, "solver_calls": 0,
                      "fifty_row_positive_prefixes_checked": 102, "strict_hall_fixtures": len(result["strict_hall_fixture"]),
                      "tiny_from_empty_search_controls": 2, "control_seconds": result["control_seconds"]}, indent=2))
