"""Read-only diagnosis of witnessed-cycle coverage in the frozen first run."""

from collections import Counter
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path
import platform
import signal
import time


HERE = Path(__file__).resolve().parent
BASE = HERE / "direction_incremental_order_artifact"
OUTPUT = HERE / "direction_incremental_order_diagnosis.json"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    raw = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    return json.loads(raw)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    require(not OUTPUT.exists(), "refusing to overwrite diagnosis")
    require(platform.python_version() == "3.13.2", "requires pinned Python 3.13.2")
    started = time.monotonic()
    def alarm(signum, frame):
        raise TimeoutError("sixty-second diagnosis bound")
    signal.signal(signal.SIGALRM, alarm)
    signal.setitimer(signal.ITIMER_REAL, 60)
    directory = BASE / "target"
    checkpoint = read(directory / "checkpoint.json")
    require(checkpoint["status"] == "INCOMPLETE" and checkpoint["reason"] == "complete_graph_limit",
            "not the frozen completed graph-limit diagnostic")
    paths = sorted(directory.glob("model-*.json.gz"))
    require(len(paths) == 32, "expected exactly 32 complete graphs")
    models = [read(path) for path in paths]
    blocks = [read(directory / name) for name in checkpoint["committed_blocks"]]
    require(len(blocks) == 248, "expected 248 committed blocks")
    for number, model in enumerate(models, 1):
        require(model["round"] == number and model["separation_status"] == "COMPLETE", "model processing")
        rows = model["adjacency"]
        require(len(rows) == 77 and all(len(set(row)) == len(row) == 7 for row in rows), "complete CH77 rows")
        require(all(u not in row and all(type(v) is int and 0 <= v < 77 for v in row)
                    for u, row in enumerate(rows)), "graph labels or loops")
        raw = json.dumps(rows, separators=(",", ":")).encode()
        require(sha256(raw).hexdigest() == model["adjacency_sha256"], "graph digest")
        for cycle in model["cycles"]:
            require(len(cycle) == len(set(cycle)), "nonsimple cycle")
            require(all(v in rows[u] for u, v in zip(cycle, cycle[1:] + cycle[:1])), "invalid witness")
    transition = []
    for current, following in zip(models, models[1:]):
        number = current["round"]
        batch = [block for block in blocks if block["parent_round"] == number]
        chosen = current["block_selection"]["selected_vertex_sets"]
        require([block["vertices"] for block in batch] == chosen and len(batch) == 8, "actual selected batch")
        require(following["active_dynamic_block_count"] == current["active_dynamic_block_count"] + 8,
                "next graph did not receive entire batch")
        sets = [set(vertices) for vertices in chosen]
        pool = current["cycles"]
        short = [i for i, cycle in enumerate(pool) if len(cycle) <= 11]
        covered = [i for i in short if any(set(pool[i]) <= vertices for vertices in sets)]
        surviving = [i for i in short if all(v in following["adjacency"][u]
                     for u, v in zip(pool[i], pool[i][1:] + pool[i][:1]))]
        require(not set(covered).intersection(surviving), "covered cycle survived a committed acyclicity block")
        transition.append({"round": number, "witness_count": len(short), "covered_count": len(covered),
                           "surviving_count": len(surviving), "short_cycle_indices": short,
                           "covered_cycle_indices": covered, "surviving_cycle_indices": surviving,
                           "four_cycle_count": sum(len(pool[i]) == 4 for i in short),
                           "covered_four_cycle_count": sum(len(pool[i]) == 4 for i in covered),
                           "surviving_four_cycle_count": sum(len(pool[i]) == 4 for i in surviving)})
    names = ("witness_count", "covered_count", "surviving_count", "four_cycle_count",
             "covered_four_cycle_count", "surviving_four_cycle_count")
    totals = {key: sum(row[key] for row in transition) for key in names}
    require([totals[k] for k in names] == [1842, 458, 1098, 1831, 454, 1092], "independent extraction disagrees")
    result = {"schema_version": 1, "status": "VERIFIED_DIAGNOSIS", "recorded_utc": datetime.now(timezone.utc).isoformat(),
              "python": platform.python_version(), "source_sha256": digest(Path(__file__)),
              "input_manifest_sha256": digest(BASE / "manifest.json"),
              "input_checkpoint_sha256": digest(directory / "checkpoint.json"),
              "input_model_sha256": {path.name: digest(path) for path in paths},
              "girth_distribution": dict(Counter(model["girth_bfs"] for model in models)),
              "changed_row_distribution": dict(Counter(model["changed_row_count"] for model in models[1:])),
              "transition": transition, "total": totals,
              "interpretation": "Counts are witness occurrences across 31 transitions, not distinct cycles across the run. Every covered witness disappears; many uncovered witnesses persist.",
              "selected_correction": "Retain the same eight order blocks and add a direct negative arc-cycle clause for every reported short witness not wholly contained in any selected block.",
              "unselected_correction": "No global four-cycle encoding, larger graph limit, larger block limit or longer deadline.",
              "new_solver_calls": 0, "new_graph_generation_calls": 0,
              "limit_seconds": 60, "elapsed_seconds": time.monotonic() - started}
    signal.setitimer(signal.ITIMER_REAL, 0)
    with OUTPUT.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({"status": result["status"], "total": totals, "elapsed_seconds": result["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
