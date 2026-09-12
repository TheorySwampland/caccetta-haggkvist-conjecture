"""Independent fixed suppression acceptance; standard library, no optimizer.

Finite scope: frozen bank record1 only; the completed original and corrected
independent-set domain only; all recorded shortcut packing witnesses; the
seven original heuristic winners and their literal positive-support cycles.
An independent include/exclude enumeration verifies coverage and original
tie breaks. It does not select a new target or solve a packing maximum.
Two prescribed cycle calibrations check the exact girth formula and retained
loops. No generator imports, LP calls, support search, or new parent trials.

The checker refuses an existing result and has one60-second wall deadline.
Incomplete inputs or an interrupted acceptance do not receive a full-domain
conclusion. The conclusion concerns full shortcut row systems, not arbitrary
induced graphs whose girth could increase.

Execute only after root review, from the unit:
  uv run --python 3.13.2 python work/direction_suppression_accept.py
"""

from collections import Counter, deque
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import platform
import resource
import signal
import sys
import time
import traceback


ROOT = Path(__file__).resolve().parent
INPUT_NAMES = ("new_fractional_result.json", "direction_suppression.json", "direction_suppression_correction.json")
PARENT_ADJACENCY_SHA = "a28b8a0e7d50bdfbd962cd4e0ebbd6c681bc30c9cd4883f7376c2dadcd87ab25"
SECONDS = 60


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def graph_digest(graph):
    return sha256(json.dumps(graph, separators=(",", ":")).encode()).hexdigest()


def validate_graph(graph):
    n = len(graph)
    assert n > 0
    assert all(row == sorted(set(row)) for row in graph)
    assert all(isinstance(v, int) and not isinstance(v, bool) and 0 <= v < n for row in graph for v in row)
    # Loops are deliberately accepted here and counted by the girth checker.


def graph_girth(graph):
    """Shortest return to every start, using independent ordinary BFS."""
    answer = None
    for root in range(len(graph)):
        distance = [-1] * len(graph)
        distance[root] = 0
        pending = deque([root])
        while pending:
            u = pending.popleft()
            for v in graph[u]:
                if v == root:
                    length = distance[u] + 1
                    answer = length if answer is None else min(answer, length)
                if distance[v] < 0:
                    distance[v] = distance[u] + 1
                    pending.append(v)
    return answer


def reachable(graph, root):
    seen = {root}
    pending = [root]
    while pending:
        u = pending.pop()
        new = set(graph[u]) - seen
        seen.update(new)
        pending.extend(new)
    return seen


def graph_info(graph):
    validate_graph(graph)
    n = len(graph)
    incoming = [[u for u, row in enumerate(graph) if v in row] for v in range(n)]
    return {
        "n": n, "arc_count": sum(map(len, graph)),
        "outdegree": list(map(len, graph)), "indegree": list(map(len, incoming)),
        "girth": graph_girth(graph),
        "strongly_connected": len(reachable(graph, 0)) == n and len(reachable(incoming, 0)) == n,
        "adjacency_sha256": graph_digest(graph),
    }


def primal_check(graph, x):
    assert len(x) == len(graph) and all(value >= 0 for value in x)
    masses = [sum((x[v] for v in row), Fraction(0)) for row in graph]
    assert all(value >= 1 for value in masses)
    return masses


def dual_check(graph, y):
    assert len(y) == len(graph) and all(value >= 0 for value in y)
    loads = [sum((y[u] for u, row in enumerate(graph) if v in row), Fraction(0)) for v in range(len(graph))]
    assert all(value <= 1 for value in loads)
    return loads


def exact_certificate(graph, x, y):
    row_mass = primal_check(graph, x)
    column_load = dual_check(graph, y)
    assert sum(x) == sum(y)
    assert all(y[u] * (row_mass[u] - 1) == 0 for u in range(len(graph)))
    assert all(x[v] * (1 - column_load[v]) == 0 for v in range(len(graph)))
    return {"primal": list(map(str, x)), "dual": list(map(str, y)), "optimum": str(sum(x)), "checked_with": "fractions.Fraction; Ax>=1,A^Ty<=1,equal objectives"}


def reconstruct_shortcut(parent, deleted):
    """Direct edge predicate, rather than the generator's neighborhood union."""
    assert deleted == tuple(sorted(set(deleted)))
    n = len(parent)
    assert all(0 <= s < n for s in deleted)
    removed = set(deleted)
    old_rows = list(map(set, parent))
    assert all(not old_rows[s].intersection(removed) for s in deleted)
    labels = [v for v in range(n) if v not in removed]
    graph = []
    for u in labels:
        row = []
        for index, v in enumerate(labels):
            if v in old_rows[u] or any(s in old_rows[u] and v in old_rows[s] for s in deleted):
                row.append(index)
        graph.append(row)
    return labels, graph


def independent_sets(parent):
    """Binary include/exclude recursion, independent of recorded DFS order."""
    n = len(parent)
    conflict = [1 << u for u in range(n)]
    for u, row in enumerate(parent):
        for v in row:
            conflict[u] |= 1 << v
            conflict[v] |= 1 << u

    def recurse(available, chosen):
        if available == 0:
            yield tuple(v for v in range(n) if chosen & (1 << v))
            return
        low = available & -available
        u = low.bit_length() - 1
        yield from recurse(available ^ low, chosen)
        yield from recurse(available & ~conflict[u], chosen | low)

    yield from recurse((1 << n) - 1, 0)


def shortcut_diagnostics(parent, x, y, deleted):
    labels, graph = reconstruct_shortcut(parent, deleted)
    inherited = [x[v] for v in labels]
    row_mass = primal_check(graph, inherited)
    info = graph_info(graph)
    assert info["strongly_connected"] and info["girth"] is not None
    assert 6 <= info["girth"] <= 12
    assert sum(inherited) >= info["girth"]
    old_owners = [v for v in labels if y[v] == 1]
    index = {label: i for i, label in enumerate(labels)}
    overlaps = [[u, v] for i, u in enumerate(old_owners) for v in old_owners[i + 1:]
                if set(graph[index[u]]).intersection(graph[index[v]])]
    item = {
        "deleted": list(deleted), "labels": labels, "adjacency": graph,
        "girth": info["girth"], "inherited_primal": list(map(str, inherited)),
        "inherited_mass": str(sum(inherited)), "row_surplus": str(sum(row_mass) - len(graph)),
        "surviving_old_packing_owner": old_owners, "old_packing_overlap_pair": overlaps,
    }
    return item, info


def packing_dual(graph, labels, owners, parent_dual):
    assert isinstance(owners, list) and len(owners) == len(set(owners))
    assert all(v in labels and parent_dual[v] == 1 for v in owners)
    index = {v: u for u, v in enumerate(labels)}
    used = set()
    for owner in owners:
        heads = set(graph[index[owner]])
        assert heads and not heads.intersection(used)
        used.update(heads)
    dual = [Fraction(int(label in owners)) for label in labels]
    dual_check(graph, dual)
    assert sum(dual) == len(owners)
    return dual


def inherited_support_cycle(item):
    graph, labels = item["adjacency"], item["labels"]
    inherited = list(map(Fraction, item["inherited_primal"]))
    support = [i for i, value in enumerate(inherited) if value > 0]
    index = {u: i for i, u in enumerate(support)}
    induced = [[index[v] for v in graph[u] if v in index] for u in support]
    support_labels = [labels[u] for u in support]
    info = graph_info(induced)
    h = item["girth"]
    assert len(support) == h and all(inherited[u] == 1 for u in support)
    assert all(value == 1 for value in info["outdegree"] + info["indegree"])
    assert info["strongly_connected"] and info["girth"] == h
    cycle = [0]
    for _ in range(1, h):
        cycle.append(induced[cycle[-1]][0])
    assert len(set(cycle)) == h and induced[cycle[-1]] == [0]
    cert = exact_certificate(induced, [Fraction(1)] * h, [Fraction(1)] * h)
    return {"labels": support_labels, "adjacency": induced, "cycle": cycle, "graph": info, "certificate": cert,
            "scope": "Literal inherited positive support only; no induced-support optimization or broader exclusion"}


def calibrate(original_calibration):
    records = []
    for n, deleted in ((12, tuple(range(0, 12, 2))), (2, (0,))):
        cycle = [[(u + 1) % n] for u in range(n)]
        labels, graph = reconstruct_shortcut(cycle, deleted)
        surviving_length = n - len(deleted)
        expected = [[(u + 1) % surviving_length] for u in range(surviving_length)]
        assert graph == expected and graph_girth(graph) == surviving_length
        # A simple directed n-cycle has exactly one original simple cycle.
        assert surviving_length == len(set(range(n)) - set(deleted))
        cert = exact_certificate(graph, [Fraction(1)] * surviving_length, [Fraction(1)] * surviving_length)
        assert Fraction(cert["optimum"]) - (surviving_length - 1) == 1
        records.append({"parent_cycle_length": n, "deleted": list(deleted), "labels": labels, "adjacency": graph,
                        "girth": surviving_length, "exact_cycle_formula_checked": True, "certificate": cert})
    c = records[0]
    assert original_calibration["deleted"] == c["deleted"]
    assert original_calibration["labels"] == c["labels"] and original_calibration["adjacency"] == c["adjacency"]
    assert original_calibration["girth"] == 6 and Fraction(original_calibration["inherited_mass"]) == 6
    assert list(map(Fraction, original_calibration["inherited_primal"])) == [1] * 6
    assert Fraction(original_calibration["row_surplus"]) == 0
    assert original_calibration["surviving_old_packing_owner"] == c["labels"]
    assert original_calibration["old_packing_overlap_pair"] == []
    assert records[1]["adjacency"] == [[0]], "suppression loops must be retained"
    return records


def check_source_binding(data):
    checked = {}
    for name, expected in data["source_sha256"].items():
        assert Path(name).name == name
        actual = digest(ROOT / name)
        assert actual == expected, ("source binding", name, expected, actual)
        checked[name] = actual
    return checked


def accept(bank, original, correction, report):
    assert original["status"] == correction["status"] == "COMPLETE"
    assert original["parent_record"] == 1
    assert original["lp_calls"] == correction["lp_calls"] == 0
    report["original_source_binding"] = check_source_binding(original)
    report["correction_source_binding"] = check_source_binding(correction)
    parent_record = bank["record"][1]
    parent = parent_record["adjacency"]
    assert parent == original["parent_adjacency"]
    assert original["parent_certificate"] == parent_record["fractional_domination"]
    assert graph_digest(parent) == parent_record["adjacency_sha256"] == PARENT_ADJACENCY_SHA
    parent_info = graph_info(parent)
    assert parent_info["n"] == 24 and parent_info["arc_count"] == 114
    assert parent_info["girth"] == 12 and parent_info["strongly_connected"]
    x = list(map(Fraction, original["parent_certificate"]["primal"]))
    y = list(map(Fraction, original["parent_certificate"]["dual"]))
    assert x == y == [Fraction(int(v >= 12)) for v in range(24)]
    assert Fraction(original["parent_certificate"]["optimum"]) == 12
    report["parent"] = {"graph": parent_info, "certificate": exact_certificate(parent, x, y)}
    report["calibration"] = calibrate(original["calibration"])

    records = correction["record"]
    claimed_count = original["completed_independent_set_count"]
    assert claimed_count == correction["completed_independent_set_count"] == len(records)
    assert 0 < claimed_count <= 20000
    assert original["limit"] == correction["limit"] == {"subset": 20000, "seconds": 60}
    by_deleted = {}
    for record in records:
        deleted = tuple(record["deleted"])
        assert deleted == tuple(sorted(set(deleted))) and deleted not in by_deleted
        by_deleted[deleted] = record
    assert correction["selected"] == []
    seen, histogram, winners, winner_keys = set(), Counter(), {}, {}
    minimum_gap_lower_bound = None
    for deleted in independent_sets(parent):
        # Never construct an unrecorded graph beyond the claimed completed domain.
        assert deleted in by_deleted and deleted not in seen
        assert len(seen) < claimed_count
        record = by_deleted[deleted]
        item, info = shortcut_diagnostics(parent, x, y, deleted)
        h = item["girth"]
        assert record["girth"] == h
        assert Fraction(record["inherited_mass"]) == Fraction(item["inherited_mass"])
        owners = record["blocking_packing_owner"]
        assert owners is not None and len(owners) == h
        dual = packing_dual(item["adjacency"], item["labels"], owners, y)
        lower_gap = sum(dual) - (h - 1)
        assert lower_gap == 1
        minimum_gap_lower_bound = lower_gap if minimum_gap_lower_bound is None else min(minimum_gap_lower_bound, lower_gap)
        key = (Fraction(item["inherited_mass"]), -Fraction(item["row_surplus"]), deleted)
        if h not in winner_keys or key < winner_keys[h]:
            winner_keys[h], winners[h] = key, (item, info)
        seen.add(deleted)
        histogram[h] += 1
        report["independent_set_checks_completed"] = len(seen)
    assert seen == set(by_deleted) and len(seen) == claimed_count
    assert {str(h): n for h, n in sorted(histogram.items())} == original["girth_histogram"]
    expected_histogram = [{"girth": h, "eligible": False, "count": count} for h, count in sorted(histogram.items())]
    assert expected_histogram == correction["histogram"]
    assert [winners[h][0] for h in sorted(winners, reverse=True)] == original["selected"]

    selected_proofs = []
    for h in sorted(winners, reverse=True):
        item, info = winners[h]
        assert Fraction(item["inherited_mass"]) == h
        assert item["old_packing_overlap_pair"] == []
        owners = item["surviving_old_packing_owner"]
        assert len(owners) == h
        dual = packing_dual(item["adjacency"], item["labels"], owners, y)
        primal = list(map(Fraction, item["inherited_primal"]))
        selected_proofs.append({"deleted": item["deleted"], "labels": item["labels"], "adjacency": item["adjacency"],
                                "graph": info, "certificate": exact_certificate(item["adjacency"], primal, dual),
                                "exact_gap": "1", "old_packing_owner": owners,
                                "positive_support_cycle": inherited_support_cycle(item)})
    report.update(
        selected_exact_certificate=selected_proofs,
        independent_set_domain_complete=True,
        independent_set_count=len(seen),
        girth_histogram={str(h): count for h, count in sorted(histogram.items())},
        original_tie_break_winners_verified=True,
        correction_blocking_packing_checks=len(seen),
        correction_eligible_count=0,
        all_shortcuts_strongly_connected=True,
        minimum_full_row_gap_lower_bound=str(minimum_gap_lower_bound),
        correction_scope="Every independent-set suppression of frozen parent record1 has ordinary full-row cover at least its actual girth. This does not exclude arbitrary induced graphs with higher girth, other row systems, or other parents",
    )


def main():
    if sys.version_info[:3] != (3, 13, 2):
        raise SystemExit("Use pinned Python3.13.2 through uv")
    output = Path(__file__).with_suffix(".json")
    if output.exists():
        raise SystemExit("Refusing a second acceptance: result already exists")
    report = {"status": "RUNNING", "finite_scope": __doc__, "python": platform.python_version(),
              "implementation": platform.python_implementation(), "platform": platform.platform(),
              "source_sha256": digest(Path(__file__)), "command": "uv run --python 3.13.2 python work/direction_suppression_accept.py",
              "cwd": str(Path.cwd()), "limit_seconds": SECONDS, "optimizer_calls": 0, "generator_imports": 0,
              "acceptance_runs": 1, "independent_set_checks_completed": 0,
              "started_utc": datetime.now(timezone.utc).isoformat()}
    output.write_text(json.dumps(report, indent=2) + "\n")

    def time_limit(signum, frame):
        raise TimeoutError("The fixed60-second acceptance limit was reached")

    signal.signal(signal.SIGALRM, time_limit)
    start, cpu_start = time.perf_counter(), time.process_time()
    signal.setitimer(signal.ITIMER_REAL, SECONDS)
    try:
        loaded = [json.loads((ROOT / name).read_text()) for name in INPUT_NAMES]
        report["input_sha256"] = {name: digest(ROOT / name) for name in INPUT_NAMES}
        if loaded[1]["status"] != "COMPLETE" or loaded[2]["status"] != "COMPLETE":
            report.update(status="INCOMPLETE", interpretation="Input enumeration is incomplete; no full-domain acceptance or exclusion is claimed")
        else:
            accept(*loaded, report)
            assert all(digest(ROOT / name) == value for name, value in report["input_sha256"].items())
            report.update(status="ACCEPTED", inputs_unchanged=True,
                          interpretation="All recorded independent suppressions of the one frozen parent have full-row cover>=actual girth; the original seven winners and their literal inherited support cycles have exact gap1. No optimizer was used, and no broader induced-graph or parent exclusion is claimed")
    except (TimeoutError, FileNotFoundError):
        report.update(status="INCOMPLETE", error=traceback.format_exc(), interpretation="Acceptance incomplete; no full-domain conclusion")
    except Exception:
        report.update(status="FAILED", error=traceback.format_exc(), interpretation="Independent acceptance failed; inspect the recorded error")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    report["elapsed_seconds"] = time.perf_counter() - start
    report["cpu_seconds"] = time.process_time() - cpu_start
    report["maximum_resident_set_size_native"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report["maximum_resident_set_size_unit"] = "bytes on macOS, kibibytes on Linux"
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "elapsed_seconds", "independent_set_checks_completed", "interpretation")}, indent=2))
    if report["status"] != "ACCEPTED":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
