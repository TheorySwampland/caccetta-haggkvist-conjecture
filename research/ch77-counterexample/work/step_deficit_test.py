"""Exact semantics and independent cycle checks for the deficit encoding."""

from itertools import product
import random
import unittest
from unittest.mock import patch

from step_deficit import DeficitEncoding, family_graph, reachable_deficit
from test_sat_search import unit_consistent
from verify import bfs_shortest_cycle


def choice_assignment(encoding, bits):
    return {encoding.choices[u]: bool(bit) for u, bit in enumerate(bits)}


def actual_assignment(encoding, bits, reached):
    values = choice_assignment(encoding, bits)
    values.update({var: t in reached[root, k] for (root, k, t), var in encoding.reach.items()})
    return values


def formula_true(clauses, values):
    return all(any(values[abs(x)] == (x > 0) for x in clause) for clause in clauses)


class StepDeficitTest(unittest.TestCase):
    def test_exhaustive_small_step_families(self):
        checked = 0
        for bound in (2, 3, 4):
            enc = DeficitEncoding(3, bound, nonempty=False, rotate=False)
            clauses = list(enc.clauses()) if bound <= 3 else None
            for bits in product((0, 1), repeat=enc.n):
                bits = list(bits)
                reached = reachable_deficit(bits, 3, bound)
                dp_accepts = all(enc.target not in reached[root, bound] for root in range(enc.n))
                witness = bfs_shortest_cycle(family_graph(bits, 3))
                expected = len(witness) - 1 > bound
                self.assertEqual(dp_accepts, expected, (bound, bits))
                if clauses is not None:
                    self.assertEqual(unit_consistent(clauses, choice_assignment(enc, bits)), expected)
                    self.assertEqual(formula_true(clauses, actual_assignment(enc, bits, reached)), expected)
                checked += 1
        self.assertEqual(checked, 9344)

    def test_target_random_and_boundary_assignments(self):
        enc = DeficitEncoding(nonempty=False, rotate=False)
        clauses = list(enc.clauses())
        rng = random.Random(787811)
        controls = [[0] * 78, [1] + [0] * 77, [1] * 78]
        cases = controls + [[rng.randrange(2) for _ in range(78)] for _ in range(100)]
        for bits in cases:
            reached = reachable_deficit(bits)
            dp_accepts = all(enc.target not in reached[root, enc.bound] for root in range(enc.n))
            expected = len(bfs_shortest_cycle(family_graph(bits))) - 1 > 11
            self.assertEqual(dp_accepts, expected, bits)
            self.assertEqual(formula_true(clauses, actual_assignment(enc, bits, reached)), expected)
        self.assertTrue(all(enc.target not in reachable_deficit(controls[0])[u, 11] for u in range(78)))

    def test_nonempty_rotation_and_guard(self):
        with self.assertRaises(ValueError):
            DeficitEncoding(2, 3)
        with self.assertRaises(ValueError):
            DeficitEncoding(3, 9)
        with self.assertRaises(ValueError):
            DeficitEncoding(nonempty=False)
        for bits in product((0, 1), repeat=7):
            if any(bits):
                p = bits.index(1)
                rotated = bits[p:] + bits[:p]
                self.assertEqual(rotated[0], 1)
                self.assertEqual(len(bfs_shortest_cycle(family_graph(list(bits), 3))),
                                 len(bfs_shortest_cycle(family_graph(list(rotated), 3))))

    def test_verified_baseline_and_fail_closed_decode(self):
        enc = DeficitEncoding(nonempty=False, rotate=False, fixed_bits=[0] * 78)
        output = "s SATISFIABLE\nv " + " ".join(str(-v) for v in enc.choices.values()) + " 0\n"
        bits, graph, verified = enc.decode(output)
        self.assertEqual(bits, [0] * 78)
        self.assertEqual(verified["bfs_girth"], 12)
        self.assertFalse(verified["is_counterexample"])
        with self.assertRaises(ValueError):
            DeficitEncoding().decode(output)
        with self.assertRaises(ValueError):
            enc.decode("s SATISFIABLE\nv -1 0\n")
        with patch("step_deficit.verify_graph_data", return_value={"algorithms_agree": False}):
            with self.assertRaises(ValueError):
                enc.decode(output)


if __name__ == "__main__":
    unittest.main()
