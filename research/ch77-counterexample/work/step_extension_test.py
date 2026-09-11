"""Small exhaustive semantics, multiple wraps and real baseline controls."""

from itertools import product
import random
import unittest
from unittest.mock import patch

from step_extension import LiftedEncoding, family_graph, lifted_reach
from test_sat_search import has_cycle_by_permutation, unit_consistent
from verify import bfs_shortest_cycle


def choices_assignment(enc, selected):
    return {x: selected[u] == s for (u, s), x in enc.choices.items()}


def full_assignment(enc, selected, reached):
    values = choices_assignment(enc, selected)
    values.update({x: p in reached[root, k] for (root, k, p), x in enc.reach.items()})
    return values


def evaluate(clauses, values):
    return all(any(values[abs(x)] == (x > 0) for x in clause) for clause in clauses)


def model_text(enc, selected):
    return "s SATISFIABLE\nv " + " ".join(str(x if value else -x)
            for x, value in choices_assignment(enc, selected).items()) + " 0\n"


class StepExtensionTest(unittest.TestCase):
    def test_exhaustive_small_family(self):
        checked = 0
        for n, fixed, bound in ((5, 1, 2), (7, 1, 3), (8, 2, 2)):
            enc = LiftedEncoding(n, fixed, bound)
            clauses = list(enc.clauses())
            for selected in product(enc.steps, repeat=n):
                selected = list(selected)
                graph = family_graph(selected, fixed)
                expected = not has_cycle_by_permutation(graph, bound)
                reached = lifted_reach(selected, fixed, bound, enc.cap)
                dp_accepts = all(not set(enc.terminals).intersection(reached[u, k])
                                 for u in range(n) for k in range(1, bound + 1))
                self.assertEqual(dp_accepts, expected)
                self.assertEqual(unit_consistent(clauses, choices_assignment(enc, selected)), expected)
                self.assertEqual(evaluate(clauses, full_assignment(enc, selected, reached)), expected)
                checked += 1
        self.assertEqual(checked, 8780)

    def test_two_wrap_only_short_cycle(self):
        enc = LiftedEncoding(10, 1, 3)
        selected = [7] * 10
        selected[4] = 6
        reached = lifted_reach(selected, 1, 3, enc.cap)
        self.assertEqual(enc.terminals, (10, 20))
        self.assertTrue(all(10 not in reached[u, k] for u in range(10) for k in range(1, 4)))
        self.assertIn(20, reached[0, 3])
        self.assertEqual(len(bfs_shortest_cycle(family_graph(selected, 1))) - 1, 3)
        self.assertFalse(unit_consistent(list(enc.clauses()), choices_assignment(enc, selected)))

    def test_target_assignment_oracle_and_controls(self):
        rng = random.Random(771178)
        for n in (77, 78):
            enc = LiftedEncoding(n)
            clauses = list(enc.clauses())
            cases = [[7] * n, [enc.maximum] * n] + [[rng.choice(enc.steps) for _ in range(n)] for _ in range(10)]
            for selected in cases:
                reached = lifted_reach(selected, 6, 11, enc.cap)
                expected = len(bfs_shortest_cycle(family_graph(selected))) - 1 > 11
                dp_accepts = all(not set(enc.terminals).intersection(reached[u, k])
                                 for u in range(n) for k in range(1, 12))
                self.assertEqual(dp_accepts, expected)
                self.assertEqual(evaluate(clauses, full_assignment(enc, selected, reached)), expected)
            if n == 78:
                selected, graph, verified = enc.decode(model_text(enc, [7] * n))
                self.assertEqual(verified["bfs_girth"], 12)
                self.assertFalse(verified["is_counterexample"])
            else:
                with self.assertRaises(ValueError):
                    enc.decode(model_text(enc, [7] * n))

    def test_one_hot_nonbaseline_and_decode(self):
        enc = LiftedEncoding(7, 1, 3, nonbaseline=True)
        regular = [2] * 7
        self.assertFalse(unit_consistent(list(enc.clauses()), choices_assignment(enc, regular)))
        with self.assertRaises(ValueError):
            enc.decode(model_text(enc, regular))
        enc = LiftedEncoding(7, 1, 3)
        values = choices_assignment(enc, regular)
        values[enc.choices[0, 3]] = True
        self.assertFalse(unit_consistent(list(enc.clauses()), values))
        with self.assertRaises(ValueError):
            enc.decode("s SATISFIABLE\nv 1 0\n")
        with patch("step_extension.verify_graph_data", return_value={"algorithms_agree": False}):
            with self.assertRaises(ValueError):
                enc.decode(model_text(enc, regular))
        with self.assertRaises(ValueError):
            LiftedEncoding(7, 2, 3)


if __name__ == "__main__":
    unittest.main()
