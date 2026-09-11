"""Semantic checks against explicit small weighted graphs and constructions."""

from itertools import product
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from sat_search import write_dimacs
from sat_weighted import WeightedEncoding, topological_relabel
from test_sat_search import has_cycle_by_permutation, unit_consistent
from verify_weighted import verify_weighted_data


def fixed_assignment(encoding, adjacency, weights):
    values = {x: v in adjacency[u] for (u, v), x in encoding.edges.items()}
    values.update({x: weights[v] >= t for (v, t), x in encoding.weights.items()})
    return values


def single_outside_graph(k, state):
    graph = [[(u + 1) % k] if u < k else [] for u in range(k + 1)]
    for u, orientation in enumerate(state):
        if orientation == 1:
            graph[u].append(k)
        elif orientation == 2:
            graph[k].append(u)
    return graph


class WeightedEncodingTest(unittest.TestCase):
    def test_exhaustive_small_weighted_graphs(self):
        outcomes = set()
        checked = 0
        for k, budgets in ((3, (5, 6, 7)), (4, (7, 8, 9))):
            n, demand = k + 1, 2
            formulas = {}
            for budget in budgets:
                encoding = WeightedEncoding(n, demand, budget, k, topological=False)
                formulas[budget] = encoding, list(encoding.clauses())
            for state in product(range(3), repeat=k):
                graph = single_outside_graph(k, state)
                girth_ok = not has_cycle_by_permutation(graph, k - 1)
                for weights in product((1, 2), repeat=n):
                    demand_ok = all(sum(weights[v] for v in row) >= demand for row in graph)
                    for budget, (encoding, clauses) in formulas.items():
                        expected = girth_ok and demand_ok and sum(weights) <= budget
                        actual = unit_consistent(clauses, fixed_assignment(encoding, graph, weights))
                        self.assertEqual(actual, expected, (k, graph, weights, budget))
                        outcomes.add(expected)
                        checked += 1
        self.assertEqual(checked, 9072)
        self.assertEqual(outcomes, {False, True})

    def test_weighted_degree_is_not_unweighted_degree(self):
        graph = [[1, 3], [2], [0], [1, 2]]
        weights = [2, 1, 2, 1]
        encoding = WeightedEncoding(4, 2, 6, 3)
        self.assertEqual({len(row) for row in graph}, {1, 2})
        self.assertTrue(unit_consistent(list(encoding.clauses()), fixed_assignment(encoding, graph, weights)))
        self.assertFalse(encoding.metadata()["unweighted_degree_constraints"])

    def test_demand_one_and_impossible_positive_total(self):
        graph = [[1], [2], [0]]
        for budget in (2, 3, 4):
            encoding = WeightedEncoding(3, 1, budget, 3)
            self.assertEqual(unit_consistent(list(encoding.clauses()), fixed_assignment(encoding, graph, [1, 1, 1])),
                             budget >= 3)

    def test_topological_symmetry_boundary(self):
        self.assertTrue(WeightedEncoding(23, 1, 23, 12).topological)
        self.assertFalse(WeightedEncoding(24, 1, 24, 12).topological)
        with self.assertRaises(ValueError):
            WeightedEncoding(24, 1, 24, 12, topological=True)
        graph = [[1], [2], [0], [0], [3]]
        ordered, new_to_old = topological_relabel(graph, 3)
        self.assertEqual(new_to_old, [0, 1, 2, 4, 3])
        self.assertTrue(all(u < v for u in range(3, 5) for v in ordered[u] if v >= 3))

    def test_incomplete_model_rejected(self):
        with self.assertRaises(ValueError):
            WeightedEncoding(3, 2, 6, 3).decode("s SATISFIABLE\nv 1 0\n")

    def test_model_must_respect_fixed_control(self):
        graph = [[1, 3], [2], [0], [1, 2]]
        weights = [2, 1, 2, 1]
        encoding = WeightedEncoding(4, 2, 7, 3, fixed_rows=dict(enumerate(graph)), fixed_weights=weights)
        for changed_graph, changed_weights in (([[1, 3], [2], [0], [2]], weights), (graph, [2, 2, 2, 1])):
            values = fixed_assignment(encoding, changed_graph, changed_weights)
            model = "s SATISFIABLE\nv " + " ".join(str(x if value else -x) for x, value in values.items()) + " 0\n"
            with self.assertRaises(ValueError):
                encoding.decode(model)

    @unittest.skipUnless(shutil.which("cadical"), "CaDiCaL unavailable")
    def test_solver_nonuniform_positive_control_and_lifting(self):
        graph = [[1, 3], [2], [0], [1, 2]]
        expected_weights = [2, 1, 2, 1]
        encoding = WeightedEncoding(4, 2, 6, 3, fixed_rows=dict(enumerate(graph)),
                                    fixed_weights=expected_weights)
        with tempfile.TemporaryDirectory(prefix="ch77-weighted-test-") as temporary:
            path = Path(temporary) / "input.cnf"
            write_dimacs(path, encoding, [])
            completed = subprocess.run([shutil.which("cadical"), "-q", "-t", "5", str(path)],
                                       text=True, capture_output=True, timeout=7)
            self.assertEqual(completed.returncode, 10, completed.stderr)
            actual, weights = encoding.decode(completed.stdout)
            self.assertEqual(actual, graph)
            self.assertEqual(weights, expected_weights)
            verified = verify_weighted_data({"n": 4, "adjacency": actual, "weights": weights,
                                             "r": 2, "target_n": 6, "girth": 3}, pad=True)
            self.assertTrue(verified["satisfies_declared_model"])
            self.assertEqual(verified["expanded_n"], 6)
            self.assertTrue(verified["graph_verification"]["outdegree"]["exactly_r"])
            self.assertEqual(verified["graph_verification"]["bfs_girth"], 3)
            self.assertFalse(verified["is_counterexample"])


if __name__ == "__main__":
    unittest.main()
