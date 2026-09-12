"""Read-only comparison of the two independently accepted archived runs.

No solver, graph generation, generator import, or repeated CNF acceptance.
Counts refer to reported cycle occurrences at consecutive models, not a census
of all cycles or a count of distinct cycles across the entire search.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import platform
import signal
import time


HERE = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def exists(cycle, rows):
    return all(v in rows[u] for u, v in zip(cycle, cycle[1:] + cycle[:1]))


def compare_run(name):
    prefix = HERE / f"direction_incremental_{name}"
    acceptance_path = prefix.with_name(prefix.name + "_accept.json")
    accepted = read(acceptance_path)
    require(accepted["status"] == "ACCEPTED", "input was not accepted")
    require(accepted["source_sha256"] == digest(prefix.with_name(prefix.name + "_accept.py")),
            "acceptance source changed")
    artifact = prefix.with_name(prefix.name + "_artifact")
    actual = {str(p.relative_to(artifact)): digest(p) for p in sorted(artifact.rglob("*")) if p.is_file()}
    require(actual == accepted["artifact_sha256"], "accepted artifact bytes changed")
    target = accepted["instance"]["target"]
    models = [read(artifact / "target" / m["path"]) for m in target["models"]]
    require(len(models) == 32, "comparison is restricted to the two saved 32-model sequences")
    transitions = []
    for old, new in zip(models, models[1:]):
        rows, next_rows = list(map(set, old["adjacency"])), list(map(set, new["adjacency"]))
        cycles = old["cycles"]
        require(all(exists(c, rows) for c in cycles), "old witness lacks an arc")
        require(all(exists(c, next_rows) for c in new["cycles"]), "new witness lacks an arc")
        selected = list(map(set, old["block_selection"]["selected_vertex_sets"]))
        short = [i for i, c in enumerate(cycles) if len(c) <= 11]
        covered = [i for i in short if any(set(cycles[i]) <= vertices for vertices in selected)]
        survived = [i for i in short if exists(cycles[i], next_rows)]
        require(not set(covered).intersection(survived), "covered witness survived")
        residual = old.get("residual_supplement", {}).get("residual_cycle_indices", [])
        if name == "complete":
            require(set(covered).isdisjoint(residual) and set(covered).union(residual) == set(short),
                    "correction coverage mismatch")
            require(not survived, "reported witness survived correction")
        next_four = [i for i, c in enumerate(new["cycles"]) if len(c) == 4]
        previously_existing = [i for i in next_four if exists(new["cycles"][i], rows)]
        newly_created = [i for i in next_four if not exists(new["cycles"][i], rows)]
        transitions.append({
            "old_round": old["round"], "new_round": new["round"],
            "old_reported_short_indices": short,
            "old_reported_four_indices": [i for i in short if len(cycles[i]) == 4],
            "covered_indices": covered,
            "covered_four_indices": [i for i in covered if len(cycles[i]) == 4],
            "residual_indices": residual,
            "survived_indices": survived,
            "survived_four_indices": [i for i in survived if len(cycles[i]) == 4],
            "next_reported_four_indices": next_four,
            "next_four_already_present_indices": previously_existing,
            "next_four_using_new_arc_indices": newly_created,
            "changed_rows": [i for i, (a, b) in enumerate(zip(rows, next_rows)) if a != b],
        })
        require(len(transitions[-1]["changed_rows"]) == new["changed_row_count"], "changed-row metadata")
    counts = {key.removesuffix("_indices"): sum(len(t[key]) for t in transitions)
              for key in transitions[0] if key.endswith("_indices")}
    changed = [len(t["changed_rows"]) for t in transitions]
    return {
        "acceptance_sha256": digest(acceptance_path), "artifact_files_checked": len(actual),
        "models": len(models), "transitions": transitions, "occurrence_count": counts,
        "girth_histogram": dict(Counter(m["girth_bfs"] for m in models)),
        "changed_row_range": [min(changed), max(changed)],
        "changed_row_histogram": dict(sorted(Counter(changed).items())),
        "solve_wall_seconds_sum": sum(m["solve_wall_seconds"] for m in models),
        "measured_seconds_from_ready": target["measured_seconds_from_ready"],
        "finalization_seconds": target["finalization_seconds"],
        "final_variables": target["final_variables"], "final_clauses": target["final_clauses"],
        "blocks": target["dynamic_blocks"], "residual_clauses": target.get("residual_clauses", 0),
        "assignment_clause_checks": sum(m["clauses_checked"] for instance in accepted["instance"].values()
                                       for m in instance["models"]),
        "first_adjacency_sha256": models[0]["adjacency_sha256"],
        "all_adjacency_sha256": [m["adjacency_sha256"] for m in models],
    }


def timeout(signum, frame):
    raise TimeoutError("sixty-second read-only comparison limit")


def main():
    output = HERE / "direction_incremental_comparison.json"
    require(not output.exists(), "refusing to overwrite comparison")
    require(platform.python_version() == "3.13.2", "requires pinned Python")
    started = time.monotonic()
    signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, 60)
    runs = {name: compare_run(name) for name in ("order", "complete")}
    signal.setitimer(signal.ITIMER_REAL, 0)
    result = {
        "schema_version": 1, "status": "VERIFIED_ARCHIVED_COMPARISON",
        "source_sha256": digest(Path(__file__)), "python": platform.python_version(),
        "limit_seconds": 60, "solver_calls": 0, "generated_graphs": 0,
        "scope": "Accepted saved model sequences; occurrence counts, not all-cycle enumeration.",
        "first_graph_identical": runs["order"]["first_adjacency_sha256"] == runs["complete"]["first_adjacency_sha256"],
        "distinct_labeled_target_graphs": len({h for run in runs.values() for h in run["all_adjacency_sha256"]}),
        "run": runs, "elapsed_seconds": time.monotonic() - started,
        "finished_utc": datetime.now(timezone.utc).isoformat(),
    }
    with output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({"status": result["status"], "elapsed_seconds": result["elapsed_seconds"],
                      "first_graph_identical": result["first_graph_identical"],
                      "distinct_labeled_target_graphs": result["distinct_labeled_target_graphs"],
                      "run": {name: {k: v for k, v in run.items() if k in
                              ("occurrence_count", "changed_row_range", "solve_wall_seconds_sum",
                               "assignment_clause_checks", "girth_histogram")} for name, run in runs.items()}}))


if __name__ == "__main__":
    main()
