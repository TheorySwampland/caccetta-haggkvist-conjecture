"""Check one literal model of the unqueried base-plus-64-cuts conjunction.

Uses the already accepted C13 control and saved deltas. No solver, optimizer,
graph generator, girth replay, or predecessor program import is invoked.
"""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import platform
import signal
import time


HERE = Path(__file__).resolve().parent
RECEIPT_SHA = "b7dd62b88de77b167a3f1535182a84638efd40a38700be690777626c6f1fa639"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def dimacs(path):
    lines = path.read_text().splitlines()
    header = lines[0].split()
    require(len(header) == 4 and header[:2] == ["p", "cnf"], "DIMACS header")
    variables, count = map(int, header[2:])
    clauses = []
    for line in lines[1:]:
        row = list(map(int, line.split()))
        require(row and row[-1] == 0 and all(0 < abs(v) <= variables for v in row[:-1]),
                "DIMACS clause")
        clauses.append(row[:-1])
    require(len(clauses) == count, "DIMACS count")
    return variables, clauses


def main():
    signal.signal(signal.SIGALRM, lambda sig, frame: (_ for _ in ()).throw(TimeoutError("30-second limit")))
    signal.setitimer(signal.ITIMER_REAL, 30)
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(platform.python_version() == "3.13.2", "Use uv Python 3.13.2")
    archive = HERE / "direction_sms_thirteen_artifact"
    output = args.output.resolve()
    require(not output.exists() and output.parent != archive, "Output exists or changes the archive")
    receipt_path = HERE / "direction_sms_thirteen_accept.json"
    require(digest(receipt_path) == RECEIPT_SHA, "Changed accepted receipt")
    receipt = load(receipt_path)
    require(receipt["status"] == "CHECKED_SAVED_EVIDENCE" and
            receipt["counts_from_saved_rounds"] == {
                "sat_calls_started": 64, "lp_calls_started": 128,
                "completed_pairs": 64, "cuts_completed": 64}, "Selected completed window")
    for name, expected in receipt["artifact_sha256"].items():
        require(name == Path(name).name and digest(archive / name) == expected, "Changed accepted artifact")
    require(receipt["worker_reported_result"]["status"] == "ROUND_LIMIT", "Endpoint not at selected round cap")
    control = load(archive / "controls.json")["controls"][0]
    require(control["name"] == "C13_step123" and control["optimum"] == "13/3", "Literal control identity")
    graph = control["graph"]["adjacency"]
    require(len(graph) == 13 and all(len(row) == 3 for row in graph), "Three-outregular control")
    values = control["assignment"][:]
    variables, clauses = dimacs(archive / "base.cnf")
    require(variables == len(values) == 1092 and len(clauses) == 9750, "Initial formula")
    selected, parts = [], ["base.cnf"]
    for k in range(64):
        record = load(archive / f"round_{k:03d}.json")
        require(record["round"] == k and record["stage"] == "cut_complete", "Committed cut order")
        cut = record["cut"]
        selectors = list(range(1093 + 13 * k, 1106 + 13 * k))
        require(cut["selectors"] == selectors, "Selector allocation")
        coefficients, denominator = cut["a"], cut["D"]
        require(len(coefficients) == 13 and denominator > 0 and min(coefficients) >= 0,
                "Normalized nonnegative dual")
        require(Fraction(sum(coefficients), denominator) >= Fraction(9, 2), "Observed dual mass bound")
        loads = [sum(coefficients[u] for u, row in enumerate(graph) if v in row) for v in range(13)]
        require(sum(loads) == 3 * sum(coefficients) > 13 * denominator, "Three-outdegree averaging")
        column = next(v for v in range(13) if loads[v] > denominator)
        values.extend(s if v == column else -s for v, s in enumerate(selectors))
        name = f"round_{k:03d}.cut.cnf"
        variables, delta = dimacs(archive / name)
        require(variables == 1092 + 13 * (k + 1) and delta == cut["clauses"], "Exact cut delta")
        clauses.extend(delta)
        parts.append(name)
        selected.append({"round": k, "column": column, "selector": selectors[column],
                         "integer_column_load": loads[column], "denominator": denominator})
    require(variables == 1924 and len(clauses) == 23086, "Final necessary conjunction")
    require([abs(v) for v in values] == list(range(1, variables + 1)), "Complete signed model")
    assignment = set(values)
    require(all(any(v in assignment for v in row) for row in clauses), "Literal model falsifies a clause")
    cnf = (f"p cnf {variables} {len(clauses)}\n" +
           "".join(" ".join(map(str, row)) + " 0\n" for row in clauses)).encode()
    result = {
        "schema": "ch77-sms-thirteen-literal-endpoint-v1", "status": "CHECKED_LITERAL_SAT_MODEL",
        "script_sha256": digest(Path(__file__).resolve()), "receipt_sha256": RECEIPT_SHA,
        "source_parts_sha256": {name: digest(archive / name) for name in parts},
        "controls_sha256": digest(archive / "controls.json"),
        "final_cnf": {"variables": variables, "clauses": len(clauses),
                      "bytes": len(cnf), "sha256": sha256(cnf).hexdigest()},
        "complete_assignment": values, "selected_overloads": selected,
        "graph": "accepted C13_step123 literal control", "exact_cover": "13/3",
        "all_64_cuts_included": True, "last_cut_queried_by_native": False,
        "native_symmetry_clauses_included": False, "literal_canonicality_claimed": False,
        "closed_cover_at_most_four_certified": False, "counterexample_found": False,
        "solver_or_optimizer_calls": 0, "graph_generation_or_girth_replay": False,
        "seconds_before_serialization": time.monotonic() - started,
        "alarm_seconds_including_serialization": 30,
        "scope": "One model of the reconstructed necessary-condition formula, including its unqueried "
                 "last cut. It is not a target-cover certificate or a model of a native symmetry augmentation."
    }
    with output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
    signal.setitimer(signal.ITIMER_REAL, 0)
    print(json.dumps({"status": result["status"], "final_cnf": result["final_cnf"],
                      "output_sha256": digest(output)}))


if __name__ == "__main__":
    main()
