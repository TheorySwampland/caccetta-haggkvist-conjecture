"""Independently check every incoming pattern, translated index and control."""

from itertools import combinations, zip_longest
import unittest

from four_extension import ModularEncoding, control_data, modular_reach
from four_extension_incoming import IncomingEncoding
from four_extension_test import evaluate, full_assignment, model_text


def direct_patterns(n):
    """Enumerate domain intersections without the structural formula/helper."""
    steps = tuple(range(4, n - 30))
    allowed = {s: {t for t in steps if not n - 27 <= s + t <= n} for s in steps}
    pairs = {pair for pair in combinations(steps, 2)
             if len(allowed[pair[0]] & allowed[pair[1]]) < 4}
    triples = {triple for triple in combinations(steps, 3)
               if all(pair not in pairs for pair in combinations(triple, 2))
               and len(set.intersection(*(allowed[s] for s in triple))) < 4}
    return allowed, pairs, triples


class IncomingTest(unittest.TestCase):
    def test_complete_minimal_patterns_by_direct_intersection(self):
        for n, pair_count, triple_count in ((77, 74, 264), (78, 70, 312)):
            enc = IncomingEncoding(n)
            allowed, pairs, triples = direct_patterns(n)
            self.assertTrue(all(len(row) >= 4 for row in allowed.values()))
            self.assertEqual(set(enc.incoming_pairs), pairs)
            self.assertEqual(set(enc.incoming_triples), triples)
            self.assertEqual((len(pairs), len(triples)), (pair_count, triple_count))
            self.assertEqual(len(enc.incoming_pairs), len(set(enc.incoming_pairs)))
            self.assertEqual(len(enc.incoming_triples), len(set(enc.incoming_triples)))

    def test_all_translated_clauses_indices_counts_and_falsification(self):
        for n, total in ((77, 26026), (78, 29796)):
            enc = IncomingEncoding(n)
            _, pairs, triples = direct_patterns(n)
            expected = {tuple(-enc.choices[(v - s) % n, s] for s in pattern)
                        for v in range(n) for pattern in pairs | triples}
            clauses = list(enc.incoming_clauses())
            self.assertEqual(len(clauses), total)
            self.assertEqual(set(clauses), expected)
            reverse = {x: arc for arc, x in enc.choices.items()}
            for clause in clauses:
                self.assertTrue(all(x < 0 for x in clause))
                self.assertEqual(len(set(clause)), len(clause))
                arcs = [reverse[-x] for x in clause]
                self.assertEqual(len({(u + s) % n for u, s in arcs}), 1)
                self.assertFalse(evaluate([clause], {-x: True for x in clause}))
                for released in clause:
                    self.assertTrue(evaluate([clause], {-x: x != released for x in clause}))
            self.assertEqual(enc.metadata()["incoming_capacity_clauses"], total)

    def test_exactly_inherited_formula_plus_incoming_clause_suffix(self):
        for n, nonregular in ((77, False), (78, True)):
            enc = IncomingEncoding(n, nonregular=nonregular)
            base = ModularEncoding(n, nonregular=nonregular)
            self.assertEqual(enc.variables, base.variables)
            self.assertEqual(enc.choices, base.choices)
            self.assertEqual(enc.reach, base.reach)
            clauses = enc.clauses()
            for expected in base.clauses():
                self.assertEqual(next(clauses), expected)
            sentinel = object()
            for actual, expected in zip_longest(clauses, enc.incoming_clauses(), fillvalue=sentinel):
                self.assertEqual(actual, expected)

    def test_both_regular_control_labelings_satisfy_full_formula(self):
        for kind in ("baseline", "p3"):
            extras, graph, permutation = control_data(78, kind)
            enc = IncomingEncoding(78, fixed_extras=extras)
            self.assertTrue(evaluate(enc.clauses(), full_assignment(enc, extras, modular_reach(graph, 11))))
            actual, actual_graph, indegree, verified = enc.decode(model_text(enc, extras))
            self.assertEqual(actual, extras)
            self.assertEqual(actual_graph, graph)
            self.assertEqual(set(indegree), {7})
            self.assertEqual(verified["bfs_girth"], 12)
            self.assertTrue(verified["algorithms_agree"])
            self.assertEqual(sorted(permutation), list(range(78)))

    def test_scope_guard(self):
        with self.assertRaises(ValueError):
            IncomingEncoding(76)
        with self.assertRaises(ValueError):
            IncomingEncoding(77, nonregular=True)


if __name__ == "__main__":
    unittest.main()
