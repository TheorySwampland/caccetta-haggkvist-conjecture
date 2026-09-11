"""Bounded exact SAT search; only independently verified witnesses are solutions.

The power11 encoding covers every labeled graph unless fixed_rows or anchor is
supplied; anchor preserves every isomorphism class.
The cuts encoding starts with degrees and digons, then excludes witnessed cycles.
Only Python's standard library and external CaDiCaL are required.
"""

from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass, field
import hashlib
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time


Literal = int | bool


def neg(literal: Literal) -> Literal:
    return not literal if isinstance(literal, bool) else -literal


def simplify(clause: tuple[Literal, ...]) -> tuple[int, ...] | None:
    if any(x is True for x in clause):
        return None
    return tuple(x for x in clause if x is not False)


@dataclass
class Encoding:
    n: int
    degree: int
    bound: int
    method: str = "power11"
    fixed_rows: dict[int, list[int]] = field(default_factory=dict)
    anchor: bool = False

    def __post_init__(self):
        if self.n < 2 or not 0 <= self.degree < self.n or self.bound < 2:
            raise ValueError("require n>=2, 0<=degree<n, bound>=2")
        if self.method not in {"power11", "layered", "cuts"}:
            raise ValueError("unknown encoding")
        if self.method == "power11" and self.bound != 11:
            raise ValueError("power11 requires bound=11")
        if self.anchor and self.fixed_rows:
            raise ValueError("anchor symmetry must not be combined with fixed rows")
        for u, row in self.fixed_rows.items():
            if not 0 <= u < self.n or len(row) != len(set(row)):
                raise ValueError("invalid fixed row")
            if any(not 0 <= v < self.n or v == u for v in row):
                raise ValueError("invalid fixed arc")
        self.edges = {(u, v): u * (self.n - 1) + v + 1 - (v > u)
                      for u in range(self.n) for v in range(self.n) if u != v}
        self.variables = self.n * (self.n - 1)
        self.counter = []
        self.degree_units = []
        for u in range(self.n):
            previous: dict[int, Literal] = {0: True}
            for i, v in enumerate((v for v in range(self.n) if v != u), 1):
                current: dict[int, Literal] = {0: True}
                for j in range(1, min(i, self.degree + 1) + 1):
                    z = self.fresh()
                    a, b = previous.get(j, False), previous.get(j - 1, False)
                    self.counter.append((z, a, b, self.edges[u, v]))
                    current[j] = z
                previous = current
            self.degree_units.extend([previous[self.degree], neg(previous.get(self.degree + 1, False))])
        self.reach = {1: self.edges}
        if self.method == "power11":
            levels = [2, 4, 8]
        elif self.method == "layered":
            levels = range(2, self.bound)
        else:
            levels = []
        for length in levels:
            self.reach[length] = {pair: self.fresh() for pair in self.edges}

    def fresh(self):
        self.variables += 1
        return self.variables

    def clauses(self):
        for u in range(self.n):
            for v in range(u + 1, self.n):
                yield (-self.edges[u, v], -self.edges[v, u])
        # z <=> a OR (b AND x), where a/b are preceding threshold bits.
        for z, a, b, x in self.counter:
            for raw in ((neg(a), z), (neg(b), -x, z), (a, b, -z), (a, x, -z)):
                clause = simplify(raw)
                if clause is not None:
                    yield clause
        for literal in self.degree_units:
            clause = simplify((literal,))
            if clause is not None:
                yield clause
        fixed = self.fixed_rows or ({0: list(range(1, self.degree + 1))} if self.anchor else {})
        for u, row in sorted(fixed.items()):
            targets = set(row)
            for v in range(self.n):
                if u != v:
                    x = self.edges[u, v]
                    yield (x if v in targets else -x,)
        for length, current in self.reach.items():
            if length == 1:
                continue
            previous = self.reach[length // 2 if self.method == "power11" else length - 1]
            right = previous if self.method == "power11" else self.edges
            for (u, v), z in current.items():
                yield (-previous[u, v], z)
                for w in range(self.n):
                    if w != u and w != v:
                        yield (-previous[u, w], -right[w, v], z)
        if self.method == "power11":
            for u, v in self.edges:
                for w in range(self.n):
                    if w != u and w != v:
                        yield (-self.reach[8][u, v], -self.reach[2][v, w], -self.edges[w, u])
        elif self.method == "layered":
            for u, v in self.edges:
                yield (-self.reach[self.bound - 1][u, v], -self.edges[v, u])

    def metadata(self):
        return {"n": self.n, "degree": self.degree, "forbidden_cycle_bound": self.bound,
                "method": self.method, "variables": self.variables,
                "edge_variables": len(self.edges), "counter_variables": len(self.counter),
                "reach_variables": sum(len(v) for k, v in self.reach.items() if k != 1),
                "fixed_rows": sorted(self.fixed_rows), "anchor_first_row": self.anchor}


def write_dimacs(path: Path, encoding: Encoding, cuts: list[tuple[int, ...]]):
    # Reserve a fixed-width header and stream the clauses, avoiding a large list.
    count = 0
    with path.open("w", encoding="ascii") as stream:
        stream.write(" " * 79 + "\n")
        for clause in encoding.clauses():
            stream.write(" ".join(map(str, clause)) + " 0\n")
            count += 1
        for clause in cuts:
            stream.write(" ".join(map(str, clause)) + " 0\n")
            count += 1
        stream.seek(0)
        stream.write(f"p cnf {encoding.variables} {count}".ljust(79) + "\n")
    return count


def short_cycles(adjacency: list[list[int]], bound: int):
    """Return at most n distinct shortest witnessed cycles, one BFS per root."""
    cycles = set()
    for root in range(len(adjacency)):
        previous = {root: None}
        distance = {root: 0}
        queue = deque([root])
        cycle = None
        while queue and cycle is None:
            u = queue.popleft()
            if distance[u] + 1 > bound:
                continue
            for v in adjacency[u]:
                if v == root:
                    chain = [u]
                    while chain[-1] != root:
                        chain.append(previous[chain[-1]])
                    chain.reverse()
                    pivot = chain.index(min(chain))
                    cycle = tuple(chain[pivot:] + chain[:pivot])
                    break
                if v not in previous:
                    previous[v] = u
                    distance[v] = distance[u] + 1
                    queue.append(v)
        if cycle is not None:
            cycles.add(cycle)
    return sorted(cycles)


def validate_graph(adjacency: list[list[int]], n: int, degree: int, bound: int):
    if len(adjacency) != n:
        raise ValueError("incorrect row count")
    for u, row in enumerate(adjacency):
        if len(row) != degree or len(set(row)) != degree:
            raise ValueError("incorrect outdegree or duplicate neighbor")
        if any(type(v) is not int or not 0 <= v < n or v == u for v in row):
            raise ValueError("invalid neighbor")
    return short_cycles(adjacency, bound)


def parse_model(output: str, encoding: Encoding):
    values = {}
    for line in output.splitlines():
        if line.startswith("v "):
            for literal in map(int, line[2:].split()):
                if literal:
                    if abs(literal) in values and values[abs(literal)] != (literal > 0):
                        raise ValueError("inconsistent SAT model")
                    values[abs(literal)] = literal > 0
    if any(x not in values for x in encoding.edges.values()):
        raise ValueError("incomplete edge assignment")
    adjacency = [[v for v in range(encoding.n) if v != u and values[encoding.edges[u, v]]]
                 for u in range(encoding.n)]
    return adjacency


def sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            digest.update(block)
    return digest.hexdigest()


def deleted_circulant_fixed_rows(n: int, degree: int, free_rows: int):
    if not degree <= free_rows <= n:
        raise ValueError("free_rows must lie between degree and n")
    return {u: [(u + 1 + step) % (n + 1) - 1 for step in range(1, degree + 1)
                if (u + 1 + step) % (n + 1) != 0]
            for u in range(n - free_rows)}


def search(args):
    if args.mode == "repair":
        fixed = deleted_circulant_fixed_rows(args.n, args.degree, args.free_rows)
    elif args.mode == "fixed-circulant":
        fixed = {u: [(u + step) % args.n for step in range(1, args.degree + 1)] for u in range(args.n)}
    else:
        fixed = {}
    encoding = Encoding(args.n, args.degree, args.bound, args.method, fixed,
                        anchor=args.anchor and args.mode == "unrestricted")
    solver = shutil.which(args.solver)
    if solver is None:
        raise ValueError("CaDiCaL executable not found")
    started = time.monotonic()
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json to keep report and proof artifacts separate")
    output.parent.mkdir(parents=True, exist_ok=True)
    result = {"encoding": encoding.metadata(), "scope": args.mode,
              "free_rows": args.free_rows if args.mode == "repair" else None,
              "solver": solver,
              "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"seconds": args.seconds, "rounds": args.rounds, "conflicts_per_round": args.conflicts,
                        "proof_seconds": args.proof_seconds if args.check_proof else None},
              "status": "unknown", "round": [], "unsat_independently_checked": False}
    cuts = []
    seen = set()
    with tempfile.TemporaryDirectory(prefix="ch77-sat-") as temp:
        cnf = Path(temp) / "instance.cnf"
        proof = Path(temp) / "proof.drat"
        for iteration in range(args.rounds):
            if time.monotonic() - started >= args.seconds:
                result["stop_reason"] = "wall_time_budget"
                break
            count = write_dimacs(cnf, encoding, cuts)
            remaining = args.seconds - (time.monotonic() - started)
            if remaining <= 0:
                result["stop_reason"] = "wall_time_budget_after_encoding"
                break
            command = [solver, "-q", "--no-binary", "-t", str(max(1, int(remaining))),
                       "-c", str(args.conflicts), str(cnf)]
            if args.check_proof:
                command.append(str(proof))
            run_started = time.monotonic()
            try:
                completed = subprocess.run(command, text=True, capture_output=True, timeout=remaining + 2)
            except subprocess.TimeoutExpired:
                result["stop_reason"] = "external_wall_time_limit"
                break
            item = {"index": iteration, "clauses": count, "cuts_before": len(cuts),
                    "solver_seconds": round(time.monotonic() - run_started, 6), "returncode": completed.returncode}
            result["round"].append(item)
            if completed.returncode == 20 and "s UNSATISFIABLE" in completed.stdout:
                result["status"] = "solver_reported_unsat"
                result["cnf_sha256"] = sha256(cnf)
                result["cycle_cuts"] = [list(cut) for cut in cuts]
                if args.check_proof:
                    checker = shutil.which(args.checker)
                    if checker is None:
                        result["proof_check"] = "checker_unavailable"
                    else:
                        # Many fixed-row cases are already unit-refutable. Try
                        # the two-byte certificate before retaining a large log
                        # of preprocessing deletions; accept it only if checked.
                        minimal = Path(temp) / "empty.drat"
                        minimal.write_text("0\n")
                        check_started = time.monotonic()
                        for candidate in (minimal, proof):
                            check_remaining = args.proof_seconds - (time.monotonic() - check_started)
                            if check_remaining <= 0:
                                result["proof_check"] = "checker_time_limit"
                                break
                            try:
                                check = subprocess.run([checker, str(cnf), str(candidate)], text=True,
                                                       capture_output=True, timeout=check_remaining)
                                checked = check.returncode == 0 and "s VERIFIED" in check.stdout
                                result["unsat_independently_checked"] = checked
                                result["proof_check"] = {"checker": checker, "returncode": check.returncode,
                                                         "stdout_tail": check.stdout[-3000:], "stderr_tail": check.stderr[-1000:]}
                                if checked:
                                    result["status"] = "unsat_proof_checked"
                                    proof = candidate
                                    break
                            except subprocess.TimeoutExpired:
                                result["proof_check"] = "checker_time_limit"
                                break
                    proof_target = output.with_suffix(".drat")
                    shutil.copyfile(proof, proof_target)
                    result["proof_file"] = proof_target.name
                    result["proof_sha256"] = sha256(proof_target)
                    cnf_target = output.with_suffix(".cnf.gz")
                    with cnf.open("rb") as source, cnf_target.open("wb") as target:
                        with gzip.GzipFile(filename="", mode="wb", fileobj=target, mtime=0) as compressed:
                            shutil.copyfileobj(source, compressed)
                    result["cnf_file"] = cnf_target.name
                break
            if completed.returncode == 10 and "s SATISFIABLE" in completed.stdout:
                adjacency = parse_model(completed.stdout, encoding)
                cycles = validate_graph(adjacency, args.n, args.degree, args.bound)
                item["cycles_found"] = len(cycles)
                item["shortest_cycle"] = min(map(len, cycles), default=None)
                if not cycles:
                    result["status"] = "sat_bfs_verified"
                    result["adjacency"] = adjacency
                    break
                if args.method != "cuts":
                    raise RuntimeError("full girth encoding accepted a forbidden cycle")
                for cycle in cycles:
                    if cycle not in seen:
                        seen.add(cycle)
                        cuts.append(tuple(-encoding.edges[u, cycle[(i + 1) % len(cycle)]]
                                          for i, u in enumerate(cycle)))
                result["last_relaxation_adjacency"] = adjacency
                result["last_relaxation_shortest_cycle"] = item["shortest_cycle"]
                continue
            if completed.returncode not in (0, 124):
                raise RuntimeError(f"solver failed ({completed.returncode}): {completed.stderr[-1000:]}")
            result["stop_reason"] = "solver_limit"
            break
        else:
            result["stop_reason"] = "round_limit"
    result["elapsed_seconds"] = round(time.monotonic() - started, 6)
    result["cycle_cut_count"] = len(cuts)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in {"round", "adjacency", "last_relaxation_adjacency", "cycle_cuts", "proof_check"}}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=77)
    parser.add_argument("--degree", type=int, default=7)
    parser.add_argument("--bound", type=int, default=11)
    parser.add_argument("--method", choices=["power11", "layered", "cuts"], default="power11")
    parser.add_argument("--mode", choices=["unrestricted", "repair", "fixed-circulant"], default="unrestricted")
    parser.add_argument("--free-rows", type=int, default=14)
    parser.add_argument("--anchor", action="store_true")
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--rounds", type=int, default=20)
    parser.add_argument("--conflicts", type=int, default=10000)
    parser.add_argument("--solver", default="cadical")
    parser.add_argument("--check-proof", action="store_true")
    parser.add_argument("--checker", default="drat-trim")
    parser.add_argument("--proof-seconds", type=float, default=30)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.seconds <= 0 or args.rounds <= 0 or args.conflicts < 0 or args.proof_seconds <= 0:
        parser.error("limits must be positive (conflicts may be zero)")
    search(args)


if __name__ == "__main__":
    main()
