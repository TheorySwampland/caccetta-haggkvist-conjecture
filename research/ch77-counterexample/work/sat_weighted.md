# Weighted exact search

The positive integer weighted CH77 construction is **excluded at base orders 15 and 16** by independently checked SAT certificates. The order-17 follow-up returned **UNKNOWN** after 60 seconds. Combined with the earlier small-base exclusion, every sink component of a viable positive weighted representation must contain at least 17 base vertices. These results do not exclude general CH77 graphs or the mother conjecture. No counterexample has been constructed.

## Exact scope

For a loopless simple base digraph \(Q\) of order \(m\), the model seeks

\[
w_v\in\{1,\ldots,7\},\qquad
\sum_v w_v\le77,\qquad
\sum_{v\in N_Q^+(u)}w_v\ge7\quad(u\in V(Q)),
\]

with girth at least 12. Base outdegree is not fixed at seven; in particular, a single neighbor of weight seven can satisfy a row. Zero weights, fractional weights, and deletion of support vertices are outside this model.

The upper weight bound loses no positive integer solution. If a weight exceeds seven, capping it at seven preserves every row demand: any row containing a capped coordinate already receives seven from that coordinate, and every other row is unchanged. Capping cannot increase total weight. Thus the reported exclusions also cover uncapped positive integer weights satisfying the same total and demand.

Replace vertex \(v\) by \(w_v\) independent copies, and replace each arc by the complete directed bipartite graph between its endpoint clusters. The expanded graph has order \(N=\sum_vw_v\), weighted row sums as its outdegrees, and the same girth as \(Q\). Projection of an expanded cycle gives a positive closed base walk; a shortest base cycle lifts by choosing one copy per vertex. Retain seven outgoing arcs at each expanded vertex and append vertices pointing only into the original graph until the order is 77. Deletion and this padding cannot introduce a short cycle. Any satisfying target model therefore yields a complete CH77 counterexample, subject to the independent checks described below.

Conversely, using a fixed shortest 12-cycle does not lose a feasible weighted target. Expand a hypothetical model, thin to exact outdegree seven, and apply Shen's bound as recorded in [structure.md](structure.md). At \(N\le77\), the thinned graph has girth at most 12. The girth inequalities are

\[
12\le g(Q)=g(\text{expansion})\le g(\text{thinning})\le12.
\]

Thus the base has a shortest 12-cycle, which can be relabeled onto vertices 0–11. This coverage depends on the published bound and its source scope in the structural note. The generic implementation is exact for its anchored graph class at other demands and girths; it does not automatically assert that every graph at those parameters has the prescribed shortest-cycle length.

The exterior graph has fewer than twelve vertices at base orders 15–23. Its girth condition makes it acyclic, so its labels can be chosen in topological order. The model forbids backward exterior arcs only when the number of exterior vertices is strictly less than the prescribed girth. It automatically stops applying that symmetry restriction at base order 24. No strong-connectivity, vertex-transitivity, equal-indegree, or additional cycle-weight normalization is imposed.

## Encoding

[sat_weighted.py](sat_weighted.py) reuses only `AnchorEncoding.structural_clauses` from [sat_anchor.py](sat_anchor.py). The template's unweighted degree counter and its constraints are not emitted. A dense variable remapping removes the template's unused counter variables. The retained subsystem fixes the chordless cycle, forbids short exterior cycles, and imposes the exact excursion condition proved in [cycle_anchor.md](cycle_anchor.md). Digon prohibitions are added separately.

Unary variables \(U_{v,t}\) express \(w_v\ge t\), for \(t=1,\ldots,7\). Each \(U_{v,1}\) is true, and \(U_{v,t}\Rightarrow U_{v,t-1}\). For each base arc and each \(t\ge2\), an exact three-clause conjunction represents

\[
Z_{uvt}\iff E_{uv}\land U_{v,t}.
\]

Level one is the arc variable itself. Therefore

\[
\sum_{v\ne u}\left(E_{uv}+\sum_{t=2}^{7} Z_{uvt}\right)
=\sum_{v\in N_Q^+(u)}w_v.
\]

An exact threshold counter forces this sum to be at least seven. Its recurrence is \(S_{i,j}\iff S_{i-1,j}\lor(S_{i-1,j-1}\land x_i)\), with the usual true zero-threshold and false impossible-threshold constants. Only thresholds through the required lower bound are needed; no upper degree equality is added.

For the total budget, the implementation counts missing unary levels:

\[
\sum_vw_v\le77
\iff
\sum_v\sum_{t=2}^{7}\neg U_{v,t}\ge7m-77.
\]

This often requires a narrower threshold counter than directly counting all true weight bits up to 78. Nonpositive required deficits impose no constraint; a required deficit exceeding the number of optional bits produces an empty clause. The same construction works for generic positive integer demand \(r\), using cap \(r\).

| Base order | Arc variable | Structural auxiliary | Weight | Conjunction | Row counter | Budget counter | Total variable | Clause |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 15 | 210 | 342 | 105 | 1,260 | 9,975 | 2,142 | 14,034 | 52,650 |
| 16 | 240 | 468 | 112 | 1,440 | 11,424 | 2,765 | 16,449 | 62,360 |
| 17 | 272 | 600 | 119 | 1,632 | 12,971 | 3,423 | 19,017 | 72,920 |

These smaller representations search restricted base orders. Their size should not be compared with the full 77-vertex encoder as though they represented the same graph family.

## Validation

[test_sat_weighted.py](test_sat_weighted.py) passes seven tests. The exhaustive component checks 9,072 fixed assignments: every oriented attachment of one external vertex to a 3- or 4-cycle, every assignment of positive weights one or two, and three total-weight budgets for each order. Expected acceptance uses explicit weighted sums and independently enumerated simple cycles. Both accepted and rejected instances occur.

Other tests cover demand one, a budget below the positivity floor, the exterior-order boundary at base orders 23 and 24, incomplete model rejection, and fixed-control mismatches. A nonuniform four-vertex control has base outdegrees one and two, weighted demand two, weights \((2,1,2,1)\), and expanded order six. It is SAT and passes independent expansion and thinning, demonstrating that no unintended unweighted exact-degree restriction survived the structural import. An independent reviewer additionally checked 24,057 demand-three assignments, with 360 accepted and 23,697 rejected, and reviewed the capping argument, counter, remapping, symmetries, coverage, and decoder.

Two degree-seven boundary controls also pass the complete runner:

| Control | Solver-selected weight | Expanded order | Weighted outdegree | Base, expanded, and thinned girth | Counterexample |
| --- | --- | ---: | --- | ---: | --- |
| [Directed 12-cycle](sat_weighted_cycle84.json) | All seven | 84 | Seven | 12 | No |
| [Fixed \(C_{23}(1,2)\)](sat_weighted_circulant81.json) | Three or four | 81 | Seven or eight | 12 | No |

The second control actually exercises thinning of surplus arcs. Each report embeds the independent weighted verification and its complete final exact-degree adjacency data. Both have CH threshold 12, so their girth gives no counterexample.

Every SAT model is independently passed to [verify_weighted.py](verify_weighted.py). This validates the weighted data, expands the graph, compares base and expanded girths using separate BFS and Boolean-matrix implementations, thins, pads only when the target ceiling preserves a counterexample, and verifies the full final graph. The runner requires the declared girth and model predicates, and requires an actual target-counterexample verdict whenever its total budget and demand make this a counterexample search. It also checks unary monotonicity, weighted inequalities, the prescribed cycle, topological order, and any fixed rows or weights when decoding the solver model.

## Certified result

The [order-15 run](sat_weighted_order15.json) used a 60-second solver limit and a separate 30-second checker limit. CaDiCaL 3.0.1 returned UNSAT, and `drat-trim` verified the proof. Encoding, solving, checking, and compression took 5.524 seconds altogether. This independently corroborates the stronger, separately proved [three-exterior-vertex obstruction](weighted_three.md).

The [order-16 run](sat_weighted_order16.json) also returned UNSAT before its 60-second solver limit, but its first independent proof check hit the 30-second checker limit. The original report remains frozen with `solver_reported_unsat`, accurately describing that first run. A [separate recheck](sat_weighted_order16_recheck.json) decompressed the archived exact CNF and proof, matched both hashes, and reran only `drat-trim` with a 120-second wall limit. It returned `s VERIFIED` after 41.279 seconds, using 29,260,413 resolution steps. Thus the order-16 exclusion is now independently certified; no second solver search was required.

The verified order-16 result excludes every positive integer weighted base of that order satisfying the stated CH77 construction. Together with the structural exclusion of all smaller bases, this implies a sink-component bound. Restrict any hypothetical base to a sink strongly connected component. Its outgoing neighborhoods stay inside the component, so all weighted demands survive; its positive integer total is still at most 77, and its girth is still at least 12. A component of order at most 16 would contradict the established exclusions. Hence **every sink component has at least 17 base vertices**. In particular, a feasible base of order exactly 17 would have to be strongly connected. This conclusion is specific to positive integer demand-seven constructions with total at most 77; the order-16 certificate does not rule out a fractional construction at another demand or denominator.

The [order-17 follow-up](sat_weighted_order17.json) used the same model with a single 60-second solver limit and a 120-second proof-check limit if UNSAT was reported. It returned UNKNOWN after 60.011 seconds in the solver phase, with 60.081 seconds total elapsed time. Its CNF has SHA-256 `7ef40fe67da57f1d5da39745828e884df6ff0c245f26f7079139785b0c3c085b`. No completed graph or UNSAT certificate was produced, and no order-18 run is part of this batch.

## Artifact and reproduction

All runs use one solver process at a time. The solver budget begins after CNF generation. The external process timeout adds a two-second termination allowance; proof checking has its separate recorded bound, and finite encoding and compression time is additional. UNKNOWN or an incomplete proof check is never reported as a certified exclusion.

The first four results were generated before a decoder hardening change that additionally checks fixed control rows and weights. Their exact source is preserved in [sat_weighted_source_v1.py](sat_weighted_source_v1.py), SHA-256 `91b12c56d832b48426981516c15d7963456182aefbcc73d47379e1a538414fce`. This is an archival snapshot, not the recommended entry point. The current executable source has SHA-256 `55843ba2f58269aca79a768979197c4a0cd5dfae7e3dea8e44a6b16949fa46ca`. The hardening changes no clause, and the current source regenerates the original exact CNFs. The order-17 result records the current source hash. Existing encoders were not modified.

The research lead's [artifact audit](../output/weighted-sat-check.json) independently regenerates all five CNFs, binds both source versions, rechecks the order-15 proof, verifies the order-16 archives against the successful supplemental check, and reconstructs the fixed controls and their independent graph verification.

The compressed complete CNF and binary DRAT files are retained for both certified exclusions. Hashes below and in the reports cover the **uncompressed contents**, rather than the gzip files:

| Base order | CNF SHA-256 | Proof SHA-256 |
| ---: | --- | --- |
| 15 | `8b86366b4f1b33d635bffd975b819604e1fd898dd415d1d0eb6e16e98ba9c287` | `bae6acfc8fc88d424bb4757fa5a4ae6c51aa21b4b15ac80e793531cd4028387e` |
| 16 | `9deb43a191a235a21a8fda9376650ee2e752548d3f8737905f023a2421bea33e` | `715d2d6471e5404510f1bc56576e0c7a71c22c1c6061b976c80dcfaecc26a24c` |

The order-15 archives are approximately 211 KiB for the CNF and 1.9 MiB for the proof. The order-16 archives are approximately 248 KiB and 20 MiB; their uncompressed contents contain 1,060,937 and 47,147,815 bytes respectively. The supplemental order-16 recheck also binds the original result-report hash.

Run from the research-unit root:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python -m unittest discover -s work -p test_sat_weighted.py -v
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/sat_weighted.py --order 15 --seconds 60 --proof-seconds 30 --output /private/tmp/ch77-weighted15.json
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/sat_weighted.py --order 16 --seconds 60 --proof-seconds 120 --output /private/tmp/ch77-weighted16.json
```

To verify the archived order-16 proof without solver search:

```sh
gzip -dc work/sat_weighted_order16.cnf.gz > /private/tmp/ch77-weighted16.cnf
gzip -dc work/sat_weighted_order16.drat.gz > /private/tmp/ch77-weighted16.drat
shasum -a 256 /private/tmp/ch77-weighted16.cnf /private/tmp/ch77-weighted16.drat
drat-trim /private/tmp/ch77-weighted16.cnf /private/tmp/ch77-weighted16.drat -t 120
```

Substitute 15 for 16 to check the other certificate. Source-bound CNF regeneration is also available without invoking the solver:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python - <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, 'work')
from sat_weighted import WeightedEncoding
from sat_search import sha256, write_dimacs
path = Path('/private/tmp/ch77-weighted16-regenerated.cnf')
count = write_dimacs(path, WeightedEncoding(16, 7, 77, 12), [])
print(count, sha256(path))
PY
```

The remaining objective is still an actual complete counterexample. A proved normalization of the chosen cycle by maximum cycle-weight sum, followed by rotation to put a maximum-weight cycle vertex first, is a possible next exact-search improvement; it is not imposed in these runs.
