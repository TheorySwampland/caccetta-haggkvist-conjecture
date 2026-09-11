"""Exhaustive and boundary checks of the anchored SAT encoding."""

from itertools import combinations, product
from pathlib import Path
import random
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from sat_anchor import AnchorEncoding, anchored_circulant, check_witness
from sat_search import parse_model, validate_graph, write_dimacs
from test_sat_search import has_cycle_by_permutation, unit_consistent
from verify import bfs_shortest_cycle


def anchored_graph(n, k, pairs, state):
    graph = [[(u + 1) % k] if u < k else [] for u in range(n)]
    for (u, v), orientation in zip(pairs, state):
        if orientation == 1:
            graph[u].append(v)
        elif orientation == 2:
            graph[v].append(u)
    return graph


def structural_formula(encoding):
    orientation = [(-encoding.edges[u, v], -encoding.edges[v, u])
                   for u, v in combinations(range(encoding.n), 2)]
    return orientation + list(encoding.structural_clauses())


def fixed_consistent(encoding, clauses, graph):
    assignment = {x: v in graph[u] for (u, v), x in encoding.edges.items()}
    return unit_consistent(clauses, assignment)


class AnchorEncodingTest(unittest.TestCase):
    def test_all_oriented_four_cycle_with_two_external_vertices(self):
        n, k = 6, 4
        pairs = [(u, v) for u, v in combinations(range(n), 2) if u >= k or v >= k]
        encoding = AnchorEncoding(n, 1, k)
        structural = structural_formula(encoding)
        full = list(encoding.clauses())
        accepted = 0
        for state in product(range(3), repeat=len(pairs)):
            graph = anchored_graph(n, k, pairs, state)
            expected = not has_cycle_by_permutation(graph, k - 1)
            self.assertEqual(fixed_consistent(encoding, structural, graph), expected, graph)
            regular_expected = expected and all(len(row) == 1 for row in graph)
            self.assertEqual(fixed_consistent(encoding, full, graph), regular_expected, graph)
            accepted += expected
        self.assertEqual(3 ** len(pairs), 19683)
        self.assertGreater(accepted, 0)
        self.assertLess(accepted, 19683)

    def test_single_external_vertex_for_generic_cycle_lengths(self):
        for k in range(3, 7):
            n = k + 1
            encoding = AnchorEncoding(n, 1, k)
            clauses = structural_formula(encoding)
            pairs = [(u, k) for u in range(k)]
            for state in product(range(3), repeat=k):
                graph = anchored_graph(n, k, pairs, state)
                self.assertEqual(fixed_consistent(encoding, clauses, graph),
                                 not has_cycle_by_permutation(graph, k - 1), (k, graph))

    def test_excursion_horizon_every_cycle_offset(self):
        k = 12
        for length in range(11):
            n = k + length + 1
            encoding = AnchorEncoding(n, 1, k)
            clauses = structural_formula(encoding)
            for advance in range(k):
                graph = [[(u + 1) % k] if u < k else [] for u in range(n)]
                graph[0].append(k)
                for u in range(k, n - 1):
                    graph[u].append(u + 1)
                graph[n - 1].append(advance)
                expected = length + 2 + (-advance) % k >= k
                self.assertEqual(fixed_consistent(encoding, clauses, graph), expected,
                                 (length, advance))

    def test_external_cycles_are_separately_forbidden(self):
        for k in (4, 5, 12):
            for length in range(2, k + 1):
                n = k + length
                encoding = AnchorEncoding(n, 1, k)
                graph = [[(u + 1) % k] if u < k else [k + (u - k + 1) % length]
                         for u in range(n)]
                self.assertEqual(fixed_consistent(encoding, structural_formula(encoding), graph), length >= k)

    def test_multi_excursion_random_graphs(self):
        generator = random.Random(7712)
        n, k = 10, 6
        pairs = [(u, v) for u, v in combinations(range(n), 2) if u >= k or v >= k]
        encoding = AnchorEncoding(n, 1, k)
        clauses = structural_formula(encoding)
        outcomes = set()
        for _ in range(400):
            state = [generator.choice((0, 0, 0, 0, 0, 0, 1, 2)) for _ in pairs]
            graph = anchored_graph(n, k, pairs, state)
            witness = bfs_shortest_cycle(graph)
            expected = len(witness) - 1 >= k
            outcomes.add(expected)
            self.assertEqual(fixed_consistent(encoding, clauses, graph), expected)
        self.assertEqual(outcomes, {False, True})

    def test_cycle_chords_are_not_allowed(self):
        encoding = AnchorEncoding(5, 1, 4)
        graph = [[1, 2], [2], [3], [0], []]
        self.assertFalse(fixed_consistent(encoding, structural_formula(encoding), graph))

    def test_independent_verification_fails_closed(self):
        graph, _ = anchored_circulant(5, 1, 5)
        encoding = AnchorEncoding(5, 1, 5)
        with patch("sat_anchor.verify_graph_data", return_value={"algorithms_agree": False}):
            with self.assertRaises(RuntimeError):
                check_witness(graph, encoding)

    @unittest.skipUnless(shutil.which("cadical"), "CaDiCaL unavailable")
    def test_solver_positive_controls(self):
        for n, degree, k in ((5, 1, 5), (12, 1, 12), (23, 2, 12)):
            graph, old_order = anchored_circulant(n, degree, k)
            self.assertEqual(sorted(old_order), list(range(n)))
            encoding = AnchorEncoding(n, degree, k, dict(enumerate(graph)))
            with tempfile.TemporaryDirectory(prefix="ch77-anchor-test-") as temporary:
                path = Path(temporary) / "input.cnf"
                write_dimacs(path, encoding, [])
                completed = subprocess.run([shutil.which("cadical"), "-q", "-t", "5", str(path)],
                                           text=True, capture_output=True, timeout=7)
                self.assertEqual(completed.returncode, 10, completed.stderr)
                actual = parse_model(completed.stdout, encoding)
                self.assertEqual(actual, graph)
                self.assertEqual(validate_graph(actual, n, degree, k - 1), [])


if __name__ == "__main__":
    unittest.main()
