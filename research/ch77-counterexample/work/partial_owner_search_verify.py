"""No-search replay of both complete recorded partial-ownership DFS traces."""

from collections import deque
import gzip
import hashlib
import json
from pathlib import Path
import random


def graph_for(rows, partial):
    return [rows[i] if i >= 0 else [] for i in partial]


def direct_domains(rows, partial, target_girth):
    """Forward BFS from every column, independently of reverse bitsets."""
    graph = graph_for(rows, partial)
    reach = []
    for source in range(len(rows)):
        distance = {source: 0}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            if distance[u] >= target_girth - 2:
                continue
            for v in graph[u]:
                if v not in distance:
                    distance[v] = distance[u] + 1
                    queue.append(v)
        reach.append(set(distance))
    unused = sorted(set(range(len(rows))) - set(partial))
    return {u: [i for i in unused if all(u not in reach[v] for v in rows[i])]
            for u, i in enumerate(partial) if i < 0}


def has_matching(domains):
    """Breadth-first augmenting paths, independent of the DFS matcher."""
    left, right = {}, {}
    for owner in sorted(domains):
        queue = deque([owner])
        reached_owners = {owner}
        previous = {}
        end = None
        while queue and end is None:
            u = queue.popleft()
            for row in domains[u]:
                if row in previous:
                    continue
                previous[row] = u
                if row not in right:
                    end = row
                    break
                v = right[row]
                if v not in reached_owners:
                    reached_owners.add(v)
                    queue.append(v)
        if end is None:
            return False
        while end is not None:
            u = previous[end]
            former = left.get(u)
            left[u], right[end] = end, u
            end = former
    return True


def check_hall(rows, partial, target_girth, domains, certificate):
    assert certificate["partial_assignment"] == partial
    assert certificate["target_girth"] == target_girth
    owners = certificate["hall_owners"]
    neighbors = certificate["hall_rows"]
    unused = sorted(set(range(len(rows))) - set(partial))
    assert certificate["unused_rows"] == unused
    assert owners == sorted(set(owners)) and owners and all(u in domains for u in owners)
    assert neighbors == sorted({i for u in owners for i in domains[u]})
    assert len(neighbors) < len(owners)
    required = {(u, i) for u in owners for i in unused if i not in neighbors}
    witnessed = set()
    graph = graph_for(rows, partial)
    for item in certificate["forbidden_pair_witnesses"]:
        u, i, path = item["owner"], item["row"], item["return_path"]
        assert (u, i) in required and (u, i) not in witnessed
        assert path and len(path) == len(set(path)) and len(path) - 1 <= target_girth - 2
        assert path[0] in rows[i] and path[-1] == u
        assert all(v in graph[a] for a, v in zip(path, path[1:]))
        witnessed.add((u, i))
    assert witnessed == required
    return len(witnessed)


def replay(rows, outcome):
    n, girth = len(rows), outcome["target_girth"]
    assert n == 50 and girth == 5 and outcome["initial_assignment"] == [-1] * n
    assert outcome["seed"] == 5041203 and outcome["node_limit"] == 2500
    assert 0 < outcome["seconds_limit"] <= 5
    generator = random.Random(5041203)
    vertices, row_order = list(range(n)), list(range(n))
    generator.shuffle(vertices)
    generator.shuffle(row_order)
    assert outcome["vertex_priority"] == vertices and outcome["row_priority"] == row_order
    vrank, rrank = {u: i for i, u in enumerate(vertices)}, {u: i for i, u in enumerate(row_order)}
    partial = [-1] * n
    best = partial[:]
    trace = outcome["trace"]
    offset = 0
    counts = {"visited_nodes": 0, "empty_domain_rejections": 0, "hall_rejections": 0,
              "maximum_assigned_owners": 0, "matching_calls": 0}
    chosen_pairs = path_count = 0

    def consume(event, depth):
        nonlocal offset
        assert offset < len(trace)
        item = trace[offset]
        offset += 1
        assert item["event"] == event and item["depth"] == depth
        return item

    def walk(depth):
        nonlocal best, chosen_pairs, path_count
        # Resource limits are checked on entry, before a visit event. The
        # final safe assignment may therefore be present without a visit.
        if offset == len(trace):
            assert outcome["stop_reason"] in ("node_limit", "wall_limit")
            return "limit"
        consume("visit", depth)
        counts["visited_nodes"] += 1
        assert sum(i >= 0 for i in partial) == depth
        if depth > counts["maximum_assigned_owners"]:
            counts["maximum_assigned_owners"] = depth
            best = partial[:]
        if depth == n:
            consume("complete", depth)
            assert outcome["complete_ownership"]["row_assignment"] == partial
            assert outcome["complete_ownership"]["adjacency"] == graph_for(rows, partial)
            return "complete"
        domains = direct_domains(rows, partial, girth)
        empty = [u for u in domains if not domains[u]]
        if empty:
            item = consume("empty_domain", depth)
            assert item["owners"] == empty
            counts["empty_domain_rejections"] += 1
            return "backtrack"
        if outcome["use_hall"]:
            counts["matching_calls"] += 1
            if trace[offset]["event"] == "hall_deficit":
                item = consume("hall_deficit", depth)
                path_count += check_hall(rows, partial, girth, domains, item["certificate"])
                counts["hall_rejections"] += 1
                return "backtrack"
            assert has_matching(domains)
        owner = min(domains, key=lambda u: (len(domains[u]), vrank[u]))
        for row in sorted(domains[owner], key=rrank.__getitem__):
            item = consume("assign", depth)
            assert item["owner"] == owner and item["row"] == row
            assert partial[owner] < 0 and row not in partial
            partial[owner] = row
            chosen_pairs += 1
            status = walk(depth + 1)
            if status != "backtrack":
                return status
            item = consume("undo", depth)
            assert item["owner"] == owner and item["row"] == row and partial[owner] == row
            partial[owner] = -1
        return "backtrack"

    terminal = walk(0)
    assert offset == len(trace) and counts == outcome["counters"]
    assert best == outcome["best_partial_assignment"]
    assert counts["visited_nodes"] <= outcome["node_limit"]
    if outcome["stop_reason"] == "node_limit":
        assert terminal == "limit" and counts["visited_nodes"] == outcome["node_limit"]
    elif outcome["stop_reason"] == "wall_limit":
        assert terminal == "limit"
    elif outcome["stop_reason"] == "exhausted":
        assert terminal == "backtrack" and partial == [-1] * n
    elif outcome["stop_reason"] == "complete_ownership":
        assert terminal == "complete"
    else:
        raise AssertionError("unknown terminal reason")
    if terminal != "complete":
        assert outcome["complete_ownership"] is None and "full_acceptance" not in outcome
    return {"use_hall": outcome["use_hall"], "stop_reason": outcome["stop_reason"],
            "trace_events_checked": offset, "safe_chosen_pairs_checked": chosen_pairs,
            "forbidden_pair_paths_checked": path_count, "counters": counts,
            "empty_root_and_seed_priorities_verified": True,
            "every_explored_branch_and_rejection_replayed": True,
            "family_exclusion_claimed": False}


def audit():
    root = Path(__file__).parent
    path = root / "partial_owner_search_pilot.json.gz"
    compressed = path.read_bytes()
    raw = gzip.decompress(compressed)
    record = json.loads(raw)
    metadata_path = root / "partial_owner_search_pilot.json"
    metadata = json.loads(metadata_path.read_text())
    expected_runs = [{**{key: value for key, value in run.items() if key != "trace"},
                      "trace_event_count": len(run["trace"])} for run in record["run"]]
    assert metadata["run"] == expected_runs
    assert {key: value for key, value in metadata.items() if key not in ("run", "trace_archive")} == {
        key: value for key, value in record.items() if key != "run"}
    archive_binding = metadata["trace_archive"]
    assert archive_binding["file"] == path.name
    assert archive_binding["raw_sha256"] == hashlib.sha256(raw).hexdigest()
    assert archive_binding["gzip_sha256"] == hashlib.sha256(compressed).hexdigest()
    assert archive_binding["raw_bytes"] == len(raw) and archive_binding["gzip_bytes"] == len(compressed)
    assert archive_binding["archive_source_sha256"] == hashlib.sha256((root / "partial_owner_search_archive.py").read_bytes()).hexdigest()
    for name, digest in record["source_sha256"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    binding = record["input_binding"]
    source_raw = (root / binding["file"]).read_bytes()
    assert hashlib.sha256(source_raw).hexdigest() == binding["sha256"]
    assert record["incidence_rows"] == json.loads(source_raw)["set_system"]
    assert record["status"] == "bounded_pilot_completed" and record["schedule_authorized"]
    assert record["solver_calls"] == 0 and record["search_calls"] == 2
    assert not record["automatic_continuation"]
    assert [item["use_hall"] for item in record["run"]] == [False, True]
    checked = [replay(record["incidence_rows"], item) for item in record["run"]]
    assert record["new_complete_ownership_found"] is False and record["counterexample_found"] is False
    return {"verified": True, "pilot_artifact": path.name,
            "pilot_metadata_sha256": hashlib.sha256(metadata_path.read_bytes()).hexdigest(),
            "pilot_archive_sha256": hashlib.sha256(compressed).hexdigest(),
            "pilot_raw_sha256": hashlib.sha256(raw).hexdigest(),
            "verifier_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "target_search_calls_repeated": 0, "solver_calls": 0, "run": checked,
            "all_source_and_input_hashes_match": True,
            "scope": "Complete replay of both bounded explored traces; neither node-limited traversal excludes the ownership family."}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_name("partial_owner_search_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
