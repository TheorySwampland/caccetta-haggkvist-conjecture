"""Exact component extraction of the one accepted terminal descent graph.

No graph search, optimizer, or generator import. A positive overlap recognition
is checked entry by entry; failure of the recognition rule proves no exclusion.
"""

from __future__ import annotations

from collections import deque
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import signal
import time


HERE = Path(__file__).resolve().parent
RESULT_SHA = "b8e934e939907a08b1b0f7f9ea282df92db871777ca1c66ef619f631c15928f9"
ACCEPTANCE_SHA = "d2788ef33053f36206f4681df4bc22a7d413107ccabb7c677f3a9dc431c8759b"
VERIFIER_SHA = "239c66021ca73a0dfe71f0f6399b6f5f7aad8fc625183bfde834a68df9e123dc"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reachability(rows):
    result = []
    for root in range(len(rows)):
        seen, todo = {root}, deque([root])
        while todo:
            for target in rows[todo.popleft()]:
                if target not in seen:
                    seen.add(target)
                    todo.append(target)
        result.append(seen)
    return result


def recognize(rows, degree):
    sets = list(map(set, rows))
    domains = [[v for v in row if len(sets[u] & sets[v]) == degree - 1] for u, row in enumerate(rows)]
    if any(len(domain) != 1 for domain in domains):
        return {"status": "UNRECOGNIZED_BY_OVERLAP_RULE", "successor_domains": domains}
    successor = [domain[0] for domain in domains]
    order, seen, vertex = [], set(), 0
    while vertex not in seen:
        seen.add(vertex)
        order.append(vertex)
        vertex = successor[vertex]
    if vertex != 0 or len(order) != len(rows):
        return {"status": "UNRECOGNIZED_BY_OVERLAP_RULE", "successor": successor, "orbit": order}
    m = len(rows)
    if any(sets[u] != {order[(i + step) % m] for step in range(1, degree + 1)} for i, u in enumerate(order)):
        return {"status": "UNRECOGNIZED_BY_OVERLAP_RULE", "successor": successor, "orbit": order}
    return {"status": "EXACT_CONSECUTIVE_STEP_CIRCULANT", "order": m, "degree": degree,
            "cyclic_order_in_component_labels": order, "successor": successor,
            "verification": "Every complete outgoing row equals the next degree vertices in the displayed cycle."}


def examine():
    result_path = HERE / "direction_return_finish.json"
    acceptance_path = HERE / "direction_return_finish_accept.json"
    check(digest(result_path) == RESULT_SHA, "terminal result changed")
    check(digest(acceptance_path) == ACCEPTANCE_SHA, "terminal acceptance changed")
    saved = json.loads(result_path.read_text())
    acceptance = json.loads(acceptance_path.read_text())
    check(acceptance["status"] == "ACCEPTED" and acceptance["generator_record_sha256"] == RESULT_SHA,
          "input lacks bound independent acceptance")
    check(digest(HERE / "direction_return_finish_accept.py") == acceptance["source_sha256"], "acceptance source changed")
    check(saved["status"] == acceptance["target_status"] == "ROW_LOCAL_MINIMUM", "wrong terminal outcome")
    verifier_path = HERE / "verify.py"
    check(digest(verifier_path) == VERIFIER_SHA, "strict verifier changed")
    spec = importlib.util.spec_from_file_location("return_component_strict", verifier_path)
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    rows = saved["target"]["states"][-1]["adjacency"]
    full = verifier.verify_graph_data({"n": 77, "r": 7, "adjacency": rows}, ch77=True)
    check(full["algorithms_agree"], "full-graph girth algorithms disagree")
    reachable = reachability(rows)
    unused, components = set(range(77)), []
    while unused:
        root = min(unused)
        block = sorted(v for v in unused if v in reachable[root] and root in reachable[v])
        check(block, "empty component")
        for u in block:
            check({v for v in range(77) if v in reachable[u] and u in reachable[v]} == set(block),
                  "mutual reachability component mismatch")
        unused.difference_update(block)
        components.append(block)
    owner = {vertex: index for index, block in enumerate(components) for vertex in block}
    records = []
    for index, block in enumerate(components):
        local = {v: i for i, v in enumerate(block)}
        sub = [[local[v] for v in rows[u] if v in local] for u in block]
        exits = sorted({owner[v] for u in block for v in rows[u] if v not in local})
        degree = min(map(len, sub))
        record = {"index": index, "original_labels": block, "adjacency": sub,
                  "exiting_component_indices": exits, "terminal": not exits,
                  "minimum_internal_outdegree": degree}
        if degree:
            graph = verifier.verify_graph_data({"n": len(block), "r": degree, "adjacency": sub})
            check(graph["algorithms_agree"], "component girth algorithms disagree")
            record["graph"] = graph
            regular = all(len(row) == degree for row in sub) and all(sum(v in row for row in sub) == degree for v in range(len(sub)))
            record["in_out_regular"] = regular
            if regular:
                record["exact_cover"] = {"numerator": len(sub), "denominator": degree,
                                         "primal_and_dual_coordinate": f"1/{degree}",
                                         "proof": "Every outgoing and incoming row sum equals degree; uniform primal and dual are feasible with equal objective."}
            record["recognition"] = recognize(sub, degree) if all(len(row) == degree for row in sub) else {"status": "NOT_OUTREGULAR"}
        records.append(record)
    cyclic_labels = {v for record in records if record["minimum_internal_outdegree"] for v in record["original_labels"]}
    exterior = sorted(set(range(77)) - cyclic_labels)
    ties = sorted(row["root"] for row in acceptance["terminal_row_boundary_ties"] if row["optimal_row_subsets"] > 1)
    return {"result_sha256": RESULT_SHA, "acceptance_sha256": digest(acceptance_path),
            "acceptance_source_sha256": acceptance["source_sha256"], "verifier_sha256": VERIFIER_SHA,
            "full_graph": full, "components": records,
            "acyclic_component_vertex_labels": exterior, "cost_preserving_alternative_row_labels": ties,
            "all_alternative_rows_exactly_acyclic_exterior": ties == exterior,
            "counterexample_components": [record["index"] for record in records if record.get("graph", {}).get("is_counterexample")],
            "scope": "Every strongly connected component of the one final graph; no other support, graph, or LP search."}


def timeout(signum, frame):
    raise TimeoutError("sixty-second component verification limit")


def main():
    output = HERE / "direction_return_component.json"
    check(not output.exists(), "refusing to overwrite component record")
    check(platform.python_version() == "3.13.2", "requires pinned Python")
    started = time.monotonic()
    signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, 60)
    result = examine()
    signal.setitimer(signal.ITIMER_REAL, 0)
    result.update(status="VERIFIED_COMPONENT_EXTRACTION", source_sha256=digest(Path(__file__)),
                  python=platform.python_version(), elapsed_seconds=time.monotonic() - started,
                  limit_seconds=60, finished_utc=datetime.now(timezone.utc).isoformat(), optimizer_calls=0, solver_calls=0)
    with output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({"status": result["status"], "elapsed_seconds": result["elapsed_seconds"],
                      "component_orders": [len(c["adjacency"]) for c in result["components"]],
                      "cyclic_components": [{"index": c["index"], "n": len(c["adjacency"]), "r": c["minimum_internal_outdegree"],
                                              "girth": c["graph"]["bfs_girth"], "recognition": c["recognition"]["status"]}
                                             for c in result["components"] if c["minimum_internal_outdegree"]],
                      "alternative_rows_equal_exterior": result["all_alternative_rows_exactly_acyclic_exterior"],
                      "counterexample_components": result["counterexample_components"]}))


if __name__ == "__main__":
    main()
