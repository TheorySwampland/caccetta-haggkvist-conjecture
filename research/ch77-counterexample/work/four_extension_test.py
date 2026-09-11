"""Modular girth, exact cardinality, indegree witness and explicit controls."""

from itertools import combinations, product
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from four_extension import ModularEncoding, control_data, family_graph, modular_reach
from test_sat_search import has_cycle_by_permutation, unit_consistent
from verify import bfs_shortest_cycle


def choices_assignment(enc, extras):
    return {x: s in extras[u] for (u, s), x in enc.choices.items()}


def full_assignment(enc, extras, reached):
    values = choices_assignment(enc, extras)
    for bits, group in enc.counter_groups:
        prefix = [0]
        for x in bits:
            prefix.append(prefix[-1] + values[x])
        values.update({z: prefix[i] >= j for z, i, j in group})
    values.update({x: v in reached[root, k] for (root, k, v), x in enc.reach.items()})
    return values


def evaluate(clauses, values):
    return all(any(values[abs(x)] == (x > 0) for x in clause) for clause in clauses)


def model_text(enc, extras):
    return "s SATISFIABLE\nv " + " ".join(str(x if value else -x)
            for x, value in choices_assignment(enc, extras).items()) + " 0\n"


class FourExtensionTest(unittest.TestCase):
    def test_small_graph_and_indegree_equivalence(self):
        checked = accepted_nonregular = 0
        for n, count, maximum, free in ((6, 1, 4, list(range(6))),
                                        (7, 2, 4, list(range(7))),
                                        (11, 4, 6, [0, 1, 5, 6])):
            encodings = [ModularEncoding(n, 1, count, 2, maximum, nonregular=flag) for flag in (False, True)]
            formulas = [list(enc.clauses()) for enc in encodings]
            row_choices = list(combinations(encodings[0].steps, count))
            for choices in product(row_choices, repeat=len(free)):
                extras = [list(range(2, count + 2)) for _ in range(n)]
                for u, row in zip(free, choices):
                    extras[u] = list(row)
                graph = family_graph(extras, 1)
                girth_ok = not has_cycle_by_permutation(graph, 2)
                indegree_zero = sum(0 in row for row in graph)
                reached = modular_reach(graph, 2)
                self.assertEqual(all(u not in reached[u, k] for u in range(n) for k in (1, 2)), girth_ok)
                for enc, clauses in zip(encodings, formulas):
                    expected = girth_ok and (not enc.nonregular or indegree_zero >= enc.degree + 1)
                    self.assertEqual(unit_consistent(clauses, choices_assignment(enc, extras)), expected)
                    self.assertEqual(evaluate(clauses, full_assignment(enc, extras, reached)), expected)
                    accepted_nonregular += expected and enc.nonregular
                    checked += 1
        self.assertEqual(checked, 7082)
        self.assertGreater(accepted_nonregular, 0)

    def test_all_eight_bit_row_cardinalities(self):
        enc = ModularEncoding(11, 1, 4, 2, 9)
        clauses = list(enc.clauses())
        for bits in product((False, True), repeat=8):
            extras = [[2, 3, 4, 5] for _ in range(11)]
            extras[0] = [s for s, bit in zip(enc.steps, bits) if bit]
            expected = sum(bits) == 4 and not has_cycle_by_permutation(family_graph(extras, 1), 2)
            self.assertEqual(unit_consistent(clauses, choices_assignment(enc, extras)), expected)

    def test_explicit_permutations_and_full_target_cnf(self):
        saved = json.loads(Path(__file__).with_name("cyclic_label_rigidity.json").read_text())
        for n in (77, 78):
            extras, graph, permutation = control_data(n, "p3")
            record = next(row for row in saved["record"] if row["n"] == n)
            self.assertEqual(graph, record["adjacency"])
            self.assertEqual(permutation, record["permutation_to_standard"])
            self.assertEqual(sorted(permutation), list(range(n)))
            if n == 78:
                self.assertTrue(all(row == ([40, 41, 42, 43] if u % 2 == 0 else [39, 40, 41, 42])
                                    for u, row in enumerate(extras)))
            else:
                self.assertTrue(all(row == [39, 40, 41, 42] for row in extras))
            for kind in ("baseline", "p3"):
                extras, graph, _ = control_data(n, kind)
                reached = modular_reach(graph, 11)
                for nonregular in (False, True):
                    enc = ModularEncoding(n, nonregular=nonregular, fixed_extras=extras)
                    expected = n == 78 and not nonregular
                    self.assertEqual(evaluate(enc.clauses(), full_assignment(enc, extras, reached)), expected)
                    if expected:
                        actual, actual_graph, indegree, verified = enc.decode(model_text(enc, extras))
                        self.assertEqual(actual, extras)
                        self.assertEqual(actual_graph, graph)
                        self.assertEqual(set(indegree), {7})
                        self.assertEqual(verified["bfs_girth"], 12)
                        self.assertFalse(verified["is_counterexample"])
                    else:
                        with self.assertRaises(ValueError):
                            enc.decode(model_text(enc, extras))

    def test_multiple_wrap_cycles(self):
        for n, bound, maximum, vertex, step in ((10, 3, 7, 4, 6), (17, 5, 11, 6, 11)):
            enc = ModularEncoding(n, 1, 1, bound, maximum)
            extras = [[7 if n == 10 else 10] for _ in range(n)]
            extras[vertex] = [step]
            graph = family_graph(extras, 1)
            self.assertEqual(len(bfs_shortest_cycle(graph)) - 1, bound)
            self.assertFalse(unit_consistent(list(enc.clauses()), choices_assignment(enc, extras)))

    def test_indegree_rotation_and_fail_closed(self):
        graph = [[1, 3], [2, 3], [3, 4], [4, 5], [0, 5], [0, 1]]
        self.assertEqual(sum(3 in row for row in graph), 3)
        # Rotate a high-indegree vertex to zero without changing any step size.
        shift = 3
        rotated = [sorted((v - shift) % 6 for v in graph[(u + shift) % 6]) for u in range(6)]
        extras = [[(v - u) % 6 for v in row if (v - u) % 6 != 1] for u, row in enumerate(rotated)]
        enc = ModularEncoding(6, 1, 1, 2, 4, nonregular=True)
        self.assertTrue(unit_consistent(list(enc.clauses()), choices_assignment(enc, extras)))
        _, _, indegree, verified = enc.decode(model_text(enc, extras))
        self.assertEqual(indegree[0], 3)
        self.assertTrue(verified["algorithms_agree"])
        baseline, _, _ = control_data(78)
        target = ModularEncoding(78)
        with self.assertRaises(ValueError):
            target.decode("s SATISFIABLE\nv 1 0\n")
        with patch("four_extension.verify_graph_data", return_value={"algorithms_agree": False}):
            with self.assertRaises(ValueError):
                target.decode(model_text(target, baseline))
        with self.assertRaises(ValueError):
            ModularEncoding(77, maximum=47)


if __name__ == "__main__":
    unittest.main()
