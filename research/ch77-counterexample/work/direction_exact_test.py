"""Acceptance and full-map checks for the unrestricted triangle pilot."""

import unittest
from unittest.mock import patch

from direction_exact_probe import ShortGirthEncoding, layered_nonregular_control
from direction_exact_search import decode, recognize_circulant


def model(encoding, graph):
    return "s SATISFIABLE\nv " + " ".join(str(x if v in graph[u] else -x)
            for (u, v), x in encoding.edges.items()) + " 0\n"


class DirectionExactTest(unittest.TestCase):
    def test_positive_decoding_and_full_circulant_map(self):
        n, degree = 22, 7
        original = [[(u + s) % n for s in range(1, degree + 1)] for u in range(n)]
        for permutation in (list(range(n)), [(3 * u + 5) % n for u in range(n)]):
            graph = [None] * n
            for u, row in enumerate(original):
                graph[permutation[u]] = sorted(permutation[v] for v in row)
            encoding = ShortGirthEncoding(n, degree, 3)
            decoded, verified = decode(encoding, model(encoding, graph))
            self.assertEqual(decoded, graph)
            self.assertEqual(verified["bfs_girth"], 4)
            self.assertFalse(verified["is_counterexample"])
            match = recognize_circulant(graph, degree)
            self.assertIsNotNone(match)
            order = match["cycle_position_to_vertex"]
            self.assertEqual(sorted(order), list(range(n)))
            for i, u in enumerate(order):
                self.assertEqual(set(graph[u]), {order[(i + s) % n] for s in range(1, degree + 1)})

    def test_invalid_or_incomplete_models_fail_closed(self):
        encoding = ShortGirthEncoding(21, 7, 3)
        graph = [[(u + s) % 21 for s in range(1, 8)] for u in range(21)]
        with self.assertRaises(ValueError):
            decode(encoding, model(encoding, graph))
        with self.assertRaises(ValueError):
            decode(encoding, "s SATISFIABLE\nv 1 0\n")
        positive = ShortGirthEncoding(22, 7, 3)
        graph = [[(u + s) % 22 for s in range(1, 8)] for u in range(22)]
        with patch("direction_exact_search.verify_graph_data", return_value={"algorithms_agree": False}):
            with self.assertRaises(ValueError):
                decode(positive, model(positive, graph))

    def test_nonregular_positive_is_not_mislabeled_as_circulant(self):
        graph = layered_nonregular_control()
        self.assertIsNone(recognize_circulant(graph, 8))
        encoding = ShortGirthEncoding(41, 8, 4)
        actual, verified = decode(encoding, model(encoding, graph))
        self.assertEqual(actual, graph)
        self.assertEqual(verified["bfs_girth"], 5)


if __name__ == "__main__":
    unittest.main()
