"""One fixed H_3(4) fusion diagnostic; --check verifies retained certificates."""

from __future__ import annotations

import argparse
from collections import Counter, deque
from fractions import Fraction as F
import json
from pathlib import Path
import time


DEST = Path(__file__).with_suffix(".json")


def parent():
    rows = [{(i + 1) % 4} for i in range(4)]
    for _ in range(2):
        old = [set(row) for row in rows]
        n = len(old)
        rows = [set(row) for row in old]
        for owner in range(n):
            first = len(rows)
            rows[owner].add(first)
            for j in range(4):
                rows.append(old[owner] | {first + (j + 1) % 4})
    return rows


def distances(rows, root):
    dist = {root: 0}
    queue = deque([root])
    while queue:
        u = queue.popleft()
        for v in sorted(rows[u]):
            if v not in dist:
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


def girth(rows):
    best = len(rows) + 1
    for u in range(len(rows)):
        dist = distances(rows, u)
        best = min([best] + [dist[v] + 1 for v, row in enumerate(rows)
                            if u in row and v in dist])
    return best


def root_cut(rows, root):
    """Integral node splitting, augment at most three units, return a min cut."""
    size = 2 * len(rows)
    graph = [[] for _ in range(size)]

    def edge(u, v, capacity):
        graph[u].append([v, capacity, len(graph[v])])
        graph[v].append([u, 0, len(graph[u]) - 1])

    for u, row in enumerate(rows):
        if u != root:
            edge(2 * u, 2 * u + 1, 1)
        for v in sorted(row):
            edge(2 * u + 1, 2 * v, 3)
    source, sink = 2 * root + 1, 2 * root
    value = 0
    while value < 3:
        pred = {source: None}
        queue = deque([source])
        while queue and sink not in pred:
            u = queue.popleft()
            for index, (v, capacity, _) in enumerate(graph[u]):
                if capacity and v not in pred:
                    pred[v] = (u, index)
                    queue.append(v)
        if sink not in pred:
            cut = [u for u in range(len(rows)) if u != root
                   and 2 * u in pred and 2 * u + 1 not in pred]
            assert len(cut) == value
            return value, cut
        v = sink
        while v != source:
            u, index = pred[v]
            target, _, reverse = graph[u][index]
            graph[u][index][1] -= 1
            graph[target][reverse][1] += 1
            v = u
        value += 1
    return value, None


def all_root_cut(rows):
    cuts, values = [], []
    for root in range(len(rows)):
        value, cut = root_cut(rows, root)
        if value == 3:
            return None, {"root": root, "packing_lower_bound": 3}
        cuts.append(cut)
        values.append(value)
    return {"cut": cuts, "packing_number": values}, None


def fusion(rows, clusters, pair):
    a, b = pair
    retained = [u for u in range(len(rows)) if u != b]
    renumber = {u: i for i, u in enumerate(retained)}
    renumber[b] = renumber[a]
    newrows = [set() for _ in retained]
    newclusters = [[] for _ in retained]
    for u, row in enumerate(rows):
        nu = renumber[u]
        newclusters[nu].extend(clusters[u])
        newrows[nu].update(renumber[v] for v in row)
    assert all(u not in row for u, row in enumerate(newrows))
    return newrows, [sorted(block) for block in newclusters]


def cover(rows):
    import numpy as np
    from scipy.optimize import linprog

    n = len(rows)
    matrix = np.zeros((n, n))
    for u, row in enumerate(rows):
        for v in row:
            matrix[u, v] = 1
    solved = linprog(np.ones(n), A_ub=-matrix, b_ub=-np.ones(n),
                     bounds=(0, None), method="highs")
    assert solved.success, solved.message
    primal = [F(float(z)).limit_denominator(10**7) for z in solved.x]
    dual = [F(float(-z)).limit_denominator(10**7)
            for z in solved.ineqlin.marginals]
    verify_cover(rows, primal, dual)
    support = [u for u, z in enumerate(primal) if z > 0]
    labels = {u: j for j, u in enumerate(support)}
    induced = [{labels[v] for v in rows[u] if v in labels} for u in support]
    return {"mass": str(sum(primal)), "primal": list(map(str, primal)),
            "dual": list(map(str, dual)), "positive_support": support,
            "support_girth": girth(induced),
            "support_row": [sorted(row) for row in induced]}


def verify_cover(rows, primal, dual):
    assert all(z >= 0 for z in primal + dual)
    assert all(sum(primal[v] for v in row) >= 1 for row in rows)
    assert all(sum(dual[u] for u, row in enumerate(rows) if v in row) <= 1
               for v in range(len(rows)))
    assert sum(primal) == sum(dual)


def snapshot(rows, clusters, cuts, index):
    n = len(rows)
    g = girth(rows)
    return {"index": index, "n": n, "arc_count": sum(map(len, rows)),
            "outdegree_histogram": dict(sorted(Counter(map(len, rows)).items())),
            "girth": g, "row": [sorted(row) for row in rows],
            "cluster": clusters, "local_cycle": cuts,
            "cover": cover(rows), "uniform_feasible_mass": str(F(n, 3)),
            "integer_slack_at_r3": n - 3 * (g - 1)}


def check_cut(rows, root, cut):
    assert root not in cut and len(cut) <= 2
    seen = set(cut)
    queue = deque(sorted(rows[root] - seen))
    while queue:
        u = queue.popleft()
        assert u != root, (root, cut)
        if u in seen:
            continue
        seen.add(u)
        queue.extend(sorted(rows[u] - seen))


def verify_record(record):
    for data in record["accepted"]:
        rows = list(map(set, data["row"]))
        assert len(rows) == data["n"]
        assert all(u not in row and len(row) >= 3 for u, row in enumerate(rows))
        assert girth(rows) == data["girth"] == 4
        assert sorted(z for block in data["cluster"] for z in block) == list(range(100))
        for root, cut in enumerate(data["local_cycle"]["cut"]):
            check_cut(rows, root, set(cut))
        cert = data["cover"]
        verify_cover(rows, list(map(F, cert["primal"])), list(map(F, cert["dual"])))
        assert sum(map(F, cert["primal"])) == F(cert["mass"])
    assert record["accepted"][0]["row"] == [sorted(row) for row in parent()]


def run():
    # Import compilation/dependency setup is excluded; all graph/LP work is timed.
    import scipy
    start = time.monotonic()
    rows = parent()
    clusters = [[u] for u in range(len(rows))]
    cuts, failure = all_root_cut(rows)
    assert failure is None
    record = {"domain": {"parent": "H_3(4), two literal private C4 attachments to C4",
                         "proposal_cap": 20, "compute_seconds": 60,
                         "selection": "At each accepted graph, lexicographic unordered pairs; require both directed distances at least 4 and no common predecessor. Previously proposed original-cluster pairs are skipped. Every accepted proposal becomes the next parent.",
                         "acceptance": "girth exactly 4, minimum outdegree at least 3, every root has a cut of size at most 2, exact rational primal/dual cover certificate"},
              "scipy_version": scipy.__version__, "accepted": [], "proposal": []}
    record["accepted"].append(snapshot(rows, clusters, cuts, 0))
    proposed = set()
    filter_count = Counter()
    while len(record["proposal"]) < 20 and time.monotonic() - start < 60:
        n = len(rows)
        dist = [distances(rows, u) for u in range(n)]
        chosen = None
        for a in range(n):
            for b in range(a + 1, n):
                key = (tuple(clusters[a]), tuple(clusters[b]))
                if key in proposed:
                    continue
                if min(dist[a].get(b, n + 1), dist[b].get(a, n + 1)) < 4:
                    filter_count["distance_below_four"] += 1
                    continue
                if any(a in row and b in row for row in rows):
                    filter_count["common_predecessor_no_uniform_mass_saving"] += 1
                    continue
                chosen = a, b, key
                break
            if chosen:
                break
        if chosen is None:
            record["stop"] = "no eligible pair"
            break
        a, b, key = chosen
        proposed.add(key)
        child, newclusters = fusion(rows, clusters, (a, b))
        childcuts, failure = all_root_cut(child)
        proposal = {"index": len(record["proposal"]) + 1,
                    "parent_index": record["accepted"][-1]["index"],
                    "pair": [a, b], "original_cluster_pair": [list(z) for z in key],
                    "directed_distance": [dist[a][b], dist[b][a]],
                    "uniform_mass_saving": "1/3"}
        if failure:
            proposal.update({"status": "rejected", "reason": "three openly disjoint rooted cycles", "failure": failure})
        else:
            data = snapshot(child, newclusters, childcuts, proposal["index"])
            assert data["girth"] == 4 and min(map(len, child)) >= 3
            proposal.update({"status": "accepted", "n": len(child),
                             "cover_mass": data["cover"]["mass"]})
            record["accepted"].append(data)
            rows, clusters = child, newclusters
        record["proposal"].append(proposal)
    if "stop" not in record:
        record["stop"] = "proposal cap" if len(record["proposal"]) == 20 else "compute cap"
    record["filter_encounter_count"] = dict(filter_count)
    record["elapsed_seconds"] = time.monotonic() - start
    verify_record(record)
    DEST.write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"proposal": len(record["proposal"]), "accepted_fusion": len(record["accepted"]) - 1,
                      "final_n": len(rows), "stop": record["stop"],
                      "elapsed_seconds": record["elapsed_seconds"],
                      "cover_mass": record["accepted"][-1]["cover"]["mass"]}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        data = json.loads(DEST.read_text())
        verify_record(data)
        print("Retained adjacency, girth, root cuts, and rational cover certificates pass.")
    else:
        run()
