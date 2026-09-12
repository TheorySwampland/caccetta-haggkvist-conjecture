"""One bounded safe-dyadic correction, reusing two accepted oracle records.

Launch only through the independent adaptive supervisor after source freeze.
Frozen original helpers are hash-checked before import. No old control or
oracle is rerun. All new arithmetic and LP calls share one external deadline.
"""

from __future__ import annotations

import argparse
from fractions import Fraction as F
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import sys
import time


SCHEMA = "kernel-adaptive-v1"
MAX_NEW_GRADIENT_ORACLES = 23
MAX_COMBINED_GRADIENT_ORACLES = 24
DENOMINATOR_BIT_LIMIT = 8192
SOURCE_BINDINGS = {
    "direction_kernel_global.py": "5fa5c86bf30ec0d89cfb4a0a277faebbb850fb86d2b4adf39fb8ae8b1f5c6213",
    "direction_kernel_global.md": "5b37349ead4e830a6c229d75f11a60fb32ff554d47e0b06e2d5b247267eba992",
    "direction_kernel_rounding.md": "140811cae6d4d923119a0bef0914c2bba2a7a628acf6f64f4fb4a38690cde656",
    "direction_kernel_step.md": "b97c5b4f0c01e42d84b0a0f6375a3c385bc32a255eb2359f2c7d41c5077099c2",
    "direction_kernel_global_accept.json": "2539a5d27e649a230b800e43b315d922ed4ec43a28182289c961547fa3333dcb",
    "direction_kernel_global_artifact/oracle-0000.json": "f4ea9bf4b5d38a5e6ac9d89cf77c80d2cc22476f4d168e16e8c9ec24543809eb",
    "direction_kernel_global_artifact/oracle-0001.json": "7aa795bb3fa89beccab86c25c28ded8e63c828e7bfd37d551468962bc18045cd",
    "direction_kernel_global_artifact/step-0001.json": "efefd1e474eb7a3559f1fe5df5302102bfe3e09141edcc201f513b864cdc643d",
    "direction_kernel_global_artifact/worker-result.json": "d8002b42d401d337943b681a8fd85290a527f8fb8f2fba8871eb224c61fb102e",
}
EXPECTED_HISTORICAL_COUNTS = {
    "lp_started": 6, "lp_completed": 6, "certified_oracles": 3,
    "target_oracles_completed": 2, "gradient_oracles_completed": 1,
    "dyadic_cost_evaluations": 7, "kernel_evaluations": 7,
    "graph_evaluations": 14, "accepted_steps": 0,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def file_digest(path):
    checksum = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    return checksum.hexdigest()


def load_bound_input(directory):
    for name, expected in SOURCE_BINDINGS.items():
        require(file_digest(directory / name) == expected, f"frozen input changed: {name}")
    acceptance = json.loads((directory / "direction_kernel_global_accept.json").read_bytes())
    require(acceptance["status"] == "ACCEPTED", "predecessor acceptance did not pass")
    for name in ("oracle-0000.json", "oracle-0001.json", "step-0001.json", "worker-result.json"):
        require(acceptance["artifact_sha256"][name]
                == SOURCE_BINDINGS[f"direction_kernel_global_artifact/{name}"], "predecessor artifact binding")
    for name in ("direction_kernel_global.py", "direction_kernel_global.md", "direction_kernel_rounding.md"):
        require(acceptance["source_bindings"][name] == SOURCE_BINDINGS[name], "predecessor source binding")
    artifact = directory / "direction_kernel_global_artifact"
    first = json.loads((artifact / "oracle-0000.json").read_bytes())
    second = json.loads((artifact / "oracle-0001.json").read_bytes())
    step = json.loads((artifact / "step-0001.json").read_bytes())
    result = json.loads((artifact / "worker-result.json").read_bytes())
    require(result["stop_reason"] == "dyadic_grid_stall" and step["chosen_gamma"] is None,
            "predecessor stopping state changed")
    require(result["counts"] == EXPECTED_HISTORICAL_COUNTS, "predecessor counter baseline")
    require(step["oracle_gap"] == "8100" and not acceptance["weighted_witness_records"],
            "predecessor correction premise")
    return {"first": first, "second": second, "historical_counts": result["counts"]}


def import_frozen_helper(directory):
    path = directory / "direction_kernel_global.py"
    require(file_digest(path) == SOURCE_BINDINGS[path.name], "helper changed before import")
    spec = importlib.util.spec_from_file_location("_ch77_kernel_global_frozen", path)
    require(spec is not None and spec.loader is not None, "cannot load frozen helper")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper


def decode_state(record):
    certificate = record["certificate"]
    return {"P": [[F(value) for value in row] for row in certificate["P"]],
            "x": [F(value) for value in certificate["x"]]}


def denominator_record(current):
    values = [value for row in current["P"] for value in row] + current["x"]
    denominator = math.lcm(*(value.denominator for value in values))
    return {"common_denominator": str(denominator), "bit_length": denominator.bit_length()}


def safe_dyadic(bound):
    require(F(0) < bound <= F(1, 2), "invalid rational safe bound")
    exponent = max(1, bound.denominator.bit_length() - bound.numerator.bit_length())
    if bound.numerator * (1 << exponent) < bound.denominator:
        exponent += 1
    value = F(1, 1 << exponent)
    require(value <= bound and (exponent == 1 or 2 * value > bound), "dyadic maximality")
    return value, exponent


def worker_class(base):
    class AdaptiveWorker(base.Worker):
        def __init__(self, output_dir, source_hash, protocol_hash, source_dir, bundle):
            self.historical_counts = dict(bundle["historical_counts"])
            self.denominator_boundary_record = None
            super().__init__(output_dir, source_hash, protocol_hash)
            self.counts.update({"safe_cost_evaluations": 0, "coefficient_calculations": 0})
            self.source_dir = source_dir
            self.bundle = bundle

        def cumulative_counts(self):
            return {key: self.historical_counts.get(key, 0) + self.counts.get(key, 0)
                    for key in sorted(set(self.historical_counts) | set(self.counts))}

        def atomic_write(self, name, data, immutable=False):
            adapted = {**data, "schema": SCHEMA, "cumulative_counts": self.cumulative_counts(),
                       "denominator_boundary_record": self.denominator_boundary_record}
            return super().atomic_write(name, adapted, immutable=immutable)

        def copy_reused(self, index):
            original_name = f"oracle-{index:04d}.json"
            source = self.source_dir / "direction_kernel_global_artifact" / original_name
            payload = source.read_bytes()
            expected = SOURCE_BINDINGS[f"direction_kernel_global_artifact/{original_name}"]
            require(hashlib.sha256(payload).hexdigest() == expected, "reused bytes changed")
            name = f"reused-{original_name}"
            target = self.output_dir / name
            temporary = self.output_dir / f".{name}.tmp-{os.getpid()}"
            with temporary.open("xb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.link(temporary, target)
            temporary.unlink()
            return {"file": name, "sha256": expected}

        def evaluate_kernel(self, current, eta=base.ETA):
            evaluation = super().evaluate_kernel(current, eta)
            evaluation["state_denominator"] = denominator_record(current)
            return evaluation

        def finish(self, reason, candidate_record=None):
            self.checkpoint("finished", reason, candidate_record)
            result = {
                "schema": SCHEMA, "status": "worker_finished", "stop_reason": reason,
                "candidate_record": candidate_record, "counts": dict(self.counts),
                "last_complete_oracle": self.last_oracle, "last_complete_step": self.last_step,
                "last_commit": self.last_commit,
                "current_state_sha256": None if self.current_state is None else base.digest(self.current_state),
                "elapsed_worker_seconds": time.monotonic() - self.started,
                "full_counterexample_goal_completed": False,
            }
            self.atomic_write("worker-result.json", result, immutable=True)
            self.progress("finished", stop_reason=reason)
            print(json.dumps(base.encode({**result, "cumulative_counts": self.cumulative_counts(),
                                          "denominator_boundary_record": self.denominator_boundary_record}),
                             sort_keys=True), flush=True)

        def stop_for_evaluation(self, evaluation, reference):
            if self.has_counterexample(evaluation):
                self.finish("weighted_counterexample_witness", reference)
                return True
            if evaluation["state_denominator"]["bit_length"] > DENOMINATOR_BIT_LIMIT:
                self.denominator_boundary_record = reference
                self.finish("denominator_bit_limit")
                return True
            return False

        def cubic_data(self, before, returned, gap):
            self.progress("cubic_coefficients")
            p, q = before["P"], returned["P"]
            n = len(p)
            difference = [[q[i][j] - p[i][j] for j in range(n)] for i in range(n)]
            square = base.matrix_product(difference, difference)
            trace_d_squared = sum((square[i][i] for i in range(n)), F(0))
            trace_p_d_squared = sum((p[i][j] * square[j][i] for i in range(n) for j in range(n)), F(0))
            trace_d_cubed = sum((square[i][j] * difference[j][i] for i in range(n) for j in range(n)), F(0))
            b = 4050 * trace_d_squared + 729000 * trace_p_d_squared
            c = 243000 * trace_d_cubed
            remainder_bound = max(b, F(0)) + max(c, F(0))
            maximum = max(gap, remainder_bound)
            rational_bound = None
            dyadic_bound = None
            exponent = None
            if gap > 0:
                rational_bound = gap / (2 * maximum)
                dyadic_bound, exponent = safe_dyadic(rational_bound)
            self.counts["coefficient_calculations"] += 1
            return {"gap": gap, "b": b, "c": c,
                    "positive_remainder_bound": remainder_bound, "max_bound": maximum,
                    "safe_gamma": rational_bound, "safe_dyadic_gamma": dyadic_bound,
                    "dyadic_exponent": exponent,
                    "trace_D_squared": trace_d_squared, "trace_P_D_squared": trace_p_d_squared,
                    "trace_D_cubed": trace_d_cubed}

        def run(self):
            executable_hash = file_digest(sys.executable)
            manifest = {
                "schema": SCHEMA, "source_sha256": self.source_hash, "protocol_sha256": self.protocol_hash,
                "source_bindings": SOURCE_BINDINGS, "historical_counts": self.historical_counts,
                "n": base.ORDER, "budget": base.BUDGET, "eta": base.ETA,
                "original_grid": base.GAMMAS, "maximum_new_gradient_oracles": MAX_NEW_GRADIENT_ORACLES,
                "maximum_combined_gradient_oracles": MAX_COMBINED_GRADIENT_ORACLES,
                "denominator_bit_limit": DENOMINATOR_BIT_LIMIT,
                "extra_candidate": "largest dyadic at most gap/(2*max(gap,b_positive+c_positive))",
                "objective_coefficients": {"trace_two": 4050, "trace_three": 243000},
                "reused_oracle_records": 2, "old_controls_reexecuted": False,
                "old_oracle_solves_reexecuted": False,
                "python_version": platform.python_version(), "python_executable": sys.executable,
                "python_executable_sha256": executable_hash,
                "expected_python_version": base.EXPECTED_PYTHON_VERSION,
                "expected_python_executable_sha256": base.EXPECTED_EXECUTABLE_SHA256,
                "integer_string_conversion_limit": sys.get_int_max_str_digits(),
                "worker_started_monotonic_seconds": self.started,
                "external_supervisor_required": True, "global_time_limit_seconds": 60,
            }
            self.last_commit = self.atomic_write("manifest.json", manifest, immutable=True)
            self.checkpoint("manifest_complete")
            self.progress("runtime_verification")
            require(platform.python_version() == base.EXPECTED_PYTHON_VERSION, "Sage Python version mismatch")
            require(executable_hash == base.EXPECTED_EXECUTABLE_SHA256, "Sage executable hash mismatch")
            require(sys.get_int_max_str_digits() == 0, "integer serialization limit not disabled")
            self.progress("sage_import")
            from sage.all import MixedIntegerLinearProgram, QQ, version
            self.milp_type, self.qq = MixedIntegerLinearProgram, QQ
            sage_version = version()
            self.atomic_write("runtime.json", {
                "schema": SCHEMA, "sage_version": sage_version, "python_version": platform.python_version(),
                "python_executable": sys.executable, "python_executable_sha256": executable_hash,
                "expected_sage_version_text": base.EXPECTED_SAGE_VERSION_TEXT,
                "expected_sage_release_date": base.EXPECTED_SAGE_RELEASE_DATE,
                "integer_string_conversion_limit": sys.get_int_max_str_digits(),
            }, immutable=True)
            require(base.EXPECTED_SAGE_VERSION_TEXT in sage_version
                    and base.EXPECTED_SAGE_RELEASE_DATE in sage_version, "Sage version mismatch")

            self.progress("validate_reused_state")
            first = decode_state(self.bundle["first"])
            second = decode_state(self.bundle["second"])
            require(base.digest(first) == self.bundle["first"]["returned_state_sha256"], "initial state hash")
            require(base.digest(second) == self.bundle["second"]["returned_state_sha256"], "first oracle state hash")
            require(base.digest(first) == self.bundle["second"]["input_state_sha256"], "reused oracle input")
            copied = [self.copy_reused(index) for index in (0, 1)]
            self.current_state = first
            self.last_oracle = copied[1]
            reuse = {
                "schema": SCHEMA, "source_bindings": SOURCE_BINDINGS,
                "predecessor_acceptance": {"file": "direction_kernel_global_accept.json",
                    "sha256": SOURCE_BINDINGS["direction_kernel_global_accept.json"], "status": "ACCEPTED"},
                "historical_counts": self.historical_counts, "copied_oracles": copied,
                "initial_state_sha256": base.digest(first), "first_oracle_state_sha256": base.digest(second),
                "counts": dict(self.counts),
            }
            self.last_commit = self.atomic_write("reuse.json", reuse, immutable=True)
            self.checkpoint("reused_start_complete")

            for index in range(1, MAX_COMBINED_GRADIENT_ORACLES + 1):
                self.current_oracle_index = index
                before = self.current_state
                before_data, _ = base.return_data(before["P"])
                costs = base.gradient(before["P"])
                if index == 1:
                    returned, oracle_reference = second, copied[1]
                    require(base.digest(costs) == self.bundle["second"]["costs_sha256"],
                            "cached first oracle cost differs from current gradient")
                else:
                    require(self.counts["gradient_oracles_completed"] < MAX_NEW_GRADIENT_ORACLES,
                            "new oracle cap exceeded")
                    returned, evaluation, oracle_reference = self.save_target_oracle(index, costs, before)
                    if self.stop_for_evaluation(evaluation, oracle_reference):
                        return
                gap = base.linear_cost(costs, before["P"]) - base.linear_cost(costs, returned["P"])
                require(gap >= 0, "negative exact oracle gap")
                cubic = self.cubic_data(before, returned, gap)
                candidates = [("grid", gamma) for gamma in base.GAMMAS]
                if cubic["safe_dyadic_gamma"] is not None:
                    candidates.append(("safe_dyadic", cubic["safe_dyadic_gamma"]))
                self.progress("candidate_cost_evaluation")
                trials = []
                best_index = None
                best_state = None
                best_value = before_data["F"]
                for candidate_index, (kind, gamma) in enumerate(candidates):
                    proposed = base.mixture(before, returned, gamma)
                    base.check_primal(proposed["P"], proposed["x"], base.BUDGET)
                    data, _ = base.return_data(proposed["P"])
                    polynomial_value = before_data["F"] - gap * gamma + cubic["b"] * gamma**2 + cubic["c"] * gamma**3
                    require(data["F"] == polynomial_value, "direct trace and cubic disagreement")
                    if kind == "safe_dyadic":
                        require(data["F"] <= before_data["F"] - gap * gamma / 2,
                                "proved dyadic descent bound failed")
                        self.counts["safe_cost_evaluations"] += 1
                    else:
                        self.counts["dyadic_cost_evaluations"] += 1
                    trials.append({"kind": kind, "gamma": gamma, **data})
                    if data["F"] < best_value:
                        best_index, best_state, best_value = candidate_index, proposed, data["F"]
                require(gap == 0 or best_state is not None, "positive gap lost guaranteed descent")
                accepted_evaluation = None
                if best_state is not None:
                    self.progress("accepted_mixture_graph_evaluation")
                    accepted_evaluation = self.evaluate_kernel(best_state)
                    self.counts["accepted_steps"] += 1
                chosen = None if best_index is None else trials[best_index]
                record = {
                    "schema": SCHEMA, "index": index, "previous_commit": self.last_commit,
                    "oracle": oracle_reference, "input_state_sha256": base.digest(before),
                    "input_return_data": before_data, "oracle_gap": gap, "first_order_gap_zero": gap == 0,
                    "cubic": cubic, "candidate_trials": trials,
                    "chosen_gamma": None if chosen is None else chosen["gamma"],
                    "chosen_candidate_index": best_index,
                    "chosen_candidate_kind": None if chosen is None else chosen["kind"],
                    "accepted_state": best_state,
                    "accepted_state_sha256": None if best_state is None else base.digest(best_state),
                    "accepted_evaluation": accepted_evaluation, "counts_after_step": dict(self.counts),
                    "elapsed_worker_seconds": time.monotonic() - self.started,
                }
                reference = self.atomic_write(f"step-{index:04d}.json", record, immutable=True)
                self.last_step = reference
                self.last_commit = reference
                if best_state is not None:
                    self.current_state = best_state
                self.checkpoint("step_complete")
                if best_state is None:
                    self.finish("adaptive_candidate_stall")
                    return
                if self.stop_for_evaluation(accepted_evaluation, reference):
                    return
            self.finish("combined_gradient_oracle_limit")

    return AdaptiveWorker


def main():
    sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--expect-source-sha256", required=True)
    parser.add_argument("--expect-protocol-sha256", required=True)
    args = parser.parse_args()
    source = Path(__file__).resolve()
    require(file_digest(source) == args.expect_source_sha256, "adaptive source hash mismatch")
    require(file_digest(source.with_suffix(".md")) == args.expect_protocol_sha256, "adaptive protocol hash mismatch")
    bundle = load_bound_input(source.parent)
    base = import_frozen_helper(source.parent)
    worker = worker_class(base)(args.output_dir, args.expect_source_sha256,
                               args.expect_protocol_sha256, source.parent, bundle)
    try:
        worker.run()
    except Exception as error:
        worker.progress("worker_error", error_type=type(error).__name__, error=str(error))
        worker.atomic_write("worker-error.json", {"schema": SCHEMA,
            "error_type": type(error).__name__, "error": str(error), "counts": dict(worker.counts),
            "elapsed_worker_seconds": time.monotonic() - worker.started}, immutable=True)
        raise


if __name__ == "__main__":
    main()
