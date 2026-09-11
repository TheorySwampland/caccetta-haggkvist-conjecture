"""Global row-ownership search for a frozen outneighborhood incidence system."""

from __future__ import annotations

import argparse
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from sat_search import sha256, write_dimacs
from sat_anchor import compress_file
from verify import verify_graph_data


class OwnershipEncoding:
    """A perfect matching assigns each abstract neighborhood to one vertex."""

    def __init__(self, rows, bound=3, fixed_assignment=None):
        self.rows = [tuple(row) for row in rows]
        self.n = len(rows)
        if self.n < 2 or bound not in (3, 5, 9, 11):
            raise ValueError("require at least two rows and bound in 3,5,9,11")
        if any(not row or len(set(row)) != len(row) or
               any(type(v) is not int or not 0 <= v < self.n for v in row)
               for row in self.rows):
            raise ValueError("rows must be nonempty subsets of the column labels")
        self.bound = bound
        self.fixed_assignment = fixed_assignment
        if fixed_assignment is not None and sorted(fixed_assignment) != list(range(self.n)):
            raise ValueError("fixed assignment must be a permutation")
        self.variables = 0
        self.owner = {(u, i): self.fresh() for u in range(self.n)
                      for i, row in enumerate(self.rows) if u not in row}
        self.edges = {(u, v): self.fresh() for u in range(self.n)
                      for v in range(self.n) if u != v}
        self.reach = {1: self.edges}
        maximum = 2 if bound == 3 else 4 if bound == 5 else 8
        length = 2
        while length <= maximum:
            self.reach[length] = {pair: self.fresh() for pair in self.edges}
            length *= 2

    def fresh(self):
        self.variables += 1
        return self.variables

    @staticmethod
    def exactly_one(bits):
        yield tuple(bits)
        for a, b in combinations(bits, 2):
            yield (-a, -b)

    def clauses(self):
        for u in range(self.n):
            yield from self.exactly_one([x for (v, _), x in self.owner.items() if v == u])
        for i in range(self.n):
            yield from self.exactly_one([x for (_, j), x in self.owner.items() if j == i])
        if self.fixed_assignment is not None:
            for u, i in enumerate(self.fixed_assignment):
                yield (self.owner[u, i],) if (u, i) in self.owner else ()
        # Each edge is equivalent to the disjunction of its possible owners.
        for (u, i), x in self.owner.items():
            for v in self.rows[i]:
                yield (-x, self.edges[u, v])
        for (u, v), edge in self.edges.items():
            yield (-edge, *(x for (tail, i), x in self.owner.items()
                            if tail == u and v in self.rows[i]))
        for u in range(self.n):
            for v in range(u + 1, self.n):
                yield (-self.edges[u, v], -self.edges[v, u])
        # Forward implications for paths of at most 2,4,8 edges. Diagonal
        # states are unnecessary: a shortest forbidden cycle is simple.
        for length, current in self.reach.items():
            if length == 1:
                continue
            previous = self.reach[length // 2]
            for (u, v), z in current.items():
                yield (-previous[u, v], z)
                for w in range(self.n):
                    if w != u and w != v:
                        yield (-previous[u, w], -previous[w, v], z)
        if self.bound == 11:
            for u, v in self.edges:
                for w in range(self.n):
                    if w != u and w != v:
                        yield (-self.reach[8][u, v], -self.reach[2][v, w], -self.edges[w, u])
        else:
            for u, v in self.edges:
                yield (-self.reach[self.bound - 1][u, v], -self.edges[v, u])

    def metadata(self):
        return {"n": self.n, "forbidden_cycle_bound": self.bound,
                "variables": self.variables, "owner_variables": len(self.owner),
                "edge_variables": len(self.edges),
                "reach_variables": sum(len(x) for k, x in self.reach.items() if k > 1),
                "fixed_assignment": self.fixed_assignment,
                "scope": "all_bijective_loopless_row_assignments_of_fixed_incidence_system"}

    def decode(self, output):
        values = {}
        for line in output.splitlines():
            if line.startswith("v "):
                for literal in map(int, line[2:].split()):
                    if literal:
                        key, value = abs(literal), literal > 0
                        if key in values and values[key] != value:
                            raise ValueError("inconsistent model")
                        values[key] = value
        if any(x not in values for x in (*self.owner.values(), *self.edges.values())):
            raise ValueError("incomplete model")
        assignment = []
        for u in range(self.n):
            selected = [i for (v, i), x in self.owner.items() if v == u and values[x]]
            if len(selected) != 1:
                raise ValueError("owner matching is not functional")
            assignment.append(selected[0])
        if sorted(assignment) != list(range(self.n)):
            raise ValueError("owner matching is not bijective")
        if self.fixed_assignment is not None and assignment != self.fixed_assignment:
            raise ValueError("model differs from fixed ownership control")
        graph = [list(self.rows[i]) for i in assignment]
        for (u, v), x in self.edges.items():
            if values[x] != (v in graph[u]):
                raise ValueError("model adjacency differs from its selected row")
        verified = verify_graph_data({"n": self.n, "r": min(map(len, graph)), "adjacency": graph})
        if not verified["algorithms_agree"] or verified["bfs_girth"] <= self.bound:
            raise ValueError("independent girth verification rejected model")
        return assignment, graph, verified


def run(rows, bound, seconds, output, *, input_binding, fixed_assignment=None):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    solver = shutil.which("cadical")
    checker = Path("/Users/Reiko/.local/bin/drat-trim")
    if solver is None or output.suffix != ".json" or seconds <= 0:
        raise ValueError("require CaDiCaL, JSON output and positive time limit")
    enc = OwnershipEncoding(rows, bound, fixed_assignment)
    result = {"status": "unknown", "encoding": enc.metadata(), "input_binding": input_binding,
              "incidence_rows": rows, "solver": solver,
              "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "solver_limit_seconds": seconds, "unsat_independently_checked": False,
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("ownership_search.py", "sat_search.py", "sat_anchor.py", "verify.py")}}
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="ch77-ownership-") as temporary:
        cnf, proof = Path(temporary) / "input.cnf", Path(temporary) / "proof.drat"
        result["clauses"] = write_dimacs(cnf, enc, [])
        result["cnf_sha256"] = sha256(cnf)
        print(json.dumps({"phase": "solver_started", "bound": bound,
                          "variables": enc.variables, "clauses": result["clauses"]}), flush=True)
        solve_started = time.monotonic()
        try:
            solved = subprocess.run([solver, "-q", "-t", str(seconds), str(cnf), str(proof)],
                                    text=True, capture_output=True, timeout=seconds + 2)
        except subprocess.TimeoutExpired:
            result["stop_reason"] = "external_wall_time_limit"
        else:
            result["solver_returncode"] = solved.returncode
            if solved.returncode == 10 and "s SATISFIABLE" in solved.stdout:
                assignment, graph, checked = enc.decode(solved.stdout)
                result.update(status="sat_independently_verified", row_assignment=assignment,
                              adjacency=graph, independent_verification=checked)
            elif solved.returncode == 20 and "s UNSATISFIABLE" in solved.stdout:
                result["status"] = "solver_reported_unsat"
                result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
                check_started = time.monotonic()
                try:
                    checked = subprocess.run([str(checker), str(cnf), str(proof), "-t", "30"],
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
                raise RuntimeError(f"unexpected solver return code {solved.returncode}")
        result.setdefault("solver_seconds", round(time.monotonic() - solve_started, 6))
    result["elapsed_seconds"] = round(time.monotonic() - started, 6)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "solver_seconds", "elapsed_seconds")}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON with incidence_rows")
    parser.add_argument("--bound", type=int, choices=(3, 5, 9, 11), default=3)
    parser.add_argument("--seconds", type=int, default=15)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.seconds <= 0:
        parser.error("seconds must be positive")
    path = Path(args.input)
    data = json.loads(path.read_text())
    run(data["incidence_rows"], args.bound, args.seconds, args.output,
        input_binding={"file": path.name, "sha256": sha256(path)})


if __name__ == "__main__":
    main()
