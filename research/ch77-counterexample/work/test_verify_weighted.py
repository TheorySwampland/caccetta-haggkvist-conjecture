"""Acceptance tests independent of the weighted SAT encoding.

Run from the unit directory: uv run python -m unittest discover -s work -p test_verify_weighted.py -v
"""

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
import verify_weighted as weighted


def cycle_data(n=3, weight=1, r=1, target_n=None):
    return {"n": n, "adjacency": [[(i + 1) % n] for i in range(n)], "weights": [weight] * n, "r": r, "target_n": n * weight if target_n is None else target_n, "girth": n}


class WeightedValidationTest(unittest.TestCase):
    def test_invalid_weight_and_parameter_types(self):
        changes = [
            ("weights", [True, 1, 1]), ("weights", [1.0, 1, 1]),
            ("weights", ["1", 1, 1]), ("weights", [0, 1, 1]),
            ("weights", [-1, 1, 1]), ("weights", [1, 1]),
            ("weights", (1, 1, 1)), ("n", True), ("n", 4),
            ("r", True), ("r", 1.0), ("r", 0), ("r", 3),
            ("target_n", True), ("target_n", 3.0), ("target_n", 2),
            ("girth", True), ("girth", 1), ("girth", None),
        ]
        for key, value in changes:
            with self.subTest(key=key, value=value), self.assertRaises(verify.GraphValidationError):
                data = cycle_data()
                data[key] = value
                weighted.verify_weighted_data(data)

    def test_base_validation_and_insufficient_weighted_degree(self):
        for adjacency in ([[0], [2], [0]], [[1, 1], [2], [0]], [[True], [2], [0]], [[3], [2], [0]], [[1], [], [0]], [[1], (2,), [0]]):
            with self.subTest(adjacency=adjacency), self.assertRaises(verify.GraphValidationError):
                data = cycle_data()
                data["adjacency"] = adjacency
                weighted.verify_weighted_data(data)
        data = cycle_data()
        data["r"] = 2
        with self.assertRaises(verify.GraphValidationError):
            weighted.verify_weighted_data(data)

    def test_missing_fields_and_nonobject(self):
        for data in (None, [], {}, {"adjacency": []}):
            with self.subTest(data=data), self.assertRaises(verify.GraphValidationError):
                weighted.verify_weighted_data(data)
        for key in ("adjacency", "weights", "r", "target_n"):
            data = cycle_data()
            del data[key]
            with self.subTest(key=key), self.assertRaises(verify.GraphValidationError):
                weighted.verify_weighted_data(data)

    def test_n_optional_and_demand_larger_than_base_degree(self):
        data = cycle_data(3, 3, 3)
        del data["n"]
        report = weighted.verify_weighted_data(data)
        self.assertTrue(report["valid_construction"])
        self.assertEqual(report["expanded_n"], 9)
        self.assertEqual(report["weighted_outdegrees"], [3, 3, 3])
        self.assertFalse(report["is_counterexample"])


class ConstructionTest(unittest.TestCase):
    def test_nonregular_base_expansion_and_thinning(self):
        data = {"adjacency": [[1, 2], [0], [1]], "weights": [2, 3, 1], "r": 2, "target_n": 6}
        before = copy.deepcopy(data)
        expanded = weighted.expand_graph(data["adjacency"], data["weights"], 2)
        self.assertEqual(expanded["adjacency"], [[2, 3, 4, 5], [2, 3, 4, 5], [0, 1], [0, 1], [0, 1], [2, 3, 4]])
        report = weighted.verify_weighted_data(data)
        self.assertEqual(report["weighted_outdegrees"], [4, 2, 3])
        self.assertEqual(report["graph"]["adjacency"], [[2, 3], [2, 3], [0, 1], [0, 1], [0, 1], [2, 3]])
        self.assertEqual(report["expanded_verification"]["bfs_girth"], 2)
        self.assertTrue(report["graph_verification"]["outdegree"]["exactly_r"])
        self.assertEqual(data, before)

    def test_all_positive_three_vertex_base_expansions(self):
        # Independent product definition of blow-up arcs, over every positive-
        # outdegree loopless three-vertex base and weights in {1,2}.
        arcs = [(u, v) for u in range(3) for v in range(3) if u != v]
        checked = 0
        for mask in range(1 << len(arcs)):
            adjacency = [[] for _ in range(3)]
            for bit, (u, v) in enumerate(arcs):
                if mask >> bit & 1:
                    adjacency[u].append(v)
            if not all(adjacency):
                continue
            for weights in itertools.product((1, 2), repeat=3):
                labels = [base for base, count in enumerate(weights) for _ in range(count)]
                expected = [[j for j, b in enumerate(labels) if b in adjacency[a]] for a in labels]
                expanded = weighted.expand_graph(adjacency, list(weights), 1)
                self.assertEqual(expanded["adjacency"], expected)
                report = weighted.verify_weighted_data({"adjacency": adjacency, "weights": list(weights), "r": 1, "target_n": sum(weights)})
                self.assertEqual(report["base_verification"]["boolean_matrix_girth"], report["expanded_verification"]["boolean_matrix_girth"])
                self.assertFalse(report["is_counterexample"])
                checked += 1
        self.assertEqual(checked, 216)

    def test_weight_capping_preserves_demands_without_changing_expansion(self):
        data = cycle_data(3, 8, 7)
        data["weights"] = [8, 9, 10]
        data["target_n"] = 27
        report = weighted.verify_weighted_data(data)
        self.assertEqual(report["capped_weights"], [7, 7, 7])
        self.assertEqual(report["capped_weighted_outdegrees"], [7, 7, 7])
        self.assertEqual(report["expanded_n"], 27)
        self.assertEqual(report["graph"]["n"], 27)

    def test_padding_primitive_preserves_cycles_and_creates_only_new_tails(self):
        graph = {"n": 3, "r": 1, "adjacency": [[1], [2], [0]]}
        padded = weighted.pad_graph(graph, 6)
        self.assertEqual(padded["adjacency"], [[1], [2], [0], [0], [0], [0]])
        self.assertEqual(graph["n"], 3)
        report = verify.verify_graph_data(padded)
        self.assertEqual(report["bfs_girth"], 3)
        self.assertEqual(report["boolean_matrix_girth"], 3)
        self.assertFalse(report["is_counterexample"])


class AcceptanceTest(unittest.TestCase):
    def test_cycle12_weight7_positive_control(self):
        report = weighted.verify_weighted_data(cycle_data(12, 7, 7), pad=True)
        self.assertTrue(report["valid_construction"])
        self.assertTrue(report["meets_required_girth"])
        self.assertEqual(report["graph"]["n"], 84)
        self.assertEqual(report["graph_verification"]["bfs_girth"], 12)
        self.assertEqual(report["graph_verification"]["ch_threshold"], 12)
        self.assertFalse(report["is_counterexample"])
        self.assertFalse(report["is_ch77_counterexample"])
        self.assertFalse(report["is_target_counterexample"])

    def test_ceiling_jump_and_integer_arithmetic(self):
        self.assertTrue(weighted.padding_preserves_counterexample(12, 77, 7))
        self.assertFalse(weighted.padding_preserves_counterexample(12, 78, 7))
        self.assertFalse(weighted.padding_preserves_counterexample(12, 84, 7))
        r = 10**20 + 1
        self.assertTrue(weighted.padding_preserves_counterexample(12, 11 * r, r))
        self.assertFalse(weighted.padding_preserves_counterexample(12, 11 * r + 1, r))

    def test_unsafe_requested_padding_is_not_performed(self):
        report = weighted.verify_weighted_data(cycle_data(3, target_n=4), pad=True)
        self.assertEqual(report["graph"]["n"], 3)
        self.assertEqual(report["padding"]["added_vertex_count"], 0)
        self.assertEqual(report["padding"]["reason"], "target_ceiling_does_not_certify_a_counterexample")
        self.assertFalse(report["is_target_counterexample"])

    def test_false_girth_claim_fails_model_acceptance(self):
        data = cycle_data()
        data["girth"] = 12
        report = weighted.verify_weighted_data(data)
        self.assertTrue(report["valid_construction"])
        self.assertFalse(report["meets_required_girth"])
        self.assertFalse(report["satisfies_declared_model"])
        self.assertFalse(report["is_counterexample"])

    def test_algorithm_disagreement_fails_closed(self):
        with patch.object(verify, "boolean_matrix_girth", return_value=99):
            with self.assertRaises(weighted.WeightedVerificationError):
                weighted.verify_weighted_data(cycle_data())


class FileTest(unittest.TestCase):
    def test_export_and_input_hash_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "weighted.json"
            output = Path(tmp) / "graph.json"
            raw = (json.dumps(cycle_data(), indent=2) + "\n").encode()
            source.write_bytes(raw)
            report = weighted.verify_weighted_file(source)
            self.assertEqual(report["weighted_input_sha256"], hashlib.sha256(raw).hexdigest())
            with self.assertRaises(weighted.WeightedValidationError):
                weighted.write_verified_graph(report, source)
            emitted = weighted.write_verified_graph(report, output)
            self.assertEqual(json.loads(output.read_text()), report["graph"])
            self.assertEqual(emitted["raw_file_sha256"], report["graph_json_sha256"])
            self.assertEqual(emitted["canonical_adjacency_sha256"], report["graph_verification"]["canonical_adjacency_sha256"])
            report["graph"]["adjacency"][0] = [2]
            with self.assertRaises(weighted.WeightedVerificationError):
                weighted.write_verified_graph(report, output)

    def test_strict_json_parser(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            for raw in (b'{"r":1,"r":2}', b'{"extra":NaN}', b'\xff', b'{'):
                path.write_bytes(raw)
                with self.subTest(raw=raw), self.assertRaises(verify.GraphValidationError):
                    weighted.verify_weighted_file(path)

    def test_cli_graph_and_report_and_alias_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "weighted.json"
            graph = Path(tmp) / "graph.json"
            output = Path(tmp) / "report.json"
            source.write_text(json.dumps(cycle_data()))
            cmd = [sys.executable, weighted.__file__, str(source), "--graph-output", str(graph), "--output", str(output)]
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report, json.loads(output.read_text()))
            self.assertEqual(report["graph"], json.loads(graph.read_text()))
            self.assertFalse(report["is_counterexample"])
            link = Path(tmp) / "link.json"
            link.hardlink_to(source)
            original = source.read_bytes()
            result = subprocess.run([sys.executable, weighted.__file__, str(source), "--output", str(link)], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(source.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
