"""One frozen-parent independent-set shortcut diagnostic; standard library only."""
from collections import Counter, deque
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import platform
import signal
import time

ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def shortcut(adjacency, deleted):
    removed = set(deleted)
    labels = [v for v in range(len(adjacency)) if v not in removed]
    index = {v: i for i, v in enumerate(labels)}
    graph = []
    for u in labels:
        heads = set(adjacency[u]) - removed
        for s in removed.intersection(adjacency[u]):
            heads.update(adjacency[s])
        assert not heads.intersection(removed)
        graph.append(sorted(index[v] for v in heads))
    return labels, graph


def girth(graph):
    best = len(graph) + 1
    for root in range(len(graph)):
        distance = {root: 0}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == root:
                    best = min(best, distance[u] + 1)
                elif v not in distance and distance[u] + 1 < best:
                    distance[v] = distance[u] + 1
                    queue.append(v)
    assert best <= len(graph), "covered finite graph must have a cycle"
    return best


def candidate(adjacency, primal, dual, deleted):
    labels, graph = shortcut(adjacency, deleted)
    x = [primal[v] for v in labels]
    row_mass = [sum((x[v] for v in row), F(0)) for row in graph]
    assert min(row_mass) >= 1
    packing = [i for i, v in enumerate(labels) if dual[v] == 1]
    overlaps = [[labels[u], labels[v]]
                for i, u in enumerate(packing) for v in packing[i + 1:]
                if set(graph[u]).intersection(graph[v])]
    return {
        "deleted": list(deleted), "labels": labels, "adjacency": graph,
        "girth": girth(graph), "inherited_primal": list(map(str, x)),
        "inherited_mass": str(sum(x)), "row_surplus": str(sum(row_mass) - len(graph)),
        "surviving_old_packing_owner": [labels[u] for u in packing],
        "old_packing_overlap_pair": overlaps,
    }


def run():
    output = ROOT / "direction_suppression.json"
    if output.exists():
        raise FileExistsError(output)
    start = time.monotonic()
    bank = json.loads((ROOT / "new_fractional_result.json").read_text())
    parent = bank["record"][1]
    adjacency = parent["adjacency"]
    primal = list(map(F, parent["fractional_domination"]["primal"]))
    dual = list(map(F, parent["fractional_domination"]["dual"]))
    assert len(adjacency) == 24 and sum(map(len, adjacency)) == 114
    assert sum(primal) == sum(dual) == 12 and girth(adjacency) == 12
    cycle = [[(v + 1) % 12] for v in range(12)]
    calibration = candidate(cycle, [F(1)] * 12, [F(1)] * 12, tuple(range(0, 12, 2)))
    assert calibration["adjacency"] == [[(v + 1) % 6] for v in range(6)]
    assert calibration["inherited_mass"] == "6" and calibration["girth"] == 6
    conflict = [set(row) for row in adjacency]
    for u, row in enumerate(adjacency):
        for v in row:
            conflict[v].add(u)
    winners = {}
    keys = {}
    count = 0
    histogram = Counter()
    status = "COMPLETE"

    class Limit(Exception):
        pass

    def alarm(signum, frame):
        raise Limit("wall_limit")

    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(60)

    def visit(deleted, remaining):
        nonlocal count
        if count >= 20000:
            raise Limit("subset_limit")
        item = candidate(adjacency, primal, dual, deleted)
        g = item["girth"]
        assert 6 <= g <= 12
        assert F(item["inherited_mass"]) >= g
        key = (F(item["inherited_mass"]), -F(item["row_surplus"]), deleted)
        previous_mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGALRM})
        try:
            if g not in keys or key < keys[g]:
                keys[g] = key
                winners[g] = item
            count += 1
            histogram[g] += 1
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, previous_mask)
        for i, v in enumerate(remaining):
            visit(deleted + (v,), [w for w in remaining[i + 1:] if w not in conflict[v]])

    try:
        visit((), list(range(24)))
    except Limit as error:
        status = str(error)
    finally:
        signal.alarm(0)
    result = {
        "status": status, "completed_independent_set_count": count,
        "girth_histogram": dict(sorted(histogram.items())),
        "selected": [winners[g] for g in sorted(winners, reverse=True)],
        "calibration": calibration, "parent_record": 1,
        "parent_adjacency": adjacency, "parent_certificate": parent["fractional_domination"],
        "limit": {"subset": 20000, "seconds": 60},
        "elapsed_seconds": time.monotonic() - start,
        "python": platform.python_version(),
        "source_sha256": {p: digest(ROOT / p) for p in [
            "direction_suppression.py", "direction_suppression.md", "new_fractional_result.json"]},
        "lp_calls": 0,
    }
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in [
        "status", "completed_independent_set_count", "girth_histogram", "elapsed_seconds"]}))


if __name__ == "__main__":
    run()
