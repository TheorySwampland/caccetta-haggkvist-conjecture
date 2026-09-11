"""Independent finite oracle and malformed/boundary tests for verify.py.

Run: uv run --no-project python -m unittest discover -s work -p test_verify.py -v
"""

from collections import Counter
import copy
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import verify


def brute_simple_cycle_length(adjacency):
    """Enumerate vertex permutations, explicitly requiring distinct vertices."""
    n = len(adjacency)
    for length in range(1, n + 1):
        for cycle in itertools.permutations(range(n), length):
            # Every cycle has a unique rotation whose first vertex is smallest.
            if cycle[0] != min(cycle):
                continue
            if all(cycle[(i + 1) % length] in adjacency[cycle[i]] for i in range(length)):
                return length
    return None


def circulant(n, r):
    return {"n": n, "r": r, "adjacency": [[(u + step) % n for step in range(1, r + 1)] for u in range(n)]}


class CycleAlgorithmTest(unittest.TestCase):
    def assert_cycle_witness(self, adjacency, cycle):
        self.assertEqual(cycle[0], cycle[-1])
        self.assertEqual(len(set(cycle[:-1])), len(cycle) - 1)
        for source, target in zip(cycle, cycle[1:]):
            self.assertIn(target, adjacency[source])

    def test_all_loopless_digraphs_through_four_vertices(self):
        tested = 0
        distributions = {}
        for n in range(1, 5):
            possible_arcs = [(u, v) for u in range(n) for v in range(n) if u != v]
            distribution = Counter()
            for mask in range(1 << len(possible_arcs)):
                adjacency = [[] for _ in range(n)]
                for bit, (source, target) in enumerate(possible_arcs):
                    if mask & (1 << bit):
                        adjacency[source].append(target)
                expected = brute_simple_cycle_length(adjacency)
                witness = verify.bfs_shortest_cycle(adjacency)
                observed = None if witness is None else len(witness) - 1
                self.assertEqual(observed, expected, (n, mask, "BFS"))
                self.assertEqual(verify.boolean_matrix_girth(adjacency), expected, (n, mask, "matrix"))
                if witness is not None:
                    self.assert_cycle_witness(adjacency, witness)
                for bound in range(n + 1):
                    bounded_expected = expected if expected is not None and expected <= bound else None
                    self.assertEqual(verify.boolean_matrix_girth(adjacency, bound), bounded_expected, (n, mask, bound))
                distribution[expected] += 1
                tested += 1
            distributions[n] = dict(distribution)
        self.assertEqual(tested, 4165)
        self.assertEqual(distributions, {
            1: {None: 1},
            2: {None: 3, 2: 1},
            3: {None: 25, 2: 37, 3: 2},
            4: {None: 543, 2: 3367, 3: 180, 4: 6},
        })

    def test_bitsets_above_machine_word_width(self):
        adjacency = circulant(129, 1)["adjacency"]
        self.assertEqual(verify.boolean_matrix_girth(adjacency), 129)
        self.assertEqual(verify.boolean_matrix_girth(adjacency, 128), None)
        cycle = verify.bfs_shortest_cycle(adjacency)
        self.assertEqual(len(cycle) - 1, 129)
        self.assert_cycle_witness(adjacency, cycle)

    def test_empty_graph_and_dag_helpers(self):
        for adjacency in ([], [[]], [[1, 2], [2], []]):
            self.assertIsNone(verify.bfs_shortest_cycle(adjacency))
            self.assertIsNone(verify.boolean_matrix_girth(adjacency))

    def test_invalid_matrix_bound(self):
        for bound in (-1, True, 2.0, "2"):
            with self.subTest(bound=bound), self.assertRaises(ValueError):
                verify.boolean_matrix_girth([[1], [0]], bound)


class ValidationTest(unittest.TestCase):
    def test_reject_malformed_graphs(self):
        malformed = [
            None, [], {},
            {"n": 2, "r": 1},
            {"n": True, "r": 1, "adjacency": [[1], [0]]},
            {"n": 2.0, "r": 1, "adjacency": [[1], [0]]},
            {"n": 1, "r": 1, "adjacency": [[]]},
            {"n": 0, "r": 0, "adjacency": []},
            {"n": 2, "r": True, "adjacency": [[1], [0]]},
            {"n": 2, "r": 1.0, "adjacency": [[1], [0]]},
            {"n": 2, "r": 0, "adjacency": [[1], [0]]},
            {"n": 2, "r": -1, "adjacency": [[1], [0]]},
            {"n": 2, "r": 2, "adjacency": [[1], [0]]},
            {"n": 2, "r": 1, "adjacency": [[1]]},
            {"n": 2, "r": 1, "adjacency": [[1], [0], [0]]},
            {"n": 2, "r": 1, "adjacency": ((1,), (0,))},
            {"n": 2, "r": 1, "adjacency": [[1], (0,)]},
            {"n": 2, "r": 1, "adjacency": [[True], [0]]},
            {"n": 2, "r": 1, "adjacency": [[1.0], [0]]},
            {"n": 2, "r": 1, "adjacency": [["1"], [0]]},
            {"n": 2, "r": 1, "adjacency": [[-1], [0]]},
            {"n": 2, "r": 1, "adjacency": [[2], [0]]},
            {"n": 2, "r": 1, "adjacency": [[0], [0]]},
            {"n": 2, "r": 1, "adjacency": [[1, 1], [0]]},
            {"n": 2, "r": 1, "adjacency": [[], [0]]},
        ]
        for data in malformed:
            with self.subTest(data=data), self.assertRaises(verify.GraphValidationError):
                verify.verify_graph_data(data)

    def test_general_graph_can_have_digons_and_unequal_degrees(self):
        data = {"n": 3, "r": 1, "adjacency": [[1, 2], [0], [1]], "metadata": {"description": "allowed"}}
        report = verify.verify_graph_data(data)
        self.assertTrue(report["valid_graph"])
        self.assertEqual(report["digons"], [[0, 1]])
        self.assertFalse(report["outdegree"]["exactly_r"])
        self.assertEqual(report["bfs_girth"], 2)
        self.assertFalse(report["is_counterexample"])

    def test_ch77_requires_its_parameters_and_exact_degree(self):
        examples = [circulant(78, 7), circulant(77, 6), circulant(77, 8)]
        extra_arc = circulant(77, 7)
        extra_arc["adjacency"][0].append(8)
        examples.append(extra_arc)
        for data in examples:
            with self.subTest(n=data["n"], r=data["r"]), self.assertRaises(verify.GraphValidationError):
                verify.verify_graph_data(data, ch77=True)

    def test_no_mutation_of_input(self):
        data = circulant(8, 2)
        before = copy.deepcopy(data)
        verify.verify_graph_data(data)
        self.assertEqual(data, before)


class AcceptanceBoundaryTest(unittest.TestCase):
    def test_ch77_standard_circulant_has_forbidden_eleven_cycle(self):
        report = verify.verify_graph_data(circulant(77, 7), ch77=True)
        self.assertTrue(report["ch77_parameters_match"])
        self.assertEqual(report["arc_count"], 539)
        self.assertEqual(report["digon_count"], 0)
        self.assertEqual(report["ch_threshold"], 11)
        self.assertEqual(report["bfs_girth"], 11)
        self.assertEqual(report["boolean_matrix_girth"], 11)
        self.assertFalse(report["is_counterexample"])

    def test_n78_girth12_is_not_a_counterexample(self):
        report = verify.verify_graph_data(circulant(78, 7))
        self.assertTrue(report["valid_graph"])
        self.assertEqual(report["ch_threshold"], 12)
        self.assertEqual(report["bfs_girth"], 12)
        self.assertEqual(report["boolean_matrix_girth"], 12)
        self.assertFalse(report["no_cycle_at_or_below_ch_threshold"])
        self.assertFalse(report["is_counterexample"])
        self.assertFalse(report["is_ch77_counterexample"])

    def test_degree_one_cycle_and_degree_n_minus_one(self):
        for n, r, expected_girth in ((2, 1, 2), (11, 1, 11), (7, 6, 2)):
            report = verify.verify_graph_data(circulant(n, r))
            self.assertEqual(report["bfs_girth"], expected_girth)
            self.assertEqual(report["boolean_matrix_girth"], expected_girth)
            self.assertFalse(report["is_counterexample"])

    def test_algorithm_disagreement_prevents_acceptance(self):
        with patch.object(verify, "boolean_matrix_girth", return_value=99):
            report = verify.verify_graph_data(circulant(3, 1))
        self.assertFalse(report["algorithms_agree"])
        self.assertFalse(report["is_counterexample"])


class FileAndCliTest(unittest.TestCase):
    def test_raw_and_canonical_digest_binding(self):
        first = circulant(6, 2)
        second = copy.deepcopy(first)
        second["adjacency"] = [list(reversed(row)) for row in second["adjacency"]]
        second["metadata"] = "different serialization, same graph"
        with tempfile.TemporaryDirectory() as tmp:
            paths = [Path(tmp) / "first.json", Path(tmp) / "second.json"]
            reports = []
            for path, data in zip(paths, (first, second)):
                raw = (json.dumps(data, indent=2) + "\n").encode("utf-8")
                path.write_bytes(raw)
                report = verify.verify_file(path)
                self.assertEqual(report["raw_file_sha256"], hashlib.sha256(raw).hexdigest())
                reports.append(report)
            self.assertNotEqual(reports[0]["raw_file_sha256"], reports[1]["raw_file_sha256"])
            self.assertEqual(reports[0]["canonical_adjacency_sha256"], reports[1]["canonical_adjacency_sha256"])
            canonical = json.dumps([sorted(row) for row in first["adjacency"]], separators=(",", ":")).encode("utf-8")
            self.assertEqual(reports[0]["canonical_adjacency_sha256"], hashlib.sha256(canonical).hexdigest())

    def test_file_parser_rejects_ambiguous_or_nonstandard_json(self):
        bad_files = [
            b'{"n":2,"n":3,"r":1,"adjacency":[[1],[0]]}',
            b'{"n":2,"r":1,"adjacency":[[1],[0]],"metadata":NaN}',
            b'{"n":2,"r":1,"adjacency":[[1],[0]],"metadata":Infinity}',
            b'{"n":2,',
            b'\xff',
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "graph.json"
            for raw in bad_files:
                with self.subTest(raw=raw), self.assertRaises(verify.GraphValidationError):
                    path.write_bytes(raw)
                    verify.verify_file(path)

    def test_cli_reports_valid_rejection_and_malformed_input(self):
        script = Path(verify.__file__)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "graph.json"
            output = Path(tmp) / "report.json"
            path.write_text(json.dumps(circulant(3, 1)), encoding="utf-8")
            process = subprocess.run([sys.executable, str(script), str(path), "--output", str(output)], capture_output=True, text=True, check=False)
            self.assertEqual(process.returncode, 0, process.stderr)
            report = json.loads(process.stdout)
            self.assertEqual(report, json.loads(output.read_text(encoding="utf-8")))
            self.assertEqual(report["verdict"], "not_counterexample")
            path.write_text("{}", encoding="utf-8")
            process = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True, check=False)
            self.assertEqual(process.returncode, 2)
            report = json.loads(process.stdout)
            self.assertFalse(report["valid_graph"])
            self.assertFalse(report["is_counterexample"])

    def test_cli_refuses_to_overwrite_input(self):
        script = Path(verify.__file__)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "graph.json"
            original = json.dumps(circulant(3, 1))
            path.write_text(original, encoding="utf-8")
            hardlink = Path(tmp) / "hardlink.json"
            hardlink.hardlink_to(path)
            symlink = Path(tmp) / "symlink.json"
            symlink.symlink_to(path)
            for output in (path, hardlink, symlink):
                with self.subTest(output=output):
                    process = subprocess.run([sys.executable, str(script), str(path), "--output", str(output)], capture_output=True, text=True, check=False)
                    self.assertEqual(process.returncode, 2)
                    self.assertEqual(path.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
