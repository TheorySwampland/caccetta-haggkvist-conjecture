"""Independent stored-object acceptance; no SAT or numerical optimization.

Run from the unit with uv run python work/direction_root_cut_accept.py.
--write creates the separate deterministic acceptance JSON; otherwise compare.
"""

import argparse
from collections import Counter, deque
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import platform

from verify import verify_graph_data


BASE = Path(__file__).resolve().parent


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((BASE / name).read_text())


def reach(rows, root):
    distance = {root: 0}
    queue = deque([root])
    while queue:
        u = queue.popleft()
        for v in rows[u]:
            if v not in distance:
                distance[v] = distance[u] + 1
                queue.append(v)
    return distance


def cut_check(rows, root, cut, cap):
    assert len(cut) == len(set(cut)) <= cap
    assert all(type(v) is int and 0 <= v < len(rows) and v != root for v in cut)
    deleted = set(cut)
    allowed = [set(row) - deleted for row in rows]
    seen = reach(allowed, root)
    assert not any(root in allowed[u] for u in seen)


def packing_check(rows, root, cycles):
    used = set()
    for cycle in cycles:
        assert cycle[0] == cycle[-1] == root and len(cycle) >= 3
        assert len(set(cycle[:-1])) == len(cycle) - 1
        assert all(v in rows[u] for u, v in zip(cycle, cycle[1:]))
        interior = set(cycle[1:-1])
        assert used.isdisjoint(interior)
        used |= interior


def three_cycles(rows, root):
    """Independent matrix residual flow, followed by positive-flow decomposition."""
    size = 2 * len(rows)
    capacity = [[0] * size for _ in range(size)]
    for u, row in enumerate(rows):
        if u != root:
            capacity[2*u][2*u+1] = 1
        for v in row:
            capacity[2*u+1][2*v] = 3
    residual = [row[:] for row in capacity]
    source, sink = 2*root+1, 2*root

    def path(matrix):
        predecessor = {source: None}
        queue = deque([source])
        while queue and sink not in predecessor:
            u = queue.popleft()
            for v, value in enumerate(matrix[u]):
                if value > 0 and v not in predecessor:
                    predecessor[v] = u
                    queue.append(v)
        assert sink in predecessor, "Claimed three-cycle rejection has no packing"
        result = [sink]
        while result[-1] != source:
            result.append(predecessor[result[-1]])
        return result[::-1]

    for _ in range(3):
        walk = path(residual)
        for u, v in zip(walk, walk[1:]):
            residual[u][v] -= 1
            residual[v][u] += 1
    flow = [[max(0, capacity[u][v] - residual[u][v]) for v in range(size)]
            for u in range(size)]
    cycles = []
    for _ in range(3):
        walk = path(flow)
        for u, v in zip(walk, walk[1:]):
            flow[u][v] -= 1
        cycle = []
        for v in walk:
            if not cycle or cycle[-1] != v // 2:
                cycle.append(v // 2)
        cycles.append(cycle)
    packing_check(rows, root, cycles)
    return cycles


def original_parent():
    # Construct from the literal private-cycle rule, independent of discovery.
    edges, order = {(0, 1), (1, 2), (2, 3), (3, 0)}, 4
    for _ in range(2):
        previous = set(edges)
        for owner in range(order):
            first = order + 4*owner
            edges.add((owner, first))
            for j in range(4):
                edges.add((first+j, first+(j+1) % 4))
                edges.update((first+j, v) for u, v in previous if u == owner)
        order *= 5
    assert order == 100
    return edges


def quotient(edges, clusters):
    assert sorted(v for block in clusters for v in block) == list(range(100))
    assert all(block and block == sorted(block) for block in clusters)
    owner = {v: i for i, block in enumerate(clusters) for v in block}
    rows = [set() for _ in clusters]
    for u, v in edges:
        rows[owner[u]].add(owner[v])
    assert all(u not in row for u, row in enumerate(rows))
    return rows


def fusion_acceptance():
    data = read("direction_cut_fusion.json")
    edges = original_parent()
    retained = {item["index"]: item for item in data["accepted"]}
    summary = []
    for item in data["accepted"]:
        rows = quotient(edges, item["cluster"])
        assert [sorted(row) for row in rows] == item["row"]
        n = len(rows)
        result = verify_graph_data({"n": n, "r": 3, "adjacency": item["row"]})
        assert result["algorithms_agree"] and result["bfs_girth"] == 4
        assert not result["is_counterexample"] and n == item["n"]
        assert result["arc_count"] == item["arc_count"]
        assert {str(k): v for k, v in Counter(map(len, rows)).items()} == item["outdegree_histogram"]
        reverse = [{u for u in range(n) if v in rows[u]} for v in range(n)]
        assert len(reach(rows, 0)) == len(reach(reverse, 0)) == n
        cuts = item["local_cycle"]["cut"]
        assert len(cuts) == n
        for root, cut in enumerate(cuts):
            cut_check(rows, root, cut, 2)
        cover = item["cover"]
        x, y = [list(map(F, cover[key])) for key in ("primal", "dual")]
        assert len(x) == len(y) == n and min(x + y) >= 0
        assert all(sum(x[v] for v in row) >= 1 for row in rows)
        assert all(sum(y[u] for u in reverse[v]) <= 1 for v in range(n))
        assert sum(x) == sum(y) == F(cover["mass"]) == 4
        support = [u for u in range(n) if x[u] > 0]
        assert support == cover["positive_support"] == [0, 1, 2, 3]
        assert all(x[u] == 1 and u in item["cluster"][u] for u in support)
        assert [sorted(rows[u] & set(support)) for u in support] == [[1], [2], [3], [0]]
        assert cover["support_row"] == [[1], [2], [3], [0]] and cover["support_girth"] == 4
        assert F(item["uniform_feasible_mass"]) == F(n, 3)
        assert item["integer_slack_at_r3"] == n - 9
        summary.append({"proposal": item["index"], "graph": result, "strong": True,
                        "all_root_cut_cap": 2, "exact_cover_mass": "4"})
    assert list(retained) == [0, 1, 4, 7, 10, 13, 16, 19]
    current, proposed, failures = 0, set(), []
    screens = Counter()
    assert len(data["proposal"]) == 20 and data["stop"] == "proposal cap"
    for index, proposal in enumerate(data["proposal"], 1):
        assert proposal["index"] == index and proposal["parent_index"] == current
        item = retained[current]
        clusters = item["cluster"]
        rows = quotient(edges, clusters)
        distances = [reach(rows, u) for u in range(len(rows))]
        selected = None
        for a in range(len(rows)):
            for b in range(a+1, len(rows)):
                key = (tuple(clusters[a]), tuple(clusters[b]))
                if key in proposed:
                    continue
                if min(distances[a].get(b, 101), distances[b].get(a, 101)) < 4:
                    screens["distance_below_four"] += 1
                    continue
                if any({a, b} <= row for row in rows):
                    screens["common_predecessor_no_uniform_mass_saving"] += 1
                    continue
                selected = a, b, key
                break
            if selected:
                break
        assert selected is not None
        a, b, key = selected
        proposed.add(key)
        assert proposal["pair"] == [a, b]
        assert proposal["original_cluster_pair"] == [list(block) for block in key]
        assert proposal["directed_distance"] == [distances[a][b], distances[b][a]]
        assert F(proposal["uniform_mass_saving"]) == F(1, 3)
        merged = [sorted(clusters[a]+clusters[b]) if u == a else block[:]
                  for u, block in enumerate(clusters) if u != b]
        child = quotient(edges, merged)
        if proposal["status"] == "accepted":
            assert retained[index]["cluster"] == merged
            assert retained[index]["row"] == [sorted(row) for row in child]
            current = index
        else:
            assert proposal["status"] == "rejected"
            root = proposal["failure"]["root"]
            assert proposal["failure"]["packing_lower_bound"] == 3 and root == a
            failures.append({"proposal": index, "root": root, "merged_original_cluster": merged[root],
                             "cycles": three_cycles(child, root)})
    assert len(failures) == 13 and dict(screens) == data["filter_encounter_count"]
    return {"retained_graph": summary, "proposal_count": 20, "accepted_fusion": 7,
            "rejection_witness": failures, "filter_encounter_count": dict(screens),
            "scope": "All saved states reconstructed from original arcs; all twenty deterministic proposals replayed without LP or search. No claim about all optimal covers."}


def cnf_check(name, record):
    path = BASE / name
    raw = path.read_bytes()
    assert digest(path) == record["formula"]["dimacs_sha256"]
    lines = raw.decode().splitlines()
    header = lines[0].split()
    assert header[:2] == ["p", "cnf"]
    clauses = [list(map(int, line.split())) for line in lines[1:]]
    assert int(header[3]) == len(clauses)
    assert all(row[-1] == 0 and all(0 < abs(v) <= int(header[2]) for v in row[:-1]) for row in clauses)
    return [row[:-1] for row in clauses]


def unit_conflict(clauses):
    assignments = set()
    while True:
        changed = False
        for clause in clauses:
            if any(v in assignments for v in clause):
                continue
            remaining = [v for v in clause if -v not in assignments]
            if not remaining:
                return True
            if len(remaining) == 1:
                assignments.add(remaining[0])
                changed = True
        if not changed:
            return False


def search_acceptance():
    positive = read("direction_root_cut_search.control-cap7.json")
    negative = read("direction_root_cut_search.control-cap6.json")
    first = read("direction_root_cut_search.json")
    probe = read("direction_root_cut_probe.json")
    for mode, record in [("control-cap7", positive), ("control-cap6", negative), ("target", first)]:
        suffix = "" if mode == "target" else "." + mode
        clauses = cnf_check("direction_root_cut_search" + suffix + ".cnf", record)
        assert record["script_sha256"] == digest(BASE / "direction_root_cut_search.py")
        assert record["solver_calls_started"] == 1
        assert record["python_version"] == "3.13.2" and record["python_sat_version"] == "1.9.dev15"
        if mode == "control-cap6":
            assert unit_conflict(clauses), "Independent input unit propagation must refute this fixed control"
        if mode == "target":
            assert len(clauses) == 23470 and max(abs(v) for c in clauses for v in c) == 6846
    assert positive["status"] == "SAT" and negative["status"] == "UNSAT"
    rows = positive["verification"]["adjacency"]
    assert rows == [sorted((v+i) % 22 for i in range(1, 8)) for v in range(22)]
    graph = verify_graph_data({"n": 22, "r": 7, "adjacency": rows})
    assert graph["bfs_girth"] == graph["boolean_matrix_girth"] == 4 and not graph["is_counterexample"]
    certificates = positive["verification"]["all_root_cut_certificates"]
    assert len(certificates) == 22
    for v, certificate in enumerate(certificates):
        assert certificate["root"] == v
        cut_check(rows, v, certificate["cut"], 7)
        cycles = [[v, (v+i) % 22, (v+i+7) % 22, (v+i+14) % 22, v] for i in range(1, 8)]
        packing_check(rows, v, cycles)
    assert negative["unsat_proof_checked"] and negative["proof_verification"]["checked"]
    for metadata in [negative["raw_drat"], negative["proof_verification"]["log"]]:
        path = BASE / Path(metadata["path"]).name
        assert digest(path) == metadata["sha256"] and path.stat().st_size == metadata["bytes"]
    assert "s VERIFIED" in (BASE / "direction_root_cut_search.control-cap6.proof.log").read_text()
    assert first["status"] == "UNKNOWN" and not first["unsat_proof_checked"]
    assert not first["raw_drat"]["retained"] and not first["raw_drat"]["complete_unsat_proof"]
    assert probe["status"] in {"UNKNOWN", "UNSAT"}, "A SAT model requires separate full counterexample acceptance"
    assert probe["formula"]["dimacs_sha256"] == first["formula"]["dimacs_sha256"]
    assert probe["script_sha256"] == digest(BASE / "direction_root_cut_probe.py")
    assert probe["solver_calls_started"] == 1 and probe["total_target_solver_calls_started_across_batch"] == 2
    assert not probe["proof_logging_enabled"] and not probe["unsat_proof_checked"]
    for name, value in probe["original_artifact_sha256_before"].items():
        assert digest(BASE / name) == value
    return {"control_graph": graph, "all_22_rooted_packing_numbers": 7,
            "negative_control_input_unit_propagation": "contradiction",
            "negative_control_stored_drat_check": "VERIFIED; proof and log hashes match",
            "first_target_status": first["status"], "correction_target_status": probe["status"],
            "target_solver_calls_across_batch": 2, "control_solver_calls": 2,
            "new_solver_or_optimizer_calls_in_this_checker": 0,
            "target_exclusion_established": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = {"python_version": platform.python_version(),
              "fusion": fusion_acceptance(), "root_cut": search_acceptance()}
    path = Path(__file__).with_suffix(".json")
    serialized = json.dumps(result, indent=2) + "\n"
    if args.write:
        if path.exists():
            raise SystemExit("Refusing to overwrite a recorded acceptance")
        path.write_text(serialized)
    else:
        assert read(path.name) == result
    print("PASS: eight fusion states, twenty proposals, thirteen explicit packing witnesses, fixed controls, target provenance; no target exclusion.")


if __name__ == "__main__":
    main()
