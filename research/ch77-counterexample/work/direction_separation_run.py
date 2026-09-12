"""One bounded joint graph/cover optimization, followed by exact acceptance.

Public modes are --control NAME and --target. Only the target gets 30 solver
seconds. Every result, including time-limit incumbents, is retained; no
numeric MIP status is an exclusion or a certified global optimum.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

from direction_separation import build_model, control, model_bytes


HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def solve_worker(model_path, raw_path, seconds):
    import inspect
    import numpy as np
    import scipy
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import csc_matrix
    model = json.loads(Path(model_path).read_text())
    nvar = len(model["variables"])
    matrix = np.zeros((len(model["constraints"]), nvar))
    lower, upper = [], []
    from fractions import Fraction
    for r, row in enumerate(model["constraints"]):
        for index, coefficient in row["terms"]:
            matrix[r, index] += coefficient
        lower.append(-np.inf if row["lower"] is None else float(Fraction(row["lower"])))
        upper.append(np.inf if row["upper"] is None else float(Fraction(row["upper"])))
    objective = np.zeros(nvar)
    for index, coefficient in model["objective"]:
        objective[index] = coefficient
    bounds = Bounds([float(v["lower"]) for v in model["variables"]], [float(v["upper"]) for v in model["variables"]])
    integrality = np.array([int(v["kind"] == "binary") for v in model["variables"]])
    options = {"time_limit": float(seconds), "mip_rel_gap": 0.0, "threads": 1, "parallel": "off", "disp": True}
    start = time.monotonic()
    print(json.dumps({"phase": "milp_call", "pid": os.getpid(), "variables": nvar,
                      "constraints": len(model["constraints"]), "options": options}), flush=True)
    try:
        result = milp(objective, integrality=integrality, bounds=bounds,
                      constraints=LinearConstraint(csc_matrix(matrix), lower, upper), options=options.copy())
        raw = {key: getattr(result, key, None) for key in ("status", "message", "success", "fun", "mip_node_count", "mip_dual_bound", "mip_gap")}
        raw["x"] = None if result.x is None else result.x.tolist()
        # Diagnostic bounds may be infinite when no incumbent exists. Preserve
        # them as strings, never nonstandard JSON values.
        for key, value in list(raw.items()):
            if isinstance(value, float) and not math.isfinite(value):
                raw[key] = str(value)
        raw["worker_error"] = None
    except Exception as error:
        raw = {"status": None, "message": str(error), "x": None,
               "worker_error": f"{type(error).__name__}: {error}"}
    raw.update({"solver_seconds": round(time.monotonic() - start, 6), "options": options,
                "scipy_version": scipy.__version__, "python_version": sys.version,
                "scipy_milp_source_sha256": digest(inspect.getsourcefile(milp)),
                "rational_model_sha256": digest(model_path),
                "global_optimality_certified": False, "infeasibility_certified": False})
    Path(raw_path).write_text(json.dumps(raw, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({"phase": "milp_returned", "status": raw["status"], "has_incumbent": raw["x"] is not None,
                      "solver_seconds": raw["solver_seconds"]}), flush=True)
    return 0 if raw["worker_error"] is None else 1


def acceptance_worker(model_path, raw_path, output_path):
    from direction_separation_accept import accept
    result = accept(json.loads(Path(model_path).read_text()), json.loads(Path(raw_path).read_text()), output_path)
    print(json.dumps({key: result[key] for key in ("status", "support_tau", "support_girth", "expanded_order", "primitive_demand", "benchmark_improvement", "is_counterexample")}), flush=True)
    return 0


def bounded_process(command, stdout_path, stderr_path, seconds, env, phase):
    start = time.monotonic()
    with Path(stdout_path).open("w") as stdout, Path(stderr_path).open("w") as stderr:
        process = subprocess.Popen(command, stdout=stdout, stderr=stderr, env=env, start_new_session=True)
        print(json.dumps({"phase": phase, "pid": process.pid, "external_seconds": seconds}), flush=True)
        timed_out = False
        try:
            returncode = process.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            returncode = process.wait()
    return {"pid": process.pid, "returncode": returncode, "external_timeout": timed_out,
            "elapsed_seconds": round(time.monotonic() - start, 6)}


def run(args):
    output = Path(args.output).resolve()
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    model_path = output.with_suffix(".model.json")
    raw_path = output.with_suffix(".raw.json")
    acceptance_path = output.with_suffix(".acceptance.json")
    solve_stdout = output.with_suffix(".solver.stdout.log")
    solve_stderr = output.with_suffix(".solver.stderr.log")
    accept_stdout = output.with_suffix(".acceptance.stdout.log")
    accept_stderr = output.with_suffix(".acceptance.stderr.log")
    paths = (output, model_path, raw_path, acceptance_path, solve_stdout, solve_stderr, accept_stdout, accept_stderr,
             acceptance_path.with_suffix(".weighted.json"), acceptance_path.with_suffix(".graph.json"))
    if any(path.exists() for path in paths):
        raise FileExistsError("use an unused output prefix; existing evidence is immutable")
    output.parent.mkdir(parents=True, exist_ok=True)
    if args.target:
        model, solver_seconds, role = build_model(), 30, "unseeded_joint_graph_cover_target"
    else:
        graph, _, _, budget = control(args.control)
        model, solver_seconds, role = build_model(10, budget, fixed_graph=graph), 5, "fixed_equality_feasible_control"
    model_path.write_bytes(model_bytes(model))
    sources = ("direction_separation.py", "direction_separation_run.py", "direction_separation_accept.py", "verify.py", "verify_weighted.py", "direction_joint_tight.md", "direction_joint_tight.py", "direction_joint_tight.json")
    result = {"status": "prepared", "role": role, "control_name": args.control,
              "model_file": model_path.name, "rational_model_sha256": digest(model_path),
              "variables": len(model["variables"]), "constraints": len(model["constraints"]),
              "all_adjacency_choices_free": model["all_adjacency_choices_free"],
              "total_weight_ceiling": model["budget"], "competitive_benchmark": "10/3",
              "triangle_counterexample_threshold": "3", "target_solver_calls": int(args.target),
              "control_solver_calls": int(not args.target), "restart_count": 0,
              "limits": {"solver_seconds": solver_seconds, "solver_external_seconds": solver_seconds + 2,
                         "acceptance_external_seconds": 60},
              "source_sha256": {name: digest(HERE / name) for name in sources},
              "global_optimality_certified": False, "infeasibility_certified": False,
              "is_counterexample": False}

    def save():
        output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

    save()
    sage = shutil.which("sage")
    if sage is None:
        raise RuntimeError("Sage interpreter unavailable")
    env = os.environ.copy()
    env.update({"DOT_SAGE": "/private/tmp/ch77-direction-separation-sage", "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache",
                "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"})
    started = time.monotonic()
    command = [sage, "-python", str(Path(__file__).resolve()), "_solve", str(model_path), str(raw_path), str(solver_seconds)]
    result["solver_process"] = bounded_process(command, solve_stdout, solve_stderr, solver_seconds + 2, env, "solver_worker_started")
    result["status"] = "solver_terminal"
    save()
    if raw_path.exists():
        raw = json.loads(raw_path.read_text())
        result["raw_solver_file"] = raw_path.name
        result["raw_solver_sha256"] = digest(raw_path)
        result["numeric_status"] = raw.get("status")
        result["numeric_message"] = raw.get("message")
        result["numeric_objective"] = raw.get("fun")
        result["numeric_dual_bound"] = raw.get("mip_dual_bound")
        result["numeric_gap"] = raw.get("mip_gap")
        result["solver_seconds"] = raw["solver_seconds"]
        result["incumbent_available"] = raw.get("x") is not None
        save()
        if result["incumbent_available"]:
            command = [sage, "-python", str(Path(__file__).resolve()), "_accept", str(model_path), str(raw_path), str(acceptance_path)]
            result["acceptance_process"] = bounded_process(command, accept_stdout, accept_stderr, 60, env, "exact_acceptance_started")
            if acceptance_path.exists():
                acceptance = json.loads(acceptance_path.read_text())
                result["acceptance_file"] = acceptance_path.name
                result["acceptance_sha256"] = digest(acceptance_path)
                if result["acceptance_process"]["returncode"] == 0 and acceptance.get("status") == "graph_and_weighted_expansion_certified":
                    result["status"] = "incumbent_graph_and_expansion_certified"
                    for key in ("support_tau", "support_girth", "primitive_integer_weights", "primitive_demand", "expanded_order",
                                "benchmark_improvement", "exact_model_feasible", "exact_support_within_budget", "is_counterexample"):
                        result[key] = acceptance[key]
                    if not args.target:
                        expected_tau = "10/3" if args.control == "circulant10" else "15/4"
                        if acceptance["support_tau"] != expected_tau or acceptance["exact_model_feasible"] is not True:
                            result["status"] = "control_failed_exact_expectation"
                else:
                    result["status"] = "incumbent_acceptance_incomplete_or_failed"
            else:
                result["status"] = "incumbent_acceptance_failed_before_candidate_export"
        else:
            result["status"] = "terminal_without_incumbent"
            if raw.get("status") == 2:
                result["status"] = "numeric_infeasibility_conflicts_with_known_control"
    else:
        result["status"] = "solver_stopped_without_raw_result"
        result["incumbent_available"] = None
    result["artifacts"] = {path.name: {"sha256": digest(path), "bytes": path.stat().st_size} for path in paths if path != output and path.exists()}
    result["elapsed_seconds"] = round(time.monotonic() - started, 6)
    save()
    print(json.dumps({key: result[key] for key in ("status", "role", "solver_seconds", "support_tau", "benchmark_improvement", "elapsed_seconds") if key in result}), flush=True)
    return result


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "_solve":
        return solve_worker(sys.argv[2], sys.argv[3], float(sys.argv[4]))
    if len(sys.argv) > 1 and sys.argv[1] == "_accept":
        return acceptance_worker(sys.argv[2], sys.argv[3], sys.argv[4])
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--target", action="store_true")
    modes.add_argument("--control", choices=("circulant10", "nonuniform10"))
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    run(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
