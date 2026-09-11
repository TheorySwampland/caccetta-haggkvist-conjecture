"""Exact girth encoding with a fixed chordless cycle and external excursions.

At n=77, degree=7, cycle_length=12, coverage of every possible counterexample
uses Shen's girth upper bound. The generic formula is exact for the class
containing the specified cycle, without a theorem about existence of that cycle.
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from sat_search import Encoding, parse_model, sha256, validate_graph, write_dimacs
from verify import bfs_shortest_cycle, verify_graph_data


class AnchorEncoding(Encoding):
    def __init__(self, n, degree, cycle_length=12, fixed_rows=None):
        if not 3 <= cycle_length <= n:
            raise ValueError("require 3 <= cycle_length <= n")
        super().__init__(n, degree, cycle_length - 1, "cuts", fixed_rows or {})
        self.cycle_length = cycle_length
        self.cycle = range(cycle_length)
        self.outside = range(cycle_length, n)
        self.outside_method = "power11" if cycle_length == 12 else "layered"
        self.outside_reach = {1: {(u, v): self.edges[u, v]
                                  for u in self.outside for v in self.outside if u != v}}
        lengths = (2, 4, 8) if self.outside_method == "power11" else range(2, cycle_length - 1)
        for length in lengths:
            self.outside_reach[length] = {pair: self.fresh() for pair in self.outside_reach[1]}
        # P_t[j,y]: cycle vertex j -> X, followed by at most t X-only arcs.
        self.prefix = {0: {(j, y): self.edges[j, y] for j in self.cycle for y in self.outside}}
        for length in range(1, cycle_length - 2):
            self.prefix[length] = {pair: self.fresh() for pair in self.prefix[0]}

    def structural_clauses(self):
        k = self.cycle_length
        for u in self.cycle:
            for v in self.cycle:
                if u != v:
                    x = self.edges[u, v]
                    yield (x if v == (u + 1) % k else -x,)
        # These local attachment clauses are redundant consequences of the
        # excursion system, but expose the short return restriction directly.
        for j in self.cycle:
            for y in self.outside:
                for i in self.cycle:
                    if (i - j) % k not in (1, 2):
                        yield (-self.edges[j, y], -self.edges[y, i])
        for length, current in self.outside_reach.items():
            if length == 1:
                continue
            previous_length = length // 2 if self.outside_method == "power11" else length - 1
            previous = self.outside_reach[previous_length]
            right = previous if self.outside_method == "power11" else self.outside_reach[1]
            for (u, v), z in current.items():
                yield (-previous[u, v], z)
                for w in self.outside:
                    if w != u and w != v:
                        yield (-previous[u, w], -right[w, v], z)
        if self.outside_method == "power11":
            for u, v in self.outside_reach[1]:
                for w in self.outside:
                    if w != u and w != v:
                        yield (-self.outside_reach[8][u, v],
                               -self.outside_reach[2][v, w], -self.edges[w, u])
        else:
            for u, v in self.outside_reach[1]:
                yield (-self.outside_reach[k - 2][u, v], -self.edges[v, u])
        for length in range(1, k - 2):
            current, previous = self.prefix[length], self.prefix[length - 1]
            for (j, y), z in current.items():
                yield (-previous[j, y], z)
                for x in self.outside:
                    if x != y:
                        yield (-previous[j, x], -self.edges[x, y], z)
        for j in self.cycle:
            for y in self.outside:
                yield (-self.prefix[k - 3][j, y], -self.edges[y, j])
                for advance in range(3, k):
                    i = (j + advance) % k
                    yield (-self.prefix[advance - 3][j, y], -self.edges[y, i])

    def clauses(self):
        yield from super().clauses()
        yield from self.structural_clauses()

    def metadata(self):
        data = super().metadata()
        data.update({"method": "cycle_anchor", "cycle_length": self.cycle_length,
                     "cycle_vertex": list(self.cycle), "outside_vertex_count": len(self.outside),
                     "outside_method": self.outside_method,
                     "outside_reach_variables": sum(len(v) for t, v in self.outside_reach.items() if t != 1),
                     "prefix_variables": sum(len(v) for t, v in self.prefix.items() if t != 0),
                     "reach_variables": sum(len(v) for t, v in self.outside_reach.items() if t != 1)
                     + sum(len(v) for t, v in self.prefix.items() if t != 0)})
        return data


def anchored_circulant(n, degree, cycle_length):
    graph = [[(u + step) % n for step in range(1, degree + 1)] for u in range(n)]
    witness = bfs_shortest_cycle(graph)
    if witness is None or len(witness) - 1 != cycle_length:
        raise ValueError("circulant's shortest cycle does not have requested length")
    old_order = witness[:-1] + [v for v in range(n) if v not in witness]
    new_label = {old: new for new, old in enumerate(old_order)}
    relabeled = [sorted(new_label[v] for v in graph[old]) for old in old_order]
    return relabeled, old_order


def compress_file(source, target):
    with source.open("rb") as raw, target.open("wb") as stream:
        with gzip.GzipFile(filename="", fileobj=stream, mode="wb", mtime=0) as compressed:
            shutil.copyfileobj(raw, compressed)


def check_witness(adjacency, encoding):
    n, degree, k = encoding.n, encoding.degree, encoding.cycle_length
    if validate_graph(adjacency, n, degree, k - 1):
        raise RuntimeError("anchored encoding accepted a short cycle")
    for u in range(k):
        if {v for v in adjacency[u] if v < k} != {(u + 1) % k}:
            raise RuntimeError("SAT model does not contain the prescribed chordless cycle")
    is_ch77 = (n, degree, k) == (77, 7, 12)
    verified = verify_graph_data({"n": n, "r": degree, "adjacency": adjacency}, ch77=is_ch77)
    if (verified.get("algorithms_agree") is not True
            or verified.get("positive_degree_cycle_exists") is not True
            or type(verified.get("bfs_girth")) is not int
            or verified["bfs_girth"] < k
            or (is_ch77 and verified.get("is_ch77_counterexample") is not True)):
        raise RuntimeError("independent verifier did not confirm the anchored target")
    return verified


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver = shutil.which(args.solver)
    if solver is None:
        raise ValueError("CaDiCaL executable unavailable")
    fixed = {}
    old_order = None
    if args.fixed_circulant:
        graph, old_order = anchored_circulant(args.n, args.degree, args.cycle_length)
        fixed = dict(enumerate(graph))
    start = time.monotonic()
    encoding = AnchorEncoding(args.n, args.degree, args.cycle_length, fixed)
    result = {"status": "unknown", "encoding": encoding.metadata(),
              "scope": "fixed_circulant" if fixed else "all_graphs_with_specified_shortest_cycle",
              "ch77_full_coverage_dependency": "Shen girth upper bound <=12" if
              (args.n, args.degree, args.cycle_length) == (77, 7, 12) and not fixed else None,
              "script_sha256": sha256(Path(__file__)),
              "base_encoder_sha256": sha256(Path(__file__).with_name("sat_search.py")),
              "solver": solver,
              "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "conflicts": args.conflicts,
                        "proof_seconds": args.proof_seconds if args.check_proof else None},
              "unsat_independently_checked": False}
    if old_order is not None:
        result["new_to_original_label"] = old_order
    with tempfile.TemporaryDirectory(prefix="ch77-anchor-") as temporary:
        cnf = Path(temporary) / "input.cnf"
        proof = Path(temporary) / "proof.drat"
        result["clauses"] = write_dimacs(cnf, encoding, [])
        result["cnf_sha256"] = sha256(cnf)
        result["encoding_seconds"] = round(time.monotonic() - start, 6)
        command = [solver, "-q", "-t", str(math.ceil(args.seconds))]
        if args.conflicts is not None:
            command.extend(["-c", str(args.conflicts)])
        command.append(str(cnf))
        if args.check_proof:
            command.append(str(proof))
        print(json.dumps({"phase": "solver_started", "encoding": encoding.metadata(),
                          "clauses": result["clauses"], "solver_wall_seconds": args.seconds}), flush=True)
        solve_start = time.monotonic()
        try:
            completed = subprocess.run(command, text=True, capture_output=True, timeout=args.seconds + 2)
        except subprocess.TimeoutExpired:
            result["stop_reason"] = "external_wall_time_limit"
        else:
            result["solver_returncode"] = completed.returncode
            if completed.returncode == 10 and "s SATISFIABLE" in completed.stdout:
                adjacency = parse_model(completed.stdout, encoding)
                result["adjacency"] = adjacency
                result["independent_verification"] = check_witness(adjacency, encoding)
                result["status"] = "sat_independently_verified"
            elif completed.returncode == 20 and "s UNSATISFIABLE" in completed.stdout:
                result["status"] = "solver_reported_unsat"
                if args.check_proof:
                    checker = shutil.which(args.checker)
                    if checker:
                        try:
                            checked = subprocess.run([checker, str(cnf), str(proof)], text=True,
                                                     capture_output=True, timeout=args.proof_seconds)
                            result["proof_check"] = {"checker": checker, "returncode": checked.returncode,
                                                     "stdout_tail": checked.stdout[-3000:],
                                                     "stderr_tail": checked.stderr[-1000:]}
                            if checked.returncode == 0 and "s VERIFIED" in checked.stdout:
                                result["unsat_independently_checked"] = True
                                result["status"] = "unsat_proof_checked"
                        except subprocess.TimeoutExpired:
                            result["proof_check"] = "checker_time_limit"
                    else:
                        result["proof_check"] = "checker_unavailable"
                    output.parent.mkdir(parents=True, exist_ok=True)
                    for source, kind, suffix in ((cnf, "cnf", ".cnf.gz"), (proof, "proof", ".drat.gz")):
                        target = output.with_suffix(suffix)
                        compress_file(source, target)
                        result[kind + "_file"] = target.name
                        result[kind + "_sha256"] = sha256(source)
            elif completed.returncode == 0:
                result["stop_reason"] = "solver_limit"
            else:
                raise RuntimeError(f"solver failed ({completed.returncode}): {completed.stderr[-1000:]}")
        result["solver_and_check_seconds"] = round(time.monotonic() - solve_start, 6)
    result["elapsed_seconds"] = round(time.monotonic() - start, 6)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in
                      {"adjacency", "independent_verification", "new_to_original_label", "proof_check"}}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=77)
    parser.add_argument("--degree", type=int, default=7)
    parser.add_argument("--cycle-length", type=int, default=12)
    parser.add_argument("--seconds", type=float, default=90)
    parser.add_argument("--conflicts", type=int)
    parser.add_argument("--fixed-circulant", action="store_true")
    parser.add_argument("--solver", default="cadical")
    parser.add_argument("--check-proof", action="store_true")
    parser.add_argument("--checker", default="drat-trim")
    parser.add_argument("--proof-seconds", type=float, default=30)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.degree < 1 or args.seconds <= 0 or args.proof_seconds <= 0 or (args.conflicts is not None and args.conflicts < 0):
        parser.error("degree and time limits must be positive; conflict limit must be nonnegative")
    run(args)


if __name__ == "__main__":
    main()
