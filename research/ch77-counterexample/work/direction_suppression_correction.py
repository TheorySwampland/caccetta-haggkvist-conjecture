"""One same-domain correction of the fixed shortcut selection heuristic."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
import hashlib
import json
from pathlib import Path
import platform
import signal
import time

from direction_suppression import candidate

ROOT = Path(__file__).resolve().parent


def blocking_packing(item):
    index = {v: u for u, v in enumerate(item["labels"])}
    rows = {v: set(item["adjacency"][index[v]])
            for v in item["surviving_old_packing_owner"]}
    for owners in combinations(rows, item["girth"]):
        union = set()
        for u in owners:
            if union.intersection(rows[u]):
                break
            union.update(rows[u])
        else:
            return list(owners)
    return None


def run():
    output = ROOT / "direction_suppression_correction.json"
    if output.exists():
        raise FileExistsError(output)
    before = time.monotonic()
    original = json.loads((ROOT / "direction_suppression.json").read_text())
    graph = original["parent_adjacency"]
    primal = list(map(F, original["parent_certificate"]["primal"]))
    dual = list(map(F, original["parent_certificate"]["dual"]))
    conflict = [set(row) for row in graph]
    for u, row in enumerate(graph):
        for v in row:
            conflict[v].add(u)
    records = []
    winners = {}
    keys = {}
    histogram = Counter()
    status = "COMPLETE"

    class Limit(Exception):
        pass

    def alarm(signum, frame):
        raise Limit("wall_limit")

    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(60)

    def visit(deleted, available):
        if len(records) >= 20000:
            raise Limit("subset_limit")
        item = candidate(graph, primal, dual, deleted)
        packing = blocking_packing(item)
        h = item["girth"]
        key = (F(item["inherited_mass"]), -F(item["row_surplus"]), deleted)
        old_mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGALRM})
        try:
            records.append({"deleted": list(deleted), "girth": h,
                            "inherited_mass": item["inherited_mass"],
                            "blocking_packing_owner": packing})
            histogram[(h, packing is None)] += 1
            if packing is None and (h not in keys or key < keys[h]):
                keys[h] = key
                winners[h] = item
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, old_mask)
        for i, v in enumerate(available):
            visit(deleted + (v,), [w for w in available[i + 1:] if w not in conflict[v]])

    try:
        visit((), list(range(len(graph))))
    except Limit as error:
        status = str(error)
    finally:
        signal.alarm(0)
    result = {
        "status": status, "record": records,
        "completed_independent_set_count": len(records),
        "histogram": [{"girth": h, "eligible": eligible, "count": count}
                      for (h, eligible), count in sorted(histogram.items())],
        "selected": [winners[h] for h in sorted(winners, reverse=True)],
        "limit": {"subset": 20000, "seconds": 60},
        "elapsed_seconds": time.monotonic() - before,
        "python": platform.python_version(), "lp_calls": 0,
        "source_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                          for name in ["direction_suppression_correction.py",
                                       "direction_suppression_correction.md",
                                       "direction_suppression.py", "direction_suppression.json"]},
    }
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in [
        "status", "completed_independent_set_count", "histogram", "elapsed_seconds"]}))


if __name__ == "__main__":
    run()
