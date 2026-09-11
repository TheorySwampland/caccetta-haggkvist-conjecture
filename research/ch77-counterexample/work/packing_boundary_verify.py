"""Independently reconstruct the complete packing-boundary case g=6, n=10.

Run from the unit directory:
    uv run work/packing_boundary_verify.py work/packing_boundary_result.json \
        --output work/packing_boundary_verification.json

No generator helper is imported. Outside DAGs are reconstructed from every
oriented four-vertex graph; distances use Floyd-Warshall; entry compatibility
uses direct modular inequalities. Packing uses exhaustive six-row subsets,
not the generator's competition-graph vertex-cover search. Per-DAG model and
certificate counts are compared; the generator's cover-dependent certificate
stream digests are not replayed. No incomplete parameter case is run.
"""

from __future__ import annotations

import argparse
import hashlib
from itertools import combinations, permutations, product
import json
from pathlib import Path
import platform
import sys
import time


GIRTH, ORDER, OUTSIDE = 6, 10, 4
UNIVERSE = (1 << GIRTH) - 1
PERMUTATIONS = tuple(permutations(range(OUTSIDE)))
SUBSETS = tuple(combinations(range(ORDER), GIRTH))
ENTRY = tuple(tuple(i for i in range(GIRTH) if mask >> i & 1) for mask in range(1 << GIRTH))


class VerificationError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise VerificationError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise VerificationError(f"Nonstandard JSON numeric constant: {value}")


def canonical_dag_key(arcs):
    """Canonical tuple of adjacency-row masks under all outside permutations."""
    return min(
        tuple(sum(1 << label[v] for u, v in arcs if label[u] == row) for row in range(OUTSIDE))
        for label in PERMUTATIONS
    )


def independent_dag_classes():
    """Enumerate all orientations, then remove sources to test acyclicity."""
    pairs = tuple(combinations(range(OUTSIDE), 2))
    classes = set()
    labeled_count = 0
    for states in product(range(3), repeat=len(pairs)):
        arcs = []
        for (u, v), state in zip(pairs, states):
            if state == 1:
                arcs.append((u, v))
            elif state == 2:
                arcs.append((v, u))
        remaining = set(range(OUTSIDE))
        while remaining:
            roots = {v for v in remaining if not any(u in remaining and w == v for u, w in arcs)}
            if not roots:
                break
            remaining -= roots
        if not remaining:
            labeled_count += 1
            classes.add(canonical_dag_key(arcs))
    require(labeled_count == 543 and len(classes) == 31, "Independent four-vertex DAG reconstruction failed.")
    return classes


def allowed_exit(mask, length):
    return sum(
        1 << target for target in range(GIRTH)
        if all(1 <= (target - source) % GIRTH <= length for source in ENTRY[mask])
    )


def six_disjoint_rows(rows):
    """Search every six-row subset until one has disjoint target sets.

    Sorting only changes search order. Each combination chooses six distinct
    row positions; their neighborhoods are checked directly by set union.
    """
    ranked = sorted(rows, key=int.bit_count)
    for choice in SUBSETS:
        used = 0
        for row in choice:
            if used & ranked[row]:
                break
            used |= ranked[row]
        else:
            return True
    return False


def read_arcs(record):
    values = record["outside_arc"]
    require(type(values) is list, "Outside arc collection must be a list.")
    arcs = []
    for pair in values:
        require(type(pair) is list and len(pair) == 2, "Each outside arc must have two endpoints.")
        require(all(type(v) is int and 0 <= v < OUTSIDE for v in pair), "Outside endpoint out of range.")
        require(pair[0] != pair[1], "Outside self-loop.")
        arcs.append(tuple(pair))
    require(len(arcs) == len(set(arcs)), "Duplicate outside arc.")
    return arcs


def reconstruct_one_dag(record, arcs, deadline):
    distance = [[0 if u == v else 99 for v in range(OUTSIDE)] for u in range(OUTSIDE)]
    for u, v in arcs:
        distance[u][v] = 1
    for via in range(OUTSIDE):
        for u in range(OUTSIDE):
            for v in range(OUTSIDE):
                distance[u][v] = min(distance[u][v], distance[u][via] + distance[via][v])
    sources = {u for u in range(OUTSIDE) if not any(v == u for _, v in arcs)}
    sinks = {u for u in range(OUTSIDE) if not any(v == u for v, _ in arcs)}
    domains = []
    for u in range(OUTSIDE):
        domain = {}
        for mask in range(int(u in sources), 1 << GIRTH):
            exits = tuple(
                allowed_exit(mask, distance[u][v] + 2) if distance[u][v] < 99 else UNIVERSE
                for v in range(OUTSIDE)
            )
            if all(exits[v] for v in sinks):
                domain[mask] = exits
        domains.append(domain)
    anchor = max(sources, key=lambda u: (len(domains[u]), -u))
    domains[anchor] = {
        mask: exits for mask, exits in domains[anchor].items()
        if mask == min(sum(1 << ((i + shift) % GIRTH) for i in ENTRY[mask]) for shift in range(GIRTH))
    }
    require(type(record["rotation_anchor"]) is int and anchor == record["rotation_anchor"], "Rotation anchor mismatch.")
    sizes = record["candidate_count"]
    require(type(sizes) is list and all(type(value) is int for value in sizes), "Invalid candidate counts.")
    require([len(domain) for domain in domains] == sizes, "Candidate-domain count mismatch.")

    # Natural outside-label order after the anchor differs from the generator's
    # minimum-domain ordering. Both enumerate the entire admissible product.
    order = [anchor] + [u for u in range(OUTSIDE) if u != anchor]
    count = 0
    stack = [(0, (0,) * OUTSIDE, (UNIVERSE,) * OUTSIDE)]
    while stack:
        depth, entry, exits = stack.pop()
        if depth < OUTSIDE:
            u = order[depth]
            for mask, domain in domains[u].items():
                updated = tuple(a & b for a, b in zip(exits, domain))
                if all(updated[v] for v in sinks):
                    assigned = list(entry)
                    assigned[u] = mask
                    stack.append((depth + 1, tuple(assigned), updated))
            continue
        rows = [1 << ((i + 1) % GIRTH) for i in range(GIRTH)] + list(exits)
        for u, mask in enumerate(entry):
            for i in ENTRY[mask]:
                rows[i] |= 1 << (GIRTH + u)
        for u, v in arcs:
            rows[GIRTH + u] |= 1 << (GIRTH + v)
        require(six_disjoint_rows(rows), f"Six-row packing fails: arcs={arcs}, entries={entry}, exits={exits}")
        count += 1
        if count % 256 == 0:
            require(time.monotonic() < deadline, "Independent reconstruction exceeded its runtime bound.")
    for key in ("maximal_graph", "packing_certificate"):
        expected = record["count"][key]
        require(type(expected) is int and count == expected, f"Per-DAG {key} count mismatch.")
    return {"outside_arc": [list(arc) for arc in arcs], "rotation_anchor": anchor, "model_count": count,
            "six_row_packing_verified": True}


def verify_file(path, source=None, seconds=25):
    path = Path(path)
    source = Path(source) if source is not None else path.with_name("packing_boundary.py")
    raw = path.read_bytes()
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object, parse_constant=reject_constant)
    source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    require(source_hash == data["script_sha256"], "Generator source SHA-256 mismatch.")
    selected = [case for case in data["case"] if (case["girth"], case["order"]) == (GIRTH, ORDER)]
    require(len(selected) == 1, "Expected exactly one stored case g=6, n=10.")
    case = selected[0]
    require(case["complete"] is True and case["outside_count"] == OUTSIDE, "Required case is incomplete or malformed.")
    records = case["dag"]
    require(type(records) is list and len(records) == 31 and case["dag_class_count"] == 31, "DAG class count mismatch.")
    arcs = [read_arcs(record) for record in records]
    keys = [canonical_dag_key(value) for value in arcs]
    require(len(set(keys)) == len(keys), "Repeated outside DAG isomorphism class.")
    require(set(keys) == independent_dag_classes(), "Stored DAG classes are not complete.")
    deadline = time.monotonic() + seconds
    verified = []
    for record, values in zip(records, arcs):
        require(record["complete"] is True and record["packing_defect"] is None, "A stored DAG class is incomplete or has a defect.")
        verified.append(reconstruct_one_dag(record, values, deadline))
    count = sum(record["model_count"] for record in verified)
    require(type(case["maximal_graph_count"]) is int and count == case["maximal_graph_count"] == 98142,
            "Complete-case model count mismatch.")
    return {
        "status": "pass",
        "scope": "Independent complete reconstruction of girth6/order10 only; no incomplete case is run.",
        "girth": GIRTH, "order": ORDER, "outside_vertex_count": OUTSIDE,
        "dag_class_count": len(keys), "model_count": count,
        "packing_oracle": "Exhaustive six-row subsets with direct target-disjointness checks.",
        "input_file": str(path), "input_sha256": hashlib.sha256(raw).hexdigest(),
        "generator_file": str(source), "generator_sha256": source_hash,
        "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "python_version": platform.python_version(), "dag": verified,
    }


def same_file(left, right):
    return left.resolve() == right.resolve() or (left.exists() and right.exists() and left.samefile(right))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    parser.add_argument("--source", type=Path, help="generator source, default: beside the result")
    parser.add_argument("--seconds", type=float, default=25, help="bound for the fixed-case reconstruction")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 0 < args.seconds <= 120:
        parser.error("--seconds must be positive and at most 120")
    source = args.source or args.result.with_name("packing_boundary.py")
    if args.output and any(same_file(args.output, path) for path in (args.result, source, Path(__file__))):
        parser.error("Output must not overwrite the input, generator, or verifier.")
    try:
        report = verify_file(args.result, source, args.seconds)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "fail", "error": str(exc)}))
        return 2
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
        print(json.dumps({key: report[key] for key in ("status", "girth", "order", "dag_class_count", "model_count")}))
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
