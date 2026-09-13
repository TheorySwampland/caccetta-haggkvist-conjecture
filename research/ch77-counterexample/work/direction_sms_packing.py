"""Fresh directed-SMS target with complete five-owner packing initialization.

The supervisor owns all wall/storage limits and the process group. Original
CNFs are reconstructable from one retained base and retained rational-cut
deltas. The old native control is reused by bound receipt, without replay.
Two new literal initialization controls invoke no solver or LP.
"""

import argparse
import ast
from collections import deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations
import json
from math import ceil, gcd, lcm
from pathlib import Path
import platform
import subprocess
import sys
import time
import traceback


BASELINE = "a11afb1742ee033ee2a3334b2b7212b4bbca8689"
LIMITS = {"target": (60.0, 33554432)}
TARGET = {"n": 10, "girth_min": 5, "cover_max": "4", "max_rounds": 64}
OLD_CONTROL_SHA = "e58d0ac436cbe219b4c43581b5e02ad5280bc55e8b22bc11cf7b5375a68574c6"
OLD_WORKER_SHA = "b0c8fb293cfcd9e588a9007555f84736757d778db2d7b4575257111a3f91a7ea"
OLD_ACCEPTOR_SHA = "cd527f9076369dd1f57d622cf39b570ac51c80979aacb0b5640e3dc527b1060e"
NATIVE_SHA = "3c1b16413fe8e244122852f74ba0f8ccce3162340ae4ee7d54492a7d2fa64b66"


def binding(path):
    path = Path(path)
    digest, size = sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
            size += len(block)
    return {"path": str(path.absolute()), "sha256": digest.hexdigest(), "bytes": size}


def atomic(path, value):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def arc(n, u, v):
    assert 0 <= u < n and 0 <= v < n and u != v
    return (n - 1) * u + v + 1 - int(v > u)


def packing_maps():
    pairs = list(combinations(range(10), 2))
    triples = [(a, b, v) for a, b in pairs for v in range(10) if v not in (a, b)]
    return ({key: 91 + i for i, key in enumerate(triples)},
            {key: 451 + i for i, key in enumerate(pairs)})


def base_clauses():
    n = TARGET["n"]
    clauses = [[arc(n, u, v) for v in range(n) if u != v] for u in range(n)]
    clauses += [[-arc(n, u, v), -arc(n, v, u)] for u, v in combinations(range(n), 2)]
    for size in (3, 4):
        for vertices in combinations(range(n), size):
            for rest in permutations(vertices[1:]):
                cycle = (vertices[0],) + rest
                clauses.append([-arc(n, cycle[i], cycle[(i + 1) % size]) for i in range(size)])
    assert len(clauses) == 1555
    q, shared = packing_maps()
    for (a, b, v), variable in q.items():
        left, right = arc(n, a, v), arc(n, b, v)
        clauses += [[-variable, left], [-variable, right], [variable, -left, -right]]
    for (a, b), variable in shared.items():
        terms = [q[a, b, v] for v in range(n) if v not in (a, b)]
        clauses.append([-variable] + terms)
        clauses += [[-term, variable] for term in terms]
    for owners in combinations(range(n), 5):
        clauses.append([shared[pair] for pair in combinations(owners, 2)])
    assert len(clauses) == 3292 and sum(map(len, clauses)) == 12105
    return clauses


def cnf_bytes(variables, clauses):
    return (f"p cnf {variables} {len(clauses)}\n" +
            "".join(" ".join(map(str, row)) + " 0\n" for row in clauses)).encode()


def write_new(path, data):
    with path.open("xb") as stream:
        stream.write(data)


def graph_data(graph):
    n, shortest = len(graph), None
    assert all(row == sorted(set(row)) and u not in row
               and all(type(v) is int and 0 <= v < n for v in row) for u, row in enumerate(graph))
    for root in range(n):
        paths, queue = {root: [root]}, deque([root])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == root and (shortest is None or len(paths[u]) < len(shortest)):
                    shortest = paths[u]
                elif v not in paths:
                    paths[v] = paths[u] + [v]
                    queue.append(v)
    raw = json.dumps(graph, separators=(",", ":")).encode()
    return {"adjacency": graph, "adjacency_sha256": sha256(raw).hexdigest(),
            "outdegree": list(map(len, graph)), "indegree": [sum(v in row for row in graph) for v in range(n)],
            "girth": None if shortest is None else len(shortest), "shortest_cycle": shortest}


def literal_controls(clauses):
    q, shared = packing_maps()
    examples = [
        ("padded_C9_step12", [sorted({(u + 1) % 9, (u + 2) % 9}) for u in range(9)] + [[1, 2]],
         [F(1, 2)] * 9 + [F(0)], True),
        ("padded_C5", [[(u + 1) % 5] for u in range(5)] + [[1] for _ in range(5)],
         [F(1)] * 5 + [F(0)] * 5, False)]
    controls = []
    for name, graph, weights, expected in examples:
        assignment = [0] * 495
        for u in range(10):
            for v in range(10):
                if u != v:
                    variable = arc(10, u, v)
                    assignment[variable - 1] = variable if v in graph[u] else -variable
        for (a, b, v), variable in q.items():
            assignment[variable - 1] = variable if v in graph[a] and v in graph[b] else -variable
        for (a, b), variable in shared.items():
            assignment[variable - 1] = variable if set(graph[a]) & set(graph[b]) else -variable
        assert all(abs(value) == i for i, value in enumerate(assignment, 1))
        failed = [i for i, row in enumerate(clauses) if not any(assignment[abs(v) - 1] == v for v in row)]
        data = graph_data(graph)
        primal_loads = [sum(weights[v] for v in row) for row in graph]
        dual_loads = [sum(weights[u] for u in range(10) if v in graph[u]) for v in range(10)]
        assert data["girth"] == 5 and all(load >= 1 for load in primal_loads)
        assert all(load <= 1 for load in dual_loads) and (not failed) == expected
        assert all(i >= 3040 for i in failed)
        controls.append({"name": name, "graph": data, "primal": list(map(str, weights)),
            "dual": list(map(str, weights)), "optimum": str(sum(weights)),
            "primal_row_loads": list(map(str, primal_loads)), "dual_column_loads": list(map(str, dual_loads)),
            "assignment": assignment, "violated_clause_indices": failed, "initialization_passed": expected})
    return {"schema": "ch77-sms-packing-controls-v1", "controls": controls,
            "solver_calls": 0, "lp_calls": 0, "controls_are_target_seeds": False}


def parse_native(stdout, witness_bytes, n, variables, code, clauses):
    models, graphs = [], []
    for line in stdout.splitlines():
        if line.startswith("SMS_MODEL "):
            models.append(json.loads(line[len("SMS_MODEL "):]))
        if line == "[]" or line.startswith("[("):
            edges = ast.literal_eval(line)
            assert type(edges) is list and all(type(edge) is tuple and len(edge) == 2 for edge in edges)
            assert all(type(u) is int and type(v) is int and 0 <= u < n and 0 <= v < n and u != v for u, v in edges)
            assert edges == sorted(set(edges))
            graphs.append([[v for a, v in edges if a == u] for u in range(n)])
    witness = json.loads(witness_bytes)
    assert set(witness) == {"sym_clauses"}
    symmetry_clauses = []
    for record in witness["sym_clauses"]:
        assert type(record) is list and len(record) == 2
        triples, permutation = record
        assert type(permutation) is list and all(type(v) is int for v in permutation)
        assert sorted(permutation) == list(range(n)) and type(triples) is list
        row = []
        for triple in triples:
            assert type(triple) is list and len(triple) == 3
            sign, u, v = triple
            assert type(sign) is int and sign in (-1, 1) and type(u) is type(v) is int
            row.append(sign * arc(n, u, v))
        symmetry_clauses.append(row)
    assert code in (0, 10, 20)
    result = {"status": {0: "UNKNOWN", 10: "SATISFIABLE", 20: "UNSATISFIABLE"}[code],
              "witness_records": len(symmetry_clauses), "native_graphs": graphs,
              "assignment": [], "original_clauses_checked": 0, "symmetry_clauses_checked": 0}
    if code == 10:
        assert len(models) == len(graphs) == 1
        values = models[0]
        assert type(values) is list and len(values) == variables
        assert all(type(v) is int and abs(v) == i for i, v in enumerate(values, 1))
        for row in clauses + symmetry_clauses:
            assert any(values[abs(v) - 1] == v for v in row)
        decoded = [[v for v in range(n) if v != u and values[arc(n, u, v) - 1] > 0] for u in range(n)]
        assert decoded == graphs[0]
        result.update(assignment=values, original_clauses_checked=len(clauses),
                      symmetry_clauses_checked=len(symmetry_clauses))
    else:
        assert not models and not graphs
    return result


def dual_cut(dual, round_index):
    assert len(dual) == 10 and all(v >= 0 for v in dual) and sum(dual) > 4
    denominator = lcm(*(v.denominator for v in dual))
    numerators = [int(v * denominator) for v in dual]
    divisor = gcd(denominator, *numerators)
    denominator, numerators = denominator // divisor, [v // divisor for v in numerators]
    selectors = list(range(496 + 10 * round_index, 506 + 10 * round_index))
    clauses, columns = [selectors], []
    for j, selector in enumerate(selectors):
        owners = [u for u in range(10) if u != j and numerators[u] > 0]
        weights, variables = [numerators[u] for u in owners], [arc(10, u, j) for u in owners]
        maximal = []
        for mask in range(1 << len(owners)):
            total = sum(w for i, w in enumerate(weights) if mask & (1 << i))
            if total <= denominator and all(mask & (1 << i) or total + w > denominator for i, w in enumerate(weights)):
                maximal.append(mask)
                clauses.append([-selector] + [v for i, v in enumerate(variables) if not mask & (1 << i)])
        columns.append({"column": j, "selector": selector, "owners": owners,
                        "arc_variables": variables, "weights": weights, "maximal_bad_masks": maximal})
    return {"D": denominator, "a": numerators, "normalization_gcd": divisor,
            "dual_mass": str(sum(dual)), "selectors": selectors, "columns": columns, "clauses": clauses}


def support_data(graph, primal):
    labels = [u for u, value in enumerate(primal) if value > 0]
    index = {u: i for i, u in enumerate(labels)}
    support = [[index[v] for v in graph[u] if v in index] for u in labels]
    weights = [primal[u] for u in labels]
    assert all(sum(weights[v] for v in row) >= 1 for row in support)
    result = graph_data(support)
    denominator = lcm(*(v.denominator for v in weights))
    integers = [int(v * denominator) for v in weights]
    divisor = gcd(*integers)
    integers = [v // divisor for v in integers]
    order, degree = sum(integers), min(sum(integers[v] for v in row) for row in support)
    result.update(labels=labels, weights=list(map(str, weights)), mass=str(sum(weights)), optimality_claimed=False,
        primitive_expansion={"denominator": denominator, "weight_gcd": divisor, "integer_weights": integers,
            "expanded_order": order, "minimum_outdegree": degree, "ratio": str(F(order, degree)),
            "ceiling": ceil(F(order, degree)), "counterexample": result["girth"] > ceil(F(order, degree))})
    return result


def run(args):
    out, mode = args.out, args.mode
    assert out.is_absolute() and out.is_dir() and args.binary.is_absolute() and args.bindings.is_absolute()
    assert {p.name for p in out.iterdir()} <= {"bindings.json", "supervisor.json", "stdout.log", "stderr.log"}
    assert (args.wall_seconds, args.byte_cap) == LIMITS[mode]
    freeze = json.loads(args.bindings.read_bytes())
    n, variables = 10, 495
    clauses, record, record_path = base_clauses(), None, None
    q, shared = packing_maps()
    counts = {"sat_calls_started": 0, "lp_calls_started": 0, "completed_pairs": 0, "cuts_completed": 0}
    manifest = {"schema": "ch77-sms-packing-worker-v1", "mode": mode, "freeze": freeze,
        "bindings_file": binding(args.bindings), "source": binding(__file__), "binary": binding(args.binary),
        "n": n, "base_variables": variables, "base_clauses": clauses,
        "base_literal_count": sum(map(len, clauses)),
        "q_variables": [[a, b, v, variable] for (a, b, v), variable in q.items()],
        "R_variables": [[a, b, variable] for (a, b), variable in shared.items()],
        "packing_owner_count": 5,
        "arc_variables": [[u, v, arc(n, u, v)] for u in range(n) for v in range(n) if u != v],
        "limits": {"wall_seconds": args.wall_seconds, "byte_cap": args.byte_cap},
        "supervisor_start_monotonic": args.supervisor_start_monotonic,
        "runtime": {"python": platform.python_version(), "executable": binding(sys.executable)},
        "scope": "Fresh directed SMS with complete five-owner packing; closed full-cover gate at4; no target exclusion proof"}

    def checkpoint(stage, update_round=True):
        if record is not None and update_round:
            record["stage"] = stage
            atomic(record_path, record)
        atomic(out / "progress.json", {"mode": mode, "stage": stage,
            "round": None if record is None else record["round"], **counts,
            "elapsed_seconds": time.monotonic() - args.supervisor_start_monotonic})

    def finish(status, error=None):
        checkpoint("worker_finished", False)
        inventory = {p.name: binding(p) for p in sorted(out.iterdir()) if p.is_file()
                     and p.name not in {"result.json", "terminal.json", "supervisor.json", "stdout.log", "stderr.log"}}
        result = {"schema": "ch77-sms-packing-worker-result-v1", "mode": mode, "status": status, **counts,
                  "artifact_inventory": inventory, "error": error, "global_exclusion_certified": False,
                  "elapsed_seconds": time.monotonic() - args.supervisor_start_monotonic}
        atomic(out / "result.json", result)
        return result

    atomic(out / "manifest.json", manifest)
    try:
        checkpoint("bindings_check")
        assert freeze["schema"] == "ch77-sms-packing-freeze-v1" and freeze["baseline_commit"] == BASELINE
        assert freeze["target"] == TARGET
        assert freeze["limits"] == {key: {"wall_seconds": wall, "byte_cap": cap} for key, (wall, cap) in LIMITS.items()}
        assert Path(freeze["sms_binary"]) == args.binary
        private_lib = args.binary.parent.parent / "lib"
        assert {Path(item["path"]) for item in freeze["tools"]} == {
            args.binary, Path("/usr/local/bin/sage"), Path("/var/tmp/sage-10.9-current/local/bin/python3"),
            private_lib / "libboost_graph.dylib", private_lib / "libboost_program_options.dylib"}
        entries = freeze["sources"] + freeze["tools"] + freeze["inputs"]
        assert len({item["path"] for item in entries}) == len(entries)
        for item in entries:
            actual = binding(item["path"])
            assert all(actual[key] == item[key] for key in ("sha256", "bytes"))
        bound = {Path(item["path"]).resolve() for item in entries}
        assert {Path(__file__).resolve(), args.binary.resolve(), Path(sys.executable).resolve()} <= bound
        assert len(freeze["sources"]) == 7 and len(freeze["inputs"]) == 1
        assert args.control_acceptance is not None and args.control_acceptance.is_absolute()
        assert str(args.control_acceptance) == freeze["inputs"][0]["path"]
        assert binding(args.control_acceptance)["sha256"] == OLD_CONTROL_SHA
        receipt = json.loads(args.control_acceptance.read_bytes())
        assert receipt["schema"] == "ch77-sms-acceptance-v1" and receipt["mode"] == "control"
        assert receipt["status"] == "CHECKED_SAVED_EVIDENCE" and receipt["control_passed"] is True
        assert receipt["worker_sha256"] == OLD_WORKER_SHA and receipt["acceptor_sha256"] == OLD_ACCEPTOR_SHA
        assert receipt["binary_sha256"] == manifest["binary"]["sha256"] == NATIVE_SHA
        inherited = receipt["source_bindings"]
        assert inherited["schema"] == "ch77-sms-freeze-v1" and inherited["inputs"] == []
        assert inherited["tools"] == freeze["tools"] and inherited["sms_binary"] == freeze["sms_binary"]
        assert len(inherited["sources"]) == 7
        for item in inherited["sources"] + inherited["tools"]:
            actual = binding(item["path"])
            assert all(actual[key] == item[key] for key in ("sha256", "bytes"))
        assert receipt["counts_from_saved_rounds"] == {
            "completed_pairs": 0, "cuts_completed": 0, "lp_calls_started": 0, "sat_calls_started": 1}
        assert receipt["control"]["derived_orbit_count"] == receipt["control"]["native_representatives"] == 218
        manifest["control_acceptance"] = binding(args.control_acceptance)
        manifest["inherited_control"] = {"replayed": False, "control_passed": True,
            "worker_sha256": OLD_WORKER_SHA, "acceptor_sha256": OLD_ACCEPTOR_SHA,
            "binary_sha256": NATIVE_SHA, "source_bindings": inherited}
        checkpoint("literal_controls")
        atomic(out / "controls.json", literal_controls(clauses))
        manifest["literal_controls"] = binding(out / "controls.json")
        checkpoint("sage_import")
        from sage.all import MixedIntegerLinearProgram
        from sage.env import SAGE_VERSION, SAGE_DATE
        manifest["runtime"].update(sage_version=SAGE_VERSION, sage_date=SAGE_DATE)
        base_path = out / "base.cnf"
        write_new(base_path, cnf_bytes(variables, clauses))
        manifest["base_cnf"] = {**binding(base_path), "variables": variables, "clauses": len(clauses)}
        atomic(out / "manifest.json", manifest)
        for k in range(TARGET["max_rounds"]):
            prefix = out / f"round_{k:03d}"
            record_path, input_path = prefix.with_suffix(".json"), prefix.with_suffix(".input.cnf")
            record = {"round": k, "mode": mode}
            checkpoint("cnf_writing")
            write_new(input_path, cnf_bytes(variables, clauses))
            record["cnf"] = {**binding(input_path), "variables": variables, "clauses": len(clauses),
                "storage": "reconstruct_from_base_and_prior_deltas", "transient_removed": False}
            checkpoint("cnf_ready")
            stdout, stderr, witness = (prefix.with_suffix(ending) for ending in (".stdout", ".stderr", ".witness.json"))
            command = [str(args.binary), "--vertices", str(n), "--directed", "--dimacs", str(input_path),
                       "--cutoff", "0", "--sym-break-clauses", str(witness)]
            record["sat"] = {"command": command, "started_monotonic": time.monotonic()}
            counts["sat_calls_started"] += 1
            checkpoint("sat_running")
            with stdout.open("xb") as native_out, stderr.open("xb") as native_error:
                process = subprocess.Popen(command, stdout=native_out, stderr=native_error, stdin=subprocess.DEVNULL)
                record["sat"]["pid"] = process.pid
                checkpoint("sat_running")
                code = process.wait()
            ended = time.monotonic()
            record["sat"].update(returncode=code, finished_monotonic=ended,
                seconds=ended - record["sat"]["started_monotonic"], stdout=binding(stdout), stderr=binding(stderr))
            if witness.exists():
                record["sat"]["witness"] = binding(witness)
            checkpoint("sat_returned")
            parsed = parse_native(stdout.read_text(), witness.read_bytes(), n, variables, code, clauses)
            record["sat"].update(parsed)
            if code == 10:
                record["graph"] = graph_data(parsed["native_graphs"][0])
                assert all(record["graph"]["adjacency"]) and record["graph"]["girth"] >= 5
            checkpoint("model_checked")
            input_path.unlink()
            record["cnf"]["transient_removed"] = True
            checkpoint("input_released")
            if code != 10:
                return finish("solver_UNSAT_UNVERIFIED" if code == 20 else "solver_UNKNOWN")
            graph, vectors = record["graph"]["adjacency"], {}
            record["lp"] = {}
            for kind in ("primal", "dual"):
                counts["lp_calls_started"] += 1
                record["lp"][kind + "_status"] = "RUNNING"
                checkpoint(kind + "_running")
                lp = MixedIntegerLinearProgram(maximization=kind == "dual", solver="PPL")
                weights = lp.new_variable(nonnegative=True)
                lp.set_objective(sum(weights[u] for u in range(n)))
                rows = graph if kind == "primal" else [[u for u in range(n) if v in graph[u]] for v in range(n)]
                for row in rows:
                    if row:
                        if kind == "primal":
                            lp.add_constraint(sum(weights[u] for u in row) >= 1)
                        else:
                            lp.add_constraint(sum(weights[u] for u in row) <= 1)
                started = time.monotonic()
                objective = F(str(lp.solve()))
                vector = [F(str(lp.get_values(weights[u]))) for u in range(n)]
                loads = [sum(vector[u] for u in row) for row in rows]
                assert all(v >= 0 for v in vector) and sum(vector) == objective
                assert all(v >= 1 for v in loads) if kind == "primal" else all(v <= 1 for v in loads)
                record["lp"].update({kind: list(map(str, vector)), kind + "_objective": str(objective),
                    kind + "_status": "EXACT_CERTIFICATE", kind + "_seconds": time.monotonic() - started,
                    "primal_row_loads" if kind == "primal" else "dual_column_loads": list(map(str, loads))})
                vectors[kind] = vector
                checkpoint(kind + "_complete")
            primal, dual = vectors["primal"], vectors["dual"]
            tau = sum(primal)
            assert tau == sum(dual)
            record["lp"]["optimum"] = str(tau)
            record["support"] = support_data(graph, primal)
            record["candidate"] = {"closed_cover_gate": tau <= 4,
                                   "compact_counterexample": record["support"]["primitive_expansion"]["counterexample"]}
            counts["completed_pairs"] += 1
            checkpoint("pair_complete")
            if any(record["candidate"].values()):
                assert record["candidate"]["compact_counterexample"]
                atomic(out / "candidate.json", {"round": k, "reason": record["candidate"],
                    "graph": record["graph"], "full_certificate": record["lp"], "positive_support": record["support"]})
                return finish("CANDIDATE")
            record["cut"] = dual_cut(dual, k)
            delta_path = prefix.with_suffix(".cut.cnf")
            write_new(delta_path, cnf_bytes(variables + 10, record["cut"]["clauses"]))
            record["cut"]["delta_cnf"] = {**binding(delta_path), "variables": variables + 10,
                                          "clauses": len(record["cut"]["clauses"])}
            clauses = clauses + record["cut"]["clauses"]
            variables += 10
            counts["cuts_completed"] += 1
            checkpoint("cut_complete")
        return finish("ROUND_LIMIT")
    except Exception as error:
        detail = {"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()}
        if record is not None:
            record["error"] = detail
            atomic(record_path, record)
        return finish("ERROR", detail)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=LIMITS, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--wall-seconds", type=float, required=True)
    parser.add_argument("--byte-cap", type=int, required=True)
    parser.add_argument("--supervisor-start-monotonic", type=float, required=True)
    parser.add_argument("--bindings", type=Path, required=True)
    parser.add_argument("--control-acceptance", type=Path)
    outcome = run(parser.parse_args())
    print(json.dumps({key: outcome[key] for key in ("mode", "status", "sat_calls_started", "lp_calls_started", "completed_pairs")}))
    sys.exit(1 if outcome["status"] == "ERROR" else 0)
