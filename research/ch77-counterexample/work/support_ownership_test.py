"""No-solver exhaustive semantics and construction controls for support ownership."""

from collections import deque
from fractions import Fraction
from itertools import combinations, permutations, product
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from support_ownership import SupportOwnershipEncoding, load_target


def graph_and_girth(enc, assignment):
    graph = [list(enc.supported_rows[i]) for i in assignment]
    girth = len(graph) + 1
    distance = []
    for source in range(len(graph)):
        found, queue = {source: 0}, deque([source])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == source:
                    girth = min(girth, found[u] + 1)
                if v not in found:
                    found[v] = found[u] + 1
                    queue.append(v)
        distance.append(found)
    return graph, girth, distance


def actual_model(enc, assignment):
    graph, girth, distance = graph_and_girth(enc, assignment)
    values = {x: assignment[u] == i for (u, i), x in enc.owner.items()}
    values.update({x: v in graph[u] for (u, v), x in enc.edges.items()})
    for length, states in enc.reach.items():
        if length > 1:
            values.update({x: distance[u].get(v, enc.n + 1) <= length for (u, v), x in states.items()})
    assert set(values) == set(range(1, enc.variables + 1))
    return values, girth


def satisfies(clauses, values):
    return all(any(values[abs(x)] == (x > 0) for x in clause) for clause in clauses)


def render(values):
    return "s SATISFIABLE\nv " + " ".join(str(x if values[x] else -x) for x in sorted(values)) + " 0\n"


def unit_consistent(clauses, initial):
    values = dict(initial)
    changed = True
    while changed:
        changed = False
        for clause in clauses:
            pending = []
            for literal in clause:
                value = values.get(abs(literal))
                if value is None:
                    pending.append(literal)
                elif value == (literal > 0):
                    break
            else:
                if not pending:
                    return False
                if len(pending) == 1:
                    literal = pending[0]
                    values[abs(literal)] = literal > 0
                    changed = True
    return True


class SupportOwnershipTest(unittest.TestCase):
    def test_exhaustive_two_support_cnf_extensions(self):
        rows_available = [list(c) + ([2] if zero else [])
                          for size in (1, 2) for c in combinations(range(2), size) for zero in (False, True)]
        cases = accepted = 0
        for rows in product(rows_available, repeat=3):
            for bound in (1, 2, 3):
                enc = SupportOwnershipEncoding(rows, [1, 1, 0], bound)
                clauses = list(enc.clauses())
                auxiliary = [x for x in range(1, enc.variables + 1) if x not in enc.owner.values()]
                for assignment in permutations(range(3), 2):
                    values, girth = actual_model(enc, assignment)
                    owner_bits = {x: values[x] for x in enc.owner.values()}
                    possible = any(satisfies(clauses, owner_bits | dict(zip(auxiliary, bits)))
                                   for bits in product((False, True), repeat=len(auxiliary)))
                    expected = girth > bound
                    self.assertEqual(possible, expected)
                    self.assertEqual(satisfies(clauses, values), expected)
                    cases += 1
                    accepted += expected
        self.assertEqual(cases, 3888)
        self.assertGreater(accepted, 0)

    def test_exhaustive_three_support_injections(self):
        subsets = [list(c) for size in range(1, 4) for c in combinations(range(3), size)]
        cases = accepted = 0
        for first in product(subsets, repeat=3):
            rows = [row + ([3] if i % 2 else []) for i, row in enumerate(first)] + [[0, 1, 2, 3]]
            for bound in (2, 3):
                enc = SupportOwnershipEncoding(rows, [1, 1, 1, 0], bound)
                clauses = list(enc.clauses())
                for assignment in permutations(range(4), 3):
                    values, girth = actual_model(enc, assignment)
                    expected = girth > bound
                    self.assertEqual(satisfies(clauses, values), expected)
                    owner_bits = {x: values[x] for x in enc.owner.values()}
                    self.assertEqual(unit_consistent(clauses, owner_bits), expected)
                    cases += 1
                    accepted += expected
        self.assertEqual(cases, 16464)
        self.assertGreater(accepted, 0)

    def test_zero_owner_completion_is_not_required(self):
        rows = [[1], [2], [0], [0, 3]]
        enc = SupportOwnershipEncoding(rows, [1, 1, 1, 0], 2)
        assignment = [0, 1, 2]
        values, girth = actual_model(enc, assignment)
        self.assertEqual(girth, 3)
        self.assertTrue(satisfies(enc.clauses(), values))
        self.assertEqual(enc.decode(render(values))[0], assignment)
        # Only row3 remains for original zero-weight vertex3, necessarily a loop.
        self.assertIn(3, rows[3])
        self.assertFalse(any(u >= 3 for u, _ in enc.owner))
        changed = SupportOwnershipEncoding([[1, 3], [2, 3], [0, 3], [0]], [1, 1, 1, 0], 2)
        self.assertEqual(list(enc.clauses()), list(changed.clauses()))
        # Two identical row contents remain two distinct usable row identities.
        duplicate = SupportOwnershipEncoding([[1], [0], [0]], [1, 1, 0], 1)
        for assignment in ([0, 1], [0, 2]):
            values, _ = actual_model(duplicate, assignment)
            self.assertTrue(satisfies(duplicate.clauses(), values))

    def test_cycle_boundary_and_full_weighted_acceptance(self):
        cases = 0
        for n in range(2, 12):
            rows = [[(u + 1) % n] for u in range(n)] + [[0, n]]
            for bound in range(1, 11):
                enc = SupportOwnershipEncoding(rows, [1] * n + [0], bound)
                values, girth = actual_model(enc, list(range(n)))
                self.assertEqual(girth, n)
                self.assertEqual(satisfies(enc.clauses(), values), n > bound)
                if n > bound:
                    self.assertEqual(enc.decode(render(values))[0], list(range(n)))
                cases += 1
        self.assertEqual(cases, 100)
        enc = SupportOwnershipEncoding([[1], [2], [0], [0, 3]], ["3/2", "1", "1", "0"], 2)
        values, _ = actual_model(enc, [0, 1, 2])
        accepted = enc.accept(render(values), require_counterexample=False)
        report = accepted["independent_weighted_verification"]
        self.assertEqual((report["expanded_n"], report["r"]), (7, 2))
        self.assertTrue(report["satisfies_declared_model"])
        self.assertFalse(report["is_counterexample"])
        with self.assertRaisesRegex(ValueError, "weighted construction"):
            enc.accept(render(values))

    def test_decoder_and_validation_guards(self):
        rows = [[(u + 1) % 5] for u in range(5)] + [[0, 5]]
        enc = SupportOwnershipEncoding(rows, [1] * 5 + [0], 3)
        values, _ = actual_model(enc, list(range(5)))
        model = render(values)
        self.assertEqual(enc.decode(model)[0], list(range(5)))
        with self.assertRaisesRegex(ValueError, "incomplete"):
            enc.decode("v 0\n")
        with self.assertRaisesRegex(ValueError, "contradictory"):
            enc.decode(model + "v " + str(-next(iter(values))) + " 0\n")
        bad = dict(values)
        edge = next(iter(enc.edges.values()))
        bad[edge] = not bad[edge]
        with self.assertRaisesRegex(ValueError, "adjacency differs"):
            enc.decode(render(bad))
        repeated, _ = actual_model(enc, [0, 0, 0, 0, 0])
        with self.assertRaises(ValueError):
            enc.decode(render(repeated))
        pinned = SupportOwnershipEncoding(rows, [1] * 5 + [0], 3, list(range(5)))
        alternate, _ = actual_model(pinned, [1, 2, 3, 4, 0])
        with self.assertRaisesRegex(ValueError, "fixed ownership"):
            pinned.decode(render(alternate))
        with patch("support_ownership.verify_graph_data", return_value={"algorithms_agree": False}):
            with self.assertRaisesRegex(ValueError, "girth verification"):
                enc.decode(model)
        flags = ("valid_construction", "meets_required_girth", "satisfies_declared_model", "is_target_counterexample")
        for flag in flags:
            with patch("support_ownership.verify_weighted_data", return_value={k: k != flag for k in flags}):
                with self.assertRaisesRegex(ValueError, "weighted construction"):
                    enc.accept(model)
        for cover in ([1, -1, 0], [1, 0, 0], [True, 1, 0], [0.5, 1, 0]):
            with self.assertRaises(ValueError):
                SupportOwnershipEncoding([[1], [0], [0]], cover, 2)

    def test_frozen_target_scope_and_negative_control(self):
        enc, binding = load_target()
        self.assertEqual((enc.row_count, enc.column_count, enc.n, enc.denominator, enc.expanded_n),
                         (48, 48, 29, 441, 3315))
        self.assertEqual(enc.metadata()["expanded_ch_threshold"], 8)
        self.assertIsNone(enc.fixed_assignment)
        self.assertEqual(sum(enc.cover), Fraction(1105, 147))
        item = json.loads(Path(__file__).with_name(binding["file"]).read_text())["main_diagnostic"][0]
        assignment = [item["loopless_row_assignment"][u] for u in enc.support]
        values, girth = actual_model(enc, assignment)
        self.assertEqual(girth, 2)
        self.assertFalse(satisfies(enc.clauses(), values))
        self.assertFalse(unit_consistent(list(enc.clauses()), {x: values[x] for x in enc.owner.values()}))
        for row in enc.supported_rows:
            self.assertGreaterEqual(sum(enc.weights[v] for v in row), 441)


if __name__ == "__main__":
    unittest.main()
