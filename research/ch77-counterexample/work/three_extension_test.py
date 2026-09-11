"""Exact cardinality, graph equivalence and multiple-wrap regressions."""

from itertools import combinations, product
import random
import unittest
from unittest.mock import patch

from three_extension import ThreeEncoding, family_graph, lifted_reach
from test_sat_search import has_cycle_by_permutation, unit_consistent
from verify import bfs_shortest_cycle


def choice_assignment(enc, extras):
    return {x: s in extras[u] for (u, s), x in enc.choices.items()}


def full_assignment(enc, extras, reached):
    values = choice_assignment(enc, extras)
    index = 0
    for u in range(enc.n):
        count = 0
        for i, s in enumerate(enc.steps, 1):
            count += s in extras[u]
            for j in range(1, min(i, enc.extra_count + 1) + 1):
                z = enc.counter[index][0]
                index += 1
                values[z] = count >= j
    values.update({x: p in reached[root, k] for (root, k, p), x in enc.reach.items()})
    return values


def evaluate(clauses, values):
    return all(any(values[abs(x)] == (x > 0) for x in clause) for clause in clauses)


def model_text(enc, extras):
    return "s SATISFIABLE\nv " + " ".join(str(x if value else -x)
            for x, value in choice_assignment(enc, extras).items()) + " 0\n"


class ThreeExtensionTest(unittest.TestCase):
    def test_small_graph_equivalence(self):
        checked = accepted = 0
        for n, maximum, free in ((7, 5, list(range(7))), (9, 5, [0, 1, 4, 5]),
                                  (11, 6, [0, 5, 6])):
            enc = ThreeEncoding(n, 1, 3, 2, maximum)
            clauses = list(enc.clauses())
            row_choices = list(combinations(enc.steps, 3))
            for choices in product(row_choices, repeat=len(free)):
                extras = [[2, 3, 4] for _ in range(n)]
                for u, row in zip(free, choices):
                    extras[u] = list(row)
                expected = not has_cycle_by_permutation(family_graph(extras, 1), 2)
                reached = lifted_reach(extras, 1, 2, enc.cap)
                dp_accepts = all(not set(enc.terminals).intersection(reached[u, k])
                                 for u in range(n) for k in (1, 2))
                self.assertEqual(dp_accepts, expected)
                self.assertEqual(unit_consistent(clauses, choice_assignment(enc, extras)), expected)
                self.assertEqual(evaluate(clauses, full_assignment(enc, extras, reached)), expected)
                checked += 1
                accepted += expected
        self.assertEqual(checked, 17640)
        self.assertGreater(accepted, 0)

    def test_all_cardinalities_through_eight_bits(self):
        enc = ThreeEncoding(11, 1, 3, 2, 9)
        clauses = list(enc.clauses())
        for bits in product((False, True), repeat=8):
            extras = [[2, 3, 4] for _ in range(11)]
            extras[0] = [s for s, bit in zip(enc.steps, bits) if bit]
            expected = sum(bits) == 3 and not has_cycle_by_permutation(family_graph(extras, 1), 2)
            self.assertEqual(unit_consistent(clauses, choice_assignment(enc, extras)), expected)

    def test_two_and_three_wrap_only_cycles(self):
        for n, bound, maximum, special_vertex, special_step, wraps in (
                (10, 3, 7, 4, 6, 2), (17, 5, 11, 6, 11, 3)):
            enc = ThreeEncoding(n, 1, 1, bound, maximum)
            extras = [[7 if n == 10 else 10] for _ in range(n)]
            extras[special_vertex] = [special_step]
            reached = lifted_reach(extras, 1, bound, enc.cap)
            self.assertTrue(all(j * n not in reached[u, k] for j in range(1, wraps)
                                for u in range(n) for k in range(1, bound + 1)))
            self.assertIn(wraps * n, reached[0, bound])
            self.assertEqual(len(bfs_shortest_cycle(family_graph(extras, 1))) - 1, bound)
            self.assertFalse(unit_consistent(list(enc.clauses()), choice_assignment(enc, extras)))

    def test_target_oracles_and_baseline(self):
        rng = random.Random(4777811)
        for n in (77, 78):
            enc = ThreeEncoding(n)
            cases = [[[5, 6, 7] for _ in range(n)], [list(enc.steps[-3:]) for _ in range(n)]]
            cases.extend([[sorted(rng.sample(enc.steps, 3)) for _ in range(n)] for _ in range(10)])
            for extras in cases:
                reached = lifted_reach(extras, 4, 11, enc.cap)
                expected = len(bfs_shortest_cycle(family_graph(extras))) - 1 > 11
                self.assertEqual(all(not set(enc.terminals).intersection(reached[u, k])
                                     for u in range(n) for k in range(1, 12)), expected)
            baseline = cases[0]
            reached = lifted_reach(baseline, 4, 11, enc.cap)
            self.assertEqual(evaluate(enc.clauses(), full_assignment(enc, baseline, reached)), n == 78)
            if n == 78:
                _, _, verified = enc.decode(model_text(enc, baseline))
                self.assertEqual(verified["bfs_girth"], 12)
                self.assertFalse(verified["is_counterexample"])
                self.assertEqual(enc.terminals, (78, 156, 234))
            else:
                with self.assertRaises(ValueError):
                    enc.decode(model_text(enc, baseline))
                self.assertEqual(enc.terminals, (77, 154))

    def test_decode_and_domain_guard(self):
        baseline = [[5, 6, 7] for _ in range(78)]
        enc = ThreeEncoding(78, nonbaseline=True)
        with self.assertRaises(ValueError):
            enc.decode(model_text(enc, baseline))
        enc = ThreeEncoding(78)
        invalid = [row[:] for row in baseline]
        invalid[0].append(8)
        with self.assertRaises(ValueError):
            enc.decode(model_text(enc, invalid))
        with self.assertRaises(ValueError):
            enc.decode("s SATISFIABLE\nv 1 0\n")
        with patch("three_extension.verify_graph_data", return_value={"algorithms_agree": False}):
            with self.assertRaises(ValueError):
                enc.decode(model_text(enc, baseline))
        with self.assertRaises(ValueError):
            ThreeEncoding(77, maximum=37)
        with self.assertRaises(ValueError):
            ThreeEncoding(78, fixed_extras=[[5, 5, 7] for _ in range(78)])


if __name__ == "__main__":
    unittest.main()
