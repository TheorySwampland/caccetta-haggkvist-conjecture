"""Three fixed controls for induced support in a finite Cayley ambient graph.

This program contains no optimizer or candidate/support/parameter search.
The output path is reserved before any graph construction or verification.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from verify import canonical_adjacency_sha256, verify_graph_data


HERE = Path(__file__).resolve().parent
RUNTIME_TARGET_SECONDS = 5
SOURCE_NAMES = [
    "direction_cayley_support.md",
    "direction_cayley_support.py",
    "verify.py",
    "structure.md",
]


def graph_record(adjacency, expected_girth):
    """Pass complete adjacency to the pre-existing two-algorithm verifier."""
    degree = min(map(len, adjacency))
    verification = verify_graph_data({
        "n": len(adjacency), "r": degree, "adjacency": adjacency,
    })
    assert verification["valid_graph"]
    assert verification["algorithms_agree"]
    assert verification["bfs_girth"] == expected_girth
    assert verification["boolean_matrix_girth"] == expected_girth
    assert verification["digon_count"] == 0
    assert not verification["is_counterexample"]
    return {
        "n": len(adjacency),
        "adjacency": adjacency,
        "canonical_adjacency_sha256": canonical_adjacency_sha256(adjacency),
        "verification": verification,
    }


def certificate(adjacency, primal, dual):
    """Check an explicit exact cover and dual, without finding either."""
    n = len(adjacency)
    assert len(primal) == len(dual) == n
    assert all(x >= 0 for x in primal + dual)
    rows = [sum((primal[v] for v in row), Fraction()) for row in adjacency]
    columns = [Fraction() for _ in adjacency]
    for u, row in enumerate(adjacency):
        for v in row:
            columns[v] += dual[u]
    assert all(value >= 1 for value in rows)
    assert all(value <= 1 for value in columns)
    assert sum(primal) == sum(dual)
    return {
        "primal": list(map(str, primal)),
        "dual": list(map(str, dual)),
        "row_mass": list(map(str, rows)),
        "column_dual_mass": list(map(str, columns)),
        "exact_tau": str(sum(primal)),
    }


def retained_record(adjacency, support, weights, expected_girth):
    assert support == sorted(set(support))
    assert len(weights) == len(adjacency)
    assert support == [v for v, weight in enumerate(weights) if weight > 0]
    relabel = {old: new for new, old in enumerate(support)}
    retained = [
        sorted(relabel[v] for v in adjacency[u] if v in relabel)
        for u in support
    ]
    result = graph_record(retained, expected_girth)
    ambient_rows = [sum(weights[v] for v in row) for row in adjacency]
    retained_weights = [Fraction(weights[u]) for u in support]
    result.update({
        "original_vertex_labels": support,
        "ambient_support_weights": weights,
        "ambient_row_mass": ambient_rows,
        "ambient_row_mass_histogram": {
            str(value): count for value, count in sorted(Counter(ambient_rows).items())
        },
        "all_ambient_rows_feasible": all(value >= 1 for value in ambient_rows),
        "constant_convolution_equals_one": all(value == 1 for value in ambient_rows),
        "positive_support_weights": list(map(str, retained_weights)),
        "inherited_total": str(sum(retained_weights)),
        "actual_girth_threshold": expected_girth - 1,
        "reaches_actual_girth_threshold": sum(retained_weights) <= expected_girth - 1,
        "cover_certificate": certificate(
            retained, retained_weights, [Fraction(1) for _ in support],
        ),
    })
    assert not result["reaches_actual_girth_threshold"]
    return result


def embedded_cycle(k, h, expected_order):
    """Instantiate the proved construction once for a frozen directed cycle."""
    assert (k, h, expected_order) in ((4, 4, 64), (5, 4, 256))
    basis = [tuple(int(i == j) for j in range(k)) for i in range(k)]
    points = [tuple((u - v) % h for u, v in zip(e, basis[0])) for e in basis]
    generators = sorted({
        tuple((u - v) % h for u, v in zip(basis[(i + 1) % k], basis[i]))
        for i in range(k)
    })
    # The first k-1 coordinates specify the final zero-sum coordinate uniquely.
    states = [prefix + ((-sum(prefix)) % h,) for prefix in product(range(h), repeat=k - 1)]
    index = {state: i for i, state in enumerate(states)}
    assert len(states) == expected_order == h ** (k - 1)
    assert len(index) == expected_order
    assert len(generators) == k
    assert all(sum(state) % h == 0 for state in states)
    adjacency = [
        sorted(index[tuple((a + b) % h for a, b in zip(state, generator))]
               for generator in generators)
        for state in states
    ]
    point_labels = [index[point] for point in points]
    for i, label in enumerate(point_labels):
        assert [j for j, target in enumerate(point_labels) if target in adjacency[label]] == [(i + 1) % k]
    support = sorted(point_labels)
    weights = [int(v in support) for v in range(expected_order)]
    ambient = graph_record(adjacency, h)
    ambient["cover_certificate"] = certificate(
        adjacency,
        [Fraction(1, k) for _ in states],
        [Fraction(1, k) for _ in states],
    )
    retained = retained_record(adjacency, support, weights, k)
    assert not retained["all_ambient_rows_feasible"]
    assert all(retained["ambient_row_mass"][v] == 1 for v in support)
    assert sum(retained["ambient_row_mass"]) == k * k
    return {
        "name": f"directed_cycle_{k}_embedded_at_exponent_{h}",
        "parameters": {"base_order": k, "exponent": h},
        "vertex_coordinates": states,
        "generator_coordinates": generators,
        "embedded_point_labels_in_base_order": point_labels,
        "base_adjacency": [[(i + 1) % k] for i in range(k)],
        "ambient": ambient,
        "retained": retained,
    }


def constant_convolution_control():
    adjacency = [sorted(((i + 1) % 12, (i + 4) % 12)) for i in range(12)]
    support = [0, 1, 2, 6, 7, 8]
    weights = [int(v in support) for v in range(12)]
    ambient = graph_record(adjacency, 3)
    ambient["cover_certificate"] = certificate(
        adjacency, list(map(Fraction, weights)), [Fraction(1, 2) for _ in adjacency],
    )
    retained = retained_record(adjacency, support, weights, 6)
    assert retained["ambient_row_mass"] == [1] * 12
    assert retained["constant_convolution_equals_one"]
    assert retained["adjacency"] == [[1], [2], [3], [4], [5], [0]]
    zero_frequencies = [j for j in range(12) if (3 * j) % 12 == 6]
    assert zero_frequencies == [2, 6, 10]
    residue_chains = [[j + 3 * step for step in range(4)] for j in range(3)]
    assert sorted(v for chain in residue_chains for v in chain) == list(range(12))
    for chain in residue_chains:
        assert [weights[v] for v in chain] == [1, 0, 1, 0]
    assert all(weights[j] + weights[(j + 3) % 12] == 1 for j in range(12))
    return {
        "name": "cyclic_order_12_steps_1_4_optimal_support",
        "parameters": {"group": "Z_12", "generators": [1, 4]},
        "ambient": ambient,
        "retained": retained,
        "character_condition": {
            "zero_frequency_congruence": "3*j = 6 mod 12",
            "zero_frequencies": zero_frequencies,
            "nullity": 3,
            "nullity_proof": "Three disjoint length-four residue chains, each with one independent alternating parameter.",
            "optimal_cover_equation": "x_j + x_(j+3) = 1 for every j mod 12",
            "residue_chains": residue_chains,
            "parameter_domain": "[0,1]^3",
            "supplied_parameters": [1, 1, 1],
            "numerical_complex_arithmetic": False,
        },
    }


def report():
    started = perf_counter()
    controls = [
        embedded_cycle(4, 4, 64),
        embedded_cycle(5, 4, 256),
        constant_convolution_control(),
    ]
    source_hashes = {name: sha256((HERE / name).read_bytes()).hexdigest() for name in SOURCE_NAMES}
    elapsed = round(perf_counter() - started, 6)
    assert elapsed < RUNTIME_TARGET_SECONDS, "The fixed computation exceeded its runtime target."
    return {
        "schema_version": 1,
        "status": "verified_fixed_control",
        "verified": True,
        "scope": "Three frozen theorem/scope controls; no candidate construction, optimization, benchmark improvement, or family exclusion beyond the proved statements.",
        "theorem": {
            "hypothesis": "h >= 3; finite simple loopless D has at least one arc and no directed cycle shorter than h.",
            "conclusion": "D embeds induced in a finite abelian Cayley graph of order h^(|D|-1) and girth exactly h.",
            "arbitrary_order_status": "Established by the note's proof; these finite controls are corroboration only.",
            "novelty_claim": False,
            "full_ch_construction_reduction_benefit_claimed": False,
        },
        "control": controls,
        "primary_source": {
            "author": "Yahya Ould Hamidoune",
            "title": "On the size of spheres of relations with a transitive group of automorphisms",
            "version": "arXiv:math/0603504v1",
            "url": "https://arxiv.org/pdf/math/0603504v1",
            "accessed": "2026-09-12",
            "location": "Corollary 6, PDF page 5",
            "statement_used": "A finite loopless vertex-transitive digraph of order n, positive outdegree d and girth g satisfies n >= 1+d(g-1).",
            "read_scope": "Statement and displayed derivation from the preceding growth corollary; earlier connectivity results not independently reproved.",
        },
        "decision": {
            "counterexample_found": False,
            "benchmark_improvement": False,
            "new_first_construction_selected": False,
            "arbitrary_induced_support_excluded": False,
            "arbitrary_arc_deletion_excluded": False,
            "complete_full_positive_blowup_cannot_beat_ambient_girth_threshold": True,
            "optimal_ambient_cover_satisfies_all_row_equalities": True,
            "optimal_cover_support_can_have_larger_actual_girth": True,
        },
        "computation": {
            "fixed_control_count": 3,
            "complete_graph_verifications": 6,
            "ambient_orders": [64, 256, 12],
            "retained_orders": [4, 5, 6],
            "graph_family_search": False,
            "support_search": False,
            "covering_lp_calls": 0,
            "solver_calls": 0,
            "graph_catalogue_used": False,
            "independent_cycle_algorithms": ["BFS", "Boolean matrix powers"],
            "seconds": elapsed,
            "runtime_target_seconds": RUNTIME_TARGET_SECONDS,
        },
        "source_sha256": source_hashes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.check:
        saved = json.loads(Path(__file__).with_suffix(".json").read_text())
        assert saved["status"] == "verified_fixed_control"
        result = report()
        result["computation"]["seconds"] = saved["computation"]["seconds"]
        assert json.loads(json.dumps(result)) == saved
    else:
        # Reserve before any construction/check, so an existing path costs no run.
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(json.dumps({"status": "reserved_not_completed"}) + "\n")
            handle.flush()
            try:
                result = report()
            except Exception as error:
                handle.seek(0)
                handle.truncate()
                handle.write(json.dumps({
                    "status": "failed_fixed_control",
                    "verified": False,
                    "error_type": type(error).__name__,
                    "error": str(error),
                }, indent=2) + "\n")
                raise
            handle.seek(0)
            handle.truncate()
            handle.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "verified": True,
        "fixed_control_count": 3,
        "ambient_girth": [4, 4, 3],
        "retained_girth": [4, 5, 6],
        "counterexample_found": False,
        "covering_lp_calls": 0,
        "seconds": result["computation"]["seconds"],
    }))


if __name__ == "__main__":
    main()
