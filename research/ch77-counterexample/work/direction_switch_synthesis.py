"""One bounded, unplanted denominator-twelve block-reflection construction.

Use Python3.13.2 and ephemeral ortools==9.15.6755. --build-only builds and
hashes the exact model, prints metadata, writes nothing, and never solves.
Execution requires --reviewed-script-sha256 matching these exact source bytes.
Each mode runs once, without an objective, hint, symmetry normalization,
indegree condition, prescribed target cycle, invertibility, or restart.
The target allows singular parents. A returned child cover is an upper bound,
not a claim of child optimality or an improved retained benchmark.

  uv run --python 3.13.2 --with ortools==9.15.6755 python work/direction_switch_synthesis.py --mode target --build-only
  uv run --python 3.13.2 --with ortools==9.15.6755 python work/direction_switch_synthesis.py --mode MODE --reviewed-script-sha256 SHA

Every selected run saves exact original model text/binary and terminal metadata.
Returned responses are saved in full, with every original variable on feasible
outcomes. External termination means UNKNOWN; target INFEASIBLE is only a solver
report, without an independently checked infeasibility proof.
"""

import argparse
from collections import Counter, deque
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import platform
import resource
import selectors
import subprocess
import sys
import time
import traceback

import ortools
from google.protobuf import text_format
from ortools.sat import cp_model_pb2
from ortools.sat.python import cp_model


N, K, DENOMINATOR = 16, 4, 12
CONTROL_RELABEL = [0, 1, 8, 9, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 15]
MODES = {
    "control4": {"mass_cap": 48, "internal_seconds": 5, "external_seconds": 7, "expected": "FEASIBLE_OR_OPTIMAL"},
    "control_gain": {"mass_cap": 47, "internal_seconds": 5, "external_seconds": 7, "expected": "INFEASIBLE"},
    "target": {"mass_cap": 47, "internal_seconds": 120, "external_seconds": 122, "expected": None},
}


def digest(data):
    return sha256(data).hexdigest()


def environment():
    if sys.version_info[:3] != (3, 13, 2) or ortools.__version__ != "9.15.6755":
        raise SystemExit("Require Python3.13.2 and ortools==9.15.6755")
    return {"python": platform.python_version(), "ortools": ortools.__version__,
            "platform": platform.platform(), "executable": sys.executable}


def binary_proto(text, message_type):
    message = message_type()
    text_format.Parse(text, message)
    return message, message.SerializeToString(deterministic=True)


def control_arc(u, v):
    return (CONTROL_RELABEL[u] // 4 + 1) % 4 == CONTROL_RELABEL[v] // 4


def build_model(mode):
    model = cp_model.CpModel()
    arcs = [(u, v) for u in range(N) for v in range(N) if u != v]
    a = {(u, v): model.new_bool_var(f"A_{u}_{v}") for u, v in arcs}
    h = {(u, v): model.new_bool_var(f"H_{u}_{v}") for u, v in arcs}
    counts = Counter()

    def add(expression, category, enforce=None):
        constraint = model.add(expression)
        if enforce is not None:
            constraint.only_enforce_if(enforce)
        counts[category] += 1

    for u, v in arcs:
        if u < K and v < K:
            add(a[u, v] == 0, "parent_independent_X")
            add(h[u, v] == 0, "child_independent_X")
        elif u >= K and v >= K:
            add(h[u, v] == a[u, v], "outside_block_unchanged")
    for u, v in combinations(range(N), 2):
        add(a[u, v] + a[v, u] <= 1, "parent_digon")
    for u, v, w in combinations(range(N), 3):
        add(a[u, v] + a[v, w] + a[w, u] <= 2, "parent_triangle")
        add(a[u, w] + a[w, v] + a[v, u] <= 2, "parent_triangle")
    for j in range(K, N):
        for direction in ("B", "C"):
            incidence = [(i, j) if direction == "B" else (j, i) for i in range(K)]
            selectors = [model.new_bool_var(f"{direction}_{j}_count_{q}") for q in (0, 2, 4)]
            add(sum(selectors) == 1, "incidence_count_selector")
            for q, selector in zip((0, 2, 4), selectors):
                add(sum(a[pair] for pair in incidence) == q, "incidence_count_selector", selector)
            half = selectors[1]
            for pair in incidence:
                add(h[pair] + a[pair] == 1, "exact_reflection", half)
                add(h[pair] == a[pair], "exact_reflection", ~half)
    x = [model.new_int_var(1, DENOMINATOR, f"x_{u}") for u in range(N)]
    y = [model.new_int_var(0, DENOMINATOR, f"y_{u}") for u in range(N)]
    z = [model.new_int_var(0, DENOMINATOR, f"z_{u}") for u in range(N)]
    products = []
    for name, matrix, weight in (("Ax", a, lambda u, v: x[v]), ("Ay", a, lambda u, v: y[u]), ("Hz", h, lambda u, v: z[v])):
        product = {}
        for u, v in arcs:
            term = model.new_int_var(0, DENOMINATOR, f"{name}_{u}_{v}")
            add(term == weight(u, v), "exact_binary_integer_product", matrix[u, v])
            add(term == 0, "exact_binary_integer_product", ~matrix[u, v])
            product[u, v] = term
        products.append(product)
    for u in range(N):
        add(sum(products[0][u, v] for v in range(N) if u != v) == DENOMINATOR, "parent_tight_primal")
    for v in range(N):
        add(sum(products[1][u, v] for u in range(N) if u != v) == DENOMINATOR, "parent_tight_dual")
    add(sum(x) == 48, "parent_primal_mass")
    add(sum(y) == 48, "parent_dual_mass")
    for u in range(N):
        add(sum(products[2][u, v] for v in range(N) if u != v) >= DENOMINATOR, "child_primal_cover")
    add(sum(z) <= MODES[mode]["mass_cap"], "child_primal_mass")
    if mode != "target":
        for u, v in arcs:
            add(a[u, v] == int(control_arc(u, v)), "fixed_control_parent")
    assert sum(counts.values()) == len(model.proto.constraints)
    assert not model.proto.has_objective() and not model.proto.has_floating_point_objective()
    assert not model.proto.has_solution_hint() and not model.proto.search_strategy
    assert not model.validate(), model.validate()
    return model, dict(counts)


def girth(graph, with_cycle=False):
    best, best_cycle = None, None
    for root in range(N):
        distance, queue = {root: 0}, deque([root])
        path = {root: [root]}
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == root:
                    length = distance[u] + 1
                    if best is None or length < best:
                        best, best_cycle = length, path[u]
                if v not in distance:
                    distance[v] = distance[u] + 1
                    path[v] = path[u] + [v]
                    queue.append(v)
    return (best, best_cycle) if with_cycle else best


def boolean_girth(graph):
    adjacency = [sum(1 << v for v in row) for row in graph]
    power = [1 << u for u in range(N)]
    for length in range(1, N + 1):
        following = []
        for bits in power:
            row = 0
            while bits:
                bit = bits & -bits
                bits -= bit
                row |= adjacency[bit.bit_length() - 1]
            following.append(row)
        power = following
        if any(row & (1 << u) for u, row in enumerate(power)):
            return length
    return None


def verify_assignment(mode, proto, assignment):
    """Evaluate every original constraint directly, without a solver call."""
    assert len(assignment) == len(proto.variables)

    def in_domain(value, domain):
        return any(domain[i] <= value <= domain[i + 1] for i in range(0, len(domain), 2))

    def literal_true(literal):
        return assignment[literal] == 1 if literal >= 0 else assignment[-literal - 1] == 0

    for value, variable in zip(assignment, proto.variables):
        assert type(value) is int and in_domain(value, variable.domain)
    active = 0
    for constraint in proto.constraints:
        assert constraint.WhichOneof("constraint") == "linear"
        if all(literal_true(lit) for lit in constraint.enforcement_literal):
            linear = constraint.linear
            value = sum(coefficient * assignment[index] for index, coefficient in zip(linear.vars, linear.coeffs))
            assert in_domain(value, linear.domain)
            active += 1
    values = {var.name: assignment[i] for i, var in enumerate(proto.variables)}
    graphs = {name: [[v for v in range(N) if v != u and values[f"{name}_{u}_{v}"]]
                     for u in range(N)] for name in ("A", "H")}
    a, h = graphs["A"], graphs["H"]
    assert all(row for row in a)
    assert all(not any(v < K for v in a[u]) for u in range(K))
    literal_h = [set(row) for row in a]
    for j in range(K, N):
        for incoming in (True, False):
            pairs = [(i, j) if incoming else (j, i) for i in range(K)]
            count = sum(v in a[u] for u, v in pairs)
            assert count in (0, 2, 4)
            if count == 2:
                for u, v in pairs:
                    literal_h[u].symmetric_difference_update({v})
    assert h == [sorted(row) for row in literal_h]
    ga, gh = girth(a), girth(h)
    assert ga is not None and ga >= 4 and gh == ga
    x, y, z = ([values[f"{name}_{u}"] for u in range(N)] for name in ("x", "y", "z"))
    assert all(1 <= value <= DENOMINATOR for value in x)
    assert all(0 <= value <= DENOMINATOR for value in y + z) and sum(x) == sum(y) == 48
    assert all(sum(x[v] for v in a[u]) == DENOMINATOR for u in range(N))
    assert all(sum(y[u] for u in range(N) if v in a[u]) == DENOMINATOR for v in range(N))
    loads = [sum(z[v] for v in h[u]) for u in range(N)]
    assert min(loads) >= DENOMINATOR and sum(z) <= MODES[mode]["mass_cap"]
    if mode != "target":
        assert a == [[v for v in range(N) if control_arc(u, v)] for u in range(N)]
        assert all(len(row) == 4 for row in a + h)
        assert all(sum(v in row for row in h) == 4 for v in range(N))
        assert sum(z) == 48
    records = {}
    for name, graph in graphs.items():
        g, cycle = girth(graph, with_cycle=True)
        assert g == boolean_girth(graph) and len(cycle) == g and len(set(cycle)) == g
        assert all(cycle[(i + 1) % g] in graph[cycle[i]] for i in range(g))
        records[name] = {"adjacency": graph, "adjacency_sha256": digest(json.dumps(graph, separators=(",", ":")).encode()),
                         "outdegree": list(map(len, graph)), "indegree": [sum(v in row for row in graph) for v in range(N)],
                         "girth": g, "boolean_girth": g, "shortest_cycle": cycle}
    return {"checked_variable_domains": len(assignment), "checked_original_constraints": len(proto.constraints),
            "active_linear_constraints": active, "literal_reflection_verified": True, "graphs": records,
            "certificate": {"denominator": DENOMINATOR, "parent_primal_integer": x,
                            "parent_primal": [str(Fraction(v, DENOMINATOR)) for v in x],
                            "parent_dual_integer": y, "parent_dual": [str(Fraction(v, DENOMINATOR)) for v in y],
                            "parent_exact_optimum": "4", "child_primal_integer": z,
                            "child_primal": [str(Fraction(v, DENOMINATOR)) for v in z], "child_row_load_integer": loads,
                            "child_cover_upper_bound": str(Fraction(sum(z), DENOMINATOR)), "child_optimality_claimed": False,
                            "strict_full_graph_gain": sum(z) < 48}}


def worker(args):
    source = Path(__file__).resolve()
    protocol = source.with_suffix(".md")
    assert digest(protocol.read_bytes()) == args.expected_protocol_sha256
    model_text = args.worker.read_text()
    assert digest(model_text.encode()) == args.expected_model_sha256
    model = cp_model.CpModel()
    assert model.proto.parse_text_format(model_text)
    assert str(model.proto) == model_text and not model.validate()
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 0
    solver.parameters.max_time_in_seconds = MODES[args.mode]["internal_seconds"]
    solver.parameters.log_search_progress = False
    print(json.dumps({"event": "ready", "ready_monotonic_ns": time.monotonic_ns(),
                      "parameters_pbtxt": str(solver.parameters)}), flush=True)
    start = time.monotonic()
    result = solver.solve(model)  # Exactly one solve call; no objective or callback.
    print(json.dumps({"status": solver.status_name(result), "response_pbtxt": str(solver.response_proto),
                      "solve_wall_seconds": time.monotonic() - start,
                      "response_stats": solver.response_stats()}), flush=True)


def read_ready(process):
    """Raw-fd reading avoids prefetching a fast control's final payload."""
    line, deadline = bytearray(), time.monotonic() + 20
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        while len(line) < 16384:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not selector.select(timeout=remaining):
                break
            character = os.read(process.stdout.fileno(), 1)
            if not character:
                break
            line.extend(character)
            if character == b"\n":
                break
    return json.loads(line) if line else {}


def run(args, metadata, model_text, model_binary, manifest_bytes, proto, paths):
    for key, data in (("model_text", model_text.encode()), ("model_binary", model_binary), ("model_manifest", manifest_bytes)):
        with paths[key].open("xb") as handle:
            handle.write(data)
    with paths["result"].open("x") as handle:
        json.dump(metadata, handle, indent=2)
    process, ready, stderr = None, {}, ""
    usage_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    start = time.monotonic()
    try:
        process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--mode", args.mode,
                                    "--worker", str(paths["model_text"]), "--reviewed-script-sha256", metadata["source_sha256"],
                                    "--expected-model-sha256", metadata["model"]["text_sha256"],
                                    "--expected-protocol-sha256", metadata["protocol_sha256"]],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        ready = read_ready(process)
        if ready.get("event") != "ready":
            raise RuntimeError("Worker supplied no valid ready marker within startup allowance")
        metadata.update(solver_calls_started=1, solver_ready=ready)
        paths["result"].write_text(json.dumps(metadata, indent=2) + "\n")
        deadline = ready["ready_monotonic_ns"] / 10**9 + MODES[args.mode]["external_seconds"]
        try:
            stdout, stderr = process.communicate(timeout=max(0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate()
            metadata.update(status="UNKNOWN", reason="External wall deadline; worker killed and reaped; no restart")
        else:
            if process.returncode != 0:
                metadata.update(status="UNKNOWN", reason="Worker exited unsuccessfully", worker_stdout=stdout)
            else:
                payload = json.loads(stdout)
                response_text = payload.pop("response_pbtxt")
                response, response_binary = binary_proto(response_text, cp_model_pb2.CpSolverResponse)
                for key, data in (("response_text", response_text.encode()), ("response_binary", response_binary)):
                    with paths[key].open("xb") as handle:
                        handle.write(data)
                assert payload["status"] == cp_model_pb2.CpSolverStatus.Name(response.status)
                metadata.update(payload)
                if response.status in (cp_model_pb2.FEASIBLE, cp_model_pb2.OPTIMAL):
                    assignment = list(response.solution)
                    with paths["assignment"].open("x") as handle:
                        json.dump({"value_by_index": assignment, "name_by_index": [v.name for v in proto.variables]}, handle)
                    try:
                        metadata["verification"] = verify_assignment(args.mode, proto, assignment)
                    except Exception:
                        metadata.update(status="FEASIBLE_VERIFICATION_FAILED", solver_status=payload["status"], error=traceback.format_exc())
    except Exception:
        metadata.update(status="ERROR", error=traceback.format_exc())
    finally:
        if process is not None:
            if process.poll() is None:
                process.kill()
                _, stderr = process.communicate()
            metadata.update(worker_returncode=process.returncode, worker_stderr=stderr)
        usage_after = resource.getrusage(resource.RUSAGE_CHILDREN)
        metadata["resource"] = {"parent_total_wall_seconds": time.monotonic() - start,
                                "worker_user_cpu_seconds": usage_after.ru_utime - usage_before.ru_utime,
                                "worker_system_cpu_seconds": usage_after.ru_stime - usage_before.ru_stime,
                                "worker_maxrss_native": usage_after.ru_maxrss, "maxrss_unit": "bytes on macOS; KiB on Linux"}
        if ready.get("event") == "ready":
            metadata["parent_observed_seconds_from_ready"] = (time.monotonic_ns() - ready["ready_monotonic_ns"]) / 10**9
        metadata["artifacts"] = {key: {"path": str(path), "sha256": digest(path.read_bytes()), "bytes": path.stat().st_size}
                                 for key, path in paths.items() if key != "result" and path.exists()}
        expected = MODES[args.mode]["expected"]
        if expected is not None:
            metadata["control_passed"] = metadata["status"] in ("FEASIBLE", "OPTIMAL") if expected == "FEASIBLE_OR_OPTIMAL" else metadata["status"] == expected
        metadata["independent_infeasibility_proof"] = False
        metadata["interpretation"] = "A verified cover is an upper bound only; reported INFEASIBLE is not an independently checked exclusion; UNKNOWN supplies no exclusion"
        metadata["finished_utc"] = datetime.now(timezone.utc).isoformat()
        paths["result"].write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps({key: metadata[key] for key in ("mode", "status", "model", "resource", "interpretation")}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=MODES, default="target")
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--reviewed-script-sha256")
    parser.add_argument("--worker", type=Path)
    parser.add_argument("--expected-model-sha256")
    parser.add_argument("--expected-protocol-sha256")
    args = parser.parse_args()
    versions = environment()
    source = Path(__file__).resolve()
    source_hash = digest(source.read_bytes())
    if (not args.build_only or args.worker) and args.reviewed_script_sha256 != source_hash:
        raise SystemExit("Exact source SHA requires completed root review before execution")
    if args.worker:
        worker(args)
        return
    protocol = source.with_suffix(".md")
    if not args.build_only and not protocol.is_file():
        raise SystemExit("Frozen protocol is required before execution")
    controls = {}
    if not args.build_only and args.mode == "target":
        for mode in ("control4", "control_gain"):
            control_path = source.with_name(source.stem + "_" + mode + ".json")
            record = json.loads(control_path.read_text())
            if not record.get("control_passed") or record["source_sha256"] != source_hash or record["protocol_sha256"] != digest(protocol.read_bytes()):
                raise SystemExit("Target requires both passing controls from this exact reviewed source and protocol")
            controls[mode] = {"path": str(control_path), "sha256": digest(control_path.read_bytes())}
    prefix = source.with_name(source.stem + "_" + args.mode)
    suffixes = {"result": ".json", "model_text": ".model.pbtxt", "model_binary": ".model.pb", "model_manifest": ".model.json",
                "response_text": ".response.pbtxt", "response_binary": ".response.pb", "assignment": ".assignment.json"}
    paths = {key: Path(str(prefix) + suffix) for key, suffix in suffixes.items()}
    if not args.build_only and any(path.exists() for path in paths.values()):
        raise SystemExit("Refusing overwrite or another call for an existing mode")
    model, categories = build_model(args.mode)
    model_text = str(model.proto)
    proto, model_binary = binary_proto(model_text, cp_model_pb2.CpModelProto)
    assert all(c.WhichOneof("constraint") == "linear" for c in proto.constraints)
    manifest = {"variables": [{"name": v.name, "domain": list(v.domain)} for v in proto.variables],
                "constraints": [{"enforcement_literal": list(c.enforcement_literal),
                                 "linear": {"vars": list(c.linear.vars), "coeffs": list(c.linear.coeffs),
                                            "domain": list(c.linear.domain)}} for c in proto.constraints]}
    manifest_bytes = (json.dumps(manifest, separators=(",", ":")) + "\n").encode()
    metadata = {"experiment": "Exact denominator-twelve directed block-reflection synthesis", "mode": args.mode,
                "status": "PREPARED_ONLY_NO_SOLVER_CALL" if args.build_only else "RUNNING",
                "source_sha256": source_hash, "protocol_sha256": digest(protocol.read_bytes()) if protocol.exists() else None,
                "accepted_controls": controls,
                "versions": versions, "started_utc": datetime.now(timezone.utc).isoformat(), "solver_calls_started": 0,
                "domain": {"n": N, "X": list(range(K)), "denominator": DENOMINATOR, "parent_outdegree_constraint": None,
                           "parent_forbidden_cycle_lengths": [1, 2, 3], "incidence_counts": [0, 2, 4],
                           "child": "exact SAS reflection", "parent_primal_integer_sum": 48, "parent_dual_integer_sum": 48,
                           "parent_primal_positive": True, "parent_all_primal_and_dual_loads_tight": True,
                           "child_primal_integer_mass_cap": MODES[args.mode]["mass_cap"],
                           "target_adjacency_free": args.mode == "target", "invertibility_required": False,
                           "indegree_constraint": None, "connectivity_constraint": None, "graph_seed": None,
                           "graph_hint": None, "symmetry_normalization": None, "prescribed_cycle": None, "transported_primal_positivity": None,
                           "control_relabel_new_to_old": CONTROL_RELABEL if args.mode != "target" else None},
                "model": {"variables": len(proto.variables), "constraints": len(proto.constraints), "category": categories,
                          "all_constraints_linear": all(c.WhichOneof("constraint") == "linear" for c in proto.constraints),
                          "text_sha256": digest(model_text.encode()), "text_bytes": len(model_text.encode()),
                          "binary_sha256": digest(model_binary), "binary_bytes": len(model_binary),
                          "manifest_sha256": digest(manifest_bytes), "manifest_bytes": len(manifest_bytes)},
                "limits": {**MODES[args.mode], "startup_seconds": 20, "workers": 1, "random_seed": 0,
                           "objective": None, "proof_logging": False, "maximum_solver_calls": 1, "restart": False}}
    if args.build_only:
        print(json.dumps(metadata, indent=2))
        return
    run(args, metadata, model_text, model_binary, manifest_bytes, proto, paths)


if __name__ == "__main__":
    main()
