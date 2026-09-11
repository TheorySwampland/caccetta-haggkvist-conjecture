"""From-empty partial row ownership with exact incremental safe domains.

No target run is started by importing or executing this module. The public
search routine never accepts an existing graph or initial partial ownership.
"""

from collections import deque
import random
import time


def validate(rows, partial_assignment, target_girth):
    n = len(rows)
    if n < 2 or type(target_girth) is not int or target_girth < 2:
        raise ValueError("require at least two rows and an integer target girth at least two")
    if len(partial_assignment) != n:
        raise ValueError("one indexed row choice is required per owner")
    if any(not row or len(set(row)) != len(row)
           or any(type(v) is not int or not 0 <= v < n for v in row) for row in rows):
        raise ValueError("rows must be nonempty subsets of the vertex labels")
    if any(type(i) is not int or not -1 <= i < n for i in partial_assignment):
        raise ValueError("row choices must be indexed rows or -1")
    used = [i for i in partial_assignment if i >= 0]
    if len(set(used)) != len(used):
        raise ValueError("assigned row identities must be distinct")


def partial_graph(rows, partial_assignment):
    return [list(rows[i]) if i >= 0 else [] for i in partial_assignment]


def safe_domains(rows, partial_assignment, target_girth):
    """Return exact safe unused row IDs for every unassigned owner.

    Precondition: the current partial graph has no cycle shorter than the
    target girth. Row safety tests include loops via the identity path. This
    function does not claim that jointly safe row choices remain safe when
    assigned together.
    """
    validate(rows, partial_assignment, target_girth)
    n = len(rows)
    row_masks = [sum(1 << v for v in row) for row in rows]
    reverse = [0] * n
    used = set()
    for u, i in enumerate(partial_assignment):
        if i >= 0:
            used.add(i)
            for v in rows[i]:
                reverse[v] |= 1 << u
    unused = [i for i in range(n) if i not in used]
    domains = {}
    for owner, i in enumerate(partial_assignment):
        if i >= 0:
            continue
        reached = frontier = 1 << owner
        for _ in range(target_girth - 2):
            previous = 0
            while frontier:
                low = frontier & -frontier
                previous |= reverse[low.bit_length() - 1]
                frontier ^= low
            frontier = previous & ~reached
            reached |= frontier
            if not frontier:
                break
        domains[owner] = [i for i in unused if not row_masks[i] & reached]
    return domains


def matching_check(domains):
    """Return a maximum matching and, on failure, an explicit Hall deficit."""
    clean = {u: sorted(set(rows)) for u, rows in domains.items()}
    row_owner = {}

    def augment(owner, visited):
        for row in clean[owner]:
            if row in visited:
                continue
            visited.add(row)
            if row not in row_owner or augment(row_owner[row], visited):
                row_owner[row] = owner
                return True
        return False

    for owner in sorted(clean, key=lambda u: (len(clean[u]), u)):
        augment(owner, set())
    matching = {owner: row for row, owner in row_owner.items()}
    if len(matching) == len(clean):
        return {"perfect": True, "matching": matching, "hall_owners": [], "hall_rows": []}
    owners = {u for u in clean if u not in matching}
    rows = set()
    queue = deque(sorted(owners))
    while queue:
        owner = queue.popleft()
        for row in clean[owner]:
            if row in rows:
                continue
            rows.add(row)
            if row in row_owner and row_owner[row] not in owners:
                owners.add(row_owner[row])
                queue.append(row_owner[row])
    assert rows == {i for u in owners for i in clean[u]}
    assert len(rows) < len(owners)
    return {"perfect": False, "matching": matching,
            "hall_owners": sorted(owners), "hall_rows": sorted(rows)}


def short_path(graph, source, target, maximum):
    """An explicit shortest path, including a length-zero identity path."""
    queue = deque([source])
    previous = {source: None}
    depth = {source: 0}
    while queue:
        u = queue.popleft()
        if u == target:
            path = []
            while u is not None:
                path.append(u)
                u = previous[u]
            return list(reversed(path))
        if depth[u] == maximum:
            continue
        for v in graph[u]:
            if v not in previous:
                previous[v] = u
                depth[v] = depth[u] + 1
                queue.append(v)
    return None


def hall_certificate(rows, partial_assignment, target_girth, domains, matched):
    if matched["perfect"]:
        raise ValueError("a perfect matching supplies no Hall deficit")
    graph = partial_graph(rows, partial_assignment)
    unused = sorted(set(range(len(rows))) - set(partial_assignment))
    owners, neighbors = matched["hall_owners"], matched["hall_rows"]
    assert set(neighbors) == {i for u in owners for i in domains[u]}
    forbidden = []
    for owner in owners:
        for row in unused:
            if row in neighbors:
                continue
            for target in rows[row]:
                path = short_path(graph, target, owner, target_girth - 2)
                if path is not None:
                    forbidden.append({"owner": owner, "row": row, "return_path": path})
                    break
            else:
                raise AssertionError("forbidden row lacks a short-return witness")
    return {"partial_assignment": list(partial_assignment), "target_girth": target_girth,
            "hall_owners": owners, "hall_rows": neighbors, "unused_rows": unused,
            "forbidden_pair_witnesses": forbidden}


def accept_frozen_ownership(frozen_input, assignment, target_girth):
    """Check complete ownership, exact LP transport, and weighted expansion."""
    from fractions import Fraction
    from verify import verify_graph_data
    from verify_weighted import verify_weighted_data
    from weighted_verify import check_certificate
    rows = frozen_input["set_system"]
    validate(rows, assignment, target_girth)
    if sorted(assignment) != list(range(len(rows))):
        raise ValueError("only a complete bijective ownership can be accepted")
    graph = partial_graph(rows, assignment)
    checked = verify_graph_data({"n": len(rows), "r": min(map(len, graph)), "adjacency": graph})
    if not checked["algorithms_agree"] or checked["bfs_girth"] < target_girth:
        raise ValueError("independent graph verification rejected the ownership")
    certificate = {"demand": 1, "lower_weight": 0,
                   "optimum": frozen_input["exact_covering_optimum"],
                   "primal": frozen_input["optimal_primal"],
                   "dual": [frozen_input["optimal_dual"][i] for i in assignment]}
    check_certificate(graph, certificate)
    if not all(Fraction(x) > 0 for key in ("primal", "dual") for x in certificate[key]):
        raise ValueError("the frozen full-positive covering geometry was not retained")
    weights, demand = frozen_input["column_weight"], frozen_input["demand"]
    weighted = verify_weighted_data({"n": len(rows), "adjacency": graph, "weights": weights,
                                     "r": demand, "target_n": sum(weights), "girth": target_girth})
    if not all(weighted.get(key) is True for key in
               ("valid_construction", "meets_required_girth", "satisfies_declared_model")):
        raise ValueError("independent weighted verifier rejected the ownership")
    threshold = (sum(weights) + demand - 1) // demand
    if target_girth > threshold and weighted.get("is_target_counterexample") is not True:
        raise ValueError("a target ownership failed full counterexample verification")
    return {"row_assignment": list(assignment), "adjacency": graph,
            "fractional_domination": certificate, "graph_verification": checked,
            "weighted_verification": weighted}


def search(rows, target_girth, *, use_hall, seed, node_limit, seconds):
    """Bounded DFS from no assigned owners, with no incumbent/seed graph.

    Vertex and row priorities are deterministic seed permutations. Hall is
    only a rejection gate; both modes otherwise use identical branching.
    'exhausted' describes this fixed row system and target only, and is not
    exported here as a proof certificate for a large family.
    """
    if type(use_hall) is not bool or type(node_limit) is not int or node_limit < 1 or seconds <= 0:
        raise ValueError("require a Boolean Hall switch and positive resource bounds")
    n = len(rows)
    assignment = [-1] * n
    validate(rows, assignment, target_girth)
    generator = random.Random(seed)
    vertices, row_order = list(range(n)), list(range(n))
    generator.shuffle(vertices)
    generator.shuffle(row_order)
    vertex_rank = {v: i for i, v in enumerate(vertices)}
    row_rank = {v: i for i, v in enumerate(row_order)}
    started = time.monotonic()
    trace = []
    counters = {"visited_nodes": 0, "empty_domain_rejections": 0, "hall_rejections": 0,
                "maximum_assigned_owners": 0, "matching_calls": 0}
    best_partial = assignment[:]
    completed = None
    stop_reason = None

    def visit(depth):
        nonlocal best_partial, completed, stop_reason
        if counters["visited_nodes"] >= node_limit:
            stop_reason = "node_limit"
            return True
        if time.monotonic() - started >= seconds:
            stop_reason = "wall_limit"
            return True
        counters["visited_nodes"] += 1
        trace.append({"event": "visit", "depth": depth})
        if depth > counters["maximum_assigned_owners"]:
            counters["maximum_assigned_owners"] = depth
            best_partial = assignment[:]
        if depth == n:
            from verify import verify_graph_data
            graph = partial_graph(rows, assignment)
            checked = verify_graph_data({"n": n, "r": min(map(len, graph)), "adjacency": graph})
            if not checked["algorithms_agree"] or checked["bfs_girth"] < target_girth:
                raise AssertionError("independent complete-graph verification failed")
            completed = {"row_assignment": assignment[:], "adjacency": graph,
                         "independent_graph_verification": checked}
            stop_reason = "complete_ownership"
            trace.append({"event": "complete", "depth": depth})
            return True
        domains = safe_domains(rows, assignment, target_girth)
        empty = [u for u in domains if not domains[u]]
        if empty:
            counters["empty_domain_rejections"] += 1
            trace.append({"event": "empty_domain", "depth": depth, "owners": empty})
            return False
        if use_hall:
            counters["matching_calls"] += 1
            matched = matching_check(domains)
            if not matched["perfect"]:
                counters["hall_rejections"] += 1
                trace.append({"event": "hall_deficit", "depth": depth,
                              "certificate": hall_certificate(rows, assignment, target_girth, domains, matched)})
                return False
        owner = min(domains, key=lambda u: (len(domains[u]), vertex_rank[u]))
        for row in sorted(domains[owner], key=row_rank.__getitem__):
            assignment[owner] = row
            trace.append({"event": "assign", "depth": depth, "owner": owner, "row": row})
            if visit(depth + 1):
                assignment[owner] = -1
                return True
            assignment[owner] = -1
            trace.append({"event": "undo", "depth": depth, "owner": owner, "row": row})
        return False

    visit(0)
    if stop_reason is None:
        stop_reason = "exhausted"
    return {"n": n, "target_girth": target_girth, "use_hall": use_hall, "seed": seed,
            "initial_assignment": [-1] * n, "vertex_priority": vertices, "row_priority": row_order,
            "node_limit": node_limit, "seconds_limit": seconds, "stop_reason": stop_reason,
            "counters": counters, "best_partial_assignment": best_partial,
            "complete_ownership": completed, "trace": trace,
            "elapsed_seconds": round(time.monotonic() - started, 6)}
