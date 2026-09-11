"""Small exhaustive semantics for ownership and transversal encodings."""

from collections import deque
from itertools import combinations, permutations, product
import unittest

from ownership_search import OwnershipEncoding
from transversal_filter import TransversalEncoding


def satisfies(clauses, values):
    return all(any(values[abs(x)] == (x > 0) for x in clause) for clause in clauses)


def owner_values(enc, assignment):
    graph = [enc.rows[i] for i in assignment]
    values = {x: assignment[u] == i for (u, i), x in enc.owner.items()}
    for (u, v), x in enc.edges.items():
        values[x] = v in graph[u]
    distance = []
    girth = enc.n + 1
    for root in range(enc.n):
        found, queue = {root: 0}, deque([root])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if v == root:
                    girth = min(girth, found[u] + 1)
                if v not in found:
                    found[v] = found[u] + 1
                    queue.append(v)
        distance.append(found)
    for length, states in enc.reach.items():
        if length > 1:
            for (u, v), x in states.items():
                values[x] = distance[u].get(v, enc.n + 1) <= length
    return values, girth


class OwnershipTest(unittest.TestCase):
    def test_all_three_point_incidence_systems_and_owners(self):
        subsets = [list(c) for size in range(1, 4) for c in combinations(range(3), size)]
        checked = 0
        for rows in product(subsets, repeat=3):
            enc = OwnershipEncoding(rows, 3)
            clauses = list(enc.clauses())
            for assignment in permutations(range(3)):
                values, girth = owner_values(enc, assignment)
                self.assertEqual(satisfies(clauses, values), girth > 3)
                checked += 1
        self.assertEqual(checked, 2058)

    def test_all_four_point_singleton_systems(self):
        accepted = 0
        for targets in product(range(4), repeat=4):
            enc = OwnershipEncoding([[v] for v in targets], 3)
            clauses = list(enc.clauses())
            for assignment in permutations(range(4)):
                values, girth = owner_values(enc, assignment)
                self.assertEqual(satisfies(clauses, values), girth > 3)
                accepted += girth > 3
        self.assertEqual(accepted, 144)

    def test_independent_cycle_threshold_controls(self):
        for n in range(4, 14):
            rows = [[(u + 1) % n] for u in range(n)]
            for bound in (3, 5, 9, 11):
                enc = OwnershipEncoding(rows, bound)
                assignment = list(range(n))
                values, girth = owner_values(enc, assignment)
                self.assertEqual(girth, n)
                self.assertEqual(satisfies(enc.clauses(), values), n > bound)
                if n > bound:
                    model = 'v ' + ' '.join(str(x if v else -x) for x, v in values.items()) + ' 0\n'
                    self.assertEqual(enc.decode(model)[0], assignment)

    def test_matching_and_fixed_control_rejection(self):
        rows = [[(u + 1) % 7] for u in range(7)]
        pinned = OwnershipEncoding(rows, 3, list(range(7)))
        different = [(u + 1) % 7 for u in range(7)]
        values, girth = owner_values(pinned, different)
        self.assertEqual(girth, 7)
        self.assertFalse(satisfies(pinned.clauses(), values))
        model = 'v ' + ' '.join(str(x if v else -x) for x, v in values.items()) + ' 0\n'
        with self.assertRaisesRegex(ValueError, 'fixed ownership'):
            pinned.decode(model)
        for assignment in ([0] * 7, list(range(6)) + [0]):
            enc = OwnershipEncoding(rows, 3)
            values, _ = owner_values(enc, assignment)
            self.assertFalse(satisfies(enc.clauses(), values))

    def test_transversal_cardinality_and_restricted_columns(self):
        checked = 0
        for n in range(1, 8):
            rows = [list(range(n)) for _ in range(n)]
            for maximum in range(n):
                for allowed in (list(range(n)), list(range(0, n, 2))):
                    enc = TransversalEncoding(rows, maximum, allowed)
                    clauses = list(enc.clauses())
                    for bits in product((False, True), repeat=n):
                        values = {v + 1: value for v, value in enumerate(bits)}
                        identifier = n
                        for i in range(1, n + 1):
                            for j in range(1, min(i, maximum + 1) + 1):
                                identifier += 1
                                values[identifier] = sum(bits[:i]) >= j
                        selected = {v for v in range(n) if bits[v]}
                        expected = 0 < len(selected) <= maximum and selected <= set(allowed)
                        self.assertEqual(satisfies(clauses, values), expected)
                        checked += 1
        self.assertEqual(checked, 3076)


if __name__ == '__main__':
    unittest.main()
