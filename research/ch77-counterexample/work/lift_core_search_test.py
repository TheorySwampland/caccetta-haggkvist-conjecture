"""Independent fixed-graph, permutation, gauge and decoding checks."""

from itertools import permutations, product
import random
import unittest
from unittest.mock import patch

from lift_core_search import LiftEncoding, Q, TREE, lift_graph
from test_sat_search import unit_consistent
from verify import bfs_shortest_cycle


def assignment(encoding, arc_permutations):
    return {x: arc_permutations[u, v][i] == j
            for (u, v, i, j), x in encoding.choices.items()}


def actual_extension(encoding, arc_permutations):
    graph = lift_graph(encoding.base, encoding.sheets, arc_permutations)
    values = assignment(encoding, arc_permutations)
    for root in range(encoding.n):
        reached = {root}
        for k in range(1, encoding.bound):
            reached = {v for u in reached for v in graph[u]}
            if k >= 2:
                for v in range(encoding.n):
                    if root != v:
                        values[encoding.reach[root, k, v]] = v in reached
    return values


def evaluate(clauses, values):
    return all(any(values[abs(x)] == (x > 0) for x in clause) for clause in clauses)


def model(encoding, arc_permutations):
    return "s SATISFIABLE\nv " + " ".join(str(x if value else -x)
            for x, value in assignment(encoding, arc_permutations).items()) + " 0\n"


def inverse(p):
    return tuple(p.index(i) for i in range(len(p)))


def normalize(base, tree, sheets, arc_permutations):
    relabel = {0: tuple(range(sheets))}
    while len(relabel) < len(base):
        for u, v in tree:
            p = arc_permutations[u, v]
            if u in relabel and v not in relabel:
                relabel[v] = tuple(relabel[u][i] for i in inverse(p))
            elif v in relabel and u not in relabel:
                relabel[u] = tuple(relabel[v][i] for i in p)
    changed = {(u, v): tuple(relabel[v][p[i]] for i in inverse(relabel[u]))
               for (u, v), p in arc_permutations.items()}
    return changed, [u * sheets + relabel[u][i] for u in range(len(base)) for i in range(sheets)]


class LiftCoreTest(unittest.TestCase):
    def test_exact_permutation_domains(self):
        checked = 0
        for q in (2, 3):
            enc = LiftEncoding(q, 2)
            clauses = list(enc.permutation_clauses())
            first = enc.free_arcs[0]
            identity = {arc: tuple(range(q)) for arc in enc.base_arcs}
            for bits in product((False, True), repeat=q * q):
                values = assignment(enc, identity)
                for (i, j), value in zip(product(range(q), repeat=2), bits):
                    values[enc.choices[*first, i, j]] = value
                expected = (all(sum(bits[i * q + j] for j in range(q)) == 1 for i in range(q)) and
                            all(sum(bits[i * q + j] for i in range(q)) == 1 for j in range(q)))
                self.assertEqual(evaluate(clauses, values), expected)
                checked += 1
        self.assertEqual(checked, 528)
        enc = LiftEncoding(5, 2)
        clauses = list(enc.permutation_clauses())
        for arc in enc.free_arcs:
            for p in permutations(range(5)):
                values = {edge: tuple(range(5)) for edge in enc.base_arcs}
                values[arc] = p
                self.assertTrue(evaluate(clauses, assignment(enc, values)))

    def test_all_normalized_two_sheet_lifts(self):
        encodings = [LiftEncoding(2, bound) for bound in range(2, 6)]
        formulas = [list(enc.clauses()) for enc in encodings]
        checked = 0
        for selected in product(tuple(permutations(range(2))), repeat=6):
            data = {arc: (0, 1) for arc in TREE}
            data.update(zip(encodings[0].free_arcs, selected))
            graph = lift_graph(Q, 2, data)
            girth = len(bfs_shortest_cycle(graph)) - 1
            for enc, clauses in zip(encodings, formulas):
                expected = girth > enc.bound
                self.assertEqual(unit_consistent(clauses, assignment(enc, data)), expected)
                self.assertEqual(evaluate(clauses, actual_extension(enc, data)), expected)
                checked += 1
        self.assertEqual(checked, 256)

    def test_all_two_sheet_tree_normalizations(self):
        arcs = tuple((u, v) for u, row in enumerate(Q) for v in row)
        for selected in product(tuple(permutations(range(2))), repeat=len(arcs)):
            data = dict(zip(arcs, selected))
            changed, mapping = normalize(Q, TREE, 2, data)
            self.assertTrue(all(changed[arc] == (0, 1) for arc in TREE))
            self.assertEqual(sorted(mapping), list(range(10)))
            old, new = lift_graph(Q, 2, data), lift_graph(Q, 2, changed)
            for u, row in enumerate(old):
                self.assertEqual(sorted(mapping[v] for v in row), new[mapping[u]])

    def test_long_lifted_cycles_and_repeated_base_walks(self):
        triangle = ((1,), (2,), (0,))
        tree = ((0, 1), (1, 2))
        for q in (2, 3, 5):
            data = {(0, 1): tuple(range(q)), (1, 2): tuple(range(q)),
                    (2, 0): tuple((i + 1) % q for i in range(q))}
            for bound in (3 * q - 1, 3 * q):
                enc = LiftEncoding(q, bound, base=triangle, tree=tree)
                self.assertEqual(unit_consistent(list(enc.clauses()), assignment(enc, data)), bound < 3 * q)
        # A simple seven-cycle projects to a concatenated three/four base walk.
        shift = (1, 2, 0)
        data = {arc: (0, 1, 2) for arc in LiftEncoding(3, 2).base_arcs}
        for i in range(3):
            data[3, i] = shift
        data[0, 1] = shift
        graph = lift_graph(Q, 3, data)
        cycle = bfs_shortest_cycle(graph)
        self.assertEqual(len(cycle) - 1, 7)
        self.assertLess(len({v // 3 for v in cycle[:-1]}), 7)
        for bound in (6, 7):
            enc = LiftEncoding(3, bound)
            self.assertEqual(unit_consistent(list(enc.clauses()), assignment(enc, data)), bound == 6)

    def test_full_target_random_assignments(self):
        rng = random.Random(71425)
        enc = LiftEncoding()
        clauses = list(enc.clauses())
        for _ in range(20):
            data = {arc: tuple(range(5)) for arc in TREE}
            data.update({arc: tuple(rng.sample(range(5), 5)) for arc in enc.free_arcs})
            graph = lift_graph(Q, 5, data)
            expected = len(bfs_shortest_cycle(graph)) - 1 > 13
            self.assertEqual(unit_consistent(clauses, assignment(enc, data)), expected)
            self.assertEqual(evaluate(clauses, actual_extension(enc, data)), expected)

    def test_independent_decoder_and_fixed_control_guards(self):
        enc = LiftEncoding(2, 3)
        data = {arc: (0, 1) for arc in TREE}
        data.update({arc: (1, 0) for arc in enc.free_arcs})
        actual, graph, verified = enc.decode(model(enc, data))
        self.assertEqual(actual, {arc: list(p) for arc, p in data.items()})
        self.assertEqual(graph, lift_graph(Q, 2, data))
        self.assertEqual(verified["bfs_girth"], 4)
        with self.assertRaises(ValueError):
            enc.decode("s SATISFIABLE\nv 1 0\n")
        bad = dict(data)
        bad[enc.free_arcs[0]] = (0, 0)
        with self.assertRaises(ValueError):
            enc.decode(model(enc, bad))
        fixed = LiftEncoding(2, 2, fixed_permutations={arc: (0, 1) for arc in enc.free_arcs})
        with self.assertRaises(ValueError):
            fixed.decode(model(fixed, data))
        with patch("lift_core_search.verify_graph_data", return_value={"algorithms_agree": False}):
            with self.assertRaises(ValueError):
                enc.decode(model(enc, data))
        with self.assertRaises(ValueError):
            LiftEncoding(tree=((0, 4), (1, 4), (2, 4), (0, 4)))


if __name__ == "__main__":
    unittest.main()
