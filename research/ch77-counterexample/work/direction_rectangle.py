"""One fixed rectangle-state preparation, activation solve and exact acceptance."""

from __future__ import annotations

import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "direction_tiling_launch.candidate.json"
TEMPLATE_SHA = "bf42c12f6e420f346705f3bdb15ba670f45d4a9e825139b6af3fd3dd8f840f05"
PREFIX = HERE / "direction_rectangle"


def path(suffix):
    return Path(str(PREFIX) + suffix)


def digest(filename):
    return sha256(Path(filename).read_bytes()).hexdigest()


def save(filename, data):
    filename = Path(filename)
    temporary = filename.with_name(filename.name + ".tmp")
    temporary.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    os.replace(temporary, filename)


def load(suffix):
    return json.loads(path(suffix).read_text())


def sources():
    names = ["direction_rectangle.py", "direction_rectangle_protocol.md",
             "direction_rectangle_theory.md", "direction_tiling_launch.candidate.json",
             "direction_separation_accept.py",
             "direction_fresh.py", "verify.py", "verify_weighted.py"]
    return {name: digest(HERE / name) for name in names}


def prepare():
    if path(".model.json").exists():
        raise FileExistsError("prepared model already exists")
    signal.alarm(10)
    started = time.monotonic()
    assert digest(TEMPLATE) == TEMPLATE_SHA
    graph = json.loads(TEMPLATE.read_text())["adjacency"]
    n = len(graph)
    assert n == 24 and all(len(row) == len(set(row)) == 7 for row in graph)
    outgoing = list(map(set, graph))
    incoming = [{u for u in range(n) if v in outgoing[u]} for v in range(n)]
    assert all(len(row) == 7 for row in incoming)
    rectangles = set()
    for row in graph:
        for mask in range(1, 1 << len(row)):
            heads = [v for j, v in enumerate(row) if mask >> j & 1]
            tails = set.intersection(*(incoming[v] for v in heads))
            closed_heads = set.intersection(*(outgoing[u] for u in tails))
            rectangles.add((tuple(sorted(tails)), tuple(sorted(closed_heads))))
            if len(rectangles) > 1024:
                raise RuntimeError("rectangle-state size guard exceeded; no alternate input")
    maximal_count = len(rectangles)
    stars = [(tuple(sorted(incoming[v])), (v,)) for v in range(n)]
    rectangles.update(stars)
    rectangles = sorted(rectangles)
    assert len(rectangles) <= 1024
    adjacency = [[j for j, (s2, _) in enumerate(rectangles) if set(t1).intersection(s2)]
                 for _, t1 in rectangles]
    m = len(rectangles)
    star_indices = [rectangles.index(star) for star in stars]
    primal = [F(0)] * m
    for i in star_indices:
        primal[i] += F(1, 7)
    dual = primal[:]
    assert all(sum(primal[j] for j in row) >= 1 for row in adjacency)
    assert all(sum(dual[i] for i, row in enumerate(adjacency) if j in row) <= 1 for j in range(m))
    assert [[v for v, j in enumerate(star_indices) if j in adjacency[i]] for i in star_indices] == graph
    # Variable order: z_0,...,z_(m-1),x_0,...,x_(m-1).
    constraints = []
    for i, row in enumerate(adjacency):
        constraints.append({"terms": [[i, -1], [m + i, 1]], "lower": None, "upper": "0"})
        constraints.append({"terms": [[i, -1]] + [[m + j, 1] for j in row], "lower": "0", "upper": None})
    constraints.append({"terms": [[i, 1] for i in range(m)], "lower": "1", "upper": None})
    constraints.append({"terms": [[m + i, 1] for i in range(m)], "lower": None, "upper": "24/7"})
    data = {"template_sha256": TEMPLATE_SHA, "source_sha256": sources(),
            "maximal_rectangle_count": maximal_count, "n": m,
            "rectangles": [{"S": list(s), "T": list(t)} for s, t in rectangles],
            "adjacency": adjacency, "star_indices": star_indices,
            "full_control": {"optimum": "24/7", "primal": list(map(str, primal)), "dual": list(map(str, dual))},
            "constraints": constraints, "variables": 2 * m,
            "budget": "24/7", "preparation_seconds": time.monotonic() - started}
    save(path(".model.json"), data)
    signal.alarm(0)
    print(json.dumps({"states": m, "maximal_rectangles": maximal_count, "arcs": sum(map(len, adjacency)),
                      "constraints": len(constraints), "preparation_seconds": data["preparation_seconds"]}), flush=True)


def solve_worker():
    import numpy as np
    import scipy
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix
    model = load(".model.json")
    assert model["source_sha256"] == sources()
    m = model["n"]
    ri, ci, coefficients, lower, upper = [], [], [], [], []
    for r, row in enumerate(model["constraints"]):
        for column, coefficient in row["terms"]:
            ri.append(r)
            ci.append(column)
            coefficients.append(coefficient)
        lower.append(-np.inf if row["lower"] is None else float(F(row["lower"])))
        upper.append(np.inf if row["upper"] is None else float(F(row["upper"])))
    matrix = coo_matrix((coefficients, (ri, ci)), shape=(len(lower), 2 * m)).tocsc()
    options = {"time_limit": 30.0, "mip_rel_gap": 0.0, "threads": 1, "parallel": "off", "disp": True}
    started = time.monotonic()
    result = milp(np.r_[np.zeros(m), np.ones(m)], integrality=np.r_[np.ones(m), np.zeros(m)],
                  bounds=Bounds(np.zeros(2 * m), np.ones(2 * m)),
                  constraints=LinearConstraint(matrix, lower, upper), options=options.copy())
    raw = {key: getattr(result, key, None) for key in
           ("status", "message", "success", "fun", "mip_node_count", "mip_dual_bound", "mip_gap")}
    for key, value in list(raw.items()):
        if isinstance(value, float) and not math.isfinite(value):
            raw[key] = str(value)
    raw.update({"x": None if result.x is None else result.x.tolist(), "options": options,
                "solver_seconds": time.monotonic() - started, "scipy_version": scipy.__version__,
                "python_version": sys.version, "model_sha256": digest(path(".model.json")),
                "global_optimality_certified": False, "infeasibility_certified": False})
    save(path(".raw.json"), raw)


def acceptance_worker():
    from direction_fresh import components, induced
    from direction_separation_accept import cover_certificate
    import verify
    import verify_weighted
    model, raw = load(".model.json"), load(".raw.json")
    assert raw["model_sha256"] == digest(path(".model.json"))
    assert model["source_sha256"] == sources()
    vector, m = raw["x"], model["n"]
    assert vector is not None and len(vector) == 2 * m
    assert all(math.isfinite(x) and min(abs(x), abs(x - 1)) <= 1e-6 for x in vector[:m])
    labels = [i for i, value in enumerate(vector[:m]) if value > 0.5]
    assert labels
    graph = induced(model["adjacency"], labels)
    result = {"status": "acceptance_started", "model_sha256": digest(path(".model.json")),
              "raw_sha256": digest(path(".raw.json")), "activation_labels": labels[:],
              "stages": [], "global_optimality_certified": False, "is_counterexample": False}
    save(path(".acceptance.json"), result)
    while True:
        assert all(graph)
        cert = cover_certificate(graph)
        weights = list(map(F, cert["primal"]))
        stage = {"labels": labels[:], "adjacency": graph, "certificate": cert}
        result["stages"].append(stage)
        save(path(".acceptance.json"), result)
        girth_cycle = verify.bfs_shortest_cycle(graph)
        girth = len(girth_cycle) - 1
        assert girth == verify.boolean_matrix_girth(graph) and girth >= 4
        sccs = components(graph)
        stage.update({"girth": girth, "shortest_cycle": girth_cycle, "sccs": sccs})
        if len(result["stages"]) == 1:
            assignment = [F(0)] * (2 * m)
            for i, label in enumerate(labels):
                assignment[label], assignment[m + label] = F(1), weights[i]
            feasible = all(0 <= x <= 1 for x in assignment)
            for row in model["constraints"]:
                value = sum(coefficient * assignment[j] for j, coefficient in row["terms"])
                feasible &= row["lower"] is None or value >= F(row["lower"])
                feasible &= row["upper"] is None or value <= F(row["upper"])
            result["activation_exact_model_feasible"] = feasible
        save(path(".acceptance.json"), result)
        support = [i for i, weight in enumerate(weights) if weight > 0]
        if len(support) < len(graph):
            stage["restriction"] = "positive_primal_support"
        elif len(sccs) > 1:
            sinks = [part for part in sccs if all(v in part for u in part for v in graph[u])]
            support = min(sinks, key=lambda part: min(labels[u] for u in part))
            stage["restriction"] = "sink_scc_with_smallest_original_label"
        else:
            break
        graph, labels = induced(graph, support), [labels[i] for i in support]
        save(path(".acceptance.json"), result)
    tau = sum(weights)
    denominator = math.lcm(*(w.denominator for w in weights))
    integers = [int(w * denominator) for w in weights]
    common = math.gcd(denominator, *integers)
    demand, integers = denominator // common, [w // common for w in integers]
    n = sum(integers)
    result.update({"status": "exact_positive_scc_certified", "support_labels": labels,
                   "support_adjacency": graph, "support_tau": str(tau), "support_girth": girth,
                   "weights": list(map(str, weights)), "least_denominator": denominator,
                   "primitive_integer_weights": integers, "primitive_demand": demand, "expanded_order": n,
                   "matched_mass_improved": tau < F(24, 7), "below_degree_seven_reference_mass": tau < F(22, 7),
                   "exact_selected_support_within_budget": tau <= F(24, 7),
                   "rational_gap": str(tau - (girth - 1)), "integer_slack": n - demand * (girth - 1),
                   "critical_same_degree_girth_order": (girth - 1) * demand + 1})
    save(path(".acceptance.json"), result)
    weighted = {"n": len(graph), "adjacency": graph, "weights": integers, "r": demand,
                "target_n": n, "girth": girth}
    save(path(".weighted.json"), weighted)
    if n > 4096:
        result["status"] = "exact_specification_explicit_expansion_pending_size_guard"
    else:
        verified = verify_weighted.verify_weighted_data(weighted)
        assert verified["valid_construction"] and verified["satisfies_declared_model"] and verified["meets_required_girth"]
        final = verify_weighted.write_verified_graph(verified, path(".graph.json"))
        assert final["is_counterexample"] == verified["is_counterexample"]
        final_girth = final["bfs_girth"]
        result.update({"status": "exact_expansion_and_thinning_verified", "weighted_verification": verified,
                       "final_verification": final, "is_counterexample": final["is_counterexample"],
                       "final_girth": final_girth, "final_rational_gap": str(tau - (final_girth - 1)),
                       "final_integer_slack": n - demand * (final_girth - 1),
                       "final_critical_same_degree_girth_order": (final_girth - 1) * demand + 1})
    save(path(".acceptance.json"), result)
    print(json.dumps({k: result[k] for k in ("status", "support_tau", "support_girth", "expanded_order", "primitive_demand", "is_counterexample")}), flush=True)


def bounded_phase(phase):
    output = path(f".{phase}.run.json")
    if output.exists() or (phase == "solve" and path(".raw.json").exists()):
        raise FileExistsError("phase already reserved or completed")
    seconds = 45 if phase == "solve" else 90
    data = {"status": "reserved", "phase": phase, "source_sha256": sources(),
            "model_sha256": digest(path(".model.json")), "external_limit_seconds": seconds}
    with output.open("x") as stream:
        stream.write(json.dumps(data, indent=2, sort_keys=True) + "\n")
    env = os.environ.copy()
    env.update({"DOT_SAGE": "/private/tmp/ch77-rectangle-sage", "PYTHONPYCACHEPREFIX": "/private/tmp/ch77-pycache",
                "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"})
    command = ["/usr/local/bin/sage", "-python", str(Path(__file__).resolve()), "_" + phase]
    started = time.monotonic()
    with path(f".{phase}.stdout.log").open("w") as stdout, path(f".{phase}.stderr.log").open("w") as stderr:
        process = subprocess.Popen(command, stdout=stdout, stderr=stderr, env=env, start_new_session=True)
        print(json.dumps({"phase": phase, "pid": process.pid, "external_seconds": seconds}), flush=True)
        timed_out = False
        try:
            returncode = process.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            returncode = process.wait()
        except BaseException:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
            data["status"] = "supervisor_interrupted_child_reaped"
            save(output, data)
            raise
    data["process"] = {"pid": process.pid, "returncode": returncode, "external_timeout": timed_out,
                       "elapsed_seconds": time.monotonic() - started}
    data["status"] = "terminal"
    save(output, data)
    print(json.dumps(data["process"]), flush=True)


if __name__ == "__main__":
    def interrupted(signum, frame):
        raise SystemExit(128 + signum)

    for signum in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, interrupted)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "solve", "accept", "_solve", "_accept"))
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare()
    elif args.phase == "_solve":
        solve_worker()
    elif args.phase == "_accept":
        acceptance_worker()
    else:
        bounded_phase(args.phase)
