"""One bounded continuation from the accepted balanced-exchange endpoint.

Import the immutable engine after hash checks and change only MAX_MOVES to the
remaining cumulative allowance. No semantic control or matching is run again.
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


SCHEMA = "ch77-return-exchange-finish-v1"
MAX_MOVES = 341
CUMULATIVE_MAX_MOVES = 512
WALL_SECONDS = 60
PREDECESSOR_MOVES = 171
ENGINE_SHA256 = "330cf2ea36f072b458dcdb1569dad4d90b977f47e6bf2c6feb7d8cc45116fd50"
ENGINE_PROTOCOL_SHA256 = "37d06c1afc9c87d0f15c2369e1e5b8ec7514830919131e35172b4b14d296e65b"
THEORY_SHA256 = "6101891ab1395abe2a349adf32d366d45bbd5a606d41df69957633c3f4ab1591"
RESULT_SHA256 = "9a85c153f540be51a00098406361af333059b6180f2ee720a2a7b80d541500b0"
ACCEPTANCE_SHA256 = "2d918ed7ffa2d302b3ebc76cea7c36618aed7cee692a003b99b0b261e0f1e43a"
ACCEPTOR_SOURCE_SHA256 = "354a091e669323b8d32f0fae961792490105dc143543ee14419c1dc1db49e33b"
ADJACENCY_SHA256 = "e14795dc34c38e40205fdf033fe6b63fbbf88049ee21e6be16bf64ec27e78f60"


def digest(value):
    return sha256(value).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_frozen_input():
    source = Path(__file__).resolve()
    work = source.parent
    engine_path = work / "direction_return_exchange_run.py"
    result_path = work / "direction_return_exchange_run.json"
    acceptance_path = work / "direction_return_exchange_accept.json"
    require(digest(engine_path.read_bytes()) == ENGINE_SHA256, "Frozen exchange engine changed")
    require(digest(engine_path.with_suffix(".md").read_bytes()) == ENGINE_PROTOCOL_SHA256,
            "Frozen exchange protocol changed")
    require(digest((work / "direction_return_exchange.md").read_bytes()) == THEORY_SHA256,
            "Frozen exchange theory changed")
    result_bytes, acceptance_bytes = result_path.read_bytes(), acceptance_path.read_bytes()
    require(digest(result_bytes) == RESULT_SHA256, "Frozen predecessor result changed")
    require(digest(acceptance_bytes) == ACCEPTANCE_SHA256, "Frozen predecessor acceptance changed")
    require(digest((work / "direction_return_exchange_accept.py").read_bytes()) == ACCEPTOR_SOURCE_SHA256,
            "Frozen predecessor acceptor source changed")
    result, acceptance = json.loads(result_bytes), json.loads(acceptance_bytes)
    require(acceptance["status"] == "ACCEPTED" and acceptance["target_status"] == "UNKNOWN_LIMIT",
            "Required predecessor acceptance is missing")
    require(acceptance["source_sha256"] == ACCEPTOR_SOURCE_SHA256
            and acceptance["generator_record_sha256"] == RESULT_SHA256,
            "Predecessor acceptance does not bind its source and result")
    bindings = acceptance["generator_bindings"]
    require((bindings["source_sha256"], bindings["protocol_sha256"], bindings["theory_sha256"]) ==
            (ENGINE_SHA256, ENGINE_PROTOCOL_SHA256, THEORY_SHA256), "Predecessor engine bindings disagree")
    require(result["schema"] == "ch77-return-exchange-v1" and result["status"] == "UNKNOWN_LIMIT"
            and result["alarm_fired"] is True, "Wrong predecessor stopping reason")
    require(result["controls"]["status"] == "PASSED" and result["construction"]["status"] == "COMPLETE",
            "Predecessor semantic controls or initial construction are incomplete")
    target = result["target"]
    require(target["accepted_moves"] == PREDECESSOR_MOVES
            and target["complete_iteration_count"] == PREDECESSOR_MOVES
            and len(target["states"]) == PREDECESSOR_MOVES + 1
            and acceptance["accepted_moves"] == PREDECESSOR_MOVES
            and acceptance["complete_scans_checked"] == PREDECESSOR_MOVES,
            "Wrong accepted predecessor trajectory")
    require(target["pending"] == {"iteration": 172, "phase": "pair_scan", "pairs_completed": 1832,
                                  "candidates_completed": 13329}, "Wrong discarded predecessor partial scan")
    endpoint = target["states"][-1]
    require(endpoint["state_index"] == PREDECESSOR_MOVES and endpoint["adjacency_sha256"] == ADJACENCY_SHA256,
            "Wrong accepted endpoint")
    spec = importlib.util.spec_from_file_location("ch77_frozen_balanced_exchange_engine", engine_path)
    require(spec is not None and spec.loader is not None, "Cannot import frozen exchange engine")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    require(digest(engine_path.read_bytes()) == ENGINE_SHA256, "Exchange engine changed during import")
    require((engine.N, engine.R, engine.K, engine.MAX_MOVES, engine.WALL_SECONDS) == (77, 7, 11, 512, 60)
            and engine.THEORY_SHA256 == THEORY_SHA256, "Frozen engine constants changed")
    require(PREDECESSOR_MOVES + MAX_MOVES == CUMULATIVE_MAX_MOVES, "Cumulative move allowance changed")
    engine.MAX_MOVES = MAX_MOVES
    adjacency = [row[:] for row in endpoint["adjacency"]]
    engine.check_graph(adjacency, engine.N, engine.R)
    require(digest(engine.canonical(adjacency)) == ADJACENCY_SHA256, "Endpoint adjacency bytes disagree")
    frozen = {
        "source_sha256": digest(source.read_bytes()), "protocol_sha256": digest(source.with_suffix(".md").read_bytes()),
        "engine_sha256": ENGINE_SHA256, "engine_protocol_sha256": ENGINE_PROTOCOL_SHA256, "theory_sha256": THEORY_SHA256,
        "predecessor_result": {"path": str(result_path), "sha256": RESULT_SHA256,
                               "state_index": PREDECESSOR_MOVES, "adjacency_sha256": ADJACENCY_SHA256},
        "predecessor_acceptance": {"path": str(acceptance_path), "sha256": ACCEPTANCE_SHA256,
                                   "source_sha256": ACCEPTOR_SOURCE_SHA256},
        "n": engine.N, "r": engine.R, "K": engine.K, "trace_lengths": engine.TRACE_LENGTHS, "f_lengths": engine.F_LENGTHS,
        "max_accepted_moves": MAX_MOVES, "cumulative_max_accepted_moves": CUMULATIVE_MAX_MOVES,
        "predecessor_accepted_moves": PREDECESSOR_MOVES, "wall_seconds": WALL_SECONDS,
        "python_version": platform.python_version(), "python_executable": sys.executable,
        "python_executable_sha256": digest(Path(sys.executable).read_bytes()), "platform": platform.platform(),
        "solver_calls": 0, "restarts": 0, "semantic_controls_rerun": False, "construction_rerun": False,
        "move_selection": "Lexicographic f, then x,y,m,P,M; strict trace decrease only",
        "diagnostic_restriction": "Every incoming and outgoing degree equals seven",
    }
    return engine, adjacency, frozen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use pinned Python 3.13.2 through uv")
    output = args.output.resolve()
    if output.exists() or output.with_name(output.name + ".part").exists():
        raise SystemExit(f"Refusing to overwrite existing output or partial file: {output}")
    engine, adjacency, frozen = load_frozen_input()
    inherited = {"status": "ACCEPTED_PREDECESSOR", "result_sha256": RESULT_SHA256, "acceptance_sha256": ACCEPTANCE_SHA256}
    report = {"schema": SCHEMA, "status": "RUNNING", "frozen": frozen, "started_utc": engine.utc(),
              "controls": inherited.copy(), "construction": inherited.copy(), "target": None}
    with output.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    journal = {"committed": {"states": [], "iterations": [], "accepted_moves": 0, "status": "NOT_STARTED"}, "pending": None}
    old_handler = signal.signal(signal.SIGALRM, engine.alarm_handler)
    start = time.monotonic()
    report["alarm_started_utc"] = engine.utc()
    report["alarm_started_monotonic"] = start
    alarm_fired = False
    failure = None
    try:
        signal.setitimer(signal.ITIMER_REAL, WALL_SECONDS)
        print(json.dumps({"event": "ready", "pid": os.getpid(), "monotonic": start, "wall_seconds": WALL_SECONDS}), flush=True)
        engine.descend(adjacency, journal)
    except engine.BudgetExpired:
        alarm_fired = True
    except BaseException:
        failure = traceback.format_exc()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
    computation_seconds = time.monotonic() - start
    committed, pending = journal["committed"], journal["pending"]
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
                            "maximum_rss_native": usage.ru_maxrss, "rss_unit": "bytes" if sys.platform == "darwin" else "KiB"},
                  persistence_scope="Alarm disabled; at most 342 states and 341 committed complete scans",
                  general_optimality_claim=False)
    persist_start = time.monotonic()
    engine.write_final(output, report)
    persistence_seconds = time.monotonic() - persist_start
    print(json.dumps({"status": status, "accepted_moves": committed["accepted_moves"],
                      "complete_iterations": len(committed["iterations"]), "persistence_wall_seconds": persistence_seconds,
                      "output": str(output), "output_sha256": digest(output.read_bytes())}), flush=True)
    if failure:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
