#!/usr/bin/env python3
"""Independent, bounded acceptance of the frozen partial-cycle experiment.

This program imports no worker, graph generator, encoder, or solver.  Small
partial graphs are checked by enumerating simple cycles, not by reproducing
the native breadth-first search.  Native reason clauses are checked as
universal graph constraints; their callback-time state claims are not replayed.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
from hashlib import sha256
import json
import math
from pathlib import Path
import signal
import sys
import time


BASELINE = "b7585210cdb47769fe61b7b072b6a7ba6b7584d8"
MIB = 1024 * 1024
NATIVE_CONTROLS = {
    "free4": (4, 1, 4, 20),
    "free5": (5, 1, 4, 10),
    "fixed11": (11, 1, 11, 20),
    "fixed12": (12, 1, 11, 10),
}


class Rejected(Exception):
    pass


class Incomplete(Rejected):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise Rejected(message)


def integer(value: object, message: str) -> int:
    require(type(value) is int, message)
    return value  # type: ignore[return-value]


def finite_nonnegative(value: object, message: str) -> float:
    require(type(value) in (int, float), message)
    require(math.isfinite(value) and value >= 0, message)  # type: ignore[arg-type,operator]
    return float(value)  # type: ignore[arg-type]


def digest(path: Path) -> str:
    result = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def parse_json(text: str) -> object:
    return json.loads(text, object_pairs_hook=unique_object)


def read_json(path: Path) -> object:
    return parse_json(path.read_text())


def records(path: Path):
    with path.open() as stream:
        for number, line in enumerate(stream, 1):
            if not line.endswith("\n"):
                raise Incomplete(f"unclosed JSONL record: {path}:{number}")
            require(bool(line.strip()), f"blank JSONL record: {path}:{number}")
            value = parse_json(line)
            require(type(value) is dict, f"non-object JSONL record: {path}:{number}")
            yield value


def arc_id(n: int, u: int, v: int) -> int:
    require(0 <= u < n and 0 <= v < n and u != v, "invalid directed arc")
    return u * (n - 1) + v + 1 - int(v > u)


def archive_files(root: Path) -> dict[str, Path]:
    result = {}
    for path in root.rglob("*"):
        require(not path.is_symlink(), "archive contains a symlink: " + str(path))
        if path.is_file() and path != root / "inventory.json":
            result[path.relative_to(root).as_posix()] = path
    return result


def check_inventory(root: Path) -> tuple[str, dict[str, str], int]:
    inventory_path = root / "inventory.json"
    expected = read_json(inventory_path)
    require(type(expected) is dict, "inventory must map relative filenames to hashes")
    actual = archive_files(root)
    require(set(actual) == set(expected), "archive inventory is not exact")
    total = inventory_path.stat().st_size
    for name, path in actual.items():
        require(type(expected[name]) is str and digest(path) == expected[name],
                "archive hash mismatch: " + name)
        total += path.stat().st_size
    if total > 192 * MIB:
        raise Incomplete("archive exceeds its 192 MiB allowance")
    return digest(inventory_path), expected, total


def check_freeze(root: Path, own_path: Path, own_hash: str) -> dict:
    frozen = read_json(root / "freeze.json")
    require(type(frozen) is dict and frozen.get("baseline") == BASELINE,
            "wrong frozen baseline")
    sources = frozen.get("sources")
    require(type(sources) is dict and bool(sources), "missing frozen sources")
    require(sources.get(str(own_path)) == own_hash, "acceptor is not frozen at current bytes")
    for name, expected in sources.items():
        require(type(name) is str and Path(name).is_absolute(), "source path is not absolute")
        require(type(expected) is str and digest(Path(name)) == expected,
                "frozen source hash mismatch: " + name)
    for role in ("encoder", "binary"):
        require(type(frozen.get(role)) is str and frozen[role] in sources,
                "missing source binding for " + role)
    for name in ("direction_partial_cycle_run.py", "direction_partial_cycle.cpp",
                 "direction_partial_cycle_run.md"):
        require(str(own_path.with_name(name)) in sources, "missing required source binding: " + name)
    return frozen


def cycle_oracle(n: int, bound: int, digits: str) -> tuple[bool, bool]:
    """Enumerate every potentially unsatisfied simple cycle once, by least vertex."""
    possible = [[v for v in range(n) if v != u and digits[arc_id(n, u, v) - 1] != "0"]
                for u in range(n)]
    conflict = False
    unit = False
    for first in range(n):
        path = [first]
        used = {first}

        def visit(tail: int, unknown: int) -> None:
            nonlocal conflict, unit
            for head in possible[tail]:
                next_unknown = unknown + (digits[arc_id(n, tail, head) - 1] == "2")
                if head == first:
                    if len(path) >= 2:
                        conflict |= next_unknown == 0
                        unit |= next_unknown == 1
                elif head > first and head not in used and len(path) < bound:
                    used.add(head)
                    path.append(head)
                    visit(head, next_unknown)
                    path.pop()
                    used.remove(head)

        visit(first, 0)
    return conflict, unit


def check_reason(reason: object, n: int, bound: int, digits: str | None = None,
                 truth: list[bool] | None = None) -> tuple[str, int, int, tuple[int, ...]]:
    require(type(reason) is dict, "cycle reason is not an object")
    cycle = reason.get("cycle")
    clause = reason.get("clause")
    require(type(cycle) is list and 2 <= len(cycle) <= min(n, bound), "invalid cycle length")
    require(all(type(v) is int and 0 <= v < n for v in cycle), "invalid cycle vertex")
    require(len(set(cycle)) == len(cycle), "cycle vertices are not distinct")
    edges = [arc_id(n, cycle[i], cycle[(i + 1) % len(cycle)]) for i in range(len(cycle))]
    require(type(clause) is list and all(type(lit) is int for lit in clause),
            "invalid reason clause")
    require(len(clause) == len(edges) and set(clause) == {-edge for edge in edges},
            "reason is not precisely the negative cycle clause")
    closing = integer(reason.get("closing_state"), "invalid closing state")
    assigned = integer(reason.get("assigned"), "invalid assigned-arc count")
    require(closing in (1, 2), "reason closes with a false arc")
    total = n * (n - 1)
    require(0 <= assigned <= total, "assigned-arc count out of range")
    kind = "conflict" if closing == 1 else "unit"
    require(assigned >= len(cycle) - int(closing == 2), "too few assigned arcs for reason")
    require(closing != 2 or assigned < total, "unknown closing arc in complete assignment")
    if digits is not None:
        require(assigned == sum(value != "2" for value in digits), "wrong assigned-arc count")
        require(all(digits[edge - 1] == "1" for edge in edges[:-1]), "reason path is not true")
        require(int(digits[edges[-1] - 1]) == closing, "wrong closing-arc state")
    if truth is not None:
        require(any(not truth[edge] for edge in edges), "SAT model violates a saved reason")
    return kind, len(cycle), assigned, tuple(sorted(clause))


def expected_pure_cases():
    for bound in (2, 3):
        for code in range(729):
            digits = "".join(str(code // (3 ** i) % 3) for i in range(6))
            yield f"p3_{bound}_{code}", (3, bound, digits)
    for bound in (2, 3, 4):
        for code in range(4096):
            digits = "".join(str(code >> i & 1) for i in range(12))
            yield f"b4_{bound}_{code}", (4, bound, digits)
    for n in (11, 12):
        for closing in (0, 1, 2):
            digits = ["0"] * (n * (n - 1))
            for u in range(n - 1):
                digits[arc_id(n, u, u + 1) - 1] = "1"
            digits[arc_id(n, n - 1, 0) - 1] = str(closing)
            yield f"boundary_{n}_{closing}", (n, 11, "".join(digits))


def check_process(directory: Path, record: dict, command: list[str], wall_cap: int) -> None:
    process = read_json(directory / "process.json")
    require(type(process) is dict, "process receipt is not an object")
    require(all(key in record and record[key] == value for key, value in process.items()),
            "process receipt and native record disagree")
    require(process.get("command") == command, "native command differs from frozen protocol")
    if process.get("stop_reason") is not None:
        raise Incomplete(str(directory) + " resource stop: " + str(process["stop_reason"]))
    require(process.get("reaped") is True and process.get("signals") == [],
            "completed process was not reaped cleanly")
    require(process.get("interruption") is None, "completed process has an interruption")
    integer(process.get("pid"), "invalid process identifier")
    wall = finite_nonnegative(process.get("wall_seconds"), "invalid process wall time")
    if wall > wall_cap:
        raise Incomplete(f"{directory} process wall exceeds {wall_cap} seconds by {wall - wall_cap:.6f}")
    for key in ("observed_directory_bytes", "observed_archive_bytes"):
        require(integer(process.get(key), "invalid process byte measurement") >= 0,
                "negative process byte measurement")


def check_pure(root: Path, binary: str) -> dict:
    directory = root / "controls"
    process = read_json(directory / "pure-record.json")
    require(type(process) is dict, "pure process receipt is not an object")
    check_process(directory, process,
                  [binary, "pure", str(directory / "pure-input.txt"), str(directory / "pure-output.jsonl")], 30)
    require(process.get("returncode") == 0, "pure checker did not finish successfully")
    expected = dict(expected_pure_cases())
    seen = set()
    with (root / "controls" / "pure-input.txt").open() as stream:
        for line in stream:
            fields = line.split()
            require(len(fields) == 4, "malformed pure input line")
            key, n_text, bound_text, digits = fields
            require(key in expected and key not in seen, "unexpected or duplicate pure input")
            require((int(n_text), int(bound_text), digits) == expected[key], "wrong pure input")
            seen.add(key)
    require(seen == set(expected), "missing pure input cases")
    seen.clear()
    kinds = Counter()
    lengths = Counter()
    for record in records(root / "controls" / "pure-output.jsonl"):
        key = record.get("id")
        require(type(key) is str and key in expected and key not in seen,
                "unexpected or duplicate pure output")
        seen.add(key)
        n, bound, digits = expected[key]
        require(type(record.get("n")) is int and record["n"] == n, "wrong output n")
        require(type(record.get("K")) is int and record["K"] == bound, "wrong output K")
        require("reason" in record, "pure output omits reason")
        conflict, unit = cycle_oracle(n, bound, digits)
        reason = record["reason"]
        if reason is None:
            require(not conflict and not unit, "checker missed a conflict or unit cycle")
            kinds["none"] += 1
        else:
            kind, length, _, _ = check_reason(reason, n, bound, digits)
            require(conflict or unit, "checker returned an inapplicable reason")
            require(kind == ("conflict" if conflict else "unit"), "conflict priority violated")
            kinds[kind] += 1
            lengths[str(length)] += 1
    require(seen == set(expected), "missing pure output cases")
    require(len(seen) == 13752, "wrong total pure case count")
    return {"cases": len(seen), "exhaustive_cases": 13746, "boundary_cases": 6,
            "reason_kind": dict(kinds), "reason_length": dict(lengths),
            "oracle": "independent canonical simple-cycle enumeration",
            "complete_partial_assignments_checked": True}


def status_code(value: object) -> int:
    if type(value) is int and value in (0, 10, 20):
        return value
    if type(value) is str and value.upper() in ("UNKNOWN", "SAT", "UNSAT"):
        return {"UNKNOWN": 0, "SAT": 10, "UNSAT": 20}[value.upper()]
    raise Rejected("invalid native solver status")


def native_output(path: Path) -> tuple[dict, list[int] | None]:
    result = None
    model = None
    with path.open() as stream:
        for line in stream:
            if line.startswith("PC_RESULT "):
                if not line.endswith("\n"):
                    raise Incomplete("unclosed native result record")
                require(result is None, "multiple native result records")
                result = parse_json(line[len("PC_RESULT "):])
                require(type(result) is dict, "malformed native result")
            elif line.startswith("PC_MODEL "):
                if not line.endswith("\n"):
                    raise Incomplete("unclosed native model record")
                require(model is None, "multiple native model records")
                model = parse_json(line[len("PC_MODEL "):])
                require(type(model) is list, "malformed native model")
    if result is None:
        raise Incomplete("native output has no complete PC_RESULT")
    return result, model


def check_cnf(path: Path, model: list[int] | None, min_variables: int) -> tuple[dict, list[bool] | None]:
    variables = None
    declared_clauses = None
    clauses = 0
    literal_count = 0
    pending = []
    truth = None
    units = {}
    with path.open() as stream:
        for number, line in enumerate(stream, 1):
            fields = line.split()
            if not fields or fields[0] == "c":
                continue
            if fields[0] == "p":
                require(variables is None and len(fields) == 4 and fields[1] == "cnf",
                        "invalid DIMACS header")
                variables, declared_clauses = int(fields[2]), int(fields[3])
                require(variables >= min_variables and declared_clauses >= 0, "invalid CNF size")
                if model is not None:
                    require(len(model) == variables, "model omits or adds CNF variables")
                    truth = [False] * (variables + 1)
                    seen = bytearray(variables + 1)
                    for lit in model:
                        require(type(lit) is int and 1 <= abs(lit) <= variables, "invalid model literal")
                        require(not seen[abs(lit)], "duplicate model variable")
                        seen[abs(lit)] = 1
                        truth[abs(lit)] = lit > 0
                    require(all(seen[1:]), "model is not complete")
                continue
            require(variables is not None, f"CNF clause precedes header at line {number}")
            for text in fields:
                lit = int(text)
                if lit:
                    require(abs(lit) <= variables, "CNF literal exceeds declared variable range")
                    pending.append(lit)
                    literal_count += 1
                else:
                    if truth is not None:
                        require(any(truth[abs(v)] == (v > 0) for v in pending),
                                "SAT model violates an original CNF clause")
                    if len(pending) == 1 and abs(pending[0]) <= min_variables:
                        units.setdefault(abs(pending[0]), set()).add(pending[0] > 0)
                    clauses += 1
                    pending = []
    require(variables is not None and not pending, "incomplete CNF")
    require(clauses == declared_clauses, "CNF clause count disagrees with header")
    return {"variables": variables, "clauses": clauses, "literals": literal_count,
            "bytes": path.stat().st_size, "sha256": digest(path), "arc_units": units}, truth


def graph_check(n: int, degree: int, bound: int, truth: list[bool]) -> dict:
    rows = [[v for v in range(n) if v != u and truth[arc_id(n, u, v)]] for u in range(n)]
    require(all(len(row) == degree for row in rows), "decoded graph has wrong exact outdegree")
    girth_bfs = n + 1
    for first in range(n):
        distances = [-1] * n
        distances[first] = 0
        queue = deque([first])
        while queue:
            tail = queue.popleft()
            for head in rows[tail]:
                if head == first:
                    girth_bfs = min(girth_bfs, distances[tail] + 1)
                if distances[head] < 0:
                    distances[head] = distances[tail] + 1
                    queue.append(head)
    adjacency = [sum(1 << v for v in row) for row in rows]
    power = adjacency[:]
    girth_boolean = n + 1
    for length in range(1, n + 1):
        if any(power[v] >> v & 1 for v in range(n)):
            girth_boolean = length
            break
        following = []
        for reachable in power:
            bits = 0
            while reachable:
                low = reachable & -reachable
                bits |= adjacency[low.bit_length() - 1]
                reachable -= low
            following.append(bits)
        power = following
    require(girth_bfs == girth_boolean <= n, "BFS and Boolean girth disagree")
    require(girth_bfs > bound, "decoded SAT graph contains a forbidden directed cycle")
    incoming = [sum(v in row for row in rows) for v in range(n)]
    return {"n": n, "exact_outdegree": degree, "girth_bfs": girth_bfs,
            "girth_boolean": girth_boolean, "forbidden_through": bound,
            "indegree_constrained": False, "observed_indegree_min": min(incoming),
            "observed_indegree_max": max(incoming), "adjacency": rows,
            "adjacency_sha256": sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()}


def check_native(root: Path, relative: str, n: int, degree: int, bound: int,
                 partial: bool, expected: int | None, binary: str) -> dict:
    directory = root / relative
    directory_bytes = sum(path.stat().st_size for path in directory.rglob("*") if path.is_file())
    if relative.startswith("targets/") and directory_bytes > 64 * MIB:
        raise Incomplete(relative + " exceeds its 64 MiB allowance")
    record = read_json(directory / "record.json")
    require(type(record) is dict, "native record is not an object")
    for key, value in (("n", n), ("r", degree), ("K", bound)):
        require(type(record.get(key)) is int and record[key] == value, "wrong native parameter " + key)
    require(record.get("partial") is partial, "wrong native arm")
    require(record.get("expected") == expected, "wrong native expected status")
    require("stop_reason" in record, "native record omits stop reason")
    if record["stop_reason"] is not None:
        raise Incomplete(relative + " resource stop: " + str(record["stop_reason"]))
    seconds = 10 if expected is not None else 45
    require(type(record.get("solve_seconds")) is int and record["solve_seconds"] == seconds,
            "wrong native solve allowance")
    command = [binary, "solve", str(n), str(bound), str(int(partial)),
               str(directory / "input.cnf"), str(directory / "reasons.jsonl"), str(seconds)]
    check_process(directory, record, command, 15 if expected is not None else 60)
    process_wall = finite_nonnegative(record.get("wall_seconds"), "invalid process wall time")
    result, model = native_output(directory / "stdout.txt")
    require(type(result.get("n")) is int and result["n"] == n, "wrong native result n")
    require(type(result.get("K")) is int and result["K"] == bound, "wrong native result K")
    require(result.get("partial") is partial, "wrong native result arm")
    require(record.get("native") == result, "saved and raw native summaries disagree")
    status = status_code(result.get("status"))
    require(integer(record.get("returncode"), "missing native return code") == status,
            "native return code and status disagree")
    if record.get("status") is not None:
        require(status_code(record["status"]) == status, "recorded native status disagrees")
    if expected is not None:
        require(status == expected, "native control failed its expected paper result")
    require((status == 10) == (model is not None), "SAT/model presence disagrees")
    solve_wall = finite_nonnegative(result.get("solve_wall"), "invalid solve wall time")
    load_wall = finite_nonnegative(result.get("load_wall"), "invalid load wall time")
    declared_reasons = integer(result.get("reasons"), "invalid declared reason count")
    calls = integer(result.get("calls"), "invalid callback count")
    require(0 <= declared_reasons <= calls, "reason/callback counts are inconsistent")
    cnf, truth = check_cnf(directory / "input.cnf", model, n * (n - 1))
    prepared = read_json(directory / "model.json")
    require(type(prepared) is dict and type(prepared.get("metadata")) is dict,
            "missing model preparation metadata")
    require(prepared.get("sha256") == cnf["sha256"] and prepared.get("clauses") == cnf["clauses"],
            "prepared model does not bind the actual CNF")
    preparation_seconds = finite_nonnegative(prepared.get("seconds"), "invalid preparation time")
    metadata = prepared["metadata"]
    fixed = relative.endswith("fixed11") or relative.endswith("fixed12")
    wanted_metadata = {"n": n, "degree": degree, "forbidden_cycle_bound": bound,
                       "method": "cuts" if partial else "power11", "variables": cnf["variables"],
                       "edge_variables": n * (n - 1), "fixed_rows": list(range(n)) if fixed else [],
                       "anchor_first_row": False}
    require(all(metadata.get(key) == value for key, value in wanted_metadata.items()),
            "model metadata imposes an unexpected domain or encoding")
    counter_variables = n * sum(min(i, degree + 1) for i in range(1, n))
    reach_variables = 0 if partial else 3 * n * (n - 1)
    require(metadata.get("counter_variables") == counter_variables
            and metadata.get("reach_variables") == reach_variables
            and cnf["variables"] == n * (n - 1) + counter_variables + reach_variables,
            "model variable partition differs from the declared encoder")
    if relative.endswith("fixed11") or relative.endswith("fixed12"):
        for u in range(n):
            for v in range(n):
                if u != v:
                    require(cnf["arc_units"].get(arc_id(n, u, v)) == {v == (u + 1) % n},
                            "fixed-cycle control does not fix every arc as declared")
    del cnf["arc_units"]
    kinds = Counter()
    lengths = Counter()
    reason_count = 0
    partial_count = 0
    duplicates = 0
    hashes = set()
    for reason in records(directory / "reasons.jsonl"):
        kind, length, assigned, clause = check_reason(reason, n, bound, truth=truth)
        reason_count += 1
        kinds[kind] += 1
        lengths[str(length)] += 1
        partial_count += assigned < n * (n - 1)
        key = sha256(json.dumps(clause, separators=(",", ":")).encode()).digest()
        duplicates += key in hashes
        hashes.add(key)
    require(reason_count == declared_reasons, "reason log and native counter disagree")
    if not partial:
        require(reason_count == calls == 0, "static arm emitted partial-cycle callbacks")
    graph = graph_check(n, degree, bound, truth) if truth is not None else None
    outcome = "SAT_VERIFIED" if status == 10 else "UNKNOWN" if status == 0 else (
        "EXPECTED_CONTROL_UNSAT" if expected == 20 else "RAW_UNSAT_UNPROVEN")
    return {"directory": relative, "status": status, "outcome": outcome,
            "expected_control_result_verified": expected is not None,
            "target_unsat_exclusion_verified": False,
            "wall_seconds": process_wall, "solve_wall": solve_wall, "load_wall": load_wall,
            "preparation_seconds": preparation_seconds,
            "solve_wall_allowance": seconds, "solve_wall_overshoot": max(0.0, solve_wall - seconds),
            "runtime_measurements": "instrumented, not independently reconstructed",
            "input_cnf": cnf, "command": command, "calls": calls,
            "reason_count": reason_count, "reason_kind": dict(kinds), "reason_length": dict(lengths),
            "reasons_with_assigned_less_than_total": partial_count,
            "duplicate_reason_clauses": duplicates,
            "reason_clauses_universally_verified": True,
            "native_callback_state_independently_replayed": False,
            "model_count": int(model is not None), "graph": graph,
            "record_sha256": digest(directory / "record.json")}


def alarm_handler(_signal: int, _frame: object) -> None:
    raise Incomplete("independent acceptance exceeded its 120-second alarm")


def check_control_binding(root: Path, frozen: dict, inventory: dict, own_hash: str) -> dict:
    binding = read_json(root / "control-acceptance-binding.json")
    require(type(binding) is dict and type(binding.get("path")) is str, "invalid control acceptance binding")
    path = Path(binding["path"])
    require(path.is_absolute() and digest(path) == binding.get("sha256"), "control receipt hash mismatch")
    receipt = read_json(path)
    require(type(receipt) is dict and receipt.get("accepted") is True
            and receipt.get("phase") == "controls" and receipt.get("archive") == str(root),
            "target did not bind an accepted control phase for this archive")
    require(receipt.get("acceptor_sha256") == own_hash and receipt.get("source_bindings") == frozen["sources"],
            "control receipt used different frozen sources")
    require(receipt.get("inventory_sha256") == binding.get("inventory_sha256"),
            "control inventory binding disagrees")
    old_inventory = receipt.get("artifact_sha256")
    require(type(old_inventory) is dict and bool(old_inventory), "control receipt omits artifact hashes")
    require(all(inventory.get(name) == expected for name, expected in old_inventory.items()),
            "a previously accepted control artifact changed")
    return binding


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--phase", choices=("controls", "final"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.archive.resolve()
    output = args.output.resolve()
    own_path = Path(__file__).resolve()
    own_hash = digest(own_path)
    started = time.monotonic()
    receipt = {"accepted": False, "phase": args.phase, "archive": str(root),
               "inventory_sha256": None, "acceptor_sha256": own_hash,
               "acceptor_path": str(own_path), "baseline": BASELINE,
               "classification": "REJECTED", "worker_or_encoder_imported": False}
    try:
        require(not output.exists(), "receipt output already exists")
        require(output != root and root not in output.parents, "receipt must be external to archive")
        signal.signal(signal.SIGALRM, alarm_handler)
        signal.alarm(120)
        inventory_hash, inventory, archive_bytes = check_inventory(root)
        receipt["inventory_sha256"] = inventory_hash
        frozen = check_freeze(root, own_path, own_hash)
        controls_aggregate = read_json(root / "controls.json")
        require(type(controls_aggregate) is dict, "invalid controls aggregate")
        require(controls_aggregate.get("pure_cases") == 13752 and controls_aggregate.get("native_calls") == 4,
                "wrong declared control invocation count")
        require(type(controls_aggregate.get("records")) is dict
                and set(controls_aggregate["records"]) == set(NATIVE_CONTROLS), "wrong native control set")
        controls_wall = finite_nonnegative(controls_aggregate.get("wall_seconds"), "invalid control phase time")
        if controls_wall > 120:
            raise Incomplete("control phase exceeded its 120-second allowance")
        if args.phase == "controls":
            require(not (root / "targets.json").exists(), "target receipt exists before control acceptance")
        receipt["pure_controls"] = check_pure(root, frozen["binary"])
        receipt["control_phase_wall_seconds"] = controls_wall
        native_controls = {}
        for name, (n, degree, bound, expected) in NATIVE_CONTROLS.items():
            require(controls_aggregate["records"][name] == read_json(root / "controls" / name / "record.json"),
                    "aggregate and individual control records disagree")
            native_controls[name] = check_native(root, "controls/" + name, n, degree, bound, True,
                                                  expected, frozen["binary"])
        receipt["native_controls"] = native_controls
        targets = {}
        if args.phase == "final":
            binding = check_control_binding(root, frozen, inventory, own_hash)
            if not (root / "targets.json").is_file():
                raise Incomplete("target sequence has no completed aggregate receipt")
            target_aggregate = read_json(root / "targets.json")
            require(type(target_aggregate) is dict and type(target_aggregate.get("records")) is dict,
                    "invalid targets aggregate")
            target_names = set(target_aggregate["records"])
            require(target_names in ({"partial"}, {"partial", "static"}), "unexpected target invocation set")
            require(type(target_aggregate.get("native_calls")) is int
                    and target_aggregate["native_calls"] == len(target_names), "wrong target invocation count")
            require(target_aggregate.get("control_receipt") == binding["path"], "wrong target control receipt")
            preparation = finite_nonnegative(target_aggregate.get("preparation_seconds"), "invalid target preparation time")
            if preparation > 60:
                raise Incomplete("target preparation exceeded its 60-second allowance")
            finite_nonnegative(target_aggregate.get("wall_seconds"), "invalid target phase time")
            observed_names = {path.name for path in (root / "targets").iterdir()
                              if path.is_dir() and ((path / "record.json").exists() or (path / "process.json").exists())}
            require(observed_names == target_names, "unaccounted native target invocation")
            for name in ("partial", "static"):
                if name in target_names:
                    require(target_aggregate["records"][name] == read_json(root / "targets" / name / "record.json"),
                            "aggregate and individual target records disagree")
                    targets[name] = check_native(root, "targets/" + name, 77, 7, 11, name == "partial",
                                                 None, frozen["binary"])
            require(("static" in targets) == (targets["partial"]["status"] == 0),
                    "target sequence did not stop after a decisive first result")
            receipt["target_preparation_seconds"] = preparation
            receipt["control_acceptance_binding"] = binding
            receipt["targets"] = targets
        receipt["model_count"] = sum(item["model_count"] for item in native_controls.values()) + sum(
            item["model_count"] for item in targets.values())
        receipt["target_counterexamples_verified"] = [name for name, item in targets.items()
                                                        if item["status"] == 10]
        receipt["target_unsat_exclusion_verified"] = False
        receipt["source_bindings"] = frozen["sources"]
        receipt["archive_files"] = len(inventory)
        receipt["archive_bytes"] = archive_bytes
        receipt["artifact_sha256"] = inventory
        current_hash, current_inventory, current_bytes = check_inventory(root)
        require((current_hash, current_inventory, current_bytes) == (inventory_hash, inventory, archive_bytes),
                "archive changed during independent acceptance")
        require(check_freeze(root, own_path, own_hash) == frozen, "freeze changed during acceptance")
        require(digest(own_path) == own_hash, "acceptor source changed during acceptance")
        receipt["accepted"] = True
        receipt["classification"] = "ACCEPTED"
    except Incomplete as error:
        receipt["classification"] = "INCOMPLETE"
        receipt["reason"] = str(error)
    except Exception as error:
        receipt["classification"] = "REJECTED"
        receipt["reason"] = type(error).__name__ + ": " + str(error)
    finally:
        signal.alarm(0)
    receipt["acceptance_wall_seconds"] = time.monotonic() - started
    if receipt["inventory_sha256"] is None and (root / "inventory.json").is_file():
        receipt["inventory_sha256"] = digest(root / "inventory.json")
    if output.exists() or output == root or root in output.parents:
        print(json.dumps(receipt, sort_keys=True), file=sys.stderr)
        return 2
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x") as stream:
        json.dump(receipt, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({key: receipt[key] for key in ("accepted", "phase", "classification", "archive")}))
    return 0 if receipt["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
