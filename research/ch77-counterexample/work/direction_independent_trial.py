"""One canonical triangle-complex orientation pair, with exact LP audit.

Generate with Sage through uv; --check replays stored certificates in ordinary
Python without calling an optimizer. No role variants or graph-family search.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import lcm
from pathlib import Path
import signal
from time import perf_counter

from direction_fresh import components, induced
from direction_trial import determinant_integer
import verify
import verify_weighted
from weighted_verify import check_certificate

HERE = Path(__file__).resolve().parent


def extension_exists(domains, owners, available):
    match = {}
    def augment(owner, seen):
        for triangle in sorted(set(domains[owner]) & available):
            if triangle in seen:
                continue
            seen.add(triangle)
            if triangle not in match or augment(match[triangle], seen):
                match[triangle] = owner
                return True
        return False
    return all(augment(owner, set()) for owner in owners)


def lex_matching(domains):
    available, assignment, trace = set(range(len(domains))), [], []
    for owner in range(len(domains)):
        attempts = []
        for triangle in sorted(set(domains[owner]) & available):
            exists = extension_exists(domains, range(owner + 1, len(domains)), available - {triangle})
            attempts.append({"triangle": triangle, "completion_exists": exists})
            if exists:
                assignment.append(triangle)
                available.remove(triangle)
                break
        else:
            raise AssertionError("The regular incidence graph has no complete matching.")
        trace.append({"owner": owner, "attempts": attempts, "chosen_triangle": assignment[-1]})
    assert not available and len(set(assignment)) == len(domains)
    return assignment, trace


def literal_pair():
    states = list(combinations(range(6), 2))
    triangles = [list(triple) for triple in combinations(range(15), 3)
                 if len(set().union(*(set(states[v]) for v in triple))) == 6]
    assert len(triangles) == 15
    domains = [[i for i, triangle in enumerate(triangles) if v in triangle] for v in range(15)]
    assert all(len(row) == 3 for row in domains)
    first, trace0 = lex_matching(domains)
    remaining = [[i for i in row if i != first[v]] for v, row in enumerate(domains)]
    second, trace1 = lex_matching(remaining)
    third = [next(i for i in row if i != second[v]) for v, row in enumerate(remaining)]
    assert sorted(third) == list(range(15))
    roles = [[None] * 3 for _ in triangles]
    for v in range(15):
        for role, matching in enumerate((first, second, third)):
            roles[matching[v]][role] = v
    assert all(sorted(role) == triangle for role, triangle in zip(roles, triangles))
    control, candidate = [set() for _ in states], [set() for _ in states]
    for a, b, c in roles:
        control[a].add(b); control[b].add(c); control[c].add(a)
        candidate[a].update((b, c)); candidate[b].add(c)
    graphs = {"control": [sorted(row) for row in control], "candidate": [sorted(row) for row in candidate]}
    undirected_edges = {tuple(sorted((u, v))) for u, v in combinations(range(15), 2)
                        if set(states[u]).isdisjoint(states[v])}
    assert len(undirected_edges) == 45
    for name, graph in graphs.items():
        assert all(len(row) == 3 for row in graph)
        assert all(sum(v in row for row in graph) == 3 for v in range(15))
        assert {tuple(sorted((u, v))) for u, row in enumerate(graph) for v in row} == undirected_edges
        assert all(u not in graph[v] for u, row in enumerate(graph) for v in row)
    return {"states": states, "triangles": triangles, "incidence_domains": domains,
            "role_matchings": [first, second, third], "roles_by_triangle": roles,
            "lex_matching_traces": [trace0, trace1], "graphs": graphs}


def graph_facts(graph):
    n, degree = len(graph), min(map(len, graph))
    checked = verify.verify_graph_data({"n": n, "r": degree, "adjacency": graph})
    assert checked["valid_graph"] and checked["algorithms_agree"]
    sccs = components(graph)
    sinks = [scc for scc in sccs if all(v in scc for u in scc for v in graph[u])]
    matrix = [[int(v in row) for v in range(n)] for row in graph]
    return {"n": n, "adjacency": graph, "verification": checked,
            "determinant": determinant_integer(matrix), "sccs": sccs, "sink_sccs": sinks,
            "minimum_indegree": min(sum(v in row for row in graph) for v in range(n))}


def uniform_certificate(graph):
    degree, n = len(graph[0]), len(graph)
    assert all(len(row) == degree for row in graph)
    assert all(sum(v in row for row in graph) == degree for v in range(n))
    cert = {"demand": 1, "lower_weight": 0, "optimum": str(Fraction(n, degree)),
            "primal": [str(Fraction(1, degree))] * n, "dual": [str(Fraction(1, degree))] * n}
    check_certificate(graph, cert)
    return cert


def inspect_cover(graph, cert):
    assert cert["demand"] == 1 and cert["lower_weight"] == 0
    check_certificate(graph, cert)
    x = list(map(Fraction, cert["primal"]))
    support = [v for v, weight in enumerate(x) if weight]
    return {"certificate": cert, "positive_support": support,
            "positive_weight_values": sorted(set(map(str, (x[v] for v in support)))),
            "least_denominator": lcm(*(weight.denominator for weight in x)),
            "support_adjacency": induced(graph, support)}


def primitive(graph, cert):
    x = list(map(Fraction, cert["primal"]))
    assert all(x)
    denominator = lcm(*(weight.denominator for weight in x))
    weights = [int(denominator * weight) for weight in x]
    total = sum(weights)
    result = verify_weighted.verify_weighted_data({"adjacency": graph, "weights": weights,
                                                 "r": denominator, "target_n": total})
    assert result["valid_construction"] and result["satisfies_declared_model"]
    assert result["meets_required_girth"]
    return {"n": total, "r": denominator, "weights": weights, "verification": result,
            "rational_gap": str(Fraction(total, denominator) - (result["base_verification"]["bfs_girth"] - 1)),
            "integer_slack": total - denominator * (result["base_verification"]["bfs_girth"] - 1)}


def analyze_chosen_support(graph, solve, label, records):
    facts = graph_facts(graph)
    cert = solve(graph)
    cover = inspect_cover(graph, cert)
    item = {"label": label, "graph": facts, "ordinary_cover": cover}
    records.append(item)
    if len(cover["positive_support"]) < len(graph):
        item["next_support_label"] = label + "/positive_support"
        analyze_chosen_support(cover["support_adjacency"], solve, item["next_support_label"], records)
    else:
        item["primitive_expansion"] = primitive(graph, cert)
        for i, scc in enumerate(facts["sink_sccs"]):
            if len(scc) < len(graph):
                analyze_chosen_support(induced(graph, scc), solve, label + "/sink_" + str(i), records)


def references():
    result = {}
    for name, n, degree in (("same_order_degree_C15_1_2_3", 15, 3),
                            ("girth_four_order_at_most_15_C13_1_2_3_4", 13, 4)):
        graph = [sorted((v + step) % n for step in range(1, degree + 1)) for v in range(n)]
        facts = graph_facts(graph)
        result[name] = {"graph": facts, "ordinary_cover": uniform_certificate(graph)}
    assert result["same_order_degree_C15_1_2_3"]["graph"]["verification"]["bfs_girth"] == 5
    assert result["girth_four_order_at_most_15_C13_1_2_3_4"]["graph"]["verification"]["bfs_girth"] == 4
    return result


def build_report(saved=None):
    started = perf_counter()
    pair = literal_pair()
    full = {}
    for name, graph in pair["graphs"].items():
        facts = graph_facts(graph)
        cert = uniform_certificate(graph)
        assert cert["optimum"] == "5"
        full[name] = {"graph": facts, "uniform_ordinary_cover": cert,
                      "unique_ordinary_optimum": facts["determinant"] != 0,
                      "uniform_primitive_expansion": primitive(graph, cert)}
    assert full["control"]["graph"]["verification"]["bfs_girth"] == 3
    assert full["candidate"]["graph"]["verification"]["bfs_girth"] >= 4
    refs = references()
    finite_seconds = perf_counter() - started
    assert finite_seconds <= 5
    evidence, cert_cache, lp_count = [], {}, 0
    if saved is not None:
        for item in saved["chosen_support_analysis"]:
            key = verify.canonical_adjacency_sha256(item["graph"]["adjacency"])
            cert_cache[key] = item["ordinary_cover"]["certificate"]
    else:
        # Setup is explicitly outside the five-second exact-LP budget.
        from fractional_search import covering_certificate
        from sage.all import version
        sage_version = version()
    def expired(signum, frame):
        raise TimeoutError("The five-second exact support-analysis budget expired.")
    def solve(graph):
        nonlocal lp_count
        key = verify.canonical_adjacency_sha256(graph)
        if key not in cert_cache:
            assert saved is None
            cert_cache[key] = covering_certificate(graph)
            lp_count += 1
        return cert_cache[key]
    if saved is None:
        old_handler = signal.signal(signal.SIGALRM, expired)
        signal.setitimer(signal.ITIMER_REAL, 5)
    lp_start = perf_counter()
    try:
        for name, item in full.items():
            graph = item["graph"]["adjacency"]
            if item["unique_ordinary_optimum"]:
                cert_cache[verify.canonical_adjacency_sha256(graph)] = item["uniform_ordinary_cover"]
            analyze_chosen_support(graph, solve, name, evidence)
    finally:
        if saved is None:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, old_handler)
    lp_seconds = perf_counter() - lp_start
    assert lp_seconds <= 5
    dependencies = ["direction_independent_trial.py", "direction_fresh.py", "direction_trial.py",
                    "verify.py", "verify_weighted.py", "weighted_verify.py", "fractional_search.py", "weighted_probe.py"]
    result = {"schema_version": 1, "verified": True,
              "source_sha256": {name: sha256((HERE / name).read_bytes()).hexdigest() for name in dependencies},
              "construction": pair, "full_graphs": full, "chosen_support_analysis": evidence,
              "references": refs,
              "scope": {"candidate_control_pairs": 1, "role_assignment_variants": 0,
                        "candidate_family_scan": False, "target_solver_calls": 0,
                        "finite_check_budget_seconds": 5, "exact_lp_budget_seconds_after_setup": 5,
                        "stopping_rule": "Stop after this exact lexicographic pair, its chosen ordinary-optimal supports and sink SCCs; no automatic role change or scale extension.",
                        "support_scope": "These are exact PPL-selected optimal vectors and all support/sink branches derived from them, not an enumeration of every optimal support."},
              "run": saved["run"] if saved is not None else
                     {"finite_check_seconds": round(finite_seconds, 6),
                      "exact_lp_and_support_seconds": round(lp_seconds, 6),
                      "distinct_exact_lp_calls": lp_count, "sage_version": sage_version}}
    return json.loads(json.dumps(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE / "direction_independent_trial.json"
    saved = json.loads(path.read_text()) if args.check else None
    result = build_report(saved)
    if saved is not None:
        assert result == saved
    else:
        path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"verified": True, "full": {
        name: {"girth": item["graph"]["verification"]["bfs_girth"], "determinant": item["graph"]["determinant"],
               "scc_orders": list(map(len, item["graph"]["sccs"]))}
        for name, item in result["full_graphs"].items()},
        "support_records": [{"label": item["label"], "n": item["graph"]["n"],
                             "tau": item["ordinary_cover"]["certificate"]["optimum"],
                             "positive_support": len(item["ordinary_cover"]["positive_support"]),
                             "girth": item["graph"]["verification"]["bfs_girth"]}
                            for item in result["chosen_support_analysis"]], "run": result["run"]}, sort_keys=True))


if __name__ == "__main__":
    main()
