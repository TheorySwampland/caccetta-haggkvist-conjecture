"""One deterministic positive-core construction, with no optimizer or search."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import platform
import signal
import sys
import time


PATH = Path(__file__)
DEST = PATH.with_suffix(".json")


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def mask(vertices):
    answer = 0
    for v in vertices:
        answer |= 1 << v
    return answer


def literal_h3():
    rows = [{(v + 1) % 4} for v in range(4)]
    cuts = [{(v - 1) % 4} for v in range(4)]
    for _ in range(2):
        previous = [set(row) for row in rows]
        for owner, row in enumerate(previous):
            first = len(rows)
            rows[owner].add(first)
            for j in range(4):
                rows.append(row | {first + (j + 1) % 4})
                cuts.append({owner, first + 3} if j == 0 else {first + j - 1})
    assert len(rows) == len(cuts) == 100
    return [sorted(row) for row in rows], [sorted(cut) for cut in cuts]


def deletion_j():
    """Symmetric cross-copy deletions; a diagonal here is not a graph loop."""
    edges = set()
    a = list(range(4))
    b = [4 + 4 * i for i in range(4)]
    c = [[5 + 4 * i + t for t in range(3)] for i in range(4)]
    p = [[20 + 4 * (5 * i + t) for t in range(5)] for i in range(4)]
    q = [[21 + 4 * ((15 * i + t) // 3) + (15 * i + t) % 3
          for t in range(15)] for i in range(4)]
    all_labels = a + b + sum(c, []) + sum(p, []) + sum(q, [])
    assert sorted(all_labels) == list(range(100))

    def undirected(u, v):
        edges.add((u, v))
        edges.add((v, u))

    for i in range(4):
        for v in q[i]:
            undirected(a[i], v)
        for v in p[i]:
            undirected(v, a[i])
            undirected(v, a[(i + 1) % 4])
        undirected(b[i], b[i])
        for other in range(4):
            if i != other:
                for v in c[other]:
                    undirected(b[i], v)
    circle = sum(c, [])
    for i, v in enumerate(circle):
        undirected(v, circle[(i + 1) % 12])
    assert len(edges) == 300
    return sorted(edges)


def regularize(h_rows, h_cuts, deleted):
    """Two modules: reversed H labels 0..99, H 100..199, T 200..296."""
    h_reverse = [set() for _ in range(100)]
    for u, row in enumerate(h_rows):
        for v in row:
            h_reverse[v].add(u)
    j_rows = [set() for _ in range(100)]
    j_columns = [set() for _ in range(100)]
    for u, v in deleted:
        j_rows[u].add(v)
        j_columns[v].add(u)
    assert all(len(j_rows[v]) == len(j_columns[v]) == len(h_reverse[v])
               for v in range(100))
    rows = [0] * 594
    cuts = [0] * 594
    for module in range(2):
        offset = 297 * module
        other = 297 * (1 - module)
        t_here = mask(range(offset + 200, offset + 297))
        t_next = mask(range(other + 200, other + 297))
        reverse_fiber = mask(range(offset, offset + 100))
        for v in range(100):
            rows[offset + v] = mask(offset + u for u in h_reverse[v])
            rows[offset + v] |= mask(offset + 100 + u for u in range(100)
                                     if u not in j_rows[v])
            rows[offset + 100 + v] = mask(offset + 100 + u for u in h_rows[v]) | t_next
            cuts[offset + v] = mask(offset + u for u in h_cuts[v]) | t_here
            cuts[offset + 100 + v] = mask(offset + 100 + u for u in h_cuts[v]) | t_next
        for v in range(offset + 200, offset + 297):
            rows[v] = reverse_fiber
            cuts[v] = t_next
    return rows, cuts


def outer_c4(rows, cuts):
    n = len(rows)
    full = (1 << n) - 1
    product_rows = []
    product_cuts = []
    permutation = []
    for i in range(4):
        next_offset = ((i + 1) % 4) * n
        next_fiber = full << next_offset
        for v in range(n):
            product_rows.append((rows[v] << (i * n)) | next_fiber)
            product_cuts.append((cuts[v] << (i * n)) | next_fiber)
            permutation.append(next_offset + v)
    return product_rows, product_cuts, permutation


def double_mask(original):
    answer = 0
    for v in bits(original):
        answer |= 3 << (2 * v)
    return answer


def unique_lift(rows, cuts, permutation):
    assert sorted(permutation) == list(range(len(rows)))
    lifted_rows = []
    lifted_cuts = []
    for v, row in enumerate(rows):
        assert row & (1 << permutation[v])
        doubled = double_mask(row)
        lifted_rows.extend(doubled ^ (1 << (2 * permutation[v] + bit)) for bit in range(2))
        cut = double_mask(cuts[v])
        lifted_cuts.extend([cut, cut])
    return lifted_rows, lifted_cuts


def transpose(rows):
    reverse = [0] * len(rows)
    for u, row in enumerate(rows):
        incoming = 1 << u
        for v in bits(row):
            reverse[v] |= incoming
    return reverse


def closure(rows, initial, forbidden=0):
    reached = initial & ~forbidden
    pending = reached
    while pending:
        low = pending & -pending
        pending ^= low
        v = low.bit_length() - 1
        new = rows[v] & ~(forbidden | reached)
        reached |= new
        pending |= new
    return reached


def adjacency_sha(rows):
    width = (len(rows) + 7) // 8
    digest = hashlib.sha256()
    for row in rows:
        digest.update(row.to_bytes(width, "little"))
    return digest.hexdigest()


def check_graph(rows, cuts, degree, four_cycle, unique=False):
    n = len(rows)
    assert len(cuts) == n
    assert all(row.bit_count() == degree for row in rows)
    reverse = transpose(rows)
    assert all(row.bit_count() == degree for row in reverse)
    for v, row in enumerate(rows):
        assert not (row & (1 << v)), ("loop", v)
        assert not (row & reverse[v]), ("digon", v)
        two_steps = 0
        for u in bits(row):
            two_steps |= rows[u]
        assert not (two_steps & reverse[v]), ("triangle", v)
    assert len(set(four_cycle)) == 4
    assert all(rows[u] & (1 << v)
               for u, v in zip(four_cycle, four_cycle[1:] + four_cycle[:1]))
    full = (1 << n) - 1
    assert closure(rows, 1) == closure(reverse, 1) == full
    for v, cut in enumerate(cuts):
        assert not (cut & (1 << v))
        assert cut.bit_count() < degree
        assert not (closure(rows, rows[v], cut) & (1 << v)), ("invalid root cut", v)
    value = Fraction(n, degree)
    return {"n": n, "degree": degree, "arc_count": n * degree, "girth": 4,
            "strongly_connected": True, "four_cycle": four_cycle,
            "uniform_primal": str(Fraction(1, degree)),
            "uniform_dual": str(Fraction(1, degree)),
            "exact_cover": str(value), "positive_optimum": True,
            "unique_optimum": unique,
            "maximum_certified_cut_cardinality": max(c.bit_count() for c in cuts),
            "maximum_certified_cut_mass": str(Fraction(max(c.bit_count() for c in cuts), degree)),
            "cut_cardinality_histogram": {str(k): v for k, v in sorted(Counter(c.bit_count() for c in cuts).items())},
            "all_root_cut_checks": n, "cover_gap": str(value - 3),
            "integer_slack": n - 3 * degree,
            "adjacency_sha256": adjacency_sha(rows)}


def verify_fixed(h_rows, h_cuts, deleted):
    assert h_rows == literal_h3()[0] and h_cuts == literal_h3()[1]
    assert deleted == deletion_j()
    h_bits = [mask(row) for row in h_rows]
    for v, cut in enumerate(h_cuts):
        assert len(cut) <= 2
        assert not (closure(h_bits, h_bits[v], mask(cut)) & (1 << v))
    regular, regular_cuts = regularize(h_rows, h_cuts, deleted)
    product, product_cuts, permutation = outer_c4(regular, regular_cuts)
    lifted, lifted_cuts = unique_lift(product, product_cuts, permutation)
    assert sorted(permutation) == list(range(2376))
    # Modulo two, 2A-P equals the permutation matrix -P and is nonsingular.
    # The clone-constant and clone-zero-sum invariant subspaces give the
    # rational blocks 2A-P and -P, proving the full lifted matrix nonsingular.
    return {
        "regular_parent": check_graph(regular, regular_cuts, 100, [100, 101, 102, 103]),
        "positive_core": check_graph(product, product_cuts, 694, [0, 594, 1188, 1782]),
        "unique_positive_core": check_graph(lifted, lifted_cuts, 1387, [0, 1189, 2376, 3565], unique=True),
        "supported_permutation_checked": True,
        "uniqueness_proof": "Clone-constant block 2A-P is invertible because its determinant is odd modulo 2; clone-zero-sum block -P is invertible. Positive uniform dual makes every optimal primal row tight, giving a unique primal. The same argument applies to the dual.",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    started = time.monotonic()

    def deadline(signum, frame):
        raise TimeoutError("Fixed direct-check computation exceeded 60 seconds.")

    signal.signal(signal.SIGALRM, deadline)
    signal.setitimer(signal.ITIMER_REAL, 60)
    try:
        if args.check:
            record = json.loads(DEST.read_text())
            h_rows, h_cuts = record["h_row"], record["h_cut"]
            deleted = [tuple(edge) for edge in record["j_edge"]]
            actual = verify_fixed(h_rows, h_cuts, deleted)
            assert actual == record["verification"]
            print("All three fixed graphs, compact rules, degrees, girth, and every root cut pass.")
            return
        h_rows, h_cuts = literal_h3()
        deleted = deletion_j()
        verified = verify_fixed(h_rows, h_cuts, deleted)
        record = {
            "date": "2026-09-12",
            "fixed_domain": "Literal H3(4), one explicit 300-edge complement, one two-module regularization, one outer C4 product, and one fixed two-clone permutation deletion. No parameter search or optimizer.",
            "command": "uv run python research/ch77-counterexample/work/direction_positive_cut_lex.py",
            "cwd": str(Path.cwd()), "python_version": platform.python_version(),
            "python_implementation": platform.python_implementation(),
            "source_sha256": hashlib.sha256(PATH.read_bytes()).hexdigest(),
            "compute_limit_seconds": 60, "limit_kind": "SIGALRM wall-clock deadline",
            "h_row": h_rows, "h_cut": h_cuts, "j_edge": deleted,
            "module_label_rule": "j*297+[Fprime:0..99,F:100..199,T:200..296], j in {0,1}",
            "outer_label_rule": "i*594+v, i in {0,1,2,3}; add all arcs into next outer fiber",
            "lift_label_rule": "2*u+b; keep every double-clone arc except (u,b)->(P(u),b), P(i,v)=(i+1 mod4,v)",
            "adjacency_hash_encoding": "Rows in label order, each row as a little-endian bit mask using ceil(n/8) bytes",
            "verification": verified, "elapsed_seconds": time.monotonic() - started,
        }
        DEST.write_text(json.dumps(record, indent=2) + "\n")
        print(json.dumps({"elapsed_seconds": record["elapsed_seconds"],
                          "graphs": {key: {"n": value["n"], "r": value["degree"],
                                           "mass": value["exact_cover"],
                                           "cut_mass": value["maximum_certified_cut_mass"]}
                                     for key, value in verified.items() if isinstance(value, dict)}}))
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
