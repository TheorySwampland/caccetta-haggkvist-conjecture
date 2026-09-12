"""Check one prescribed converse/block-reflection calibration, without optimization."""

from collections import deque
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import time


START = time.monotonic()
CAP = 60


def check_time():
    assert time.monotonic() - START < CAP, "fixed 60-second cap exceeded"


def matmul(a, b):
    check_time()
    cols = list(zip(*b))
    return [[sum(x * y for x, y in zip(row, col)) for col in cols] for row in a]


def matrix(labels, arcs):
    return [[int(v in arcs[u]) for v in labels] for u in labels]


def traces(a):
    power = a
    result = []
    for length in range(1, len(a) + 1):
        result.append(sum(power[i][i] for i in range(len(a))))
        if length < len(a):
            power = matmul(power, a)
    return result


def inspect(labels, arcs, primal, dual):
    check_time()
    assert set(labels) == set(arcs) == set(primal) == set(dual)
    assert all(arcs[v] and v not in arcs[v] for v in labels)
    assert all(not (u in arcs[v]) for u in labels for v in arcs[u])
    assert all(w >= 0 for w in list(primal.values()) + list(dual.values()))
    pload = {v: sum(primal[w] for w in arcs[v]) for v in labels}
    dload = {v: sum(dual[u] for u in labels if v in arcs[u]) for v in labels}
    assert all(w >= 1 for w in pload.values())
    assert all(w <= 1 for w in dload.values())
    mass = sum(primal.values())
    assert mass == sum(dual.values())
    girth = len(labels) + 1
    for source in labels:
        dist = {source: 0}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v in arcs[u]:
                if v == source:
                    girth = min(girth, dist[u] + 1)
                if v not in dist:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        assert len(dist) == len(labels), "not strongly connected"
    adjacency = {v: sorted(arcs[v]) for v in labels}
    encoded = json.dumps(adjacency, sort_keys=True, separators=(",", ":")).encode()
    return {
        "order": len(labels),
        "arc_count": sum(map(len, arcs.values())),
        "minimum_outdegree": min(map(len, arcs.values())),
        "girth": girth,
        "strongly_connected": True,
        "cover": str(mass),
        "cover_gap": str(mass - (girth - 1)),
        "adjacency": adjacency,
        "adjacency_sha256": sha256(encoded).hexdigest(),
        "primal": {v: str(primal[v]) for v in labels},
        "dual": {v: str(dual[v]) for v in labels},
        "primal_load": {v: str(pload[v]) for v in labels},
        "dual_load": {v: str(dload[v]) for v in labels},
    }


def induced(labels, arcs, selected):
    subset = set(selected)
    return selected, {v: arcs[v] & subset for v in selected}


def expand(labels, arcs, primal, dual):
    fibers = {}
    for v in labels:
        size = 6 * primal[v]
        assert size.denominator == 1 and size > 0
        fibers[v] = [f"{v}:{i}" for i in range(int(size))]
    new_labels = [clone for v in labels for clone in fibers[v]]
    new_arcs = {
        clone: {target for w in arcs[v] for target in fibers[w]}
        for v in labels for clone in fibers[v]
    }
    new_primal = {clone: primal[v] / len(fibers[v]) for v in labels for clone in fibers[v]}
    new_dual = {clone: dual[v] / len(fibers[v]) for v in labels for clone in fibers[v]}
    assert all(len(row) == 6 for row in new_arcs.values())
    return inspect(new_labels, new_arcs, new_primal, new_dual)


def main():
    patterns = {f"s{i}": {i} for i in range(1, 4)}
    patterns.update({f"t{a}": {1, 2, 3} for a in range(1, 4)})
    patterns.update({f"p{i}{a}": {i, 4} for i in range(1, 4) for a in range(1, 3)})
    xlabels = list(patterns)
    ylabels = [f"q{i}" for i in range(1, 5)]
    labels = xlabels + ylabels
    control = {v: set() for v in labels}
    for x, subset in patterns.items():
        for i in range(1, 5):
            source, target = (x, f"q{i}") if i in subset else (f"q{i}", x)
            control[source].add(target)
    switched = {v: {u for u in labels if v in control[u]} for v in labels}
    assert all(sum(i in subset for subset in patterns.values()) == 6 for i in range(1, 5))
    a = matrix(labels, control)
    b = matrix(labels, switched)
    scaled_s = [
        [(int(i < 12 and j < 12) - 6 * int(i == j)) if i < 12 else 6 * int(i == j)
         for j in range(16)]
        for i in range(16)
    ]
    assert matmul(scaled_s, scaled_s) == [[36 * int(i == j) for j in range(16)] for i in range(16)]
    assert matmul(matmul(scaled_s, a), scaled_s) == [[36 * value for value in row] for row in b]
    control_traces, switched_traces = traces(a), traces(b)
    assert control_traces == switched_traces
    assert next(i for i, value in enumerate(control_traces, 1) if value) == 4
    xp, yp = [{v: F(0) for v in labels} for _ in range(2)]
    xq, yq = [{v: F(0) for v in labels} for _ in range(2)]
    for i in range(1, 4):
        xp[f"s{i}"], yp[f"s{i}"] = F(1, 2), F(1)
        xp[f"q{i}"], yp[f"q{i}"] = F(1), F(1, 2)
        xq[f"p{i}1"], yq[f"p{i}1"] = F(1, 3), F(1, 2)
        xq[f"q{i}"], yq[f"q{i}"] = F(1, 2), F(1, 3)
    xq["t1"], yq["t1"] = F(2, 3), F(1)
    xq["q4"], yq["q4"] = F(1), F(2, 3)
    records = {}
    for name, arcs, primal, dual, cycle in [
        ("control", control, xp, yp, ["s1", "q1", "s2", "q2"]),
        ("switched", switched, xq, yq, ["p11", "q2", "p21", "q1"]),
    ]:
        records[name] = inspect(labels, arcs, primal, dual)
        selected = [v for v in labels if primal[v] > 0]
        support_labels, support_arcs = induced(labels, arcs, selected)
        support_primal = {v: primal[v] for v in selected}
        support_dual = {v: dual[v] for v in selected}
        assert all(support_dual[v] > 0 for v in selected)
        support = inspect(support_labels, support_arcs, support_primal, support_dual)
        assert set(support["primal_load"].values()) == {"1"}
        assert set(support["dual_load"].values()) == {"1"}
        records[f"{name}_support"] = support
        records[f"{name}_expansion"] = expand(support_labels, support_arcs, support_primal, support_dual)
        cycle_labels, cycle_arcs = induced(labels, arcs, cycle)
        assert all(cycle_arcs[v] == {cycle[(i + 1) % 4]} for i, v in enumerate(cycle))
        records[f"{name}_cycle"] = inspect(cycle_labels, cycle_arcs, dict.fromkeys(cycle, F(1)), dict.fromkeys(cycle, F(1)))
    assert records["control_expansion"]["order"] == 27
    assert records["switched_expansion"]["order"] == 25
    result = {
        "scope": "one prescribed pair; no enumeration, optimizer, or target search",
        "wall_cap_seconds": CAP,
        "elapsed_seconds": time.monotonic() - START,
        "integer_scaled_similarity_checked": True,
        "closed_walk_traces_through_order": control_traces,
        "converse_special_case": True,
        "full_cover_saving": "1/3",
        "best_retained_girth_four_cover_both": "4",
        "retained_tradeoff_improved": False,
        "checker_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "graphs": records,
    }
    check_time()
    destination = Path(__file__).with_suffix(".json")
    destination.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "graphs"}, sort_keys=True))


if __name__ == "__main__":
    main()
