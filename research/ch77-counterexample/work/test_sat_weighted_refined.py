"""Check refinement coverage by exact small-graph relabeling and controls."""

from itertools import combinations, product
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from sat_search import write_dimacs
from sat_weighted_refined import (RefinedWeightedEncoding, normalize_weighted_control,
                                  simple_cycles_of_length, strongly_connected)
from test_sat_search import unit_consistent
from test_sat_weighted import fixed_assignment
from verify import bfs_shortest_cycle
from verify_weighted import verify_weighted_data


class RefinedWeightedTest(unittest.TestCase):
    def test_all_small_strong_weighted_graphs_survive_normalization(self):
        pairs = list(combinations(range(4), 2))
        checked = 0
        for state in product(range(3), repeat=len(pairs)):
            graph = [[] for _ in range(4)]
            for (u, v), orientation in zip(pairs, state):
                if orientation == 1:
                    graph[u].append(v)
                elif orientation == 2:
                    graph[v].append(u)
            if not strongly_connected(graph):
                continue
            k = len(bfs_shortest_cycle(graph)) - 1
            for weights in product((1, 2), repeat=4):
                if any(sum(weights[v] for v in row) < 2 for row in graph):
                    continue
                normalized, reordered, original = normalize_weighted_control(graph, weights, k)
                self.assertEqual(sorted(original), list(range(4)))
                self.assertEqual(sum(reordered[:k]), max(sum(weights[v] for v in c)
                                                       for c in simple_cycles_of_length(graph, k)))
                encoding = RefinedWeightedEncoding(4, 2, 8, k,
                    fixed_rows=dict(enumerate(normalized)), fixed_weights=reordered, normalized_fixed_control=True)
                self.assertIsNotNone(encoding.sc_reason)
                self.assertTrue(unit_consistent(list(encoding.clauses()),
                                               fixed_assignment(encoding, normalized, reordered)))
                checked += 1
        self.assertGreater(checked, 0)

    def test_no_unconditional_strong_connectivity(self):
        graph = [[(u + 1) % 12] if u < 12 else list(range(12)) for u in range(17)]
        encoding = RefinedWeightedEncoding(17, 1, 17, 12)
        self.assertIsNone(encoding.sc_reason)
        self.assertIsNone(encoding.maximum_outdegree)
        self.assertTrue(unit_consistent(list(encoding.clauses()), fixed_assignment(encoding, graph, [1] * 17)))
        self.assertIsNone(RefinedWeightedEncoding(18, 7, 77, 12).sc_reason)
        self.assertEqual(RefinedWeightedEncoding(17, 7, 77, 12).maximum_outdegree, 6)

    def test_overlapping_bypasses_are_separate(self):
        graph = [[1, 3, 4], [2], [0], [2], [2]]
        weights = [2] * 5
        encoding = RefinedWeightedEncoding(5, 2, 10, 3, fixed_rows=dict(enumerate(graph)),
                                           fixed_weights=weights, normalized_fixed_control=True)
        self.assertGreater(weights[3] + weights[4], weights[1])
        self.assertTrue(unit_consistent(list(encoding.clauses()), fixed_assignment(encoding, graph, weights)))

    def test_fixed_control_normalization_is_explicit(self):
        with self.assertRaises(ValueError):
            RefinedWeightedEncoding(3, 2, 6, 3, fixed_rows={0: [1], 1: [2], 2: [0]})

    def test_decoder_checks_rotation(self):
        graph, weights = [[1], [2], [0, 3], [0, 1]], [1, 2, 2, 1]
        encoding = RefinedWeightedEncoding(4, 2, 6, 3)
        values = fixed_assignment(encoding, graph, weights)
        text = "s SATISFIABLE\nv " + " ".join(str(x if value else -x) for x, value in values.items()) + " 0\n"
        with self.assertRaises(ValueError):
            encoding.decode(text)

    @unittest.skipUnless(shutil.which("cadical"), "CaDiCaL unavailable")
    def test_solver_nonuniform_positive_control(self):
        graph, weights, _ = normalize_weighted_control([[1, 3], [2], [0], [1, 2]], [2, 1, 2, 1], 3)
        encoding = RefinedWeightedEncoding(4, 2, 6, 3, fixed_rows=dict(enumerate(graph)),
                                           fixed_weights=weights, normalized_fixed_control=True)
        with tempfile.TemporaryDirectory(prefix="ch77-refined-test-") as temporary:
            path = Path(temporary) / "input.cnf"
            write_dimacs(path, encoding, [])
            completed = subprocess.run([shutil.which("cadical"), "-q", "-t", "5", str(path)],
                                       text=True, capture_output=True, timeout=7)
            self.assertEqual(completed.returncode, 10, completed.stderr)
            actual, actual_weights = encoding.decode(completed.stdout)
            self.assertEqual(actual, [sorted(row) for row in graph])
            self.assertEqual(actual_weights, weights)
            verified = verify_weighted_data({"n": 4, "adjacency": actual, "weights": actual_weights,
                                             "r": 2, "target_n": 6, "girth": 3}, pad=True)
            self.assertTrue(verified["satisfies_declared_model"])
            self.assertFalse(verified["is_counterexample"])


if __name__ == "__main__":
    unittest.main()
