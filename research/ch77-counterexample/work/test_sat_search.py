"""Executable semantic checks independent of the SAT solver's search heuristic."""

from itertools import combinations, permutations, product
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from sat_search import Encoding, parse_model, short_cycles, validate_graph, write_dimacs


def unit_consistent(clauses, assignment):
    """Unit propagation with all edge bits fixed; sufficient for these encodings."""
    values = dict(assignment)
    pending = list(clauses)
    while True:
        changed = False
        unresolved = []
        for clause in pending:
            remaining = []
            satisfied = False
            for literal in clause:
                value = values.get(abs(literal))
                if value is None:
                    remaining.append(literal)
                elif value == (literal > 0):
                    satisfied = True
                    break
            if satisfied:
                continue
            if not remaining:
                return False
            if len(remaining) == 1:
                literal = remaining[0]
                values[abs(literal)] = literal > 0
                changed = True
            else:
                unresolved.append(tuple(remaining))
        if not changed:
            # All fixed-graph counter bits and true reach bits are propagated;
            # remaining reach bits can be false and satisfy Horn implications.
            return all(any(lit < 0 and abs(lit) not in values for lit in c) for c in unresolved)
        pending = unresolved


def has_cycle_by_permutation(adjacency, bound):
    for length in range(2, min(bound, len(adjacency)) + 1):
        for vertices in combinations(range(len(adjacency)), length):
            for tail in permutations(vertices[1:]):
                cycle = (vertices[0],) + tail
                if all(cycle[(i + 1) % length] in adjacency[u] for i, u in enumerate(cycle)):
                    return True
    return False


class SatEncodingTest(unittest.TestCase):
    def test_threshold_counter_all_bit_patterns(self):
        # Every threshold up to and including overflow, across all cardinalities.
        for n in range(2, 9):
            for degree in range(n):
                encoding = Encoding(n, degree, 2, "cuts")
                counter_ids = {z for z, _, _, _ in encoding.counter[:sum(min(i, degree + 1) for i in range(1, n))]}
                row_ids = {encoding.edges[0, v] for v in range(1, n)}
                clauses = [c for c in encoding.clauses() if all(abs(x) in counter_ids | row_ids for x in c)]
                for bits in product((False, True), repeat=n - 1):
                    assignment = {encoding.edges[0, v]: bits[v - 1] for v in range(1, n)}
                    self.assertEqual(unit_consistent(clauses, assignment), sum(bits) == degree,
                                     (n, degree, bits))

    def test_all_oriented_graphs_on_four_vertices(self):
        n = 4
        pairs = list(combinations(range(n), 2))
        cases = {}
        for degree in range(n):
            for bound in (2, 3, 4):
                e = Encoding(n, degree, bound, "layered")
                cases[degree, bound] = e, list(e.clauses())
        for state in product(range(3), repeat=len(pairs)):
            graph = [[] for _ in range(n)]
            for value, (u, v) in zip(state, pairs):
                if value == 1:
                    graph[u].append(v)
                elif value == 2:
                    graph[v].append(u)
            for (degree, bound), (encoding, clauses) in cases.items():
                assignment = {x: v in graph[u] for (u, v), x in encoding.edges.items()}
                expected = all(len(row) == degree for row in graph) and not has_cycle_by_permutation(graph, bound)
                self.assertEqual(unit_consistent(clauses, assignment), expected, (graph, degree, bound))
            for bound in (2, 3, 4):
                self.assertEqual(bool(short_cycles(graph, bound)), has_cycle_by_permutation(graph, bound))

    def test_all_loopless_graphs_on_three_vertices(self):
        n = 3
        encoding = Encoding(n, 1, 3, "layered")
        clauses = list(encoding.clauses())
        pairs = list(encoding.edges)
        for bits in product((False, True), repeat=len(pairs)):
            graph = [[] for _ in range(n)]
            for bit, (u, v) in zip(bits, pairs):
                if bit:
                    graph[u].append(v)
            expected = all(len(row) == 1 for row in graph) and not has_cycle_by_permutation(graph, 3)
            assignment = {encoding.edges[pair]: bit for pair, bit in zip(pairs, bits)}
            self.assertEqual(unit_consistent(clauses, assignment), expected)

    def test_power11_cycle_endpoint(self):
        # Positive controls at lengths12,13 make this a test of the upper bound.
        for length in range(2, 14):
            encoding = Encoding(length, 1, 11, "power11")
            assignment = {x: v == (u + 1) % length for (u, v), x in encoding.edges.items()}
            self.assertEqual(unit_consistent(list(encoding.clauses()), assignment), length >= 12, length)

    def test_cycle_cut_is_present_and_simple(self):
        graph = [[1, 2], [2], [0, 3], [1]]
        for cycle in short_cycles(graph, 4):
            self.assertEqual(len(cycle), len(set(cycle)))
            self.assertTrue(all(cycle[(i + 1) % len(cycle)] in graph[u] for i, u in enumerate(cycle)))

    def test_reject_partial_model(self):
        with self.assertRaises(ValueError):
            parse_model("s SATISFIABLE\nv 1 0\n", Encoding(3, 1, 2, "cuts"))

    @unittest.skipUnless(shutil.which("cadical"), "CaDiCaL unavailable")
    def test_solver_near_extremal_positive_control(self):
        # C23 with steps1,2 has girth12; C12 has girth12 and outdegree1.
        for n, degree in ((12, 1), (23, 2)):
            graph = [[(u + step) % n for step in range(1, degree + 1)] for u in range(n)]
            encoding = Encoding(n, degree, 11, "power11", dict(enumerate(graph)))
            with tempfile.TemporaryDirectory(prefix="ch77-sat-test-") as temp:
                path = Path(temp) / "fixed.cnf"
                write_dimacs(path, encoding, [])
                done = subprocess.run([shutil.which("cadical"), "-q", "-t", "5", str(path)],
                                      text=True, capture_output=True, timeout=7)
                self.assertEqual(done.returncode, 10, done.stderr)
                witness = parse_model(done.stdout, encoding)
                self.assertEqual(witness, [sorted(row) for row in graph])
                self.assertEqual(validate_graph(witness, n, degree, 11), [])


if __name__ == "__main__":
    unittest.main()
