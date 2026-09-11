"""One authorized paired from-empty pilot, capped at ten search seconds."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import time

from partial_owner_search import accept_frozen_ownership, search
from partial_owner_search_control import PROPOSED_GATE


def run():
    root = Path(__file__).parent
    output = Path(__file__).with_suffix(".json")
    if output.exists():
        raise ValueError("the authorized paired pilot already has a record; no rerun")
    source_path = root / "direction_duality_result.json"
    source = json.loads(source_path.read_text())
    rows = source["set_system"]
    assert len(rows) == 50 and source["exact_covering_optimum"] == "75/7"
    result = {"status": "running", "schedule": PROPOSED_GATE, "schedule_authorized": True,
              "started_utc": datetime.now(timezone.utc).isoformat(), "python_version": platform.python_version(),
              "solver_calls": 0, "search_calls": 0, "incidence_rows": rows,
              "input_binding": {"file": source_path.name, "sha256": hashlib.sha256(source_path.read_bytes()).hexdigest()},
              "source_sha256": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in
                                ("partial_owner_search.py", "partial_owner_search_pilot.py",
                                 "partial_owner_search_control.py", "verify.py", "verify_weighted.py", "weighted_verify.py")},
              "run": [], "automatic_continuation": False,
              "scope": "Bounded construction over all row ownerships of one frozen incidence matrix; no family exclusion from limits or unreviewed exhausted traversal."}
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"phase": "paired_pilot_started", "target_girth": 5, "common_seed": 5041203,
                      "per_mode_nodes": 2500, "per_mode_seconds": 5,
                      "initial_state": "all fifty owners unassigned"}), flush=True)
    search_elapsed = 0.0
    for use_hall in (False, True):
        seconds = min(5.0, 10.0 - search_elapsed)
        if seconds <= 0:
            result["stop_reason"] = "combined_search_wall_limit"
            break
        started = time.monotonic()
        outcome = search(rows, 5, use_hall=use_hall, seed=5041203, node_limit=2500, seconds=seconds)
        search_elapsed += time.monotonic() - started
        result["search_calls"] += 1
        complete = outcome["complete_ownership"]
        if complete is not None:
            actual_girth = complete["independent_graph_verification"]["bfs_girth"]
            assert actual_girth >= 5
            outcome["full_acceptance"] = accept_frozen_ownership(source, complete["row_assignment"], actual_girth)
        result["run"].append(outcome)
        result["combined_search_wall_seconds"] = round(search_elapsed, 6)
        output.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({"phase": "mode_finished", "use_hall": use_hall,
                          "stop_reason": outcome["stop_reason"], "counters": outcome["counters"],
                          "complete_girth": None if complete is None else complete["independent_graph_verification"]["bfs_girth"],
                          "elapsed_seconds": outcome["elapsed_seconds"]}), flush=True)
    result["status"] = "bounded_pilot_completed"
    result["new_complete_ownership_found"] = any(run["complete_ownership"] is not None for run in result["run"])
    result["counterexample_found"] = any(run.get("full_acceptance", {}).get("weighted_verification", {}).get("is_counterexample") is True
                                         for run in result["run"])
    result["finished_utc"] = datetime.now(timezone.utc).isoformat()
    output.write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    run()
