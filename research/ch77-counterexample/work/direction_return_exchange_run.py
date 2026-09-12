"""One exact balanced column-pair descent from a newly built regular graph.

All arithmetic is integral. One fixed semantic suite, one matching construction,
and one trajectory share one sixty-second alarm. No prior graph is an input.
"""

import argparse
from collections import deque
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, product
import json
import os
from pathlib import Path
import platform
import random
import resource
import signal
import sys
import time
import traceback


SCHEMA = "ch77-return-exchange-v1"
N, R, K = 77, 7, 11
SEED = 20260913
MAX_MOVES = 512
WALL_SECONDS = 60
THEORY_SHA256 = "6101891ab1395abe2a349adf32d366d45bbd5a606d41df69957633c3f4ab1591"
TRACE_LENGTHS = list(range(2, K + 1))
F_LENGTHS = list(range(1, K + 1))
TERMINAL = {"CH77_CANDIDATE", "EXCHANGE_LOCAL_MINIMUM", "MOVE_LIMIT"}
SIX_GRAPH = [[1, 4], [2, 4], [3, 5], [0, 5], [0, 1], [2, 3]]


class BudgetExpired(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def utc():
    return datetime.now(timezone.utc).isoformat()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(value):
    return sha256(value).hexdigest()


def check_graph(adjacency, n, r, regular=True):
    require(len(adjacency) == n, "Wrong graph order")
    for u, row in enumerate(adjacency):
        require(row == sorted(set(row)) and len(row) == r, "Invalid outgoing row")
        require(all(type(v) is int and 0 <= v < n and v != u for v in row), "Loop or invalid head")
    indegree = [sum(v in row for row in adjacency) for v in range(n)]
    require(not regular or indegree == [r] * n, "Incoming regularity lost")
    return indegree


def matrix_powers(adjacency):
    """Compute A^0,...,A^K by sparse left multiplication with Python ints."""
    n = len(adjacency)
    powers = [[[int(u == v) for v in range(n)] for u in range(n)]]
    for _ in range(K):
        previous = powers[-1]
        following = [[0] * n for _ in range(n)]
        for u, row in enumerate(adjacency):
            output = following[u]
            for v in row:
                for w, value in enumerate(previous[v]):
                    if value:
                        output[w] += value
        powers.append(following)
    return powers


def traces_of(powers):
    n = len(powers[0])
    return [sum(matrix[u][u] for u in range(n)) for matrix in powers]


def girth_bfs(adjacency):
    n = len(adjacency)
    best = None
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


def incoming_sets(adjacency):
    incoming = [set() for _ in adjacency]
    for u, row in enumerate(adjacency):
        for v in row:
            incoming[v].add(u)
    return incoming


def pair_domain(incoming, powers, x, y):
    plus = sorted(incoming[x] - incoming[y] - {y})
    minus = sorted(incoming[y] - incoming[x] - {x})
    profiles = {u: tuple(powers[k - 1][y][u] - powers[k - 1][x][u] for k in F_LENGTHS)
                for u in plus + minus}
    return plus, minus, profiles


def trace_delta(f):
    """Signed rank-one recurrence; f is indexed by lengths one through K."""
    contribution = [0] * (K + 1)
    for k in F_LENGTHS:
        contribution[k] = k * f[k - 1] + sum(f[j - 1] * contribution[k - j] for j in range(1, k))
    return contribution


def candidate(x, y, P, M, profiles):
    f = [sum(profiles[u][k] for u in P) - sum(profiles[v][k] for v in M) for k in range(K)]
    contribution = trace_delta(f)
    return {"x": x, "y": y, "m": len(P), "P": sorted(P), "M": sorted(M),
            "f": f, "delta": contribution[2:]}


def optimized_candidates(x, y, plus, minus, profiles):
    plus_order = sorted(plus, key=lambda u: (profiles[u], u))
    minus_order = sorted(minus, key=lambda u: (tuple(-value for value in profiles[u]), u))
    for m in range(min(len(plus), len(minus)) + 1):
        yield candidate(x, y, plus_order[:m], minus_order[:m], profiles)


def candidate_key(value):
    return tuple(value["f"]), value["x"], value["y"], value["m"], tuple(value["P"]), tuple(value["M"])


def exchange_graph(adjacency, value):
    x, y = value["x"], value["y"]
    changed = [row[:] for row in adjacency]
    for u in value["P"]:
        require(u != y and x in changed[u] and y not in changed[u], "Illegal plus exchange")
        changed[u] = sorted((set(changed[u]) - {x}) | {y})
    for v in value["M"]:
        require(v != x and y in changed[v] and x not in changed[v], "Illegal minus exchange")
        changed[v] = sorted((set(changed[v]) - {y}) | {x})
    return changed


def scan_candidates(adjacency, powers, progress):
    incoming = incoming_sets(adjacency)
    checksum = sha256()
    pair_count = candidate_count = strict_count = 0
    best = None
    for x, y in combinations(range(len(adjacency)), 2):
        plus, minus, profiles = pair_domain(incoming, powers, x, y)
        for value in optimized_candidates(x, y, plus, minus, profiles):
            checksum.update(canonical(value) + b"\n")
            candidate_count += 1
            if tuple(value["delta"]) < (0,) * (K - 1):
                strict_count += 1
            if best is None or candidate_key(value) < candidate_key(best):
                best = value
            progress(pair_count, candidate_count)
        pair_count += 1
        progress(pair_count, candidate_count)
    require(best is not None and tuple(best["f"]) <= (0,) * K, "Missing zero exchange option")
    return {"pair_count": pair_count, "candidate_count": candidate_count,
            "candidate_sha256": checksum.hexdigest(), "best": best,
            "strict_improving_candidate_count": strict_count}


def control_suite(graphs, suite, progress):
    checksum = sha256()
    graph_count = pair_count = choice_count = optimum_count = maximum_m = 0

    def update_progress():
        progress.update(suite=suite, completed_graphs=graph_count, completed_pairs=pair_count,
                        completed_subset_choices=choice_count, completed_fixed_m_optima=optimum_count)

    update_progress()
    for graph_index, adjacency in enumerate(graphs):
        n, r = len(adjacency), len(adjacency[0])
        original_indegree = check_graph(adjacency, n, r, regular=False)
        powers = matrix_powers(adjacency)
        original_traces = traces_of(powers)
        incoming = incoming_sets(adjacency)
        for x, y in combinations(range(n), 2):
            plus, minus, profiles = pair_domain(incoming, powers, x, y)
            for optimum in optimized_candidates(x, y, plus, minus, profiles):
                m = optimum["m"]
                maximum_m = max(maximum_m, m)
                expected = None
                for P in combinations(plus, m):
                    for M in combinations(minus, m):
                        value = candidate(x, y, P, M, profiles)
                        changed = exchange_graph(adjacency, value)
                        require(check_graph(changed, n, r, regular=False) == original_indegree,
                                "Control exchange changed an incoming degree")
                        actual = traces_of(matrix_powers(changed))
                        contribution = trace_delta(value["f"])
                        require(all(actual[k] - original_traces[k] == contribution[k] for k in F_LENGTHS),
                                "Signed recurrence failed a direct matrix-power control")
                        item = (tuple(actual[2:]), tuple(P), tuple(M))
                        expected = item if expected is None else min(expected, item)
                        checksum.update(canonical({"graph_index": graph_index, **value,
                                                   "direct_traces": actual[2:]}) + b"\n")
                        choice_count += 1
                        update_progress()
                require(expected is not None, "Empty fixed-m control domain")
                predicted = tuple(original_traces[k] + optimum["delta"][k - 2] for k in TRACE_LENGTHS)
                require((predicted, tuple(optimum["P"]), tuple(optimum["M"])) == expected,
                        "Sorted fixed-m exchange is not the exact canonical optimum")
                optimum_count += 1
                update_progress()
            pair_count += 1
            update_progress()
        graph_count += 1
        update_progress()
    return {"graph_count": graph_count, "pair_count": pair_count, "subset_choice_count": choice_count,
            "fixed_m_optima_checked": optimum_count, "recurrence_length_comparisons": choice_count * K,
            "case_sha256": checksum.hexdigest(), "maximum_m": maximum_m}


def four_graphs():
    for r in (1, 2):
        domains = [list(combinations([v for v in range(4) if v != u], r)) for u in range(4)]
        for rows in product(*domains):
            yield [list(row) for row in rows]


def semantic_controls(progress):
    four = control_suite(four_graphs(), "four_vertex", progress)
    require((four["graph_count"], four["pair_count"], four["subset_choice_count"],
             four["fixed_m_optima_checked"], four["maximum_m"]) == (162, 972, 1188, 1188, 1),
            "Four-vertex control domain count mismatch")
    six = control_suite([SIX_GRAPH], "six_vertex", progress)
    require(six["maximum_m"] == 2, "Six-vertex control did not exercise a balanced four-row exchange")
    six.update(adjacency=SIX_GRAPH, traces=traces_of(matrix_powers(SIX_GRAPH))[2:], girth=girth_bfs(SIX_GRAPH))
    cycle = [[(u + 1) % 12] for u in range(12)]
    cycle_powers = matrix_powers(cycle)
    cycle_traces = traces_of(cycle_powers)
    progress.update(suite="twelve_cycle", completed_graphs=0, completed_pairs=0,
                    completed_subset_choices=0, completed_fixed_m_optima=0)

    def cycle_progress(pairs, choices):
        progress.update(completed_pairs=pairs, completed_subset_choices=choices,
                        completed_fixed_m_optima=choices)

    scan = scan_candidates(cycle, cycle_powers, cycle_progress)
    require(cycle_traces[1:] == [0] * K and girth_bfs(cycle) == 12, "Twelve-cycle short-return control failed")
    require(scan["strict_improving_candidate_count"] == 0, "Zero-cost twelve-cycle has a strict improving exchange")
    twelve = {"adjacency": cycle, "traces": cycle_traces[2:], "girth": 12,
              "pair_count": scan["pair_count"], "candidate_count": scan["candidate_count"],
              "candidate_sha256": scan["candidate_sha256"], "strict_improving_move_count": 0}
    return {"status": "PASSED", "four_vertex": four, "six_vertex": six, "twelve_cycle": twelve}


def construct_graph(journal):
    rng = random.Random(SEED)
    adjacency = [[] for _ in range(N)]
    for number in range(1, R + 1):
        previous = journal["construction"]
        journal["construction"] = {**previous, "status": "RUNNING",
                                   "pending": {"round": number, "phase": "priorities", "roots_completed": 0}}
        root_order = list(range(N))
        rng.shuffle(root_order)
        priorities = []
        for u in range(N):
            heads = [v for v in range(N) if v != u and v not in adjacency[u]]
            rng.shuffle(heads)
            priorities.append(heads)
        owner = [-1] * N
        journal["construction"] = {**journal["construction"],
                                   "pending": {"round": number, "phase": "matching", "roots_completed": 0}}

        def augment(u, visited):
            for v in priorities[u]:
                if v in visited:
                    continue
                visited.add(v)
                if owner[v] < 0 or augment(owner[v], visited):
                    owner[v] = u
                    return True
            return False

        for completed, u in enumerate(root_order, 1):
            require(augment(u, set()), "Regular complement unexpectedly lacks a perfect matching")
            journal["construction"] = {**journal["construction"],
                                       "pending": {"round": number, "phase": "matching", "roots_completed": completed}}
        matching = [-1] * N
        for v, u in enumerate(owner):
            require(u >= 0 and matching[u] < 0, "Incomplete or repeated matching owner")
            matching[u] = v
        changed = [sorted(row + [matching[u]]) for u, row in enumerate(adjacency)]
        check_graph(changed, N, number)
        round_record = {"round": number, "root_order": root_order, "priorities": priorities,
                        "matching": matching, "adjacency_sha256": digest(canonical(changed))}
        rounds = previous["rounds"] + [round_record]
        journal["construction"] = {"status": "COMPLETE" if number == R else "RUNNING", "seed": SEED,
                                   "rounds": rounds, "pending": None,
                                   "final_adjacency_sha256": round_record["adjacency_sha256"] if number == R else None}
        adjacency = changed
    return adjacency


def graph_state(adjacency, powers, index, iteration):
    indegree = check_graph(adjacency, N, R)
    traces = traces_of(powers)
    require(traces[1] == 0 and all(type(value) is int and value >= 0 for value in traces), "Invalid graph traces")
    girth = girth_bfs(adjacency)
    first = next((k for k in F_LENGTHS if traces[k]), None)
    require(girth is not None and ((girth == first) if girth <= K else first is None), "Trace/BFS girth disagreement")
    return {"state_index": index, "adjacency": adjacency, "adjacency_sha256": digest(canonical(adjacency)),
            "traces": traces[2:], "girth": girth, "accepted_from_iteration": iteration,
            "arc_count": N * R, "outdegree": [R] * N, "indegree": indegree}


def descend(adjacency, journal):
    journal["pending"] = {"iteration": None, "phase": "initial_powers", "pairs_completed": 0, "candidates_completed": 0}
    powers = matrix_powers(adjacency)
    state = graph_state(adjacency, powers, 0, None)
    status = "CH77_CANDIDATE" if not any(state["traces"]) else "RUNNING"
    journal["committed"] = {"states": [state], "iterations": [], "accepted_moves": 0, "status": status}
    journal["pending"] = None
    if status in TERMINAL:
        return
    while True:
        committed = journal["committed"]
        state = committed["states"][-1]
        adjacency = state["adjacency"]
        number = len(committed["iterations"]) + 1
        started = time.monotonic()

        def scan_progress(pairs, choices):
            journal["pending"] = {"iteration": number, "phase": "pair_scan",
                                  "pairs_completed": pairs, "candidates_completed": choices}

        scan_progress(0, 0)
        scan = scan_candidates(adjacency, powers, scan_progress)
        require(scan["pair_count"] == N * (N - 1) // 2, "Incomplete target pair scan")
        best = scan["best"]
        is_strict = tuple(best["delta"]) < (0,) * (K - 1)
        require(is_strict == (tuple(best["f"]) < (0,) * K), "Signed recurrence changed lexicographic improvement")
        iteration = {"iteration": number, "input_state_index": state["state_index"],
                     "pair_count": scan["pair_count"], "candidate_count": scan["candidate_count"],
                     "candidate_sha256": scan["candidate_sha256"]}
        if not is_strict:
            require(scan["strict_improving_candidate_count"] == 0, "False exchange-local minimum")
            iteration.update(chosen=None, decision="EXCHANGE_LOCAL_MINIMUM", output_state_index=state["state_index"],
                             iteration_wall_seconds=time.monotonic() - started)
            journal["committed"] = {"states": committed["states"], "iterations": committed["iterations"] + [iteration],
                                    "accepted_moves": committed["accepted_moves"], "status": "EXCHANGE_LOCAL_MINIMUM"}
            journal["pending"] = None
            return
        journal["pending"] = {"iteration": number, "phase": "checking_proposed_state",
                              "pairs_completed": scan["pair_count"], "candidates_completed": scan["candidate_count"]}
        changed = exchange_graph(adjacency, best)
        next_powers = matrix_powers(changed)
        actual = traces_of(next_powers)[2:]
        require([a - b for a, b in zip(actual, state["traces"])] == best["delta"], "Direct powers reject predicted exchange")
        require(tuple(actual) < tuple(state["traces"]), "Nondecreasing exchange cannot be accepted")
        count = committed["accepted_moves"] + 1
        next_state = graph_state(changed, next_powers, count, number)
        iteration.update(chosen=best, decision="ACCEPTED", output_state_index=count,
                         iteration_wall_seconds=time.monotonic() - started)
        status = "CH77_CANDIDATE" if not any(actual) else ("MOVE_LIMIT" if count == MAX_MOVES else "RUNNING")
        journal["committed"] = {"states": committed["states"] + [next_state],
                                "iterations": committed["iterations"] + [iteration], "accepted_moves": count, "status": status}
        journal["pending"] = None
        powers = next_powers
        if status in TERMINAL:
            return


def alarm_handler(signum, frame):
    raise BudgetExpired("Single sixty-second diagnostic alarm")


def write_final(output, report):
    temporary = output.with_name(output.name + ".part")
    data = json.dumps(report, indent=2, ensure_ascii=False).encode() + b"\n"
    with temporary.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_suffix(".json"))
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use pinned Python 3.13.2 through uv")
    output = args.output.resolve()
    if output.exists() or output.with_name(output.name + ".part").exists():
        raise SystemExit(f"Refusing to overwrite existing output or partial file: {output}")
    source = Path(__file__).resolve()
    require(digest((source.parent / "direction_return_exchange.md").read_bytes()) == THEORY_SHA256,
            "Frozen exchange theory hash mismatch")
    frozen = {"source_sha256": digest(source.read_bytes()), "protocol_sha256": digest(source.with_suffix(".md").read_bytes()),
              "theory_sha256": THEORY_SHA256,
              "n": N, "r": R, "K": K, "seed": SEED, "trace_lengths": TRACE_LENGTHS, "f_lengths": F_LENGTHS,
              "max_accepted_moves": MAX_MOVES, "wall_seconds": WALL_SECONDS,
              "python_version": platform.python_version(), "python_executable": sys.executable, "platform": platform.platform(),
              "python_executable_sha256": digest(Path(sys.executable).read_bytes()),
              "solver_calls": 0, "restarts": 0, "old_graph_inputs": 0,
              "initial_builder": "Seven complement matchings; roots shuffled then root-label-ordered priority shuffles; recursive Kuhn",
              "move_selection": "Lexicographic f, then x,y,m,P,M; strict trace decrease only",
              "diagnostic_restriction": "Every incoming and outgoing degree equals seven"}
    report = {"schema": SCHEMA, "status": "RUNNING", "frozen": frozen, "started_utc": utc(),
              "controls": {"status": "NOT_STARTED"}, "construction": None, "target": None}
    with output.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    journal = {"construction": {"status": "NOT_STARTED", "seed": SEED, "rounds": [], "pending": None,
                                "final_adjacency_sha256": None},
               "committed": {"states": [], "iterations": [], "accepted_moves": 0, "status": "NOT_STARTED"}, "pending": None}
    control_progress = {"suite": "not_started", "completed_graphs": 0, "completed_pairs": 0,
                        "completed_subset_choices": 0, "completed_fixed_m_optima": 0}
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
        adjacency = construct_graph(journal)
        descend(adjacency, journal)
    except BudgetExpired:
        alarm_fired = True
    except BaseException:
        failure = traceback.format_exc()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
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
    construction = journal["construction"]
    if construction["status"] == "RUNNING":
        construction = {**construction, "status": "INCOMPLETE" if alarm_fired else "ERROR"}
    report["construction"] = construction
    report["target"] = {**committed, "status": status, "pending": pending,
                        "complete_iteration_count": len(committed["iterations"])}
    usage = resource.getrusage(resource.RUSAGE_SELF)
    report.update(status=status, alarm_fired=alarm_fired, computation_wall_seconds=time.monotonic() - start,
                  finished_computation_utc=utc(), error=failure,
                  resource={"user_cpu_seconds": usage.ru_utime, "system_cpu_seconds": usage.ru_stime,
                            "maximum_rss_native": usage.ru_maxrss, "rss_unit": "bytes" if sys.platform == "darwin" else "KiB"},
                  persistence_scope="Alarm disabled; at most seven matching rounds, 513 states and 512 complete scans",
                  general_optimality_claim=False)
    persist_start = time.monotonic()
    write_final(output, report)
    persistence_seconds = time.monotonic() - persist_start
    print(json.dumps({"status": status, "accepted_moves": committed["accepted_moves"],
                      "complete_iterations": len(committed["iterations"]), "persistence_wall_seconds": persistence_seconds,
                      "output": str(output), "output_sha256": digest(output.read_bytes())}), flush=True)
    if failure:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
