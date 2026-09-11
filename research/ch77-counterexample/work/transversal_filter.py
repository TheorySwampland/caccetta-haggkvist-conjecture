"""Exact small-transversal filter for a frozen neighborhood set system."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from sat_search import neg, sha256, simplify, write_dimacs
from sat_anchor import compress_file


class TransversalEncoding:
    def __init__(self, rows, maximum, allowed=None):
        self.rows = [list(row) for row in rows]
        self.n = len(rows)
        if self.n < 1 or not 0 <= maximum < self.n:
            raise ValueError("require 0<=maximum<number of rows")
        if any(not row or len(set(row)) != len(row) or
               any(type(v) is not int or not 0 <= v < self.n for v in row)
               for row in rows):
            raise ValueError("invalid square incidence system")
        self.maximum = maximum
        self.allowed = sorted(range(self.n) if allowed is None else allowed)
        if len(set(self.allowed)) != len(self.allowed) or any(not 0 <= v < self.n for v in self.allowed):
            raise ValueError("invalid allowed column set")
        self.selected = {v: v + 1 for v in range(self.n)}
        self.variables = self.n
        self.counter = []
        previous = {0: True}
        for i, x in enumerate(self.selected.values(), 1):
            current = {0: True}
            for j in range(1, min(i, maximum + 1) + 1):
                self.variables += 1
                z = self.variables
                self.counter.append((z, previous.get(j, False), previous.get(j - 1, False), x))
                current[j] = z
            previous = current
        self.last = previous[maximum + 1]

    def clauses(self):
        for row in self.rows:
            yield tuple(self.selected[v] for v in row)
        for v, x in self.selected.items():
            if v not in self.allowed:
                yield (-x,)
        for z, a, b, x in self.counter:
            for raw in ((neg(a), z), (neg(b), -x, z), (a, b, -z), (a, x, -z)):
                clause = simplify(raw)
                if clause is not None:
                    yield clause
        yield (-self.last,)

    def metadata(self):
        return {"n": self.n, "maximum_transversal_size": self.maximum,
                "allowed_columns": self.allowed, "variables": self.variables,
                "scope": "existence_of_a_transversal_in_the_allowed_columns"}


def run(rows, maximum, seconds, output, *, input_binding, allowed=None):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    enc = TransversalEncoding(rows, maximum, allowed)
    solver = shutil.which("cadical")
    if not solver or output.suffix != ".json" or seconds <= 0:
        raise ValueError("require CaDiCaL, JSON output and positive time limit")
    result = {"status": "unknown", "encoding": enc.metadata(), "incidence_rows": rows,
              "input_binding": input_binding, "solver": solver,
              "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "solver_limit_seconds": seconds, "unsat_independently_checked": False,
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("transversal_filter.py", "sat_search.py", "sat_anchor.py")}}
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="ch77-transversal-") as temporary:
        cnf, proof = Path(temporary) / "input.cnf", Path(temporary) / "proof.drat"
        result["clauses"] = write_dimacs(cnf, enc, [])
        result["cnf_sha256"] = sha256(cnf)
        solve_started = time.monotonic()
        try:
            solved = subprocess.run([solver, "-q", "-t", str(seconds), str(cnf), str(proof)],
                                    text=True, capture_output=True, timeout=seconds + 2)
        except subprocess.TimeoutExpired:
            result["stop_reason"] = "external_wall_time_limit"
        else:
            result["solver_returncode"] = solved.returncode
            if solved.returncode == 10 and "s SATISFIABLE" in solved.stdout:
                positive = {x for line in solved.stdout.splitlines() if line.startswith("v ")
                            for x in map(int, line[2:].split()) if x > 0}
                witness = [v for v, x in enc.selected.items() if x in positive]
                if len(witness) > maximum or not set(witness) <= set(enc.allowed) or \
                        any(not set(row).intersection(witness) for row in rows):
                    raise ValueError("invalid transversal witness")
                result.update(status="sat_transversal_verified", transversal=witness,
                              every_row_hit=True)
            elif solved.returncode == 20 and "s UNSATISFIABLE" in solved.stdout:
                result["status"] = "solver_reported_unsat"
                result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
                check_started = time.monotonic()
                try:
                    checked = subprocess.run(["/Users/Reiko/.local/bin/drat-trim", str(cnf), str(proof), "-t", "30"],
                                             text=True, capture_output=True, timeout=32)
                except subprocess.TimeoutExpired:
                    result["proof_check"] = {"status": "checker_time_limit"}
                else:
                    result["proof_check"] = {"returncode": checked.returncode,
                                             "stdout_tail": checked.stdout[-2000:],
                                             "stderr_tail": checked.stderr[-1000:]}
                    if checked.returncode == 0 and "s VERIFIED" in checked.stdout:
                        result.update(status="unsat_proof_checked", unsat_independently_checked=True)
                result["checker_seconds"] = round(time.monotonic() - check_started, 6)
                for source, kind, suffix in ((cnf, "cnf", ".cnf.gz"), (proof, "proof", ".drat.gz")):
                    target = output.with_suffix(suffix)
                    compress_file(source, target)
                    result[kind + "_file"] = target.name
                    result[kind + "_sha256"] = sha256(source)
                    result[kind + "_archive_sha256"] = sha256(target)
            elif solved.returncode == 0:
                result["stop_reason"] = "solver_limit"
            else:
                raise RuntimeError(f"unexpected solver status {solved.returncode}")
        result.setdefault("solver_seconds", round(time.monotonic() - solve_started, 6))
    result["elapsed_seconds"] = round(time.monotonic() - started, 6)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "solver_seconds", "elapsed_seconds")}), flush=True)
    return result
