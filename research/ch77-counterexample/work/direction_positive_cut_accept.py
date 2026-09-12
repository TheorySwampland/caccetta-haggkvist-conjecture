"""One fixed independent acceptance, with a 60-second wall deadline.

Finite scope, declared before execution: reconstruct exactly H3(4), the
prescribed 300-pair J, D594, G2376 and B4752 from the published rules; compare
the compact JSON literals/hashes; check all degrees, short cycles, explicit
four-cycles, strong connectivity, every stored-by-rule rooted cut, and exact
uniform primal/dual arithmetic. Extract ONLY the prescribed induced C4[C4]
on 16 labels and its 16 explicit five-cycle packings. Count rooted four-cycles
ONLY at B labels 200 and 400. No SAT/LP, optimizer, parameter scan, graph
search, isomorphism search, generator import, or giant adjacency JSON.

Run once from the unit:
  uv run --python 3.13.2 python work/direction_positive_cut_accept.py
--prepare-only records the finite scope and input hashes without constructing
or checking graphs. An existing result prohibits another acceptance run.
"""

import argparse
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import platform
import resource
import signal
import sys
import time
import traceback


DIRECTORY = Path(__file__).resolve().parent
INPUT = DIRECTORY / "direction_positive_cut_lex.json"
GENERATOR = DIRECTORY / "direction_positive_cut_lex.py"
GENERATOR_SHA = "461988afe7d208be6fc1315ce0cdbf87f4a34f50b599ccd56bccb853796af49a"
LIMIT_SECONDS = 60


def vertices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask -= low


def mask_of(items):
    mask = 0
    for v in items:
        mask |= 1 << v
    return mask


def matrix_hash(rows):
    width = (len(rows) + 7) // 8
    digest = sha256()
    for row in rows:
        digest.update(row.to_bytes(width, "little"))
    return digest.hexdigest()


def reconstruct_attachment():
    """Freeze old rows at each of the two prescribed attachment stages."""
    adjacency = [{(u + 1) % 4} for u in range(4)]
    cuts = [{(u - 1) % 4} for u in range(4)]
    for old_order in (4, 20):
        assert len(adjacency) == old_order
        frozen = [set(row) for row in adjacency]
        for owner in range(old_order):
            entry = old_order + 4 * owner
            adjacency[owner].add(entry)
            for position in range(4):
                adjacency.append(frozen[owner] | {entry + (position + 1) % 4})
                cuts.append({owner, entry + 3} if position == 0 else {entry + position - 1})
    return adjacency, cuts


def reconstruct_supplement():
    """The five fixed class rules, independently expanded as ordered pairs."""
    deleted = set()

    def symmetric(a, b):
        deleted.add((a, b))
        deleted.add((b, a))

    for i in range(4):
        for t in range(15):
            z = 15 * i + t
            symmetric(i, 21 + 4 * (z // 3) + z % 3)
        for t in range(5):
            p = 20 + 4 * (5 * i + t)
            symmetric(p, i)
            symmetric(p, (i + 1) % 4)
        b = 4 + 4 * i
        symmetric(b, b)
        for j in range(4):
            if i != j:
                for t in range(3):
                    symmetric(b, 5 + 4 * j + t)
    c = [5 + 4 * i + t for i in range(4) for t in range(3)]
    for u, v in zip(c, c[1:] + c[:1]):
        symmetric(u, v)
    return deleted


def reconstruct_regular(h, h_cut, deleted):
    reverse = [{u for u, row in enumerate(h) if v in row} for v in range(100)]
    rows, cuts = [], []
    for label in range(594):
        module, local = divmod(label, 297)
        here, other = 297 * module, 297 * (1 - module)
        next_t = set(range(other + 200, other + 297))
        if local < 100:
            neighbors = {here + u for u in reverse[local]}
            neighbors.update(here + 100 + v for v in range(100) if (local, v) not in deleted)
            cut = {here + u for u in h_cut[local]} | set(range(here + 200, here + 297))
        elif local < 200:
            neighbors = {here + 100 + v for v in h[local - 100]} | next_t
            cut = {here + 100 + v for v in h_cut[local - 100]} | next_t
        else:
            neighbors = set(range(here, here + 100))
            cut = next_t
        rows.append(mask_of(neighbors))
        cuts.append(mask_of(cut))
    return rows, cuts


def reconstruct_outer(d_rows, d_cuts):
    n = len(d_rows)
    rows, cuts, permutation = [], [], []
    for phase in range(4):
        following = (phase + 1) % 4
        external = ((1 << n) - 1) << (following * n)
        for v in range(n):
            rows.append((d_rows[v] << (phase * n)) | external)
            cuts.append((d_cuts[v] << (phase * n)) | external)
            permutation.append(following * n + v)
    return rows, cuts, permutation


def reconstruct_paired(g_rows, g_cuts, permutation):
    n = len(g_rows)
    assert sorted(permutation) == list(range(n))
    # Independent byte substitution implements the literal two-clone rule.
    table = [sum(3 << (2 * bit) for bit in range(8) if byte & (1 << bit)).to_bytes(2, "little") for byte in range(256)]

    def expand(mask):
        return int.from_bytes(b"".join(table[b] for b in mask.to_bytes((n + 7) // 8, "little")), "little")

    rows, cuts = [], []
    for u in range(n):
        assert g_rows[u] & (1 << permutation[u])
        expanded, cut = expand(g_rows[u]), expand(g_cuts[u])
        for bit in range(2):
            deleted_arc = 1 << (2 * permutation[u] + bit)
            assert expanded & deleted_arc
            rows.append(expanded ^ deleted_arc)
            cuts.append(cut)
    return rows, cuts


def transpose(rows):
    incoming = [0] * len(rows)
    for u, row in enumerate(rows):
        bit = 1 << u
        for v in vertices(row):
            incoming[v] |= bit
    return incoming


def reachability(rows, root, forbidden=0, reject_return=False):
    """Direct vertex traversal on materialized rows, independent of cut rules."""
    root_bit = 1 << root
    assert not forbidden & root_bit
    allowed = ((1 << len(rows)) - 1) ^ forbidden
    seen, pending = root_bit, root_bit
    while pending:
        low = pending & -pending
        pending -= low
        u = low.bit_length() - 1
        adjacent = rows[u] & allowed
        if reject_return:
            assert not adjacent & root_bit, ("rooted cycle survives cut", root, u)
        new = adjacent & ~seen
        seen |= new
        pending |= new
    return seen


def verify_cycle(rows, cycle):
    assert len(cycle) == 4 and len(set(cycle)) == 4
    assert all(rows[u] & (1 << v) for u, v in zip(cycle, cycle[1:] + cycle[:1]))


def verify_graph(rows, cuts, degree, cycle, expected=None, regular=True):
    n = len(rows)
    full = (1 << n) - 1
    assert len(cuts) == n
    assert all(row >= 0 and row & ~full == 0 for row in rows)
    assert all(row.bit_count() == degree and not row & (1 << u) for u, row in enumerate(rows))
    incoming = transpose(rows)
    if regular:
        assert all(row.bit_count() == degree for row in incoming)
    for u, row in enumerate(rows):
        assert row & incoming[u] == 0, ("digon", u)
        for v in vertices(row):
            assert rows[v] & incoming[u] == 0, ("triangle", u, v)
    verify_cycle(rows, cycle)
    assert reachability(rows, 0) == full
    assert reachability(incoming, 0) == full
    for root, cut in enumerate(cuts):
        assert cut >= 0 and cut & ~full == 0 and not cut & (1 << root)
        assert cut.bit_count() < degree
        reachability(rows, root, cut, reject_return=True)
    histogram = {str(size): count for size, count in sorted(Counter(cut.bit_count() for cut in cuts).items())}
    record = {
        "n": n, "degree": degree, "arc_count": n * degree, "girth": 4, "strongly_connected": True,
        "four_cycle": cycle, "adjacency_sha256": matrix_hash(rows), "cut_matrix_sha256": matrix_hash(cuts),
        "minimum_indegree": min(row.bit_count() for row in incoming), "maximum_indegree": max(row.bit_count() for row in incoming),
        "maximum_certified_cut_cardinality": max(cut.bit_count() for cut in cuts),
        "cut_cardinality_histogram": histogram, "all_root_cut_checks": n,
        "short_cycle_check": "Every edge u->v checked against outgoing(v) intersect incoming(u); loops and digons checked separately",
        "cut_check": "Independent traversal of every D-S_root detects any positive-length return to that root",
    }
    if regular:
        x = Fraction(1, degree)
        assert all(x * row.bit_count() == 1 for row in rows)
        assert all(x * row.bit_count() == 1 for row in incoming)
        cover = n * x
        record.update(uniform_primal=str(x), uniform_dual=str(x), exact_cover=str(cover), positive_optimum=True,
                      maximum_certified_cut_mass=str(record["maximum_certified_cut_cardinality"] * x),
                      cover_gap=str(cover - 3), integer_slack=n - 3 * degree,
                      ch_counterexample=False, ch_threshold_ceiling=(n + degree - 1) // degree)
    if expected is not None:
        for field in ("n", "degree", "arc_count", "girth", "strongly_connected", "adjacency_sha256", "uniform_primal", "uniform_dual", "exact_cover", "maximum_certified_cut_cardinality", "maximum_certified_cut_mass", "cut_cardinality_histogram", "all_root_cut_checks", "cover_gap", "integer_slack"):
            assert record[field] == expected[field], (field, record[field], expected[field])
        verify_cycle(rows, expected["four_cycle"])
        record["reference_fields_match"] = True
    return record, incoming


def induced_control(b_rows):
    ambient = [2 * (594 * phase + 100 + k) + phase % 2 for phase in range(4) for k in range(4)]
    rows = [mask_of(v for v, label in enumerate(ambient) if b_rows[u] & (1 << label)) for u in ambient]
    literal = []
    for phase in range(4):
        for k in range(4):
            literal.append(sorted({4 * phase + (k + 1) % 4} | {4 * ((phase + 1) % 4) + t for t in range(4)}))
    assert rows == list(map(mask_of, literal))
    # The outgoing cuts have size equal to degree here; verify them directly.
    incoming = transpose(rows)
    assert all(row.bit_count() == 5 for row in rows + incoming)
    for u in range(16):
        assert not rows[u] & ((1 << u) | incoming[u])
        assert all(not rows[v] & incoming[u] for v in vertices(rows[u]))
        reachability(rows, u, rows[u], reject_return=True)
    assert reachability(rows, 0) == (1 << 16) - 1
    assert reachability(incoming, 0) == (1 << 16) - 1
    certificates = []
    for root in range(16):
        phase, k = divmod(root, 4)
        cycles = [[4 * phase + (k + j) % 4 for j in range(4)]]
        cycles.extend([[root] + [4 * ((phase + j) % 4) + t for j in range(1, 4)] for t in range(4)])
        used = set()
        for cycle in cycles:
            assert cycle[0] == root
            verify_cycle(rows, cycle)
            interior = set(cycle[1:])
            assert root not in interior and not used.intersection(interior)
            used.update(interior)
        assert used == set(range(16)) - {root}
        assert len(cycles) == rows[root].bit_count() == 5
        assert sum(Fraction(1, 5) for _ in cycles) == 1
        certificates.append({"root": root, "cycles": cycles, "outneighbor_cut": literal[root], "integer_rooted_packing": 5, "uniform_weighted_lambda": "1"})
    assert Fraction(16, 5) < Fraction(4752, 1387)
    return {
        "name": "Prescribed induced C4[C4], a known architecture and not an extremal benchmark",
        "ambient_labels": ambient, "adjacency": literal, "adjacency_sha256": matrix_hash(rows),
        "n": 16, "degree": 5, "girth": 4, "strongly_connected": True,
        "uniform_primal": "1/5", "uniform_dual": "1/5", "exact_cover": str(Fraction(16, 5)),
        "all_root_packing": certificates,
        "ambient_cover_minus_induced_cover": str(Fraction(4752, 1387) - Fraction(16, 5)),
        "scope": "The induced graph uses fresh1/5 optimal weights; ambient1/1387 weights restricted to it are infeasible",
    }


def rooted_four_count(rows, incoming, root):
    forward, backward = [0] * len(rows), [0] * len(rows)
    for u in vertices(rows[root]):
        for w in vertices(rows[u]):
            forward[w] += 1
    for u in vertices(incoming[root]):
        for w in vertices(incoming[u]):
            backward[w] += 1
    return sum(a * b for a, b in zip(forward, backward))


def compute(data, result):
    h, h_cuts = reconstruct_attachment()
    assert [sorted(row) for row in h] == data["h_row"]
    assert [sorted(cut) for cut in h_cuts] == data["h_cut"]
    deleted = reconstruct_supplement()
    assert len(deleted) == len(data["j_edge"]) == 300
    assert deleted == {tuple(edge) for edge in data["j_edge"]}
    h_record, h_incoming = verify_graph(list(map(mask_of, h)), list(map(mask_of, h_cuts)), 3, [0, 1, 2, 3], regular=False)
    margin = [row.bit_count() for row in h_incoming]
    assert [sum(a == u for a, b in deleted) for u in range(100)] == margin
    assert [sum(b == v for a, b in deleted) for v in range(100)] == margin
    result["attachment"] = h_record
    result["supplement"] = {"ordered_pairs": 300, "matches_literal_json": True, "row_and_column_margins_equal_H_indegree": True}
    d, d_cut = reconstruct_regular(h, h_cuts, deleted)
    g, g_cut, permutation = reconstruct_outer(d, d_cut)
    b, b_cut = reconstruct_paired(g, g_cut, permutation)
    graphs = (("regular_parent", d, d_cut, 100, [100, 101, 102, 103]),
              ("positive_core", g, g_cut, 694, [0, 594, 1188, 1782]),
              ("unique_positive_core", b, b_cut, 1387, [200, 1389, 2576, 3765]))
    result["verification"] = {}
    b_incoming = None
    for name, rows, cuts, degree, cycle in graphs:
        record, incoming = verify_graph(rows, cuts, degree, cycle, data["verification"][name])
        if name != "unique_positive_core":
            assert rows[200] == rows[201] and incoming[200] == incoming[201]
            record.update(unique_optimum=False, false_twin_witness=[200, 201],
                          nonunique_certificate="Equal rows and columns allow opposite±1/(2r) perturbations of the two uniform primal and dual coordinates")
        else:
            b_incoming = incoming
            record.update(unique_optimum=True,
                          uniqueness_certificate="Checked supported permutation P and exact two-clone deletion rule. Mod2, adding the two clone kernel equations gives P(a+b)=0, hence a=b; then P a=0. Thus B is invertible, and the strictly positive uniform dual/primal force unique opposite optima")
        result["verification"][name] = record
        print(json.dumps({"event": "graph_accepted", "graph": name, "n": len(rows), "adjacency_sha256": record["adjacency_sha256"]}), flush=True)
    result["induced_control"] = induced_control(b)
    common, remainder = divmod(1187**4 + 1187, 1188)
    assert remainder == 0
    count_200 = rooted_four_count(b, b_incoming, 200)
    count_400 = rooted_four_count(b, b_incoming, 400)
    assert (count_200, count_400) == (common + 8, common)
    result["two_root_four_cycle_count"] = {
        "method": "Dot product of independently accumulated forward and backward length-two path multiplicities",
        "girth_four_makes_closed_four_walks_simple": True,
        "prescribed_root_200": count_200, "prescribed_root_400": count_400,
        "common_external_K": common, "K_formula": "(1187**4+1187)/1188", "difference": count_200 - count_400,
        "non_vertex_transitive": True, "non_circulant": True,
        "reason": "Unequal rooted cycle counts obstruct vertex transitivity; circulant translations are vertex transitive",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    if sys.version_info[:3] != (3, 13, 2):
        raise SystemExit("Use the pinned unit Python3.13.2")
    output = Path(__file__).with_suffix(".json")
    if not args.prepare_only and output.exists():
        raise SystemExit("Refusing a second acceptance: result already exists")
    raw = INPUT.read_bytes()
    data = json.loads(raw)
    assert data["source_sha256"] == GENERATOR_SHA == sha256(GENERATOR.read_bytes()).hexdigest()
    result = {
        "finite_acceptance_scope": __doc__, "status": "PREPARED_ONLY_NO_GRAPH_EXECUTION" if args.prepare_only else "RUNNING",
        "python_version": platform.python_version(), "python_implementation": platform.python_implementation(),
        "platform": platform.platform(), "command": "uv run --python 3.13.2 python work/direction_positive_cut_accept.py",
        "cwd": str(Path.cwd()), "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "compact_input": str(INPUT), "compact_input_sha256": sha256(raw).hexdigest(),
        "generator_source_sha256": GENERATOR_SHA, "generator_imported": False,
        "reference_generation_python_version": data["python_version"],
        "limit_seconds": LIMIT_SECONDS, "limit_kind": "SIGALRM wall-clock deadline",
        "solver_calls": 0, "optimizer_calls": 0, "fixed_acceptance_runs": 0 if args.prepare_only else 1,
        "started_utc": datetime.now(timezone.utc).isoformat(),
    }
    if args.prepare_only:
        print(json.dumps(result, indent=2))
        return
    output.write_text(json.dumps(result, indent=2) + "\n")

    def timeout(signum, frame):
        raise TimeoutError("The one fixed acceptance reached its60-second wall limit")

    signal.signal(signal.SIGALRM, timeout)
    started, cpu_started = time.perf_counter(), time.process_time()
    signal.setitimer(signal.ITIMER_REAL, LIMIT_SECONDS)
    try:
        compute(data, result)
        assert sha256(INPUT.read_bytes()).hexdigest() == result["compact_input_sha256"]
        assert sha256(GENERATOR.read_bytes()).hexdigest() == GENERATOR_SHA
        result.update(status="ACCEPTED", source_input_unchanged=True,
                      interpretation="Independent fixed acceptance passed; all constructions have actual girth4 and cover above3, so none is a CH counterexample. The final graph is non-vertex-transitive and contains the prescribed16-vertex C4[C4] control with fresh optimal cover16/5")
    except Exception:
        result.update(status="ACCEPTANCE_ERROR", error=traceback.format_exc(), interpretation="Acceptance incomplete or failed; inspect exact error, no new graph conclusion")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    result["elapsed_seconds"] = time.perf_counter() - started
    result["cpu_seconds"] = time.process_time() - cpu_started
    result["maximum_resident_set_size_native"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    result["maximum_resident_set_size_unit"] = "bytes on macOS, kibibytes on Linux"
    result["finished_utc"] = datetime.now(timezone.utc).isoformat()
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "elapsed_seconds", "cpu_seconds", "interpretation")}, indent=2))
    if result["status"] != "ACCEPTED":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
