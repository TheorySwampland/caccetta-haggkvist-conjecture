"""Exact profile filters and a complete tiny cycle-transition control.

No count solver and no ownership search are implemented or invoked.
"""

from __future__ import annotations

from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import time


HERE = Path(__file__).resolve().parent
Q = (3, 3, 3, 4, 4, 4, 4, 4)
D = tuple(q * q + q + 1 for q in Q)


def profile_data(c):
    b = tuple((0, 0, q * q - q - 1, q * q + q - 2)[x] for q, x in zip(Q, c))
    z = tuple((q * q + q + 1, q + 1, 1, 0)[x] for q, x in zip(Q, c))
    single = [i for i, x in enumerate(c) if x == 1]
    multi = [i for i, x in enumerate(c) if x >= 2]
    boundary = min((Q[i] ** 2 - Q[j] - 2 if c[j] == 2 else Q[i] ** 2 - 3 for i in single for j in multi), default=0)
    m = sum(q * q - q if x == 2 else q * q + q - 2 if x == 3 else 0 for q, x in zip(Q, c))
    return b, z, boundary, m


def cut_certificate(c):
    """Return a sufficient count-level contradiction, or None."""
    b, z, _, _ = profile_data(c)
    visited = [i for i, x in enumerate(c) if x]
    unvisited = [i for i, x in enumerate(c) if not x]
    if not visited or not unvisited:
        return None
    a, u = len(visited), len(unvisited)
    if 4 * min(a, u) >= sum(c):
        return None
    z_visited = sum(z[i] for i in visited)
    cut_lower = sum(b) - z_visited
    internal_unvisited_upper = sum(D[i] for i in unvisited) - cut_lower
    forward_lower = min(b[i] - z_visited for i in visited)
    reverse_lower = min(D[i] - internal_unvisited_upper for i in unvisited)
    mode = None
    if forward_lower >= 2 * u + 1 and reverse_lower >= 3 * a + 1:
        mode = "visited_threshold_3_unvisited_threshold_4"
    elif forward_lower >= 3 * u + 1 and reverse_lower >= 2 * a + 1:
        mode = "visited_threshold_4_unvisited_threshold_3"
    if mode is None:
        return None
    return {
        "profile": list(c), "mode": mode,
        "cut_lower": cut_lower,
        "unvisited_internal_upper": internal_unvisited_upper,
        "each_visited_cut_lower": forward_lower,
        "each_unvisited_cut_lower": reverse_lower,
        "forced_cycle_upper": 4 * min(a, u),
    }


def connected(h):
    active = {i for i, row in enumerate(h) if sum(row)}
    if not active:
        return False
    seen = {min(active)}
    while True:
        new = {j for i in seen for j in active if h[i][j] or h[j][i]}
        if new <= seen:
            return seen == active
        seen |= new


def cycle_transition_control():
    """All balanced 3x3 transition matrices of margins (2,2,2)."""
    c = (2, 2, 2)
    row_options = [row for row in product(range(3), repeat=3) if sum(row) == 2]
    balanced = {
        tuple(tuple(row) for row in h)
        for h in product(row_options, repeat=3)
        if all(sum(row[j] for row in h) == c[j] for j in range(3))
    }
    accepted = {h for h in balanced if connected(h)}
    from_words = set()
    word_count = 0
    for word in product(range(3), repeat=6):
        if tuple(word.count(i) for i in range(3)) != c:
            continue
        word_count += 1
        h = [[0] * 3 for _ in range(3)]
        for i, j in zip(word, word[1:] + word[:1]):
            h[i][j] += 1
        from_words.add(tuple(tuple(row) for row in h))
    assert accepted == from_words
    disconnected = ((2, 0, 0), (0, 0, 2), (0, 2, 0))
    assert disconnected in balanced and disconnected not in accepted
    assert disconnected not in from_words
    return {
        "visit_vector": list(c),
        "balanced_matrices": len(balanced),
        "connected_balanced_matrices": len(accepted),
        "all_labeled_words_checked": word_count,
        "distinct_word_transition_matrices": len(from_words),
        "zero_discrepancies": True,
        "disconnected_negative_control": disconnected,
    }


def diagnostic():
    start = time.monotonic()
    prior = Counter()
    scalar_pass = Counter()
    cut_reject = Counter()
    symmetric_rejections = []
    cut_certificates = []
    for c in product(range(4), repeat=8):
        g = sum(c)
        if g not in (12, 13, 14):
            continue
        b, z, boundary, m = profile_data(c)
        if sum(b) + boundary > sum(z):
            continue
        prior[g] += 1
        if 2 * (m - sum(z)) <= c.count(2):
            scalar_pass[g] += 1
        else:
            symmetric_rejections.append({"profile": list(c), "M": m, "Z": sum(z), "doubled_blocks": c.count(2)})
        cert = cut_certificate(c)
        if cert:
            cut_reject[g] += 1
            cut_certificates.append(cert)
    assert [prior[g] for g in (12, 13, 14)] == [2143, 360, 50]
    assert [scalar_pass[g] for g in (12, 13, 14)] == [2043, 360, 50]
    assert [cut_reject[g] for g in (12, 13, 14)] == [0, 0, 20]
    names = ("port_cut_encoding.py", "port_cut_encoding.md", "port_geometry.md", "port_type_control.md", "port_expansion.md", "direction_alternative.json")
    return {
        "verified": True,
        "solver_calls": 0,
        "target_ownership_trials": 0,
        "count_feasibility_claim": False,
        "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in names},
        "field_orders": Q,
        "all_visit_vectors_enumerated": 4 ** 8,
        "prior_profile_survivors": prior,
        "symmetric_scalar_filter_survivors": scalar_pass,
        "coarse_cut_filter_rejections": {g: cut_reject[g] for g in (12, 13, 14)},
        "symmetric_scalar_rejection_certificates": symmetric_rejections,
        "coarse_cut_rejection_certificates": cut_certificates,
        "cycle_transition_control": cycle_transition_control(),
        "scope": "Necessary profile filters and transition-matrix semantics only; no count candidate or ownership realization was solved.",
        "diagnostic_seconds": round(time.monotonic() - start, 6),
    }


if __name__ == "__main__":
    result = diagnostic()
    (HERE / "port_cut_encoding.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("verified", "prior_profile_survivors", "symmetric_scalar_filter_survivors", "coarse_cut_filter_rejections", "cycle_transition_control", "diagnostic_seconds")}))
