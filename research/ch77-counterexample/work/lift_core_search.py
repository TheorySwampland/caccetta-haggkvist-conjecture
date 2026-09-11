"""Exact bounded search of the five-sheet core, using full lifted walks."""

from __future__ import annotations

import argparse
from itertools import combinations
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from sat_anchor import compress_file
from sat_search import neg, sha256, simplify, write_dimacs
from verify import verify_graph_data


Q = ((1, 4), (2, 4), (0, 4), (0, 1, 2), (3,))
TREE = ((0, 4), (1, 4), (2, 4), (4, 3))


def lift_graph(base, sheets, permutations):
    return [sorted(v * sheets + permutations[u, v][i] for v in base[u])
            for u in range(len(base)) for i in range(sheets)]


class LiftEncoding:
    """All arc bijections, tree gauge, and every forbidden lifted walk length."""

    def __init__(self, sheets=5, bound=13, *, base=Q, tree=TREE, fixed_permutations=None):
        if type(sheets) is not int or sheets < 1 or type(bound) is not int or bound < 2:
            raise ValueError("positive integer sheets and forbidden bound at least two required")
        self.base = tuple(tuple(row) for row in base)
        m = len(self.base)
        if m < 2 or any(not row or len(row) != len(set(row)) or
                        any(type(v) is not int or not 0 <= v < m or v == u for v in row)
                        for u, row in enumerate(self.base)):
            raise ValueError("base must be a simple loopless digraph without empty outgoing rows")
        self.base_arcs = tuple((u, v) for u, row in enumerate(self.base) for v in row)
        self.tree = tuple(tuple(arc) for arc in tree)
        components = list(range(m))
        if len(self.tree) != m - 1:
            raise ValueError("gauge arcs must be a spanning tree")
        for arc in self.tree:
            if arc not in self.base_arcs:
                raise ValueError("gauge arc is absent from the base")
            u, v = arc
            if components[u] == components[v]:
                raise ValueError("gauge arcs contain an undirected cycle")
            old, new = components[v], components[u]
            components = [new if value == old else value for value in components]
        self.sheets, self.bound, self.n = sheets, bound, m * sheets
        self.free_arcs = tuple(arc for arc in self.base_arcs if arc not in self.tree)
        self.fixed_permutations = fixed_permutations
        if fixed_permutations is not None and (
                set(fixed_permutations) != set(self.free_arcs) or any(
                    len(p) != sheets or any(type(x) is not int for x in p) or
                    sorted(p) != list(range(sheets)) for p in fixed_permutations.values())):
            raise ValueError("fixed control must specify a bijection for every free arc")
        self.variables = 0
        self.choices = {(u, v, i, j): self.fresh() for u, v in self.free_arcs
                        for i in range(sheets) for j in range(sheets)}
        self.edges = {}
        for u, v in self.base_arcs:
            for i in range(sheets):
                if (u, v) in self.tree:
                    self.edges[u * sheets + i, v * sheets + i] = True
                else:
                    for j in range(sheets):
                        self.edges[u * sheets + i, v * sheets + j] = self.choices[u, v, i, j]
        self.reach = {(root, k, v): self.fresh() for root in range(self.n)
                      for k in range(2, bound) for v in range(self.n) if root != v}

    def fresh(self):
        self.variables += 1
        return self.variables

    def state(self, root, k, v):
        if root == v:
            return False
        if k == 1:
            return self.edges.get((root, v), False)
        if k == self.bound:
            return True
        return self.reach[root, k, v]

    def permutation_clauses(self):
        for u, v in self.free_arcs:
            for rows in (True, False):
                for i in range(self.sheets):
                    bits = [self.choices[u, v, i, j] if rows else self.choices[u, v, j, i]
                            for j in range(self.sheets)]
                    yield tuple(bits)
                    for x, y in combinations(bits, 2):
                        yield (-x, -y)
        if self.fixed_permutations is not None:
            for u, v in self.free_arcs:
                for i, j in enumerate(self.fixed_permutations[u, v]):
                    yield (self.choices[u, v, i, j],)

    def clauses(self):
        yield from self.permutation_clauses()
        for root in range(self.n):
            for k in range(1, self.bound):
                for (u, v), edge in self.edges.items():
                    previous = self.state(root, k, u)
                    current = self.state(root, k + 1, v)
                    if previous is False or current is True:
                        continue
                    clause = simplify((neg(previous), neg(edge), current))
                    if clause is not None:
                        yield clause

    def metadata(self):
        return {"base_adjacency": self.base, "sheets": self.sheets, "n": self.n,
                "tree_identity_arcs": self.tree, "free_base_arcs": self.free_arcs,
                "permutation_domain": "all_bijections_of_sheet_labels",
                "method": "exact_lifted_walk_layers_all_roots",
                "forbidden_cycle_bound": self.bound, "variables": self.variables,
                "permutation_variables": len(self.choices), "reach_variables": len(self.reach),
                "all_roots": True, "all_forbidden_lengths": True,
                "additional_mathematical_reductions": [],
                "fixed_permutations": None if self.fixed_permutations is None else
                    [{"arc": [u, v], "images": list(self.fixed_permutations[u, v])} for u, v in self.free_arcs]}

    def decode(self, output):
        values = {}
        for line in output.splitlines():
            if line.startswith("v "):
                for literal in map(int, line[2:].split()):
                    if literal:
                        if abs(literal) in values and values[abs(literal)] != (literal > 0):
                            raise ValueError("inconsistent SAT model")
                        values[abs(literal)] = literal > 0
        if any(x not in values for x in self.choices.values()):
            raise ValueError("incomplete permutation assignment")
        permutations = {arc: list(range(self.sheets)) for arc in self.tree}
        for u, v in self.free_arcs:
            images = []
            for i in range(self.sheets):
                selected = [j for j in range(self.sheets) if values[self.choices[u, v, i, j]]]
                if len(selected) != 1:
                    raise ValueError("permutation row does not have exactly one image")
                images.append(selected[0])
            if sorted(images) != list(range(self.sheets)):
                raise ValueError("arc assignment is not bijective")
            if self.fixed_permutations is not None and images != list(self.fixed_permutations[u, v]):
                raise ValueError("model violates the fixed control")
            permutations[u, v] = images
        graph = lift_graph(self.base, self.sheets, permutations)
        if any(len(row) != len(self.base[u // self.sheets]) for u, row in enumerate(graph)):
            raise ValueError("lift has an incorrect outgoing row")
        verified = verify_graph_data({"n": self.n, "r": min(map(len, self.base)), "adjacency": graph})
        if (verified.get("algorithms_agree") is not True or
                verified.get("positive_degree_cycle_exists") is not True or
                type(verified.get("bfs_girth")) is not int or verified["bfs_girth"] <= self.bound):
            raise ValueError("independent graph verification rejected the lift")
        return permutations, graph, verified


def run(args):
    output = Path(args.output)
    if output.suffix != ".json":
        raise ValueError("output must end in .json")
    solver, checker = shutil.which(args.solver), shutil.which(args.checker)
    if solver is None:
        raise ValueError("CaDiCaL unavailable")
    started = time.monotonic()
    if args.control == "cycle15":
        encoding = LiftEncoding(5, 13, base=((1,), (2,), (0,)), tree=((0, 1), (1, 2)),
                                fixed_permutations={(2, 0): (1, 2, 3, 4, 0)})
    else:
        encoding = LiftEncoding()
    result = {"status": "unknown", "scope": "fixed_positive_control" if args.control else
              "every_five_sheet_permutation_lift_of_Q_up_to_spanning_tree_gauge",
              "role": "positive_control" if args.control else "necessary_core_screen_not_a_counterexample_target",
              "control": args.control,
              "encoding": encoding.metadata(), "unsat_independently_checked": False,
              "source_sha256": {name: sha256(Path(__file__).with_name(name)) for name in
                                ("lift_core_search.py", "sat_search.py", "sat_anchor.py", "verify.py",
                                 "direction_composition.md")},
              "solver": solver, "solver_version": subprocess.check_output([solver, "--version"], text=True).strip(),
              "limit": {"solver_wall_seconds": args.seconds, "proof_wall_seconds": args.proof_seconds}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ch-lift-core-") as temporary:
        cnf, proof = Path(temporary) / "input.cnf", Path(temporary) / "proof.drat"
        result["clauses"] = write_dimacs(cnf, encoding, [])
        result["cnf_sha256"] = sha256(cnf)
        result["encoding_seconds"] = round(time.monotonic() - started, 6)
        print(json.dumps({"phase": "solver_started", "n": encoding.n, "variables": encoding.variables,
                          "clauses": result["clauses"], "solver_wall_seconds": args.seconds}), flush=True)
        solve_started = time.monotonic()
        try:
            completed = subprocess.run([solver, "-q", "-t", str(math.ceil(args.seconds)), str(cnf), str(proof)],
                                       text=True, capture_output=True, timeout=args.seconds + 2)
        except subprocess.TimeoutExpired:
            result["stop_reason"] = "external_wall_time_limit"
            result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
        else:
            result["solver_seconds"] = round(time.monotonic() - solve_started, 6)
            result["solver_returncode"] = completed.returncode
            if completed.returncode == 10 and "s SATISFIABLE" in completed.stdout:
                permutations, graph, verified = encoding.decode(completed.stdout)
                result.update({"status": "sat_independently_verified", "adjacency": graph,
                               "independent_verification": verified,
                               "arc_permutations": [{"arc": [u, v], "images": permutations[u, v]}
                                                    for u, v in encoding.base_arcs]})
            elif completed.returncode == 20 and "s UNSATISFIABLE" in completed.stdout:
                result["status"] = "solver_reported_unsat"
                check_started = time.monotonic()
                if checker:
                    try:
                        checked = subprocess.run([checker, str(cnf), str(proof), "-t", str(math.ceil(args.proof_seconds))],
                                                 text=True, capture_output=True, timeout=args.proof_seconds + 2)
                        result["proof_check"] = {"checker": checker, "returncode": checked.returncode,
                                                 "stdout_tail": checked.stdout[-3000:], "stderr_tail": checked.stderr[-1000:]}
                        if checked.returncode == 0 and "s VERIFIED" in checked.stdout:
                            result["status"] = "unsat_proof_checked"
                            result["unsat_independently_checked"] = True
                    except subprocess.TimeoutExpired:
                        result["proof_check"] = "checker_time_limit"
                else:
                    result["proof_check"] = "checker_unavailable"
                result["checker_seconds"] = round(time.monotonic() - check_started, 6)
                for source, kind, suffix in ((cnf, "cnf", ".cnf.gz"), (proof, "proof", ".drat.gz")):
                    target = output.with_suffix(suffix)
                    compress_file(source, target)
                    result[kind + "_file"] = target.name
                    result[kind + "_sha256"] = sha256(source)
                    result[kind + "_archive_sha256"] = sha256(target)
            elif completed.returncode == 0:
                result["stop_reason"] = "solver_limit"
            else:
                raise RuntimeError(f"solver failed ({completed.returncode}): {completed.stderr[-1000:]}")
    result["elapsed_seconds"] = round(time.monotonic() - started, 6)
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in
                      {"adjacency", "independent_verification", "proof_check", "encoding"}}, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", choices=("cycle15",))
    parser.add_argument("--seconds", type=float, default=30)
    parser.add_argument("--proof-seconds", type=float, default=120)
    parser.add_argument("--solver", default="cadical")
    parser.add_argument("--checker", default="/Users/Reiko/.local/bin/drat-trim")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not 0 < args.seconds <= 30 or args.proof_seconds <= 0:
        parser.error("solver limit must be in (0,30] and proof limit must be positive")
    run(args)


if __name__ == "__main__":
    main()
