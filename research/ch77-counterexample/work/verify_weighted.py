#!/usr/bin/env python3
"""Independently accept a positive integer weighted digraph construction.

Required JSON keys: adjacency, weights, r, target_n. Optional n is the base
order; optional girth declares a required minimum base girth. Other metadata
is ignored. Zero weights are rejected: support deletion is a different model.

The report embeds the full exact-r graph. --graph-output writes that object
and rechecks its actual bytes with verify.py. Valid controls need not be CH
counterexamples. --pad adds vertices only when the final integer ceiling is
strictly below the independently verified girth after thinning.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import verify


class WeightedValidationError(verify.GraphValidationError):
    """The object is not an admissible positive weighted construction."""


class WeightedVerificationError(RuntimeError):
    """Independent checks disagree or a construction invariant failed."""


def validate_weighted_data(data: Any) -> tuple[list[list[int]], list[int], int, int, int | None]:
    if type(data) is not dict:
        raise WeightedValidationError("The top-level value must be an object.")
    for key in ("adjacency", "weights", "r", "target_n"):
        if key not in data:
            raise WeightedValidationError(f"Missing required key: {key}.")
    adjacency, weights, r, target_n = (data[k] for k in ("adjacency", "weights", "r", "target_n"))
    if type(adjacency) is not list:
        raise WeightedValidationError("adjacency must be a list of rows.")
    n = len(adjacency)
    if "n" in data and (type(data["n"]) is not int or data["n"] != n):
        raise WeightedValidationError("Optional n must equal the base order as an exact integer.")
    # A positive weighted demand requires every base row to be nonempty. Base
    # outdegree itself may be smaller than the weighted demand r.
    verify.validate_graph_data({"n": n, "r": 1, "adjacency": adjacency})
    if type(weights) is not list or len(weights) != n:
        raise WeightedValidationError("weights must be a list with one entry per base vertex.")
    if any(type(weight) is not int or weight < 1 for weight in weights):
        raise WeightedValidationError("All weights must be positive integers, not booleans; zero support is not accepted.")
    if type(r) is not int or r < 1:
        raise WeightedValidationError("r must be a positive integer, not a boolean.")
    if type(target_n) is not int or target_n < 2:
        raise WeightedValidationError("target_n must be an integer at least 2, not a boolean.")
    expanded_n = sum(weights)
    if not r < expanded_n:
        raise WeightedValidationError("The expanded graph must satisfy 1 <= r <= expanded_n-1.")
    if expanded_n > target_n:
        raise WeightedValidationError("The total weight exceeds target_n.")
    if any(sum(weights[target] for target in row) < r for row in adjacency):
        raise WeightedValidationError("A weighted outgoing neighborhood has total weight below r.")
    required_girth = data.get("girth")
    if "girth" in data and (type(required_girth) is not int or required_girth < 2):
        raise WeightedValidationError("Optional girth must be an integer at least 2.")
    return adjacency, weights, r, target_n, required_girth


def expand_graph(adjacency: list[list[int]], weights: list[int], r: int) -> dict[str, Any]:
    """Expand validated positive weights into consecutive independent clusters."""
    clusters = []
    offset = 0
    for weight in weights:
        clusters.append(list(range(offset, offset + weight)))
        offset += weight
    expanded = []
    for source, row in enumerate(adjacency):
        targets = sorted(vertex for target in row for vertex in clusters[target])
        expanded.extend(targets[:] for _ in clusters[source])
    return {"n": offset, "r": r, "adjacency": expanded}


def thin_graph(graph: dict[str, Any]) -> dict[str, Any]:
    """Deterministically retain the r smallest target labels in each row."""
    verify.validate_graph_data(graph)
    return {"n": graph["n"], "r": graph["r"], "adjacency": [sorted(row)[:graph["r"]] for row in graph["adjacency"]]}


def pad_graph(graph: dict[str, Any], target_n: int) -> dict[str, Any]:
    """Append vertices pointing only into the original graph; make no CH claim.

    This operation preserves girth but can increase the CH ceiling. Acceptance
    therefore applies a separate ceiling check before calling this helper.
    """
    verify.validate_graph_data(graph)
    if type(target_n) is not int or target_n < graph["n"]:
        raise WeightedValidationError("Padding order must be an integer at least the original order.")
    rows = [row[:] for row in graph["adjacency"]]
    rows.extend(list(range(graph["r"])) for _ in range(target_n - graph["n"]))
    return {"n": target_n, "r": graph["r"], "adjacency": rows}


def padding_preserves_counterexample(girth: int, target_n: int, r: int) -> bool:
    """Use integer arithmetic; equality at a ceiling jump is insufficient."""
    if any(type(value) is not int or value < 1 for value in (girth, target_n, r)) or r >= target_n:
        raise WeightedValidationError("Padding comparison requires positive integers and r < target_n.")
    return girth > (target_n + r - 1) // r


def _require_consistent(report: dict[str, Any], stage: str) -> None:
    if not report["algorithms_agree"] or not report["positive_degree_cycle_exists"]:
        raise WeightedVerificationError(f"Independent cycle verification failed at stage {stage}.")


def _serialized_graph(graph: dict[str, Any]) -> bytes:
    return (json.dumps(graph, indent=2, sort_keys=True) + "\n").encode("utf-8")


def verify_weighted_data(data: Any, *, raw_sha256: str | None = None, pad: bool = False) -> dict[str, Any]:
    adjacency, weights, r, target_n, required_girth = validate_weighted_data(data)
    base = {"n": len(adjacency), "r": 1, "adjacency": adjacency}
    base_report = verify.verify_graph_data(base)
    _require_consistent(base_report, "base")
    expanded = expand_graph(adjacency, weights, r)
    expanded_report = verify.verify_graph_data(expanded)
    _require_consistent(expanded_report, "expansion")
    if expanded_report["bfs_girth"] != base_report["bfs_girth"]:
        raise WeightedVerificationError("Positive expansion failed to preserve directed girth.")
    graph = thin_graph(expanded)
    thinned_report = verify.verify_graph_data(graph)
    _require_consistent(thinned_report, "thinning")
    if thinned_report["bfs_girth"] < expanded_report["bfs_girth"]:
        raise WeightedVerificationError("Arc deletion unexpectedly reduced directed girth.")
    target_threshold = (target_n + r - 1) // r
    can_pad = padding_preserves_counterexample(thinned_report["bfs_girth"], target_n, r)
    padding = {"requested": pad, "added_vertex_count": 0, "target_threshold": target_threshold}
    if graph["n"] == target_n:
        padding["reason"] = "already_at_target"
    elif not pad:
        padding["reason"] = "not_requested"
    elif not can_pad:
        padding["reason"] = "target_ceiling_does_not_certify_a_counterexample"
    else:
        padding["added_vertex_count"] = target_n - graph["n"]
        # All appended arcs enter original vertices; original rows are fixed.
        graph = pad_graph(graph, target_n)
        padding["reason"] = "padded_without_new_cycles"
    graph_sha = hashlib.sha256(_serialized_graph(graph)).hexdigest()
    graph_report = verify.verify_graph_data(graph, raw_sha256=graph_sha)
    _require_consistent(graph_report, "final")
    if graph_report["bfs_girth"] != thinned_report["bfs_girth"]:
        raise WeightedVerificationError("Padding unexpectedly changed directed girth.")
    required_girth_met = required_girth is None or base_report["bfs_girth"] >= required_girth
    is_counterexample = required_girth_met and graph_report["is_counterexample"]
    weighted_degrees = [sum(weights[target] for target in row) for row in adjacency]
    capped_weights = [min(weight, r) for weight in weights]
    capped_degrees = [sum(capped_weights[target] for target in row) for row in adjacency]
    if min(capped_degrees) < r:
        raise WeightedVerificationError("Capping a positive weight at r broke a weighted demand.")
    return {
        "schema_version": 1,
        "valid_construction": True,
        "meets_required_girth": required_girth_met,
        "required_girth": required_girth,
        "satisfies_declared_model": required_girth_met,
        "weighted_input_sha256": raw_sha256,
        "base_n": len(adjacency),
        "weights": list(weights),
        "r": r,
        "target_n": target_n,
        "expanded_n": sum(weights),
        "weighted_outdegrees": weighted_degrees,
        "capped_weights": capped_weights,
        "capped_total_weight": sum(capped_weights),
        "capped_weighted_outdegrees": capped_degrees,
        "base_verification": base_report,
        "expanded_verification": expanded_report,
        "thinned_verification": thinned_report,
        "padding": padding,
        "graph": graph,
        "graph_json_encoding": "UTF-8 json.dumps(graph, indent=2, sort_keys=True) followed by one newline",
        "graph_json_sha256": graph_sha,
        "graph_verification": graph_report,
        "is_counterexample": is_counterexample,
        "is_target_counterexample": is_counterexample and graph["n"] == target_n,
        "is_ch77_counterexample": required_girth_met and graph_report["is_ch77_counterexample"],
        "verdict": "counterexample" if is_counterexample else "not_counterexample" if required_girth_met else "declared_girth_not_met",
    }


def verify_weighted_file(path: str | Path, *, pad: bool = False) -> dict[str, Any]:
    raw = Path(path).read_bytes()
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=verify._unique_object, parse_constant=verify._reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise WeightedValidationError(f"Invalid UTF-8 JSON: {exc}") from exc
    result = verify_weighted_data(data, raw_sha256=hashlib.sha256(raw).hexdigest(), pad=pad)
    result["input_file"] = str(path)
    return result


def write_verified_graph(report: dict[str, Any], path: str | Path) -> dict[str, Any]:
    """Emit exact graph bytes and return their independently recomputed report.

    Recompute acceptance from the graph itself, not from mutable input report
    flags. Callers must still check required-girth and target-order predicates.
    """
    path = Path(path)
    if "input_file" in report and _same_file(path, Path(report["input_file"])):
        raise WeightedValidationError("Graph export must not overwrite the weighted input.")
    graph = report["graph"]
    checked = verify.verify_graph_data(graph)
    _require_consistent(checked, "pre-write")
    if not checked["outdegree"]["exactly_r"]:
        raise WeightedVerificationError("Export requires exact outdegree r.")
    raw = _serialized_graph(graph)
    if hashlib.sha256(raw).hexdigest() != report["graph_json_sha256"]:
        raise WeightedVerificationError("Graph changed after weighted verification.")
    path.write_bytes(raw)
    result = verify.verify_file(path)
    _require_consistent(result, "written file")
    if result["raw_file_sha256"] != report["graph_json_sha256"]:
        raise WeightedVerificationError("Written graph hash does not match the verified graph.")
    return result


def _same_file(left: Path, right: Path) -> bool:
    return left.resolve() == right.resolve() or (left.exists() and right.exists() and left.samefile(right))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--pad", action="store_true")
    parser.add_argument("--graph-output", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    paths = [path for path in (args.input, args.graph_output, args.output) if path is not None]
    if any(_same_file(paths[i], paths[j]) for i in range(len(paths)) for j in range(i)):
        parser.error("Input, graph output, and report output must refer to different files.")
    try:
        report = verify_weighted_file(args.input, pad=args.pad)
        if args.graph_output is not None:
            report["graph_verification"] = write_verified_graph(report, args.graph_output)
        code = 0 if report["satisfies_declared_model"] else 3
    except (OSError, verify.GraphValidationError, WeightedVerificationError) as exc:
        report = {"valid_construction": False, "is_counterexample": False, "is_target_counterexample": False, "is_ch77_counterexample": False, "verdict": "invalid_input_or_verification_failure", "error": str(exc)}
        code = 2
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        try:
            args.output.write_text(rendered, encoding="utf-8")
        except OSError as exc:
            print(f"Could not write report: {exc}", file=sys.stderr)
            return 2
    print(rendered, end="")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
