"""Exact Boolean realization of fixed positive covers; preparation only."""

from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import time

from verify_weighted import verify_weighted_data


HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Case:
    weights: tuple[int, ...]
    demand: int
    label: str

    def __post_init__(self):
        if len(self.weights) < 2 or any(type(w) is not int or w < 1 for w in self.weights):
            raise ValueError("A case needs at least two positive integer weights")
        if type(self.demand) is not int or self.demand < 1:
            raise ValueError("Demand must be a positive exact integer")

    @property
    def n(self):
        return len(self.weights)

    @property
    def value(self):
        return F(sum(self.weights), self.demand)


class Realization:
    def __init__(self, cases):
        self.cases = tuple(cases)
        if not self.cases:
            raise ValueError("At least one case is required")
        self.n = max(case.n for case in self.cases)
        self.edges = {(u, v): u * (self.n - 1) + v + 1 - (v > u)
                      for u in range(self.n) for v in range(self.n) if u != v}
        self.selectors = tuple(len(self.edges) + j + 1 for j in range(len(self.cases)))
        self.variables = len(self.edges) + len(self.selectors)
        clauses = [self.selectors]
        for u, v in combinations(range(self.n), 2):
            clauses.append((-self.edges[u, v], -self.edges[v, u]))
        for u, v, w in combinations(range(self.n), 3):
            clauses.append((-self.edges[u, v], -self.edges[v, w], -self.edges[w, u]))
            clauses.append((-self.edges[u, w], -self.edges[w, v], -self.edges[v, u]))
        self.common_clauses = len(clauses)
        self.branch_clause_counts = []
        for case, selector in zip(self.cases, self.selectors):
            before = len(clauses)
            for u in range(case.n):
                targets = [v for v in range(case.n) if v != u]
                for mask in range(1 << len(targets)):
                    if sum(case.weights[v] for j, v in enumerate(targets) if mask >> j & 1) == case.demand:
                        continue
                    clauses.append((-selector,) + tuple(-self.edges[u, v] if mask >> j & 1 else self.edges[u, v]
                                                       for j, v in enumerate(targets)))
            self.branch_clause_counts.append(len(clauses) - before)
        self.clauses = tuple(clauses)

    def model(self, graph, selected=(0,)):
        if len(graph) > self.n:
            raise ValueError("Graph too large")
        values = {i: False for i in range(1, self.variables + 1)}
        for u, row in enumerate(graph):
            if len(row) != len(set(row)) or any(type(v) is not int or v == u or not 0 <= v < len(graph) for v in row):
                raise ValueError("Invalid graph row")
            for v in row:
                values[self.edges[u, v]] = True
        for index in selected:
            values[self.selectors[index]] = True
        return values

    def holds(self, values):
        return all(any(values[abs(lit)] == (lit > 0) for lit in clause) for clause in self.clauses)

    def bit_clauses(self):
        return tuple((sum(1 << (lit - 1) for lit in clause if lit > 0),
                      sum(1 << (-lit - 1) for lit in clause if lit < 0)) for clause in self.clauses)

    def dimacs_lines(self):
        yield f"p cnf {self.variables} {len(self.clauses)}\n"
        for clause in self.clauses:
            yield " ".join(map(str, clause)) + " 0\n"

    def metadata(self):
        digest = sha256()
        size = 0
        for line in self.dimacs_lines():
            raw = line.encode("ascii")
            digest.update(raw)
            size += len(raw)
        return {"variables": self.variables, "edge_variables": len(self.edges),
                "selector_variables": len(self.selectors), "clauses": len(self.clauses),
                "common_clauses_including_selector_or": self.common_clauses,
                "branch_clause_counts": self.branch_clause_counts, "dimacs_bytes": size,
                "dimacs_sha256": digest.hexdigest(),
                "branches": [{"label": case.label, "n": case.n, "weights": list(case.weights),
                              "demand": case.demand, "cover_value": str(case.value)} for case in self.cases]}

    def decode(self, values, *, require_improvement=False):
        if set(values) != set(range(1, self.variables + 1)) or any(type(value) is not bool for value in values.values()):
            raise ValueError("The complete Boolean assignment is required")
        selected = [j for j, selector in enumerate(self.selectors) if values[selector]]
        if not selected or not self.holds(values):
            raise ValueError("Model does not satisfy the full disjunction")
        index = selected[0]
        case = self.cases[index]
        graph = [[v for v in range(case.n) if v != u and values[self.edges[u, v]]]
                 for u in range(case.n)]
        if any(sum(case.weights[v] for v in row) != case.demand for row in graph):
            raise ValueError("Decoded internal row has the wrong weighted sum")
        if require_improvement and case.value >= F(10, 3):
            raise ValueError("Decoded cover fails the strict benchmark")
        weighted = {"n": case.n, "adjacency": graph, "weights": list(case.weights),
                    "r": case.demand, "target_n": sum(case.weights), "girth": 4}
        checked = verify_weighted_data(weighted)
        if any(checked.get(key) is not True for key in ("valid_construction", "meets_required_girth", "satisfies_declared_model")):
            raise ValueError("Independent weighted acceptance failed")
        for key in ("base_verification", "expanded_verification", "graph_verification"):
            report = checked[key]
            if any(report.get(flag) is not True for flag in ("valid_graph", "algorithms_agree", "positive_degree_cycle_exists")):
                raise ValueError("Independent graph acceptance failed")
            if type(report.get("bfs_girth")) is not int or report["bfs_girth"] < 4:
                raise ValueError("Independent graph has a short cycle")
        if checked["weighted_outdegrees"] != [case.demand] * case.n:
            raise ValueError("Expansion demand is not exact")
        if case.value <= 3 and checked["is_counterexample"] is not True:
            raise ValueError("Counterexample threshold and independent predicate disagree")
        return {"selected_branch_index": index, "true_branch_indices": selected,
                "label": case.label, "weighted_graph": weighted, "cover_value": str(case.value),
                "cover_optimality_certified": False, "benchmark_improvement": case.value < F(10, 3),
                "independent_verification": checked}


def target_encoding():
    catalogue = json.loads((HERE / "direction_core_search.json").read_text())
    combined = json.loads((HERE / "direction_spectrum_combined.json").read_text())
    for data in (catalogue, combined):
        for name, digest in data["source_sha256"].items():
            assert sha256((HERE / name).read_bytes()).hexdigest() == digest, name
    cases = []
    for index in combined["remaining_spectrum_indices"]:
        spectrum = catalogue["surviving_spectra"][index]
        weights = ((spectrum["primitive_low"],) * spectrum["low_multiplicity"] +
                   (spectrum["primitive_high"],) * spectrum["high_multiplicity"])
        case = Case(weights, spectrum["denominator"], f"frozen_spectrum_{index}")
        assert case.value == F(spectrum["objective"]) < F(10, 3)
        cases.append(case)
    assert len(cases) == 81
    return Realization(cases)


def cycle_free(graph):
    # Independent tiny oracle: enumerate walks, including repeated vertices.
    for root in range(len(graph)):
        endpoints = {root}
        for _ in range(3):
            endpoints = {v for u in endpoints for v in graph[u]}
            if root in endpoints:
                return False
    return True


def semantic_check():
    n = 4
    edges = [(u, v) for u in range(n) for v in range(n) if u != v]
    graphs = []
    for mask in range(1 << len(edges)):
        graph = [[] for _ in range(n)]
        for j, (u, v) in enumerate(edges):
            if mask >> j & 1:
                graph[u].append(v)
        graphs.append((graph, cycle_free(graph)))
    checked = accepted = 0
    for weights in product((1, 2), repeat=n):
        for demand in range(1, 7):
            formula = Realization([Case(weights, demand, "tiny")])
            clauses = formula.bit_clauses()
            selector_bit = 1 << (formula.selectors[0] - 1)
            for mask, (graph, girth_ok) in enumerate(graphs):
                assignment = mask | selector_bit
                actual = all((assignment & positive) or (~assignment & negative) for positive, negative in clauses)
                expected = girth_ok and all(sum(weights[v] for v in row) == demand for row in graph)
                assert bool(actual) == expected
                checked += 1
                accepted += expected
    return {"all_loopless_four_vertex_graphs": len(graphs), "weight_vectors": 16,
            "demands": list(range(1, 7)), "complete_cnf_assignments": checked, "accepted": accepted}


def controls():
    unit = json.loads((HERE / "direction_spectrum_unit.json").read_text())["positive_premise_control"]
    regular = [[(u + s) % 10 for s in (1, 2, 3)] for u in range(10)]
    cases = [Case((1,) * 10, 3, "regular_benchmark"), Case((1,) * 7 + (2,), 2, "nonuniform_eight")]
    formula = Realization(cases)
    accepted = [formula.decode(formula.model(regular, (0,))), formula.decode(formula.model(unit["adjacency"], (1,)))]
    assert [record["cover_value"] for record in accepted] == ["10/3", "9/2"]
    assert all(not record["benchmark_improvement"] for record in accepted)
    c4 = [[1], [2], [3], [0]]
    compatible = Realization([Case((1,) * 4, 1, "unit"), Case((2,) * 4, 2, "double")])
    both = compatible.decode(compatible.model(c4, (0, 1)))
    assert both["true_branch_indices"] == [0, 1] and both["selected_branch_index"] == 0
    assert not compatible.holds(compatible.model(c4, ()))
    padded = Realization([Case((1,) * 4, 1, "small"), Case((1,) * 5, 1, "large")])
    full = c4 + [[]]
    assert padded.holds(padded.model(full, (0,)))
    full[0] = [1, 4]
    assert padded.holds(padded.model(full, (0,)))
    full[0] = [4]
    assert not padded.holds(padded.model(full, (0,)))
    incomplete = compatible.model(c4)
    del incomplete[1]
    try:
        compatible.decode(incomplete)
    except ValueError:
        pass
    else:
        raise AssertionError("Incomplete model accepted")
    return {"fixed_graph_controls": accepted, "control_disjunction": formula.metadata(),
            "multiple_true_selectors_accepted": True, "all_false_selectors_rejected": True,
            "smaller_branch_zero_extension_accepted": True, "irrelevant_outside_arc_accepted": True,
            "outside_arc_cannot_repair_internal_row": True, "incomplete_model_rejected": True}


def preparation():
    started = time.monotonic()
    semantic = semantic_check()
    checked_controls = controls()
    target = target_encoding()
    metadata = target.metadata()
    names = ["direction_realization.py", "direction_realization.md", "direction_spectrum_combined.py",
             "direction_spectrum_combined.json", "direction_core_search.json", "direction_spectrum_unit.json",
             "verify.py", "verify_weighted.py"]
    return {"verified_preparation": True, "target_solver_calls": 0,
            "semantic_check": semantic, "controls": checked_controls, "target_encoding": metadata,
            "schedule": {"target_calls": 1, "solver_seconds_total": 30, "external_seconds": 32,
                         "proof_check_seconds_if_unsat": 120, "restart": False,
                         "requires_root_and_reviewer_acceptance": True},
            "elapsed_seconds": time.monotonic() - started,
            "source_sha256": {name: sha256((HERE / name).read_bytes()).hexdigest() for name in names}}


if __name__ == "__main__":
    result = preparation()
    (HERE / "direction_realization.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"verified_preparation": True, "semantic_check": result["semantic_check"],
                      "target_encoding": {key: value for key, value in result["target_encoding"].items()
                                          if key not in ("branches", "branch_clause_counts")},
                      "elapsed_seconds": result["elapsed_seconds"], "target_solver_calls": 0}, indent=2))
