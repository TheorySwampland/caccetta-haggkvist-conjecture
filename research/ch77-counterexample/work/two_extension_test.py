"""Exact-two cardinality, deficit equivalence and independent graph controls."""

from itertools import combinations, product
import random
import unittest
from unittest.mock import patch

from two_extension import TwoEncoding, family_graph, reachable_deficit
from test_sat_search import has_cycle_by_permutation, unit_consistent
from verify import bfs_shortest_cycle


def choice_assignment(enc, pairs):
    return {x: s in pairs[u] for (u, s), x in enc.choices.items()}


def full_assignment(enc, pairs, reached):
    values = choice_assignment(enc, pairs)
    values.update({x: t in reached[root, k] for (root, k, t), x in enc.reach.items()})
    return values


def evaluate(clauses, values):
    return all(any(values[abs(x)] == (x > 0) for x in clause) for clause in clauses)


def model_text(enc, pairs):
    return "s SATISFIABLE\nv " + " ".join(str(x if value else -x)
            for x, value in choice_assignment(enc, pairs).items()) + " 0\n"


class TwoExtensionTest(unittest.TestCase):
    def test_small_exact_family(self):
        checked = accepted = 0
        for n, fixed, maximum, free in ((7, 3, 6, list(range(7))),
                                        (11, 3, 6, [0, 1, 5, 6]),
                                        (15, 4, 8, [0, 1, 7, 8])):
            enc = TwoEncoding(n, fixed, 2, maximum)
            clauses = list(enc.clauses())
            choices = list(combinations(enc.steps, 2))
            for chosen in product(choices, repeat=len(free)):
                pairs = [[fixed + 1, fixed + 2] for _ in range(n)]
                for u, pair in zip(free, chosen):
                    pairs[u] = list(pair)
                expected = not has_cycle_by_permutation(family_graph(pairs, fixed), 2)
                reached = reachable_deficit(pairs, fixed, 2, maximum)
                dp_accepts = all(enc.target not in reached[u, 2] for u in range(n))
                self.assertEqual(dp_accepts, expected)
                self.assertEqual(unit_consistent(clauses, choice_assignment(enc, pairs)), expected)
                self.assertEqual(evaluate(clauses, full_assignment(enc, pairs, reached)), expected)
                accepted += expected
                checked += 1
        self.assertEqual(checked, 3564)
        self.assertGreater(accepted, 0)

    def test_all_row_cardinalities(self):
        enc = TwoEncoding(15, 4, 2, 8)
        clauses = list(enc.clauses())
        for bits in product((False, True), repeat=4):
            pairs = [[5, 6] for _ in range(15)]
            pairs[0] = [s for s, bit in zip(enc.steps, bits) if bit]
            expected = sum(bits) == 2 and not has_cycle_by_permutation(family_graph(pairs, 4), 2)
            self.assertEqual(unit_consistent(clauses, choice_assignment(enc, pairs)), expected)

    def test_real_assignments_and_baseline(self):
        rng = random.Random(5777811)
        for n in (77, 78):
            enc = TwoEncoding(n)
            clauses = list(enc.clauses())
            choices = list(combinations(enc.steps, 2))
            cases = [[[6, 7] for _ in range(n)], [list(enc.steps[-2:]) for _ in range(n)]]
            cases.extend([[list(rng.choice(choices)) for _ in range(n)] for _ in range(20)])
            for pairs in cases:
                reached = reachable_deficit(pairs, 5, 11, enc.maximum)
                expected = len(bfs_shortest_cycle(family_graph(pairs))) - 1 > 11
                self.assertEqual(all(enc.target not in reached[u, 11] for u in range(n)), expected)
                self.assertEqual(evaluate(clauses, full_assignment(enc, pairs, reached)), expected)
            if n == 78:
                _, _, verified = enc.decode(model_text(enc, cases[0]))
                self.assertEqual(verified["bfs_girth"], 12)
                self.assertFalse(verified["is_counterexample"])
            else:
                with self.assertRaises(ValueError):
                    enc.decode(model_text(enc, cases[0]))

    def test_split_shorter_cycle(self):
        enc = TwoEncoding(11, 3, 3, 6)
        pairs = [[4, 5] for _ in range(11)]
        pairs[0], pairs[5] = [4, 5], [4, 6]
        self.assertEqual(len(bfs_shortest_cycle(family_graph(pairs, 3))) - 1, 2)
        # 0->5->0 (steps5,6) splits into 0->2->5->0 (steps2,3,6).
        reached = reachable_deficit(pairs, 3, 3, 6)
        self.assertIn(enc.target, reached[0, 3])
        self.assertFalse(unit_consistent(list(enc.clauses()), choice_assignment(enc, pairs)))

    def test_decode_and_parameter_guard(self):
        pairs = [[6, 7] for _ in range(78)]
        enc = TwoEncoding(78, nonbaseline=True)
        with self.assertRaises(ValueError):
            enc.decode(model_text(enc, pairs))
        enc = TwoEncoding(78)
        invalid = [row[:] for row in pairs]
        invalid[0].append(8)
        with self.assertRaises(ValueError):
            enc.decode(model_text(enc, invalid))
        with self.assertRaises(ValueError):
            enc.decode("s SATISFIABLE\nv 1 0\n")
        with patch("two_extension.verify_graph_data", return_value={"algorithms_agree": False}):
            with self.assertRaises(ValueError):
                enc.decode(model_text(enc, pairs))
        for args in ((10, 2, 3, 5), (10, 3, 4, 6), (9, 3, 2, 4)):
            with self.assertRaises(ValueError):
                TwoEncoding(*args)


if __name__ == "__main__":
    unittest.main()
