"""One bounded continuation of the accepted exact CH77 row-return descent.

The immutable original generator is imported only after its bytes are checked.
Its sole overridden constant is MAX_MOVES; the row rule and graph domain stay
unchanged. Previously accepted semantic controls are not run again.
"""

import argparse
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import platform
import resource
import signal
import sys
import time
import traceback


SCHEMA = "ch77-return-finish-v1"
MAX_MOVES = 1024
WALL_SECONDS = 60
ENGINE_SHA256 = "47f5f9eefbc723a6eb9a5f8fa02826c1dc2ae99a136c2dbb42dabf300c5b17c1"
ENGINE_PROTOCOL_SHA256 = "8486410a314dac22e35be00b2f3e17112a4b745882e348bbb981f5071ea4b303"
RESULT_SHA256 = "2660814debe0eba2bb5a1a1a7006098cafc3dd51e8f10e95d91125cf787b8651"
ACCEPTANCE_SHA256 = "9b6805fc2140617883ea7194ee0ee97cf5167578f108bf9069e8bf38f5bc2b66"
ACCEPTOR_SOURCE_SHA256 = "68607e0fbedc13b8d88f2bda10c47cafe846dfaf8ead7bd8441304d2453217c1"
ADJACENCY_SHA256 = "01c9eb88954ff9a705442c5158a7e702b12f96098ebd51dfcb6f368e1e3a2361"
PREDECESSOR_STATE_INDEX = 128


def digest(value):
    return sha256(value).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_frozen_input():
    source = Path(__file__).resolve()
    work = source.parent
    engine_path = work / "direction_return_descent.py"
    result_path = work / "direction_return_descent.json"
    acceptance_path = work / "direction_return_descent_accept.json"
    acceptor_path = work / "direction_return_descent_accept.py"
    require(digest(engine_path.read_bytes()) == ENGINE_SHA256, "Frozen descent engine hash mismatch")
    require(digest(engine_path.with_suffix(".md").read_bytes()) == ENGINE_PROTOCOL_SHA256,
            "Frozen descent protocol hash mismatch")
    result_bytes = result_path.read_bytes()
    acceptance_bytes = acceptance_path.read_bytes()
    require(digest(result_bytes) == RESULT_SHA256, "Frozen predecessor result hash mismatch")
    require(digest(acceptance_bytes) == ACCEPTANCE_SHA256, "Frozen predecessor acceptance hash mismatch")
    require(digest(acceptor_path.read_bytes()) == ACCEPTOR_SOURCE_SHA256,
            "Frozen predecessor acceptor source hash mismatch")
    result = json.loads(result_bytes)
    acceptance = json.loads(acceptance_bytes)
    require(acceptance["status"] == "ACCEPTED" and acceptance["target_status"] == "MOVE_LIMIT",
            "Predecessor did not receive the required independent acceptance")
    require(acceptance["generator_record_sha256"] == RESULT_SHA256
            and acceptance["generator_source_sha256"] == ENGINE_SHA256
            and acceptance["source_sha256"] == ACCEPTOR_SOURCE_SHA256,
            "Predecessor acceptance does not bind the frozen result and sources")
    require(result["schema"] == "ch77-return-descent-v1" and result["status"] == "MOVE_LIMIT",
            "Wrong predecessor result or stopping reason")
    require(result["frozen"]["source_sha256"] == ENGINE_SHA256
            and result["frozen"]["protocol_sha256"] == ENGINE_PROTOCOL_SHA256,
            "Predecessor result does not bind the frozen engine and protocol")
    require(result["controls"]["status"] == "PASSED", "Predecessor semantic controls did not pass")
    target = result["target"]
    require(target["status"] == "MOVE_LIMIT" and target["accepted_moves"] == PREDECESSOR_STATE_INDEX
            and target["complete_iteration_count"] == PREDECESSOR_STATE_INDEX
            and target["pending"] is None and len(target["states"]) == PREDECESSOR_STATE_INDEX + 1,
            "Predecessor is not the accepted complete 128-move trajectory")
    predecessor = target["states"][-1]
    require(predecessor["state_index"] == PREDECESSOR_STATE_INDEX
            and predecessor["adjacency_sha256"] == ADJACENCY_SHA256 and predecessor["girth"] == 7,
            "Wrong predecessor final graph")
    spec = importlib.util.spec_from_file_location("ch77_frozen_return_descent_engine", engine_path)
    require(spec is not None and spec.loader is not None, "Cannot load the frozen descent engine")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    require(digest(engine_path.read_bytes()) == ENGINE_SHA256, "Descent engine changed during import")
    require((engine.N, engine.R, engine.K, engine.MAX_MOVES, engine.WALL_SECONDS) == (77, 7, 11, 128, 60),
            "Frozen engine constants differ from the accepted protocol")
    engine.MAX_MOVES = MAX_MOVES
    adjacency = [row[:] for row in predecessor["adjacency"]]
    engine.check_adjacency(adjacency, engine.N, engine.R)
    require(digest(engine.compact(adjacency)) == ADJACENCY_SHA256, "Predecessor adjacency bytes mismatch")
    frozen = {
        "source_sha256": digest(source.read_bytes()),
        "protocol_sha256": digest(source.with_suffix(".md").read_bytes()),
        "engine_sha256": ENGINE_SHA256, "engine_protocol_sha256": ENGINE_PROTOCOL_SHA256,
        "predecessor_result": {"path": str(result_path), "sha256": RESULT_SHA256,
                               "state_index": PREDECESSOR_STATE_INDEX, "adjacency_sha256": ADJACENCY_SHA256},
        "predecessor_acceptance": {"path": str(acceptance_path), "sha256": ACCEPTANCE_SHA256,
                                   "source_sha256": ACCEPTOR_SOURCE_SHA256},
        "K": engine.K, "n": engine.N, "r": engine.R, "trace_lengths": engine.TRACE_LENGTHS,
        "max_accepted_moves": MAX_MOVES, "wall_seconds": WALL_SECONDS,
        "python_version": platform.python_version(), "python_executable": sys.executable,
        "platform": platform.platform(), "solver_calls": 0, "restarts": 0,
        "semantic_controls_rerun": False,
        "row_selection": "Seven lexicographically smallest q profiles, label ties",
        "move_selection": "Lexicographically smallest trace delta, then root label, then sorted new row",
        "acceptance_rule": "Strict lexicographic trace decrease only; no zero-cost moves",
    }
    return engine, adjacency, frozen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use the pinned Python 3.13.2 through uv")
    output = args.output.resolve()
    if output.exists() or output.with_name(output.name + ".part").exists():
        raise SystemExit(f"Refusing to overwrite existing output or partial file: {output}")
    engine, adjacency, frozen = load_frozen_input()
    report = {"schema": SCHEMA, "status": "RUNNING", "frozen": frozen, "started_utc": engine.utc(),
              "controls": {"status": "ACCEPTED_PREDECESSOR", "result_sha256": RESULT_SHA256,
                           "acceptance_sha256": ACCEPTANCE_SHA256}, "target": None}
    with output.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    journal = {"committed": {"states": [], "iterations": [], "accepted_moves": 0, "status": "NOT_STARTED"},
               "pending": None}
    old_handler = signal.signal(signal.SIGALRM, engine.alarm_handler)
    start = time.monotonic()
    report["alarm_started_utc"] = engine.utc()
    report["alarm_started_monotonic"] = start
    alarm_fired = False
    failure = None
    try:
        signal.setitimer(signal.ITIMER_REAL, WALL_SECONDS)
        print(json.dumps({"event": "ready", "pid": os.getpid(), "monotonic": start,
                          "wall_seconds": WALL_SECONDS}), flush=True)
        engine.descend(adjacency, journal)
    except engine.BudgetExpired:
        alarm_fired = True
    except BaseException:
        failure = traceback.format_exc()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
    computation_seconds = time.monotonic() - start
    committed = journal["committed"]
    pending = journal["pending"]
    if pending is not None:
        if pending["iteration"] is None and committed["states"]:
            pending = None
        elif pending["iteration"] is not None and pending["iteration"] <= len(committed["iterations"]):
            pending = None
    status = committed["status"] if committed["status"] in engine.TERMINAL else ("ERROR" if failure else "UNKNOWN_LIMIT")
    if failure:
        status = "ERROR"
    report["target"] = {**committed, "status": status, "pending": pending,
                        "complete_iteration_count": len(committed["iterations"])}
    usage = resource.getrusage(resource.RUSAGE_SELF)
    report.update(status=status, alarm_fired=alarm_fired, computation_wall_seconds=computation_seconds,
                  finished_computation_utc=engine.utc(), error=failure,
                  resource={"user_cpu_seconds": usage.ru_utime, "system_cpu_seconds": usage.ru_stime,
                            "maximum_rss_native": usage.ru_maxrss,
                            "rss_unit": "bytes" if sys.platform == "darwin" else "KiB"},
                  persistence_scope="Alarm disabled; finite serialization of at most 1025 states and 1024 complete iterations",
                  general_optimality_claim=False)
    persist_start = time.monotonic()
    engine.write_final(output, report)
    persistence_seconds = time.monotonic() - persist_start
    print(json.dumps({"status": status, "accepted_moves": committed["accepted_moves"],
                      "complete_iterations": len(committed["iterations"]),
                      "persistence_wall_seconds": persistence_seconds,
                      "output": str(output), "output_sha256": digest(output.read_bytes())}), flush=True)
    if failure:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
