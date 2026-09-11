"""Exact small-graph semantic checks for simultaneous row repair."""

from itertools import combinations, product
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from regular_repair import RegularRepairEncoding, repair_family
from sat_search import parse_model, write_dimacs
from test_sat_search import has_cycle_by_permutation, unit_consistent


def assignment(encoding, graph):
    return {x: v in graph[u] for (u, v), x in encoding.edges.items()}


class RegularRepairTest(unittest.TestCase):
    def test_all_oriented_four_vertex_graphs(self):
        pairs = list(combinations(range(4), 2))
        cases = [(degree, fixed, required, RegularRepairEncoding(4, degree, 3, fixed,
                  require_nonregular=required)) for degree in (1, 2)
                 for fixed in ({}, {3: [0]}, {0: [1], 1: [2]}) for required in (False, True)]
        formulas = [list(enc.clauses()) for _, _, _, enc in cases]
        checked = accepted = 0
        for state in product(range(3), repeat=len(pairs)):
            graph = [[] for _ in range(4)]
            for (u, v), orientation in zip(pairs, state):
                if orientation == 1:
                    graph[u].append(v)
                elif orientation == 2:
                    graph[v].append(u)
            indegree = [sum(v in row for row in graph) for v in range(4)]
            anchored = all({v for v in graph[u] if v < 3} == {(u + 1) % 3} for u in range(3))
            for (degree, fixed, required, enc), clauses in zip(cases, formulas):
                expected = (anchored and not has_cycle_by_permutation(graph, 2)
                            and all(len(row) == degree for row in graph)
                            and all(set(graph[u]) == set(row) for u, row in fixed.items())
                            and (not required or max(indegree) >= degree + 1))
                self.assertEqual(unit_consistent(clauses, assignment(enc, graph)), expected,
                                 (graph, degree, fixed, required))
                checked += 1
                accepted += expected
        self.assertEqual(checked, 8748)
        self.assertGreater(accepted, 0)

    def test_threshold_boolean_endpoint(self):
        nonregular = [[1], [2], [0], [0]]
        regular = [[1], [2], [0]]
        for graph, expected in ((nonregular, True), (regular, False)):
            enc = RegularRepairEncoding(len(graph), 1, 3, dict(enumerate(graph)))
            self.assertEqual(enc.indegree_counter_count, 0)
            self.assertEqual(unit_consistent(list(enc.clauses()), assignment(enc, graph)), expected)

    def test_original_label_family(self):
        enc, baseline, labels, free = repair_family()
        self.assertEqual(free, list(range(64, 78)))
        self.assertEqual(sorted(labels), list(range(78)))
        self.assertEqual({labels[u] for u in enc.fixed_rows}, set(range(64)))
        for u, row in enumerate(baseline):
            self.assertEqual({labels[v] for v in row}, {(labels[u] + s) % 78 for s in range(1, 8)})
        self.assertTrue(all(labels[(j + 1) % 12] in
                            {(labels[j] + s) % 78 for s in range(1, 8)} for j in range(12)))

    def test_decoder_rejects_fixed_row_and_regular_model(self):
        graph = [[1], [2], [0], [1]]
        enc = RegularRepairEncoding(4, 1, 3, {3: [0]})
        with self.assertRaises(ValueError):
            enc.check(graph)
        enc = RegularRepairEncoding(3, 1, 3)
        with self.assertRaises(ValueError):
            enc.check([[1], [2], [0]])
        with patch("sat_anchor.verify_graph_data", return_value={"algorithms_agree": False}):
            with self.assertRaises(RuntimeError):
                RegularRepairEncoding(4, 1, 3).check([[1], [2], [0], [0]])

    @unittest.skipUnless(shutil.which("cadical"), "CaDiCaL unavailable")
    def test_nonregular_solver_positive_control(self):
        graph = [[1], [2], [0], [0]]
        enc = RegularRepairEncoding(4, 1, 3, {0: [1], 1: [2], 2: [0]})
        with tempfile.TemporaryDirectory(prefix="ch77-repair-test-") as temporary:
            path = Path(temporary) / "input.cnf"
            write_dimacs(path, enc, [])
            completed = subprocess.run([shutil.which("cadical"), "-q", "-t", "5", str(path)],
                                       text=True, capture_output=True, timeout=7)
            self.assertEqual(completed.returncode, 10, completed.stderr)
            actual = parse_model(completed.stdout, enc)
            verified, indegree = enc.check(actual)
            self.assertEqual(verified["bfs_girth"], 3)
            self.assertGreater(max(indegree), 1)
            self.assertEqual(len(actual[3]), len(graph[3]))


if __name__ == "__main__":
    unittest.main()
