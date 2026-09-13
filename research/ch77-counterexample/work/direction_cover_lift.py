"""One fresh global graph/continuous-cover MILP with reviewed valid inequalities.

This worker builds and archives exact rational specifications and literal
controls, then makes one numeric SciPy/HiGHS call. Its supervisor owns the
60-second process-group and 32-MiB artifact limits. Exact incumbent acceptance
is separate; no PPL solve, graph seed, or numeric exclusion claim occurs here.
"""

import argparse
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations
import json
import math
from pathlib import Path
import platform
import sys
import time
import traceback


HERE = Path(__file__).resolve().parent
BASELINE = "2dbf1082ed90d60d0c4cc52fdc378c690680bbf5"
TARGET = {"n": 13, "girth_min": 5, "cover_max": "22/5"}
LIMITS = {"wall_seconds": 60.0, "byte_cap": 33554432, "solver_seconds": 45.0}
OPTIONS = {"time_limit": 45.0, "mip_rel_gap": 0.0, "threads": 1,
           "parallel": False, "disp": True}
SCIPY_HOME = Path("/var/tmp/sage-10.9-current/local/lib/python3.14/site-packages/scipy")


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
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def required_sources():
    return {HERE / name for name in (
        "direction_cover_lift.py", "direction_cover_lift_run.py",
        "direction_cover_lift_accept.py", "direction_cover_lift_run.md",
        "direction_cover_lift.md", "direction_kernel_global_run.py",
        "direction_joint_tight.md", "direction_sms_proof_result.md")}


def required_tools():
    return {Path("/usr/local/bin/sage"),
        Path("/var/tmp/sage-10.9-current/local/bin/python3"),
        SCIPY_HOME / "optimize/_milp.py",
        SCIPY_HOME / "optimize/_highspy/_highs_wrapper.py",
        SCIPY_HOME / "optimize/_highspy/_core.cpython-314-darwin.so",
        SCIPY_HOME / "optimize/_highspy/_highs_options.cpython-314-darwin.so"}


def validate_freeze(freeze):
    assert freeze["schema"] == "ch77-cover-lift-freeze-v1"
    assert freeze["baseline_commit"] == BASELINE and freeze["target"] == TARGET
    assert freeze["limits"] == LIMITS
    assert required_sources() <= {Path(item["path"]) for item in freeze["sources"]}
    assert required_tools() <= {Path(item["path"]) for item in freeze["tools"]}
    assert {HERE / "direction_sms_proof_accept.json",
            HERE.parent / "output/sms-thirteen-check.json"} <= {
                Path(item["path"]) for item in freeze["inputs"]}
    entries = freeze["sources"] + freeze["tools"] + freeze["inputs"]
    assert len({item["path"] for item in entries}) == len(entries)
    for item in entries:
        assert Path(item["path"]).is_absolute()
        actual = binding(item["path"])
        assert all(actual[key] == item[key] for key in ("bytes", "sha256"))
    assert Path(sys.executable).resolve() in {Path(item["path"]).resolve() for item in freeze["tools"]}


def build_model(budget=F(22, 5)):
    variables, edges, weights, products, rows = [], {}, {}, {}, []

    def variable(name, kind="continuous"):
        index = len(variables)
        variables.append({"name": name, "kind": kind, "lower": "0", "upper": "1"})
        return index

    def constraint(kind, terms, lower=None, upper=None):
        rows.append({"kind": kind, "terms": [[i, c] for i, c in terms],
            "lower": None if lower is None else str(F(lower)),
            "upper": None if upper is None else str(F(upper))})

    for u in range(13):
        for v in range(13):
            if u != v:
                edges[u, v] = variable(f"E_{u}_{v}", "binary")
    for v in range(13):
        weights[v] = variable(f"x_{v}")
    for (u, v), edge in edges.items():
        z = products[u, v] = variable(f"z_{u}_{v}")
        x = weights[v]
        constraint("product_below_weight", [(z, 1), (x, -1)], upper=0)
        constraint("product_below_edge", [(z, 1), (edge, -1)], upper=0)
        constraint("product_lower", [(z, 1), (edge, -1), (x, -1)], lower=-1)
    for u in range(13):
        constraint("weighted_row_equality",
            [(products[u, v], 1) for v in range(13) if v != u], lower=1, upper=1)
    for v in range(12):
        constraint("weight_order", [(weights[v], 1), (weights[v + 1], -1)], lower=0)
    cycles = [(vertices[0],) + rest for size in (2, 3, 4)
        for vertices in combinations(range(13), size)
        for rest in permutations(vertices[1:])]
    for cycle in cycles:
        length = len(cycle)
        constraint(f"cycle_{length}",
            [(edges[cycle[i], cycle[(i + 1) % length]], 1) for i in range(length)],
            upper=length - 1)
    for cycle in cycles:
        length = len(cycle)
        constraint(f"weighted_cycle_{length}",
            [(products[cycle[i], cycle[(i + 1) % length]], 1) for i in range(length)] +
            [(weights[v], -1) for v in sorted(cycle) if v != max(cycle)], upper=0)
    constraint("total_weight_budget", [(weights[v], 1) for v in range(13)], upper=budget)
    constraint("small_order_lift",
        [(weights[v], 2 if v < 10 else 9) for v in range(13)], lower=9)
    constraint("acyclic_four_tail", [(weights[v], 1) for v in range(4, 13)], lower=1)
    assert len(variables) == 325 and len(rows) == 10376 and len(cycles) == 4940
    return {"order": 13, "girth_required": 5, "budget": str(F(budget)),
        "row_normalization": "equality_optimizer_preserving_over_free_graphs_and_supports",
        "sorted_weights": "nonincreasing", "fixed_control_graph": None,
        "all_adjacency_choices_free": True,
        "variables": variables, "constraints": rows,
        "edges": [[u, v, i] for (u, v), i in edges.items()],
        "weights": list(weights.values()),
        "products": [[u, v, i] for (u, v), i in products.items()],
        "objective": [[weights[v], 1] for v in range(13)]}


def assignment(model, graph, weights):
    values = [F(0)] * len(model["variables"])
    for u, v, i in model["edges"]:
        values[i] = F(v in graph[u])
    for v, i in enumerate(model["weights"]):
        values[i] = weights[v]
    for u, v, i in model["products"]:
        values[i] = weights[v] if v in graph[u] else F(0)
    return values


def evaluate(model, values, relax_integrality=False):
    assert len(values) == len(model["variables"])
    bounds, integers, rows = [], [], []
    for i, (value, variable) in enumerate(zip(values, model["variables"])):
        if not F(variable["lower"]) <= value <= F(variable["upper"]):
            bounds.append(i)
        if not relax_integrality and variable["kind"] == "binary" and value not in (0, 1):
            integers.append(i)
    for i, row in enumerate(model["constraints"]):
        load = sum(values[j] * coefficient for j, coefficient in row["terms"])
        if (row["lower"] is not None and load < F(row["lower"])) or (
                row["upper"] is not None and load > F(row["upper"])):
            rows.append(i)
    return {"integrality_relaxed": relax_integrality,
        "violated_variable_bounds": bounds, "violated_integrality": integers,
        "violated_constraint_indices": rows, "feasible": not (bounds or integers or rows)}


def literal_controls(target, auxiliary, target_binding, auxiliary_binding):
    examples = [
        ("C13_step123", target, target_binding,
         [sorted({(u + step) % 13 for step in (1, 2, 3)}) for u in range(13)],
         [F(1, 3)] * 13, [F(1, 3)] * 13),
        ("nonuniform_C5_substitution_padded13", auxiliary, auxiliary_binding,
         [[1], [2], [4, 5, 6, 7, 8], [0], [3, 5], [3, 6], [3, 7],
          [3, 8], [3, 4], [0], [0], [0], [0]],
         [F(1)] * 3 + [F(4, 5)] + [F(1, 5)] * 5 + [F(0)] * 4,
         [F(1), F(1), F(4, 5), F(1)] + [F(1, 5)] * 5 + [F(0)] * 4)]
    controls = []
    for name, model, model_binding, graph, primal, dual in examples:
        values = assignment(model, graph, primal)
        checked = evaluate(model, values)
        primal_loads = [sum(primal[v] for v in row) for row in graph]
        dual_loads = [sum(dual[u] for u in range(13) if v in graph[u]) for v in range(13)]
        assert checked["feasible"] and all(load == 1 for load in primal_loads)
        assert all(load <= 1 for load in dual_loads) and sum(primal) == sum(dual)
        controls.append({"name": name, "model": model_binding, "adjacency": graph,
            "assignment": list(map(str, values)), "evaluation": checked,
            "primal": list(map(str, primal)), "dual": list(map(str, dual)),
            "primal_row_loads": list(map(str, primal_loads)),
            "dual_column_loads": list(map(str, dual_loads)), "exact_full_cover": str(sum(primal))})
    fractional = []
    for name, weight, expected in (
            ("LP_relaxation_117_47", F(9, 47), True),
            ("old_uniform_13_12", F(1, 12), False)):
        values = [F(1, 12)] * len(target["variables"])
        for i in target["weights"]:
            values[i] = weight
        checked = evaluate(target, values, relax_integrality=True)
        assert checked["feasible"] is expected
        fractional.append({"name": name, "model": target_binding,
            "assignment": list(map(str, values)), "evaluation": checked,
            "total_weight": str(13 * weight)})
    return {"schema": "ch77-cover-lift-controls-v1", "literal_controls": controls,
        "relaxation_controls": fractional, "solver_calls": 0, "lp_calls": 0,
        "controls_are_target_seeds": False}


def json_numeric(value):
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if hasattr(value, "item"):
        return json_numeric(value.item())
    if isinstance(value, float):
        return value if math.isfinite(value) else str(value)
    if isinstance(value, (list, tuple)):
        return [json_numeric(item) for item in value]
    raise TypeError(f"Unsupported numeric result type: {type(value).__name__}")


def run(args):
    out = args.out
    assert out.is_absolute() and out.is_dir() and args.bindings.is_absolute()
    assert {p.name for p in out.iterdir()} <= {"bindings.json", "supervisor.json", "stdout.log", "stderr.log"}
    assert (args.wall_seconds, args.byte_cap, args.solver_seconds) == (
        LIMITS["wall_seconds"], LIMITS["byte_cap"], LIMITS["solver_seconds"])
    counts = {"solver_calls_started": 0, "solver_calls_returned": 0, "lp_calls_started": 0}
    manifest = {"schema": "ch77-cover-lift-worker-v1", "source": binding(__file__),
        "bindings_file": binding(args.bindings), "target": TARGET, "limits": LIMITS,
        "solver_options": OPTIONS, "runtime": {"python": platform.python_version(),
        "executable": binding(sys.executable)}, "supervisor_start_monotonic": args.supervisor_start_monotonic,
        "exact_incumbent_acceptance_in_worker": False}

    def checkpoint(stage):
        atomic(out / "manifest.json", manifest)
        atomic(out / "progress.json", {"stage": stage, **counts,
            "elapsed_seconds": time.monotonic() - args.supervisor_start_monotonic})

    def finish(status, error=None):
        checkpoint("worker_finished")
        inventory = {p.name: binding(p) for p in sorted(out.iterdir()) if p.is_file()
            and p.name not in {"result.json", "terminal.json", "supervisor.json", "stdout.log", "stderr.log"}}
        result = {"schema": "ch77-cover-lift-worker-result-v1", "status": status, **counts,
            "error": error, "artifact_inventory": inventory,
            "global_optimality_certified": False, "infeasibility_certified": False,
            "counterexample_certified": False,
            "elapsed_seconds": time.monotonic() - args.supervisor_start_monotonic}
        atomic(out / "result.json", result)
        return result

    try:
        checkpoint("bindings_check")
        frozen = json.loads(args.bindings.read_bytes())
        validate_freeze(frozen)
        manifest["freeze"] = frozen
        checkpoint("model_building")
        model, auxiliary = build_model(), build_model(F(5))
        atomic(out / "model.json", model)
        atomic(out / "control_model.json", auxiliary)
        manifest["model"] = binding(out / "model.json")
        manifest["control_model"] = binding(out / "control_model.json")
        manifest["variables"], manifest["constraints"] = len(model["variables"]), len(model["constraints"])
        checkpoint("literal_controls")
        atomic(out / "controls.json", literal_controls(
            model, auxiliary, manifest["model"], manifest["control_model"]))
        manifest["controls"] = binding(out / "controls.json")
        checkpoint("solver_import")
        import inspect
        import numpy as np
        import scipy
        from scipy.optimize import Bounds, LinearConstraint, milp
        from scipy.optimize._highspy import _core, _highs_options, _highs_wrapper
        from scipy.sparse import csc_matrix
        from sage.env import SAGE_VERSION, SAGE_DATE
        loaded = [Path(inspect.getsourcefile(milp)), Path(_highs_wrapper.__file__),
                  Path(_core.__file__), Path(_highs_options.__file__)]
        assert {path.resolve() for path in loaded} <= {
            Path(item["path"]).resolve() for item in frozen["tools"]}
        manifest["runtime"].update(numpy_version=np.__version__, scipy_version=scipy.__version__,
            sage_version=SAGE_VERSION, sage_date=SAGE_DATE, solver_modules=[binding(path) for path in loaded])
        checkpoint("sparse_matrix_building")
        matrix_rows, matrix_columns, coefficients, lower, upper = [], [], [], [], []
        for r, row in enumerate(model["constraints"]):
            for column, coefficient in row["terms"]:
                matrix_rows.append(r)
                matrix_columns.append(column)
                coefficients.append(float(coefficient))
            lower.append(-np.inf if row["lower"] is None else float(F(row["lower"])))
            upper.append(np.inf if row["upper"] is None else float(F(row["upper"])))
        matrix = csc_matrix((coefficients, (matrix_rows, matrix_columns)),
                            shape=(len(model["constraints"]), len(model["variables"])))
        objective = np.zeros(len(model["variables"]))
        for i, coefficient in model["objective"]:
            objective[i] = coefficient
        bounds = Bounds([float(F(v["lower"])) for v in model["variables"]],
                        [float(F(v["upper"])) for v in model["variables"]])
        integrality = np.array([int(v["kind"] == "binary") for v in model["variables"]])
        constraints = LinearConstraint(matrix, lower, upper)
        manifest["sparse_matrix"] = {"format": "csc", "shape": list(matrix.shape), "nonzero_entries": int(matrix.nnz)}
        validate_freeze(frozen)
        counts["solver_calls_started"] += 1
        manifest["solver_started_monotonic"] = time.monotonic()
        checkpoint("solver_running")
        print(json.dumps({"event": "milp_call", "options": OPTIONS,
            "variables": len(model["variables"]), "constraints": len(model["constraints"])}), flush=True)
        returned = milp(objective, integrality=integrality, bounds=bounds,
                        constraints=constraints, options=OPTIONS.copy())
        ended = time.monotonic()
        counts["solver_calls_returned"] += 1
        raw = {key: json_numeric(getattr(returned, key, None)) for key in
            ("status", "message", "success", "fun", "mip_node_count", "mip_dual_bound", "mip_gap")}
        raw.update(x=None if returned.x is None else json_numeric(returned.x.tolist()),
            options=OPTIONS, started_monotonic=manifest["solver_started_monotonic"],
            finished_monotonic=ended, solver_seconds=ended - manifest["solver_started_monotonic"],
            model=manifest["model"], global_optimality_certified=False, infeasibility_certified=False)
        atomic(out / "raw.json", raw)
        manifest["raw"] = binding(out / "raw.json")
        checkpoint("solver_returned")
        if raw["x"] is not None:
            values = raw["x"]
            assert len(values) == len(model["variables"])
            if all(isinstance(v, (int, float)) and math.isfinite(v) for v in values):
                edges = model["edges"]
                if all(min(abs(values[i]), abs(values[i] - 1)) <= 1e-6 for _, _, i in edges):
                    graph = [[v for a, v, i in edges if a == u and values[i] > 0.5] for u in range(13)]
                    atomic(out / "incumbent.json", {"adjacency": graph,
                        "raw": manifest["raw"], "adjacency_tolerance": 1e-6,
                        "numeric_cover": [values[i] for i in model["weights"]],
                        "graph_and_cover_certified": False})
                    manifest["incumbent"] = binding(out / "incumbent.json")
        return finish("SOLVER_RETURNED")
    except Exception as error:
        return finish("ERROR", {"type": type(error).__name__, "message": str(error),
            "traceback": traceback.format_exc()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--bindings", type=Path, required=True)
    parser.add_argument("--supervisor-start-monotonic", type=float, required=True)
    parser.add_argument("--wall-seconds", type=float, required=True)
    parser.add_argument("--byte-cap", type=int, required=True)
    parser.add_argument("--solver-seconds", type=float, required=True)
    result = run(parser.parse_args())
    print(json.dumps({key: result[key] for key in
        ("status", "solver_calls_started", "solver_calls_returned")}), flush=True)
    sys.exit(1 if result["status"] == "ERROR" else 0)
