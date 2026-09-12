"""One exact global-return descent from the frozen corrected CH77 graph.

Standard library only; invoke with the unit's Python 3.13.2 through uv.
The only CLI option is a new output path. No solver, parameter variation,
restart, alternative input, or equal-cost graph move is implemented.
"""

import argparse
from collections import deque
from datetime import datetime, timezone
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
import os
from pathlib import Path
import platform
import resource
import signal
import sys
import time
import traceback


SCHEMA = "ch77-return-descent-v1"
K = 11
N = 77
R = 7
MAX_MOVES = 128
WALL_SECONDS = 60
TRACE_LENGTHS = list(range(2, K + 1))
MODEL_RELATIVE = "direction_incremental_complete_artifact/target/model-0032.json.gz"
MODEL_SHA256 = "910300dcbf106309780477af8f7915cecab437de7dbefbf97f737e94b3e2c0b9"
ADJACENCY_SHA256 = "1395b46b52e88a970b8c042432c73a6002dea60982d84a448c0b12337f54d36c"
ACCEPTANCE_RELATIVE = "direction_incremental_complete_accept.json"
ACCEPTANCE_SHA256 = "83c154475f5b616868c98cf730deac6945323d5a3110cd4c282942960e882117"
TERMINAL = {"ROW_LOCAL_MINIMUM", "MOVE_LIMIT", "CH77_CANDIDATE"}


class BudgetExpired(Exception):
    """The single wall-clock alarm fired."""


def utc():
    return datetime.now(timezone.utc).isoformat()


def compact(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode()


def digest(value):
    return sha256(value).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_adjacency(adjacency, n, r):
    require(len(adjacency) == n, "Wrong graph order")
    for u, row in enumerate(adjacency):
        require(len(row) == r and row == sorted(set(row)), "Wrong or repeated outgoing neighbors")
        require(all(type(v) is int and 0 <= v < n and v != u for v in row), "Invalid target or loop")


def matrix_traces(adjacency):
    """Direct integer powers using sparse right multiplication by adjacency.

    Internal indexing includes lengths zero and one. Public vectors retain
    only lengths two through K, declared explicitly in the frozen metadata.
    """
    n = len(adjacency)
    power = [[int(u == v) for v in range(n)] for u in range(n)]
    traces = [n]
    for _ in range(1, K + 1):
        following = [[0] * n for _ in range(n)]
        for u, values in enumerate(power):
            output = following[u]
            for v, value in enumerate(values):
                if value:
                    for w in adjacency[v]:
                        output[w] += value
        power = following
        traces.append(sum(power[u][u] for u in range(n)))
    return traces


def girth_bfs(adjacency):
    best = None
    n = len(adjacency)
    for root in range(n):
        distances = [-1] * n
        distances[root] = 0
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v in adjacency[u]:
                if v == root:
                    length = distances[u] + 1
                    best = length if best is None else min(best, length)
                elif distances[v] < 0:
                    distances[v] = distances[u] + 1
                    queue.append(v)
    return best


def profiles(adjacency, root):
    """Return q_0,...,q_(K-1) by sparse B-vector multiplication.

    B is the current adjacency with the chosen root's outgoing row zero.
    At each multiplication its root coordinate is therefore exactly zero.
    """
    n = len(adjacency)
    q = [int(v == root) for v in range(n)]
    by_destination = [[q[v]] for v in range(n)]
    for _ in range(1, K):
        following = [0 if u == root else sum(q[v] for v in row)
                     for u, row in enumerate(adjacency)]
        q = following
        for v in range(n):
            by_destination[v].append(q[v])
    return [tuple(value) for value in by_destination]


def renewal_contribution(destination_profiles, row):
    """c_k = tr(A_row^k)-tr(B^k), with a dummy zero at index zero."""
    f = [0] + [sum(destination_profiles[v][k - 1] for v in row) for k in range(1, K + 1)]
    contribution = [0] * (K + 1)
    for k in range(1, K + 1):
        contribution[k] = k * f[k] + sum(f[i] * contribution[k - i] for i in range(1, k))
    return contribution


def row_proposal(adjacency, root, r):
    destination_profiles = profiles(adjacency, root)
    ordered = sorted((v for v in range(len(adjacency)) if v != root),
                     key=lambda v: (destination_profiles[v], v))
    new_row = sorted(ordered[:r])
    old = renewal_contribution(destination_profiles, adjacency[root])
    new = renewal_contribution(destination_profiles, new_row)
    delta = [new[k] - old[k] for k in TRACE_LENGTHS]
    require(tuple(delta) <= (0,) * (K - 1), "Sorted row has worse traces than the available old row")
    return {"root": root, "new_row": new_row, "delta": delta}


def proposal_key(proposal):
    return tuple(proposal["delta"]), proposal["root"], tuple(proposal["new_row"])


def semantic_controls(progress):
    """Exhaust the fixed n=4 domains, without graph search or optimization."""
    checksum = sha256()
    graph_count = replacement_count = optimum_count = trace_evaluations = 0
    for r in (1, 2):
        domains = [list(combinations([v for v in range(4) if v != u], r)) for u in range(4)]
        for rows in product(*domains):
            adjacency = [list(row) for row in rows]
            direct = matrix_traces(adjacency)
            trace_evaluations += 1
            for root in range(4):
                destination_profiles = profiles(adjacency, root)
                zeroed = [row[:] if u != root else [] for u, row in enumerate(adjacency)]
                zeroed_traces = matrix_traces(zeroed)
                trace_evaluations += 1
                expected_options = []
                for replacement in domains[root]:
                    changed = [row[:] for row in adjacency]
                    changed[root] = list(replacement)
                    actual = matrix_traces(changed)
                    trace_evaluations += 1
                    predicted = renewal_contribution(destination_profiles, replacement)
                    require(all(actual[k] - zeroed_traces[k] == predicted[k] for k in range(1, K + 1)),
                            "Finite control failed the renewal trace identity")
                    expected_options.append((tuple(actual[2:]), tuple(replacement)))
                    checksum.update(compact([r, adjacency, root, replacement, actual[2:], predicted[1:]]) + b"\n")
                    replacement_count += 1
                    progress.update(phase="four_vertex_control", completed_graphs=graph_count,
                                    completed_row_replacements=replacement_count,
                                    completed_row_optima=optimum_count)
                proposal = row_proposal(adjacency, root, r)
                best_traces, best_row = min(expected_options)
                require(tuple(proposal["new_row"]) == best_row, "Sorted profile tie rule differs from exact enumeration")
                require(tuple(direct[k] + proposal["delta"][k - 2] for k in TRACE_LENGTHS) == best_traces,
                        "Sorted profile row is not trace optimal")
                optimum_count += 1
            graph_count += 1
    require((graph_count, replacement_count, optimum_count) == (162, 1944, 648), "Control domain count mismatch")
    cycle = [[(u + 1) % 12] for u in range(12)]
    traces = matrix_traces(cycle)
    trace_evaluations += 1
    cycle_proposals = [row_proposal(cycle, u, 1) for u in range(12)]
    require(traces[1:] == [0] * K, "Directed twelve-cycle has a short return")
    require(all(proposal["delta"] == [0] * (K - 1) for proposal in cycle_proposals),
            "Directed twelve-cycle should have zero-cost row minima")
    require(girth_bfs(cycle) == 12, "Directed twelve-cycle girth mismatch")
    return {
        "status": "PASSED", "graph_count": graph_count, "row_replacement_count": replacement_count,
        "row_optimum_count": optimum_count, "recurrence_length_comparisons": replacement_count * K,
        "direct_matrix_trace_evaluations": trace_evaluations,
        "case_sha256": checksum.hexdigest(),
        "domain": "All loopless four-vertex exact-r graphs, r in {1,2}; every root and legal replacement row",
        "twelve_cycle": {"adjacency": cycle, "traces": traces[2:], "girth": 12,
                          "row_proposals": cycle_proposals, "strict_improving_move_count": 0},
    }


def graph_state(adjacency, traces, state_index, accepted_from_iteration):
    check_adjacency(adjacency, N, R)
    require(traces[1] == 0 and all(type(value) is int and value >= 0 for value in traces), "Invalid trace vector")
    girth = girth_bfs(adjacency)
    first_trace = next((k for k in range(1, K + 1) if traces[k]), None)
    require(girth is not None, "A positive-outdegree graph must contain a directed cycle")
    require((first_trace == girth) if girth <= K else (first_trace is None), "Trace and BFS girth disagree")
    return {"state_index": state_index, "adjacency": adjacency,
            "adjacency_sha256": digest(compact(adjacency)), "traces": traces[2:], "girth": girth,
            "accepted_from_iteration": accepted_from_iteration, "arc_count": N * R,
            "outdegree": list(map(len, adjacency)),
            "indegree": [sum(v in row for row in adjacency) for v in range(N)]}


def descend(adjacency, journal):
    journal["pending"] = {"iteration": None, "phase": "initial_trace", "rows_completed": 0}
    initial_traces = matrix_traces(adjacency)
    state = graph_state(adjacency, initial_traces, 0, None)
    status = "CH77_CANDIDATE" if not any(state["traces"]) else "RUNNING"
    # Every committed snapshot is replaced through one dictionary assignment.
    journal["committed"] = {"states": [state], "iterations": [], "accepted_moves": 0, "status": status}
    journal["pending"] = None
    if status == "CH77_CANDIDATE":
        return
    while True:
        committed = journal["committed"]
        state = committed["states"][-1]
        adjacency = state["adjacency"]
        number = len(committed["iterations"]) + 1
        journal["pending"] = {"iteration": number, "phase": "row_scan", "rows_completed": 0}
        started = time.monotonic()
        proposals = []
        for root in range(N):
            proposals.append(row_proposal(adjacency, root, R))
            journal["pending"] = {"iteration": number, "phase": "row_scan", "rows_completed": root + 1}
        best = min(proposals, key=proposal_key)
        if tuple(best["delta"]) >= (0,) * (K - 1):
            iteration = {"iteration": number, "input_state_index": state["state_index"],
                         "rows": proposals, "chosen": None, "decision": "ROW_LOCAL_MINIMUM",
                         "output_state_index": state["state_index"],
                         "iteration_wall_seconds": time.monotonic() - started}
            journal["committed"] = {"states": committed["states"],
                                    "iterations": committed["iterations"] + [iteration],
                                    "accepted_moves": committed["accepted_moves"], "status": "ROW_LOCAL_MINIMUM"}
            journal["pending"] = None
            return
        journal["pending"] = {"iteration": number, "phase": "checking_proposed_state", "rows_completed": N}
        changed = [row[:] for row in adjacency]
        changed[best["root"]] = best["new_row"][:]
        actual = matrix_traces(changed)
        require([actual[k] - state["traces"][k - 2] for k in TRACE_LENGTHS] == best["delta"],
                "Full integer matrix powers disagree with the accepted row prediction")
        require(tuple(actual[2:]) < tuple(state["traces"]), "Accepted move is not strictly lexicographically improving")
        accepted_moves = committed["accepted_moves"] + 1
        next_state = graph_state(changed, actual, accepted_moves, number)
        iteration = {"iteration": number, "input_state_index": state["state_index"],
                     "rows": proposals, "chosen": best, "decision": "ACCEPTED",
                     "output_state_index": next_state["state_index"],
                     "iteration_wall_seconds": time.monotonic() - started}
        status = "CH77_CANDIDATE" if not any(next_state["traces"]) else ("MOVE_LIMIT" if accepted_moves == MAX_MOVES else "RUNNING")
        journal["committed"] = {"states": committed["states"] + [next_state],
                                "iterations": committed["iterations"] + [iteration],
                                "accepted_moves": accepted_moves, "status": status}
        journal["pending"] = None
        if status in TERMINAL:
            return


def load_frozen_input():
    source = Path(__file__).resolve()
    model_path = source.parent / MODEL_RELATIVE
    acceptance_path = source.parent / ACCEPTANCE_RELATIVE
    model_bytes, acceptance_bytes = model_path.read_bytes(), acceptance_path.read_bytes()
    require(digest(model_bytes) == MODEL_SHA256, "Frozen input model hash mismatch")
    require(digest(acceptance_bytes) == ACCEPTANCE_SHA256, "Frozen predecessor acceptance hash mismatch")
    acceptance = json.loads(acceptance_bytes)
    require(acceptance["status"] == "ACCEPTED", "Predecessor graph batch was not accepted")
    require(acceptance["artifact_sha256"]["target/model-0032.json.gz"] == MODEL_SHA256,
            "Predecessor acceptance does not bind the selected model")
    model = json.loads(gzip.decompress(model_bytes))
    require((model["n"], model["r"], model["round"]) == (N, R, 32), "Wrong frozen input parameters")
    adjacency = model["adjacency"]
    check_adjacency(adjacency, N, R)
    require(digest(compact(adjacency)) == ADJACENCY_SHA256, "Frozen input adjacency hash mismatch")
    frozen = {
        "source_sha256": digest(source.read_bytes()), "protocol_sha256": digest(source.with_suffix(".md").read_bytes()),
        "input_model": {"path": str(model_path), "gzip_sha256": MODEL_SHA256, "adjacency_sha256": ADJACENCY_SHA256},
        "predecessor_acceptance": {"path": str(acceptance_path), "sha256": ACCEPTANCE_SHA256},
        "K": K, "trace_lengths": TRACE_LENGTHS, "n": N, "r": R,
        "max_accepted_moves": MAX_MOVES, "wall_seconds": WALL_SECONDS,
        "python_version": platform.python_version(), "python_executable": sys.executable,
        "platform": platform.platform(), "solver_calls": 0, "restarts": 0,
        "row_selection": "Seven lexicographically smallest q profiles, label ties",
        "move_selection": "Lexicographically smallest trace delta, then root label, then sorted new row",
        "acceptance_rule": "Strict lexicographic trace decrease only; no zero-cost moves",
    }
    return adjacency, frozen


def alarm_handler(signum, frame):
    raise BudgetExpired("Single sixty-second wall-clock alarm")


def write_final(path, report):
    temporary = path.with_name(path.name + ".part")
    data = json.dumps(report, indent=2, ensure_ascii=False).encode() + b"\n"
    with temporary.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use the pinned Python 3.13.2 through uv")
    output = args.output.resolve()
    if output.exists() or output.with_name(output.name + ".part").exists():
        raise SystemExit(f"Refusing to overwrite existing output or partial file: {output}")
    adjacency, frozen = load_frozen_input()
    report = {"schema": SCHEMA, "status": "RUNNING", "frozen": frozen, "started_utc": utc(),
              "controls": {"status": "NOT_STARTED"}, "target": None}
    # A write-once launch marker binds all inputs before the first control.
    with output.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    journal = {"committed": {"states": [], "iterations": [], "accepted_moves": 0, "status": "NOT_STARTED"},
               "pending": None}
    control_progress = {"phase": "not_started", "completed_graphs": 0,
                        "completed_row_replacements": 0, "completed_row_optima": 0}
    old_handler = signal.signal(signal.SIGALRM, alarm_handler)
    start = time.monotonic()
    report["alarm_started_utc"] = utc()
    report["alarm_started_monotonic"] = start
    alarm_fired = False
    failure = None
    try:
        signal.setitimer(signal.ITIMER_REAL, WALL_SECONDS)
        print(json.dumps({"event": "ready", "pid": os.getpid(), "monotonic": start, "wall_seconds": WALL_SECONDS}), flush=True)
        report["controls"] = {"status": "RUNNING"}
        control_start = time.monotonic()
        controls = semantic_controls(control_progress)
        controls["wall_seconds"] = time.monotonic() - control_start
        report["controls"] = controls
        descend(adjacency, journal)
    except BudgetExpired:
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
    status = committed["status"] if committed["status"] in TERMINAL else ("ERROR" if failure else "UNKNOWN_LIMIT")
    if failure:
        status = "ERROR"
    if report["controls"]["status"] != "PASSED":
        report["controls"] = {"status": "INCOMPLETE" if alarm_fired else "ERROR", "progress": control_progress}
    report["target"] = {**committed, "status": status, "pending": pending,
                        "complete_iteration_count": len(committed["iterations"])}
    usage = resource.getrusage(resource.RUSAGE_SELF)
    report.update(status=status, alarm_fired=alarm_fired, computation_wall_seconds=computation_seconds,
                  finished_computation_utc=utc(), error=failure,
                  resource={"user_cpu_seconds": usage.ru_utime, "system_cpu_seconds": usage.ru_stime,
                            "maximum_rss_native": usage.ru_maxrss,
                            "rss_unit": "bytes" if sys.platform == "darwin" else "KiB"},
                  persistence_scope="Alarm disabled; finite serialization of at most 129 states and 128 complete iterations",
                  general_optimality_claim=False)
    persist_start = time.monotonic()
    # Serialize once outside the alarm. Timing is emitted separately because
    # including the completed write's own duration would require rewriting it.
    write_final(output, report)
    persistence_seconds = time.monotonic() - persist_start
    print(json.dumps({"status": status, "accepted_moves": committed["accepted_moves"],
                      "complete_iterations": len(committed["iterations"]),
                      "persistence_wall_seconds": persistence_seconds,
                      "output": str(output), "output_sha256": digest(output.read_bytes())}), flush=True)
    if failure:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
