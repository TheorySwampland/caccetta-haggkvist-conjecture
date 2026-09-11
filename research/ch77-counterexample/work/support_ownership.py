"""Exact ownership injections on a fixed cover's positive support.

Preparation and decoding only: this module never launches a SAT solver.
Zero-weight columns are not graph vertices and receive no ownership constraints.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from itertools import combinations
import json
from math import lcm
from pathlib import Path
import tempfile
import time

from sat_search import sha256, write_dimacs
from verify import verify_graph_data
from verify_weighted import verify_weighted_data, write_verified_graph
from weighted_verify import check_certificate


class SupportOwnershipEncoding:
    def __init__(self, rows, cover, bound=8, fixed_assignment=None):
        if type(bound) is not int or bound < 1:
            raise ValueError("forbidden cycle bound must be a positive integer")
        if any(type(value) not in (str, int, Fraction) for value in cover):
            raise ValueError("cover coordinates must be exact integers or rationals")
        self.cover = tuple(Fraction(value) for value in cover)
        self.column_count = len(self.cover)
        if any(value < 0 for value in self.cover):
            raise ValueError("cover coordinates must be nonnegative")
        self.rows = tuple(tuple(sorted(row)) for row in rows)
        self.row_count = len(self.rows)
        if any(not row or len(row) != len(set(row)) or
               any(type(v) is not int or not 0 <= v < self.column_count for v in row)
               for row in self.rows):
            raise ValueError("rows must be nonempty simple subsets of original columns")
        if any(sum(self.cover[v] for v in row) < 1 for row in self.rows):
            raise ValueError("the supplied vector must cover every original row")
        self.support = tuple(v for v, value in enumerate(self.cover) if value > 0)
        self.n = len(self.support)
        if not 2 <= self.n <= self.row_count:
            raise ValueError("require at least two supported owners and enough original rows")
        label = {v: u for u, v in enumerate(self.support)}
        self.supported_rows = tuple(tuple(label[v] for v in row if v in label) for row in self.rows)
        self.bound = bound
        self.denominator = lcm(*(value.denominator for value in self.cover))
        self.weights = tuple(int(self.cover[v] * self.denominator) for v in self.support)
        self.expanded_n = sum(self.weights)
        self.fixed_assignment = None if fixed_assignment is None else tuple(fixed_assignment)
        if self.fixed_assignment is not None and (
                len(self.fixed_assignment) != self.n
                or any(type(i) is not int or not 0 <= i < self.row_count for i in self.fixed_assignment)
                or len(set(self.fixed_assignment)) != self.n):
            raise ValueError("fixed ownership must be an injection into original rows")
        self.variables = 0
        self.owner = {(u, i): self.fresh() for u in range(self.n)
                      for i, row in enumerate(self.supported_rows) if u not in row}
        self.owner_by_vertex = [[(i, self.owner[u, i]) for i in range(self.row_count)
                                 if (u, i) in self.owner] for u in range(self.n)]
        self.owner_by_row = [[self.owner[u, i] for u in range(self.n) if (u, i) in self.owner]
                             for i in range(self.row_count)]
        self.edges = {(u, v): self.fresh() for u in range(self.n) for v in range(self.n) if u != v}
        self.reach = {1: self.edges}
        for length in range(2, bound):
            self.reach[length] = {pair: self.fresh() for pair in self.edges}

    def fresh(self):
        self.variables += 1
        return self.variables

    def clauses(self):
        for choices in self.owner_by_vertex:
            bits = [x for _, x in choices]
            yield tuple(bits)
            for a, b in combinations(bits, 2):
                yield (-a, -b)
        # Injection only. There is deliberately no "every row has an owner" clause.
        for bits in self.owner_by_row:
            for a, b in combinations(bits, 2):
                yield (-a, -b)
        if self.fixed_assignment is not None:
            for u, i in enumerate(self.fixed_assignment):
                yield (self.owner[u, i],) if (u, i) in self.owner else ()
        for (u, i), x in self.owner.items():
            for v in self.supported_rows[i]:
                yield (-x, self.edges[u, v])
        for (u, v), edge in self.edges.items():
            yield (-edge, *(x for i, x in self.owner_by_vertex[u] if v in self.supported_rows[i]))
        for length in range(2, self.bound):
            previous, current = self.reach[length - 1], self.reach[length]
            for (u, v), z in current.items():
                yield (-previous[u, v], z)
                for w in range(self.n):
                    if w != u and w != v:
                        yield (-previous[u, w], -self.edges[w, v], z)
        if self.bound >= 2:
            for u, v in self.edges:
                yield (-self.reach[self.bound - 1][u, v], -self.edges[v, u])

    def metadata(self):
        return {"original_row_count": self.row_count, "original_column_count": self.column_count,
                "supported_order": self.n, "support_original_labels": list(self.support),
                "forbidden_cycle_bound": self.bound, "variables": self.variables,
                "owner_variables": len(self.owner), "edge_variables": len(self.edges),
                "reach_variables": sum(len(level) for length, level in self.reach.items() if length > 1),
                "row_ownership": "at_most_one_supported_owner_per_original_row",
                "zero_weight_owner_constraints": False, "outside_completion_required": False,
                "fixed_assignment": None if self.fixed_assignment is None else list(self.fixed_assignment),
                "cover_total": str(sum(self.cover)), "cover_denominator": self.denominator,
                "positive_integer_weights": list(self.weights), "expanded_n": self.expanded_n,
                "expanded_minimum_outdegree": self.denominator,
                "expanded_ch_threshold": (self.expanded_n + self.denominator - 1) // self.denominator}

    def decode(self, output):
        values = {}
        for line in output.splitlines():
            if line.startswith("v "):
                for literal in map(int, line[2:].split()):
                    if not literal:
                        continue
                    variable, value = abs(literal), literal > 0
                    if variable in values and values[variable] != value:
                        raise ValueError("contradictory model literals")
                    values[variable] = value
        if any(x not in values for x in (*self.owner.values(), *self.edges.values())):
            raise ValueError("incomplete ownership or adjacency assignment")
        assignment = []
        for choices in self.owner_by_vertex:
            selected = [i for i, x in choices if values[x]]
            if len(selected) != 1:
                raise ValueError("each supported vertex must own exactly one row")
            assignment.append(selected[0])
        if len(set(assignment)) != self.n:
            raise ValueError("supported ownership is not injective")
        if self.fixed_assignment is not None and tuple(assignment) != self.fixed_assignment:
            raise ValueError("model violates fixed ownership control")
        graph = [list(self.supported_rows[i]) for i in assignment]
        if any(u in row for u, row in enumerate(graph)):
            raise ValueError("supported ownership creates a loop")
        if any(values[x] != (v in graph[u]) for (u, v), x in self.edges.items()):
            raise ValueError("decoded adjacency differs from selected supported row")
        if any(sum(self.weights[v] for v in row) < self.denominator for row in graph):
            raise ValueError("decoded graph violates the inherited weighted demand")
        checked = verify_graph_data({"n": self.n, "r": 1, "adjacency": graph})
        if (checked.get("algorithms_agree") is not True
                or checked.get("positive_degree_cycle_exists") is not True
                or type(checked.get("bfs_girth")) is not int
                or checked["bfs_girth"] <= self.bound):
            raise ValueError("independent supported-graph girth verification failed")
        return assignment, graph, checked

    def accept(self, output, *, require_counterexample=True, graph_output=None):
        assignment, graph, base_check = self.decode(output)
        data = {"n": self.n, "adjacency": graph, "weights": list(self.weights),
                "r": self.denominator, "target_n": self.expanded_n, "girth": self.bound + 1}
        verified = verify_weighted_data(data, pad=False)
        if (verified.get("valid_construction") is not True
                or verified.get("meets_required_girth") is not True
                or verified.get("satisfies_declared_model") is not True
                or (require_counterexample and verified.get("is_target_counterexample") is not True)):
            raise ValueError("independent weighted construction verification failed")
        result = {"supported_row_assignment": assignment, "support_original_labels": list(self.support),
                  "weighted_base": data, "base_verification": base_check,
                  "independent_weighted_verification": verified}
        if graph_output is not None:
            written = write_verified_graph(verified, graph_output)
            if require_counterexample and written.get("is_counterexample") is not True:
                raise ValueError("written graph is not independently a counterexample")
            result["written_graph_verification"] = written
        return result


def load_target(path=None):
    path = Path(path) if path is not None else Path(__file__).with_name("direction_constructive_result.json")
    record = json.loads(path.read_text())
    item = record["main_diagnostic"][0]
    certificate = item["fractional_domination"]
    rows = item["set_system"]
    if check_certificate(rows, certificate) != "1105/147":
        raise ValueError("unexpected frozen covering optimum")
    encoding = SupportOwnershipEncoding(rows, certificate["primal"], 8)
    if (encoding.row_count, encoding.column_count, encoding.n, encoding.denominator, encoding.expanded_n) != (48, 48, 29, 441, 3315):
        raise ValueError("unexpected frozen target dimensions")
    binding = {"file": path.name, "sha256": sha256(path), "record": "main_diagnostic[0]",
               "seed": item["seed"], "incidence_sha256": item["incidence_sha256"],
               "fractional_certificate": certificate}
    return encoding, binding


def prepare(output):
    output = Path(output)
    if output.exists():
        raise ValueError("use an unused output path for preparation")
    started = time.monotonic()
    encoding, binding = load_target()
    with tempfile.TemporaryDirectory(prefix="ch77-support-ownership-prepare-") as directory:
        cnf = Path(directory) / "target.cnf"
        count = write_dimacs(cnf, encoding, [])
        digest = sha256(cnf)
    root = Path(__file__).parent
    result = {"status": "prepared_not_solved", "solver_calls": 0, "encoding": encoding.metadata(),
              "input_binding": binding, "clauses": count, "cnf_sha256": digest,
              "scope": "All injective assignments of original rows to positive-support owners; girth only on the supported graph.",
              "source_sha256": {name: sha256(root / name) for name in
                                ("support_ownership.py", "sat_search.py", "verify.py",
                                 "verify_weighted.py", "weighted_verify.py")},
              "elapsed_seconds": round(time.monotonic() - started, 6)}
    output.write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="unused preparation report JSON path")
    args = parser.parse_args()
    print(json.dumps(prepare(args.output), indent=2))
