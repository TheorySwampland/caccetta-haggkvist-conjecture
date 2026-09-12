"""One externally supervised exact shared-cap kernel diagnostic.

This worker is launched with Sage's Python. It imports Sage only after writing
the manifest and progress records. The independent supervisor owns the single
60-second process-group deadline; this worker does not rely on Python alarms.
No archived research module is imported. See direction_kernel_global.md.
"""

from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction as F
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import sys
import time


SCHEMA = "kernel-global-v1"
ORDER = 10
BUDGET = F(3)
ETA = F(1, 90)
MAX_GRADIENT_ORACLES = 24
GAMMAS = tuple(F(1, 2**j) for j in range(7))
COST_PREFIX = "kernel-global/20260913"
EXPECTED_PYTHON_VERSION = "3.14.3"
EXPECTED_EXECUTABLE_SHA256 = "8613b82ac3d429b4ee02d03200da80a1a863b903b71cd54e9bbe65ae6bff3f78"
EXPECTED_SAGE_VERSION_TEXT = "SageMath version 10.9"
EXPECTED_SAGE_RELEASE_DATE = "2026-05-04"


def rational(value):
    return F(str(value))


def encode(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {key: encode(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [encode(item) for item in value]
    return value


def canonical_bytes(value):
    return json.dumps(encode(value), sort_keys=True, separators=(",", ":")).encode("ascii")


def digest(value):
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def initial_costs(n=ORDER):
    return [
        [
            F(0) if i == j else F(1 + int(hashlib.sha256(
                f"{COST_PREFIX}/{i}/{j}".encode("ascii")
            ).hexdigest()[:4], 16))
            for j in range(n)
        ]
        for i in range(n)
    ]


def matrix_product(left, right):
    n = len(left)
    return [
        [sum((left[i][k] * right[k][j] for k in range(n)), F(0)) for j in range(n)]
        for i in range(n)
    ]


def return_data(kernel):
    square = matrix_product(kernel, kernel)
    n = len(kernel)
    trace_two = sum((square[i][i] for i in range(n)), F(0))
    trace_three = sum((square[i][j] * kernel[j][i] for i in range(n) for j in range(n)), F(0))
    return {"trace_two": trace_two, "trace_three": trace_three,
            "F": 4050 * trace_two + 243000 * trace_three}, square


def gradient(kernel):
    _, square = return_data(kernel)
    n = len(kernel)
    return [[F(0) if i == j else 8100 * kernel[j][i] + 729000 * square[j][i]
             for j in range(n)] for i in range(n)]


def linear_cost(costs, kernel):
    return sum((costs[i][j] * kernel[i][j]
                for i in range(len(kernel)) for j in range(len(kernel))), F(0))


def state(kernel, caps):
    return {"P": kernel, "x": caps}


def mixture(first, second, gamma):
    n = len(first["P"])
    return state(
        [[(1 - gamma) * first["P"][i][j] + gamma * second["P"][i][j]
          for j in range(n)] for i in range(n)],
        [(1 - gamma) * first["x"][j] + gamma * second["x"][j] for j in range(n)],
    )


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_primal(kernel, caps, budget):
    n = len(kernel)
    require(len(caps) == n and all(len(row) == n for row in kernel), "primal dimension")
    require(all(F(0) <= value <= F(1) for value in caps), "cap bound")
    require(sum(caps, F(0)) <= budget, "mass budget")
    for i, row in enumerate(kernel):
        require(row[i] == 0 and sum(row, F(0)) == 1, "stochastic row or diagonal")
        require(all(F(0) <= row[j] <= caps[j] for j in range(n)), "shared capacity")


def check_certificate(costs, budget, certificate):
    kernel, caps = certificate["P"], certificate["x"]
    n = len(kernel)
    require(all(costs[i][j] >= 0 for i in range(n) for j in range(n)), "negative oracle cost")
    check_primal(kernel, caps, budget)
    dual = certificate["dual"]
    row_price, capacity_price = dual["row_price"], dual["capacity_price"]
    mass_price, upper_price = dual["mass_price"], dual["upper_price"]
    require(len(row_price) == n and len(upper_price) == n, "dual dimension")
    require(len(capacity_price) == n and all(len(row) == n for row in capacity_price), "dual matrix dimension")
    require(mass_price >= 0 and min(row_price + upper_price) >= 0, "negative dual price")
    for i in range(n):
        require(capacity_price[i][i] == 0, "dual diagonal")
        for j in range(n):
            if i != j:
                require(capacity_price[i][j] >= 0, "negative capacity price")
                require(row_price[i] - capacity_price[i][j] <= costs[i][j], "dual arc inequality")
    for j in range(n):
        require(sum((capacity_price[i][j] for i in range(n)), F(0))
                <= mass_price + upper_price[j], "dual column inequality")
    primal_value = linear_cost(costs, kernel)
    dual_value = sum(row_price, F(0)) - budget * mass_price - sum(upper_price, F(0))
    require(primal_value == certificate["primal_objective"] == dual_value == dual["objective"],
            "primal-dual objective equality")


def directed_girth(adjacency):
    n = len(adjacency)
    best = n + 1
    for source in range(n):
        distance = [-1] * n
        distance[source] = 0
        queue = deque([source])
        while queue:
            owner = queue.popleft()
            for head in adjacency[owner]:
                if head == source:
                    best = min(best, distance[owner] + 1)
                elif distance[head] < 0:
                    distance[head] = distance[owner] + 1
                    queue.append(head)
    return None if best == n + 1 else best


def weighted_witness(adjacency, weights, girth):
    labels = [i for i, value in enumerate(weights) if value > 0]
    relabel = {old: new for new, old in enumerate(labels)}
    supported = [[relabel[j] for j in adjacency[i] if j in relabel] for i in labels]
    denominator = math.lcm(*(weights[i].denominator for i in labels))
    multiplicities = [int(weights[i] * denominator) for i in labels]
    common = math.gcd(*multiplicities)
    primitive = [value // common for value in multiplicities]
    demand = min(sum(primitive[j] for j in row) for row in supported)
    expanded_order = sum(primitive)
    threshold = (expanded_order + demand - 1) // demand
    require(girth is not None and girth > threshold, "weighted expansion inequality")
    return {"positive_labels": labels, "adjacency": supported,
            "weights": [str(value) for value in primitive],
            "minimum_outdegree": str(demand), "expanded_order": str(expanded_order),
            "base_girth": girth, "ceiling_order_over_degree": str(threshold),
            "status": "exact_weighted_witness_explicit_expansion_pending"}


class Worker:
    def __init__(self, output_dir, source_hash, protocol_hash):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        require(not (self.output_dir / "manifest.json").exists(), "output already has a manifest")
        require(not (self.output_dir / "checkpoint.json").exists(), "output already has a checkpoint")
        self.started = time.monotonic()
        self.source_hash = source_hash
        self.protocol_hash = protocol_hash
        self.counts = {
            "lp_started": 0, "lp_completed": 0, "certified_oracles": 0,
            "target_oracles_completed": 0, "gradient_oracles_completed": 0,
            "dyadic_cost_evaluations": 0, "kernel_evaluations": 0,
            "graph_evaluations": 0, "accepted_steps": 0,
        }
        self.current_state = None
        self.last_oracle = None
        self.last_step = None
        self.last_commit = None
        self.current_oracle_index = None
        self.milp_type = None
        self.qq = None

    def atomic_write(self, name, data, immutable=False):
        target = self.output_dir / name
        temporary = self.output_dir / f".{name}.tmp-{os.getpid()}"
        recorded = {**data, "record_prepared_monotonic_seconds": time.monotonic()}
        payload = (json.dumps(encode(recorded), sort_keys=True, indent=2) + "\n").encode("ascii")
        with temporary.open("xb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        if immutable:
            os.link(temporary, target)
            temporary.unlink()
        else:
            os.replace(temporary, target)
        return {"file": name, "sha256": hashlib.sha256(payload).hexdigest()}

    def progress(self, stage, **extra):
        self.atomic_write("progress.json", {
            "schema": SCHEMA, "stage": stage, "oracle_index": self.current_oracle_index,
            "elapsed_worker_seconds": time.monotonic() - self.started,
            "counts": dict(self.counts), "committed": False, **extra,
        })

    def checkpoint(self, phase, stop_reason=None, candidate_record=None):
        self.atomic_write("checkpoint.json", {
            "schema": SCHEMA, "phase": phase, "last_complete_oracle": self.last_oracle,
            "last_complete_step": self.last_step, "last_commit": self.last_commit,
            "current_state": self.current_state,
            "current_state_sha256": None if self.current_state is None else digest(self.current_state),
            "counts": dict(self.counts), "stop_reason": stop_reason,
            "candidate_record": candidate_record,
            "elapsed_worker_seconds": time.monotonic() - self.started,
        })

    def finish(self, reason, candidate_record=None):
        self.checkpoint("finished", reason, candidate_record)
        result = {
            "schema": SCHEMA, "status": "worker_finished", "stop_reason": reason,
            "candidate_record": candidate_record, "counts": dict(self.counts),
            "last_complete_oracle": self.last_oracle, "last_complete_step": self.last_step,
            "last_commit": self.last_commit,
            "current_state_sha256": None if self.current_state is None else digest(self.current_state),
            "elapsed_worker_seconds": time.monotonic() - self.started,
            "full_counterexample_goal_completed": False,
        }
        self.atomic_write("worker-result.json", result, immutable=True)
        self.progress("finished", stop_reason=reason)
        print(json.dumps(encode(result), sort_keys=True), flush=True)

    def q(self, value):
        value = F(value)
        return self.qq(value.numerator) / self.qq(value.denominator)

    def solve(self, model, role):
        self.counts["lp_started"] += 1
        self.progress("lp_solve", lp_role=role)
        model.solve()
        self.counts["lp_completed"] += 1
        self.progress("lp_solved", lp_role=role)

    def oracle(self, costs, budget, kind):
        n = len(costs)
        require(all(len(row) == n for row in costs), "cost dimension")
        require(all(value >= 0 for row in costs for value in row), "cost sign")
        self.progress("build_primal", oracle_kind=kind)
        primal = self.milp_type(maximization=False, solver="PPL")
        p = primal.new_variable(nonnegative=True)
        x = primal.new_variable(nonnegative=True)
        primal.set_objective(sum(self.q(costs[i][j]) * p[i, j]
                                 for i in range(n) for j in range(n) if i != j))
        for i in range(n):
            primal.add_constraint(sum(p[i, j] for j in range(n) if j != i), min=1, max=1)
        for i in range(n):
            for j in range(n):
                if i != j:
                    primal.add_constraint(p[i, j] - x[j], max=0)
        for j in range(n):
            primal.add_constraint(x[j], max=1)
        primal.add_constraint(sum(x[j] for j in range(n)), max=self.q(budget))
        self.solve(primal, "primal")
        kernel = [[F(0) if i == j else rational(primal.get_values(p[i, j]))
                   for j in range(n)] for i in range(n)]
        caps = [rational(primal.get_values(x[j])) for j in range(n)]

        self.progress("build_dual", oracle_kind=kind)
        dual = self.milp_type(maximization=True, solver="PPL")
        row = dual.new_variable(nonnegative=True)
        capacity = dual.new_variable(nonnegative=True)
        mass = dual.new_variable(nonnegative=True)
        upper = dual.new_variable(nonnegative=True)
        dual.set_objective(sum(row[i] for i in range(n)) - self.q(budget) * mass[0]
                           - sum(upper[j] for j in range(n)))
        for i in range(n):
            for j in range(n):
                if i != j:
                    dual.add_constraint(row[i] - capacity[i, j], max=self.q(costs[i][j]))
        for j in range(n):
            dual.add_constraint(sum(capacity[i, j] for i in range(n) if i != j)
                                - mass[0] - upper[j], max=0)
        self.solve(dual, "dual")
        row_price = [rational(dual.get_values(row[i])) for i in range(n)]
        capacity_price = [[F(0) if i == j else rational(dual.get_values(capacity[i, j]))
                           for j in range(n)] for i in range(n)]
        mass_price = rational(dual.get_values(mass[0]))
        upper_price = [rational(dual.get_values(upper[j])) for j in range(n)]
        certificate = {
            "P": kernel, "x": caps, "primal_objective": linear_cost(costs, kernel),
            "dual": {"row_price": row_price, "capacity_price": capacity_price,
                     "mass_price": mass_price, "upper_price": upper_price,
                     "objective": sum(row_price, F(0)) - budget * mass_price - sum(upper_price, F(0))},
        }
        check_certificate(costs, budget, certificate)
        self.counts["certified_oracles"] += 1
        self.progress("oracle_certified", oracle_kind=kind)
        return certificate

    def graph_record(self, adjacency, weights):
        self.counts["graph_evaluations"] += 1
        n = len(adjacency)
        require(all(row == sorted(set(row)) and i not in row for i, row in enumerate(adjacency)),
                "decoded graph simplicity")
        require(all(row for row in adjacency), "decoded graph sink")
        require(all(value >= 0 for value in weights), "decoded negative weight")
        row_masses = [sum((weights[j] for j in row), F(0)) for row in adjacency]
        require(min(row_masses) >= 1, "decoded cover row")
        labels = [i for i in range(n) if weights[i] > 0]
        require(all(weights[j] > 0 for row in adjacency for j in row), "arc enters zero-weight owner")
        girth = directed_girth(adjacency)
        require(girth is not None, "sink-free graph has no cycle")
        mass = sum(weights, F(0))
        is_weighted_counterexample = mass <= girth - 1
        return {
            "adjacency": adjacency, "adjacency_sha256": digest(adjacency), "girth": girth,
            "cover": weights, "cover_mass": mass, "row_masses": row_masses,
            "positive_labels": labels, "cover_is_asserted_optimal": False,
            "girth_four_benchmark_improved": girth >= 4 and mass < F(10, 3),
            "weighted_counterexample_witness":
                weighted_witness(adjacency, weights, girth) if is_weighted_counterexample else None,
        }

    def evaluate_kernel(self, current, eta=ETA):
        self.counts["kernel_evaluations"] += 1
        kernel, caps = current["P"], current["x"]
        n = len(kernel)
        data, _ = return_data(kernel)
        raw = [[j for j in range(n) if kernel[i][j] > 0] for i in range(n)]
        retained = [[j for j in range(n) if kernel[i][j] >= eta] for i in range(n)]
        retained_masses = [sum((kernel[i][j] for j in retained[i]), F(0)) for i in range(n)]
        h = min(retained_masses)
        require(h > 0, "threshold removed an entire row")
        raw_cover = [value / h for value in caps]
        capped_cover = [min(F(1), value) for value in raw_cover]
        return {**data, "raw_graph": self.graph_record(raw, caps),
                "threshold": {"eta": eta, "h": h, "retained_transition_masses": retained_masses,
                              "raw_cover": raw_cover, "raw_cover_mass": sum(raw_cover, F(0)),
                              "trace_gate_passed": data["trace_two"] < 2 * eta**2
                              and data["trace_three"] < 3 * eta**3,
                              "graph": self.graph_record(retained, capped_cover)}}

    @staticmethod
    def has_counterexample(evaluation):
        return (evaluation["raw_graph"]["weighted_counterexample_witness"] is not None
                or evaluation["threshold"]["graph"]["weighted_counterexample_witness"] is not None)

    def controls(self):
        self.progress("control_oracle")
        costs = [[F(0), F(0), F(2)], [F(0), F(0), F(3)], [F(1), F(0), F(0)]]
        certificate = self.oracle(costs, F(3, 2), "control")
        require(certificate["x"] == [F(1, 2)] * 3, "fractional control caps")
        require(certificate["P"] == [[F(0) if i == j else F(1, 2) for j in range(3)]
                                      for i in range(3)], "fractional control kernel")
        require(certificate["primal_objective"] == 3, "fractional control optimum")

        self.progress("control_threshold")
        epsilon = F(1, 100)
        rows = [[1, 4], [2, 5], [3, 5], [0, 4], [1, 5], [3, 4]]
        caps = [1 - epsilon] * 4 + [epsilon] * 2
        kernel = [[caps[j] if j in rows[i] else F(0) for j in range(6)] for i in range(6)]
        check_primal(kernel, caps, F(4))
        epsilon_evaluation = self.evaluate_kernel(state(kernel, caps), epsilon)
        twice_evaluation = self.evaluate_kernel(state(kernel, caps), 2 * epsilon)
        require(epsilon_evaluation["trace_two"] == 2 * epsilon**2, "control second trace")
        require(epsilon_evaluation["trace_three"] == 6 * epsilon**2 * (1 - epsilon), "control third trace")
        require(epsilon_evaluation["threshold"]["graph"]["girth"] == 2
                and epsilon_evaluation["threshold"]["h"] == 1, "threshold equality boundary")
        require(twice_evaluation["threshold"]["graph"]["girth"] == 4
                and twice_evaluation["threshold"]["h"] == F(99, 100), "threshold deletion")
        require(twice_evaluation["threshold"]["graph"]["cover"] == [F(1)] * 4 + [F(1, 99)] * 2,
                "threshold cover cost")

        self.progress("control_union")
        forward = [[F(int(j == (i + 1) % 3)) for j in range(3)] for i in range(3)]
        backward = [[F(int(j == (i - 1) % 3)) for j in range(3)] for i in range(3)]
        first, second = state(forward, [F(1)] * 3), state(backward, [F(1)] * 3)
        middle = mixture(first, second, F(1, 2))
        evaluations = [self.evaluate_kernel(item) for item in (first, second, middle)]
        require([item["raw_graph"]["girth"] for item in evaluations] == [3, 3, 2], "mixture girth control")
        require([item["F"] for item in evaluations] == [F(729000), F(729000), F(188325)],
                "mixture objective control")
        record = {
            "schema": SCHEMA, "all_controls_passed": True,
            "fractional_oracle": {"n": 3, "budget": F(3, 2), "costs": costs, "certificate": certificate},
            "threshold_boundary": {"epsilon": epsilon, "state": state(kernel, caps),
                                   "at_epsilon": epsilon_evaluation, "at_twice_epsilon": twice_evaluation},
            "mixture_union": {"states": [first, second, middle], "evaluations": evaluations},
            "counts_after_controls": dict(self.counts),
        }
        self.last_commit = self.atomic_write("controls.json", record, immutable=True)
        self.checkpoint("controls_complete")

    def save_target_oracle(self, index, costs, input_state):
        self.current_oracle_index = index
        kind = "initial" if index == 0 else "gradient"
        certificate = self.oracle(costs, BUDGET, kind)
        returned = state(certificate["P"], certificate["x"])
        self.progress("oracle_graph_evaluation")
        evaluation = self.evaluate_kernel(returned)
        self.counts["target_oracles_completed"] += 1
        if index > 0:
            self.counts["gradient_oracles_completed"] += 1
        record = {
            "schema": SCHEMA, "index": index, "kind": kind, "budget": BUDGET,
            "previous_commit": self.last_commit, "input_state": input_state,
            "input_state_sha256": None if input_state is None else digest(input_state),
            "costs": costs, "costs_sha256": digest(costs), "certificate": certificate,
            "returned_state_sha256": digest(returned), "evaluation": evaluation,
            "counts_after_oracle": dict(self.counts),
            "elapsed_worker_seconds": time.monotonic() - self.started,
        }
        reference = self.atomic_write(f"oracle-{index:04d}.json", record, immutable=True)
        self.last_oracle = reference
        return returned, evaluation, reference

    def run(self):
        costs = initial_costs()
        executable_hash = file_digest(sys.executable)
        manifest = {
            "schema": SCHEMA, "source_sha256": self.source_hash, "protocol_sha256": self.protocol_hash,
            "n": ORDER, "budget": BUDGET, "eta": ETA, "maximum_gradient_oracles": MAX_GRADIENT_ORACLES,
            "gammas": GAMMAS, "objective_coefficients": {"trace_two": 4050, "trace_three": 243000},
            "initial_cost_prefix": COST_PREFIX, "initial_costs": costs, "initial_costs_sha256": digest(costs),
            "python_version": platform.python_version(), "python_executable": sys.executable,
            "python_executable_sha256": executable_hash,
            "expected_python_version": EXPECTED_PYTHON_VERSION,
            "expected_python_executable_sha256": EXPECTED_EXECUTABLE_SHA256,
            "worker_started_monotonic_seconds": self.started,
            "external_supervisor_required": True, "worker_time_limit_seconds": None,
            "global_time_limit_seconds": 60, "controls_share_global_limit": True,
            "oracle_optimality_certification": "exact rational primal and dual equality; no vertex assertion",
        }
        self.last_commit = self.atomic_write("manifest.json", manifest, immutable=True)
        self.checkpoint("manifest_complete")
        self.progress("runtime_verification")
        require(platform.python_version() == EXPECTED_PYTHON_VERSION, "Sage Python version mismatch")
        require(executable_hash == EXPECTED_EXECUTABLE_SHA256, "Sage Python executable hash mismatch")
        self.progress("sage_import")
        from sage.all import MixedIntegerLinearProgram, QQ, version
        self.milp_type, self.qq = MixedIntegerLinearProgram, QQ
        sage_version = version()
        self.atomic_write("runtime.json", {"schema": SCHEMA, "sage_version": sage_version,
                                           "python_version": platform.python_version(),
                                           "python_executable": sys.executable,
                                           "python_executable_sha256": executable_hash,
                                           "expected_sage_version_text": EXPECTED_SAGE_VERSION_TEXT,
                                           "expected_sage_release_date": EXPECTED_SAGE_RELEASE_DATE}, immutable=True)
        require(EXPECTED_SAGE_VERSION_TEXT in sage_version and EXPECTED_SAGE_RELEASE_DATE in sage_version,
                "Sage version mismatch")
        self.controls()
        self.current_oracle_index = 0
        first, first_evaluation, first_reference = self.save_target_oracle(0, costs, None)
        self.current_state = first
        self.last_commit = first_reference
        self.checkpoint("initial_complete")
        if self.has_counterexample(first_evaluation):
            self.finish("weighted_counterexample_witness", first_reference)
            return

        for index in range(1, MAX_GRADIENT_ORACLES + 1):
            before = self.current_state
            before_data, _ = return_data(before["P"])
            costs = gradient(before["P"])
            returned, evaluation, oracle_reference = self.save_target_oracle(index, costs, before)
            gap = linear_cost(costs, before["P"]) - linear_cost(costs, returned["P"])
            require(gap >= 0, "certified oracle has negative gap")
            if self.has_counterexample(evaluation):
                self.finish("weighted_counterexample_witness", oracle_reference)
                return
            self.progress("dyadic_cost_evaluation")
            trials = []
            best_gamma = None
            best_state = None
            best_value = before_data["F"]
            for gamma in GAMMAS:
                proposed = mixture(before, returned, gamma)
                check_primal(proposed["P"], proposed["x"], BUDGET)
                data, _ = return_data(proposed["P"])
                self.counts["dyadic_cost_evaluations"] += 1
                trials.append({"gamma": gamma, **data})
                if data["F"] < best_value:
                    best_gamma, best_state, best_value = gamma, proposed, data["F"]
            accepted_evaluation = None
            if best_state is not None:
                self.progress("accepted_mixture_graph_evaluation")
                accepted_evaluation = self.evaluate_kernel(best_state)
                self.counts["accepted_steps"] += 1
            record = {
                "schema": SCHEMA, "index": index, "previous_commit": self.last_commit,
                "oracle": oracle_reference, "input_state_sha256": digest(before),
                "input_return_data": before_data, "oracle_gap": gap, "first_order_gap_zero": gap == 0,
                "dyadic_trials": trials, "chosen_gamma": best_gamma,
                "accepted_state": best_state,
                "accepted_state_sha256": None if best_state is None else digest(best_state),
                "accepted_evaluation": accepted_evaluation, "counts_after_step": dict(self.counts),
                "elapsed_worker_seconds": time.monotonic() - self.started,
            }
            step_reference = self.atomic_write(f"step-{index:04d}.json", record, immutable=True)
            self.last_step = step_reference
            self.last_commit = step_reference
            if best_state is not None:
                self.current_state = best_state
            self.checkpoint("step_complete")
            if best_state is None:
                self.finish("dyadic_grid_stall")
                return
            if self.has_counterexample(accepted_evaluation):
                self.finish("weighted_counterexample_witness", step_reference)
                return
        self.finish("gradient_oracle_limit")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--expect-source-sha256", required=True)
    parser.add_argument("--expect-protocol-sha256", required=True)
    args = parser.parse_args()
    source = Path(__file__).resolve()
    protocol = source.with_suffix(".md")
    require(file_digest(source) == args.expect_source_sha256, "worker source hash mismatch")
    require(file_digest(protocol) == args.expect_protocol_sha256, "worker protocol hash mismatch")
    worker = Worker(args.output_dir, args.expect_source_sha256, args.expect_protocol_sha256)
    try:
        worker.run()
    except Exception as error:
        worker.progress("worker_error", error_type=type(error).__name__, error=str(error))
        worker.atomic_write("worker-error.json", {"schema": SCHEMA,
                            "error_type": type(error).__name__, "error": str(error),
                            "counts": dict(worker.counts),
                            "elapsed_worker_seconds": time.monotonic() - worker.started}, immutable=True)
        raise


if __name__ == "__main__":
    main()
