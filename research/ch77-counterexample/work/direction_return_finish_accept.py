"""Independently verify the one continuation of exact-row short-return descent.

No generator import, graph search, optimizer, or solver. Reconstruct archived
row decisions and literal graphs; a row minimum is not a global exclusion.
Transparent fork of the bound original acceptor. Its mathematical routines
are unchanged; the accepted semantic-control record is referenced, not rerun.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import argparse
import gzip
import hashlib
import importlib.util
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import platform
import signal
import time


HERE = Path(__file__).resolve().parent
K = 11
INPUT_SHA256 = "2660814debe0eba2bb5a1a1a7006098cafc3dd51e8f10e95d91125cf787b8651"
PREDECESSOR_SHA256 = "9b6805fc2140617883ea7194ee0ee97cf5167578f108bf9069e8bf38f5bc2b66"
ENGINE_SHA256 = "47f5f9eefbc723a6eb9a5f8fa02826c1dc2ae99a136c2dbb42dabf300c5b17c1"
PREDECESSOR_ACCEPTOR_SHA256 = "68607e0fbedc13b8d88f2bda10c47cafe846dfaf8ead7bd8441304d2453217c1"
VERIFIER_SHA256 = "239c66021ca73a0dfe71f0f6399b6f5f7aad8fc625183bfde834a68df9e123dc"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def adjacency_digest(rows):
    raw = json.dumps([sorted(row) for row in rows], separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def integer_traces(rows, length=K):
    """Expand complete integer matrix powers on the right, without root deletion."""
    n = len(rows)
    matrix = [[int(i == j) for j in range(n)] for i in range(n)]
    answer = []
    for exponent in range(1, length + 1):
        next_matrix = []
        for old_row in matrix:
            new_row = [0] * n
            for source, count in enumerate(old_row):
                if count:
                    for target in rows[source]:
                        new_row[target] += count
            next_matrix.append(new_row)
        matrix = next_matrix
        if exponent >= 2:
            answer.append(sum(matrix[i][i] for i in range(n)))
    return answer


def return_profiles(rows, root):
    """Walk backward on incoming lists, forbidding departure from root."""
    n = len(rows)
    incoming = [[] for _ in rows]
    for u, row in enumerate(rows):
        if u != root:
            for v in row:
                incoming[v].append(u)
    counts = [0] * n
    counts[root] = 1
    profiles = [[counts[v]] for v in range(n)]
    for _ in range(1, K):
        following = [0] * n
        for vertex, multiplicity in enumerate(counts):
            if multiplicity:
                for predecessor in incoming[vertex]:
                    following[predecessor] += multiplicity
        counts = following
        for v, count in enumerate(counts):
            profiles[v].append(count)
    return profiles


def return_trace_part(profiles, selected):
    """Compute z F'(z)/(1-F(z)) by inversion then polynomial multiplication."""
    f = [0] + [sum(profiles[v][k - 1] for v in selected) for k in range(1, K + 1)]
    check(f[1] == 0, "replacement row has a loop")
    inverse = [1] + [0] * K
    for k in range(1, K + 1):
        inverse[k] = sum(f[i] * inverse[k - i] for i in range(1, k + 1))
    return [sum(i * f[i] * inverse[k - i] for i in range(1, k + 1)) for k in range(2, K + 1)]


def best_row(rows, root):
    profiles = return_profiles(rows, root)
    ranked = sorted((v for v in range(len(rows)) if v != root), key=lambda v: (profiles[v], v))
    chosen = sorted(ranked[:len(rows[root])])
    old_part, new_part = (return_trace_part(profiles, selected) for selected in (rows[root], chosen))
    return {"root": root, "new_row": chosen, "delta": [b - a for a, b in zip(old_part, new_part)]}


def semantic_control():
    graphs = replacements = 0
    checksum = hashlib.sha256()
    for degree in (1, 2):
        choices = [list(combinations([v for v in range(4) if v != u], degree)) for u in range(4)]
        for selected in product(*choices):
            rows = list(map(list, selected))
            old_traces = integer_traces(rows)
            graphs += 1
            for root in range(4):
                profiles = return_profiles(rows, root)
                old_part = return_trace_part(profiles, rows[root])
                possibilities = []
                for replacement in choices[root]:
                    candidate = [row[:] for row in rows]
                    candidate[root] = list(replacement)
                    traces = integer_traces(candidate)
                    part = return_trace_part(profiles, replacement)
                    check([a + b - c for a, b, c in zip(old_traces, part, old_part)] == traces,
                          "first-return formula failed finite control")
                    zeroed = [row[:] if u != root else [] for u, row in enumerate(rows)]
                    check([a - b for a, b in zip(traces, integer_traces(zeroed))] == part,
                          "absolute first-return contribution differs from row-zero trace")
                    checksum.update(json.dumps([degree, rows, root, replacement, traces, [0] + part],
                                               separators=(",", ":")).encode() + b"\n")
                    possibilities.append((traces, list(replacement)))
                    replacements += 1
                proposal = best_row(rows, root)
                candidate = [row[:] for row in rows]
                candidate[root] = proposal["new_row"]
                check((integer_traces(candidate), proposal["new_row"]) == min(possibilities),
                      "sorting is not exact row minimum with label ties")
    c12 = [[(v + 1) % 12] for v in range(12)]
    check(integer_traces(c12) == [0] * (K - 1), "C12 trace control")
    check(all(tuple(best_row(c12, u)["delta"]) == (0,) * (K - 1) for u in range(12)), "C12 optimum control")
    check((graphs, replacements) == (162, 1944), "finite control domain")
    return {"graphs": graphs, "row_replacements": replacements, "C12_zero_trace_and_no_strict_move": True,
            "case_sha256": checksum.hexdigest(), "C12_proposals": [best_row(c12, u) for u in range(12)]}


def load_verifier():
    path = HERE / "verify.py"
    check(digest(path) == VERIFIER_SHA256, "strict verifier changed")
    spec = importlib.util.spec_from_file_location("return_descent_strict_verifier", path)
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    return verifier


def accept(path):
    saved = load(path)
    check(saved["schema"] == "ch77-return-finish-v1", "record schema")
    frozen = saved["frozen"]
    check(frozen["source_sha256"] == digest(HERE / "direction_return_finish.py"), "driver source changed")
    check(frozen["protocol_sha256"] == digest(HERE / "direction_return_finish.md"), "protocol changed")
    check(frozen["engine_sha256"] == ENGINE_SHA256 == digest(HERE / "direction_return_descent.py"), "immutable engine changed")
    check(frozen["predecessor_result"]["sha256"] == INPUT_SHA256, "input hash declaration")
    check(frozen["predecessor_acceptance"]["sha256"] == PREDECESSOR_SHA256, "predecessor hash declaration")
    check(frozen["predecessor_acceptance"]["source_sha256"] == PREDECESSOR_ACCEPTOR_SHA256 ==
          digest(HERE / "direction_return_descent_accept.py"), "immutable original acceptor changed")
    input_path = HERE / "direction_return_descent.json"
    predecessor_path = HERE / "direction_return_descent_accept.json"
    check(digest(input_path) == INPUT_SHA256 and digest(predecessor_path) == PREDECESSOR_SHA256, "input bytes changed")
    original = load(input_path)
    predecessor = load(predecessor_path)
    check(frozen["engine_protocol_sha256"] == original["frozen"]["protocol_sha256"] ==
          digest(HERE / "direction_return_descent.md"), "immutable engine protocol changed")
    check(predecessor["status"] == "ACCEPTED" and predecessor["generator_record_sha256"] == INPUT_SHA256 and
          predecessor["source_sha256"] == PREDECESSOR_ACCEPTOR_SHA256, "input not bound by accepted predecessor")
    check(original["status"] == predecessor["target_status"] == "MOVE_LIMIT" and
          original["target"]["accepted_moves"] == predecessor["accepted_moves"] == 128, "predecessor endpoint")
    input_graph = original["target"]["states"][128]
    check(frozen["predecessor_result"]["state_index"] == 128 and
          frozen["predecessor_result"]["adjacency_sha256"] == adjacency_digest(input_graph["adjacency"]), "chosen endpoint")
    check((frozen["K"], frozen["n"], frozen["r"], frozen["max_accepted_moves"], frozen["wall_seconds"]) ==
          (11, 77, 7, 1024, 60), "frozen follow-up domain or limit changed")
    check(frozen["trace_lengths"] == list(range(2, 12)), "trace indexing")
    check(frozen["python_version"] == "3.13.2" and frozen["solver_calls"] == frozen["restarts"] == 0,
          "execution interpreter or solver/restart metadata")
    check(frozen["semantic_controls_rerun"] is False, "unexpected repeated driver control")
    check(saved["error"] is None and saved["general_optimality_claim"] is False, "execution error or global optimum claim")
    check(type(saved["alarm_fired"]) is bool and saved["computation_wall_seconds"] >= 0, "timing metadata")
    check(all(saved["resource"][key] >= 0 for key in ("user_cpu_seconds", "system_cpu_seconds", "maximum_rss_native")),
          "resource metadata")
    control = predecessor["semantic_control"]
    check(saved["controls"] == {"status": "ACCEPTED_PREDECESSOR", "result_sha256": INPUT_SHA256,
                                "acceptance_sha256": PREDECESSOR_SHA256}, "control provenance")
    target = saved["target"]
    states, iterations = target["states"], target["iterations"]
    if not states:
        check(saved["status"] == target["status"] == "UNKNOWN_LIMIT" and saved["alarm_fired"], "empty target is not a recorded timeout")
        check(not iterations and target["accepted_moves"] == target["complete_iteration_count"] == 0, "empty target has committed work")
        check(target["pending"] in (None, {"iteration": None, "phase": "initial_trace", "rows_completed": 0}), "empty target pending stage")
        return {"generator_record_sha256": digest(path), "generator_source_sha256": frozen["source_sha256"],
                "engine_sha256": ENGINE_SHA256, "predecessor_acceptor_sha256": PREDECESSOR_ACCEPTOR_SHA256,
                "protocol_sha256": frozen["protocol_sha256"], "input_model_sha256": INPUT_SHA256,
                "predecessor_acceptance_sha256": PREDECESSOR_SHA256, "strict_verifier_sha256": VERIFIER_SHA256,
                "theory_sha256": digest(HERE / "direction_return_row.md"), "semantic_control": control, "semantic_control_reexecuted": False,
                "target_status": "UNKNOWN_LIMIT", "states": [], "complete_iterations_checked": 0,
                "exact_row_optima_checked": 0, "accepted_moves": 0, "single_row_minimum_certified": False,
                "girth_histogram": {}, "research_verdict": "UNKNOWN", "target_exclusion_certified": False,
                "solver_calls": 0, "generator_imported": False,
                "scope": "Early timeout before a complete target state. Source/input hashes and accepted predecessor control provenance only; no partial target calculations certified."}
    check(1 <= len(states) <= 1025, "saved state count")
    check(target["complete_iteration_count"] == len(iterations) <= 1024, "complete iteration count")
    check(states[0]["adjacency"] == input_graph["adjacency"], "initial adjacency differs from selected unplanted graph")
    check(states[0]["accepted_from_iteration"] is None, "initial state provenance")
    verifier = load_verifier()
    checked_states = []
    for index, state in enumerate(states):
        check(state["state_index"] == index, "state index")
        rows = state["adjacency"]
        graph = verifier.verify_graph_data({"n": 77, "r": 7, "adjacency": rows}, ch77=True)
        check(graph["valid_graph"] and graph["algorithms_agree"], "invalid literal graph")
        check(state["adjacency_sha256"] == adjacency_digest(rows) == graph["canonical_adjacency_sha256"], "state adjacency digest")
        traces = integer_traces(rows)
        check(state["traces"] == traces, "full integer traces differ")
        check(state["girth"] == graph["bfs_girth"], "actual girth differs")
        check(state["arc_count"] == 539 and state["outdegree"] == [7] * 77 and
              state["indegree"] == [sum(v in row for row in rows) for v in range(77)], "state degree metadata")
        check(all(t == 0 for t in traces) == graph["is_ch77_counterexample"], "zero trace/counterexample mismatch")
        if index:
            check(tuple(traces) < tuple(states[index - 1]["traces"]), "accepted state is not strict descent")
        checked_states.append({"state_index": index, "graph": graph, "traces": traces})
    accepted = 0
    checked_rows = 0
    local_minimum = False
    for number, iteration in enumerate(iterations):
        check(iteration["iteration"] == number + 1 and iteration["iteration_wall_seconds"] >= 0, "iteration number/timing")
        check(iteration["input_state_index"] == accepted, "iteration input state chronology")
        rows = states[accepted]["adjacency"]
        proposals = [best_row(rows, root) for root in range(77)]
        check(iteration["rows"] == proposals, "saved row proposal differs from complete exact row optimization")
        check(all(tuple(p["delta"]) <= (0,) * 10 for p in proposals), "best row is worse than incumbent")
        checked_rows += 77
        best = min(proposals, key=lambda p: (p["delta"], p["root"], p["new_row"]))
        if tuple(best["delta"]) < (0,) * 10:
            check(iteration["decision"] == "ACCEPTED" and iteration["chosen"] == best, "chosen global row differs")
            check(accepted + 1 < len(states), "accepted move lacks a complete state")
            next_rows = [row[:] for row in rows]
            next_rows[best["root"]] = best["new_row"]
            check(states[accepted + 1]["adjacency"] == next_rows, "saved row replacement differs")
            check(states[accepted + 1]["traces"] == [a + d for a, d in zip(states[accepted]["traces"], best["delta"])],
                  "full selected traces differ from predicted delta")
            accepted += 1
            check(iteration["output_state_index"] == accepted, "accepted output state index")
            check(states[accepted]["accepted_from_iteration"] == number + 1, "state/iteration provenance")
        else:
            check(number == len(iterations) - 1, "iteration follows a row minimum")
            check(iteration["decision"] == "ROW_LOCAL_MINIMUM" and iteration["chosen"] is None, "local minimum decision")
            check(iteration["output_state_index"] == accepted, "row minimum output state")
            local_minimum = True
    check(accepted == target["accepted_moves"] == len(states) - 1, "accepted move accounting")
    status = target["status"]
    check(saved["status"] == status, "top-level/target status disagreement")
    check(sum(row["iteration_wall_seconds"] for row in iterations) <= saved["computation_wall_seconds"], "iteration timing scope")
    pending = target["pending"]
    if pending is not None:
        check(status == "UNKNOWN_LIMIT", "pending iteration at a normal terminal outcome")
        check(pending["iteration"] == len(iterations) + 1, "pending iteration chronology")
        check(pending["phase"] in {"row_scan", "checking_proposed_state"}, "pending phase")
        check(type(pending["rows_completed"]) is int and 0 <= pending["rows_completed"] <= 77, "pending row count")
        if pending["phase"] == "checking_proposed_state":
            check(pending["rows_completed"] == 77, "candidate checking before complete row scan")
    if status == "ROW_LOCAL_MINIMUM":
        check(local_minimum and target["pending"] is None, "uncertified row minimum")
    elif status == "MOVE_LIMIT":
        check(accepted == 1024 and not local_minimum and pending is None, "move limit without bound")
    elif status == "CH77_CANDIDATE":
        check(checked_states[-1]["graph"]["is_ch77_counterexample"] and pending is None, "false candidate")
    else:
        check(status == "UNKNOWN_LIMIT" and saved["alarm_fired"], "unrecognized diagnostic terminal status")
    boundary_ties = []
    if local_minimum:
        final_rows = states[-1]["adjacency"]
        for root in range(77):
            profiles = return_profiles(final_rows, root)
            allowed = sorted((v for v in range(77) if v != root), key=lambda v: (profiles[v], v))
            boundary = profiles[allowed[6]]
            forced = [v for v in allowed if profiles[v] < boundary]
            tied = [v for v in allowed if profiles[v] == boundary]
            slots = 7 - len(forced)
            check(set(forced) <= set(final_rows[root]) <= set(forced + tied), "incumbent misses row-minimum tie class")
            boundary_ties.append({"root": root, "forced_heads": forced, "boundary_heads": tied,
                                  "boundary_slots": slots, "optimal_row_subsets": comb(len(tied), slots)})
    return {
        "generator_record_sha256": digest(path), "generator_source_sha256": frozen["source_sha256"],
        "engine_sha256": ENGINE_SHA256, "predecessor_acceptor_sha256": PREDECESSOR_ACCEPTOR_SHA256,
        "protocol_sha256": frozen["protocol_sha256"], "input_model_sha256": INPUT_SHA256,
        "predecessor_acceptance_sha256": PREDECESSOR_SHA256, "strict_verifier_sha256": VERIFIER_SHA256,
        "theory_sha256": digest(HERE / "direction_return_row.md"),
        "semantic_control": control, "semantic_control_reexecuted": False, "target_status": status,
        "recorded_computation_wall_seconds": saved["computation_wall_seconds"], "pending_metadata": pending,
        "pending_scope": "Phase/count chronology only; partial proposal values are not saved and are not claimed verified.",
        "states": checked_states, "complete_iterations_checked": len(iterations), "exact_row_optima_checked": checked_rows,
        "accepted_moves": accepted, "single_row_minimum_certified": local_minimum,
        "terminal_row_boundary_ties": boundary_ties,
        "terminal_rows_with_cost_preserving_alternatives": sum(row["optimal_row_subsets"] > 1 for row in boundary_ties),
        "girth_histogram": dict(Counter(s["graph"]["bfs_girth"] for s in checked_states)),
        "research_verdict": "CH77_COUNTEREXAMPLE" if checked_states[-1]["graph"]["is_ch77_counterexample"] else "UNKNOWN",
        "target_exclusion_certified": False, "solver_calls": 0, "generator_imported": False,
        "scope": "Every complete saved graph and trace, all retained row optima and chosen steps. General row-subset coverage follows the independently reviewed sorting theorem; no all-graph exclusion.",
    }


def timeout(signum, frame):
    raise TimeoutError("sixty-second independent acceptance limit")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "direction_return_finish.json")
    parser.add_argument("--output", type=Path, default=HERE / "direction_return_finish_accept.json")
    args = parser.parse_args()
    check(not args.output.exists(), "refusing to overwrite acceptance")
    check(platform.python_version() == "3.13.2", "requires pinned Python")
    started = time.monotonic()
    result = {"schema_version": 1, "status": "INCOMPLETE_OR_FAILED", "source_sha256": digest(Path(__file__)),
              "started_utc": datetime.now(timezone.utc).isoformat(), "python": platform.python_version(), "limit_seconds": 60}
    signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, 60)
    try:
        result.update(accept(args.input))
        result["status"] = "ACCEPTED"
    except Exception as error:
        result["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        result["elapsed_seconds"] = time.monotonic() - started
        result["finished_utc"] = datetime.now(timezone.utc).isoformat()
        with args.output.open("x") as stream:
            json.dump(result, stream, indent=2, sort_keys=True)
            stream.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "research_verdict", "elapsed_seconds", "accepted_moves",
                                                 "exact_row_optima_checked", "single_row_minimum_certified", "girth_histogram")}))


if __name__ == "__main__":
    main()
