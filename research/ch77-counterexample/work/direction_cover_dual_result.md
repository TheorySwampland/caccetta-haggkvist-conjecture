# Global cover-dual separation result

The sole [selected diagnostic](direction_cover_dual_run.md) and [independent acceptance](direction_cover_dual_accept.json) completed normally. Sixty-four distinct complete labeled graphs, 64 exact primal–dual covering pairs and 64 sound adjacency cuts were checked. Every full and selected positive-support graph has girth four. The smallest full cover is `15/4`, above the requested strict `10/3` gate. No counterexample, new extremal benchmark or exclusion resulted.

## Complete run

All 90 possible loopless arcs were free, subject to nonempty rows and the complete digon and triangle exclusions. Every graph was generated from the accumulated Boolean constraints, with no prescribed seed, incoming degree or covering support. The first master has 90 variables and 295 clauses; the last queried master has 720 variables and 2,701 clauses. The final cut was retained without a subsequent query. All 64 CaDiCaL calls returned complete SAT assignments; none returned UNSAT or UNKNOWN.

The worker stopped at `ROUND_LIMIT`; the supervisor recorded `WORKER_EXITED`, with worker exit zero and no residual process group. Its lifecycle was `4.189777790976223` seconds under the 60-second allowance. The 32 MiB artifact cap did not fire. The final directory contains 265 files totaling 2,942,427 bytes, with no temporary file; all 65 worker and solver stderr files are empty. There were 128 exact PPL LP solves, no control LP and no acceptance solver call. Source and protocol bytes remained unchanged after execution.

The single independent acceptance returned `CHECKED_SAVED_EVIDENCE` with all complete records checked. Its recorded verification time before output serialization is `0.2059839169960469` seconds; its separate 120-second alarm also covered exclusive output writing. It reconstructed every full CNF and SAT assignment, every rational certificate and dual cut, all generated column truth tables, and full/support girth using BFS and Boolean powers. The five small column fixtures checked 80 selector assignments without a solver. The worker has no unfinished prefix or candidate export.

| Full cover | Complete graphs | Positive-support order | Transferred mass | Primitive order and minimum outdegree |
| --- | ---: | ---: | --- | --- |
| `4` | 62 | 4 | `4` | `(4,1)` |
| `5` | 1 | 5 | `5` | `(5,1)` |
| `15/4` | 1 | 7 | `15/4` | `(15,4)` |

Full arc counts range from ten to 43. The 64 full adjacency hashes are distinct, while the selected positive supports have eight distinct labeled adjacency hashes. All 62 four-label supports are directed four-cycles: sinklessness and girth four force that form on four labels, since any extra chord makes a shorter cycle. Different full graph hashes and arc counts do not establish a new extremal structure.

## Exact best-core identification

The unique best full cover occurs in [zero-based round 58](direction_cover_dual_artifact/round_058.json). Its positive original labels are

\[
S=(1,2,3,4,7,8,9).
\]

In that order, its complete support rows are

~~~text
0: 1 2 4 6
1: 2 5
2: 4 5
3: 0
4: 5 6
5: 3
6: 1 5
~~~

The [older nonuniform control](direction_separation.md#control-and-acceptance) has rows `[1],[2],[3,4,5,6],[0,4],[0,5],[0,6],[0,3]`. Map its labels `0,...,6` to original labels `(8,4,1,2,3,7,9)`, equivalently support-local labels `(5,3,0,1,2,4,6)`. The seven mapped rows are respectively `{4}`, `{1}`, `{2,3,7,9}`, `{3,8}`, `{7,8}`, `{8,9}`, `{2,8}` in original labels. They match every support row exactly. Thus this is the known graph obtained by substituting a directed four-cycle for one vertex of another four-cycle, together with its known `(15,4)` expansion.

A separate postrun paper certificate establishes the support's optimum, which the frozen worker deliberately did not claim. In ascending support order take

\[
x=(1,\tfrac14,\tfrac14,1,\tfrac14,\tfrac34,\tfrac14),
\qquad
y=(\tfrac34,\tfrac14,\tfrac14,1,\tfrac14,1,\tfrac14).
\]

Direct substitution gives `Ax=1` and `A^T y=1`; both masses are `15/4`. This proves the same ordinary optimum for the support without another LP. Root and a separate reviewer checked all seven mapping rows and both certificates. The frozen `optimality_claimed:false` field remains an accurate record of the worker's narrower operation.

The exceptional [round-four support](direction_cover_dual_artifact/round_004.json) has rows `[2],[0,2],[3],[4],[1]`. Its transferred mass five is not optimal: primal `(0,1,1,1,1)` has every row load one, while dual `(1,0,1,1,1)` has column loads `(0,1,1,1,1)`. Both total four. Its positive restriction is the directed cycle `1->2->3->4->1`, corresponding to original labels `3->4->6->9->3`. This independently reviewed manual calculation is separate from the executed full-graph LP, whose exact optimum remains five.

## What the cuts accomplished

Each subsequent graph satisfies every earlier all-column overload condition, so the full adjacency does respond to the covering-dual feedback. There is no soft-return objective or surviving digon in this diagnostic. However, the covering values are not monotone: 62 equal four, one rises to five, and one falls to `15/4`. They never meet the selected comparison.

The exact dual pattern count identifies a narrower obstacle:

* Sixty-one cuts have four unit coefficients and six zeros, on 61 distinct owner subsets.
* Round four has five unit coefficients and five zeros.
* Round 58 has denominator four and sorted numerators `(0,0,0,1,1,1,1,3,4,4)`.
* Round 62 has denominator three and sorted numerators `(0,0,0,1,1,1,1,2,3,3)`.

The 64 literal duals are distinct. Most iterations therefore remove a different labeling of the same four-disjoint-demand obstruction. This does not mean their full graphs are isomorphic. The fractional dual at round 62 also has mass four, so the 62 mass-four optima must not be described as 62 unit-four cuts.

## Reviewed refinement question

There is a concrete way to address this repeated packing obstruction, rather than merely increasing the round limit. For any nonnegative vector `y` with mass at least `10/3`, every qualifying adjacency must make `y` dual-infeasible. This is the same weak-duality proof as the [dual-cut theorem](direction_cover_dual.md), whether or not that vector was optimal for a queried graph. Every permutation of a valid coefficient pattern consequently yields another valid cut.

For four unit coefficients, the complete family has `binomial(10,4)=210` members. Each four-owner set must contain two rows sharing an outgoing destination; different sets may use different destinations. Equivalently, the family of outgoing neighborhoods has no four pairwise disjoint members. This does not impose a graph automorphism, a cyclic ordering or a representative restriction. It batches the packing condition already discussed in [the earlier packing note](packing_boundary.md), rather than introducing a new invariant.

The complete unit-four family implies every unit-five cut: choose four of its five owners, whose shared destination already overloads the five-owner load. The implication is strict even in this domain. A directed four-cycle padded by six sources copying one cycle row has only four distinct singleton row types; every five owners overlap, but its four cycle owners violate their unit-four cut.

These 210 conditions remain incomplete for the cover gate. The existing `C7(1,2)` has girth four and exact cover `7/2`, by uniform primal and dual weights `1/2`. Its seven two-element outgoing neighborhoods have packing number three: four disjoint pairs would require eight destinations, while rows `0,2,4` give three disjoint pairs. Three additional zero-indegree sources copying row zero preserve girth, cover and packing number. This ten-label graph passes all 210 cuts and still fails `tau<10/3`.

Root and an independent reviewer checked this refinement and its control by paper reasoning only. It warrants developing a complete packing-cut initialization or coefficient-permutation strategy as the next method question. It is not a measured speedup, an executed follow-up, or a decision to replay the completed archive. A future run needs its own concrete selection; the current one ends at its original 64-round bound.

## Independent direction and record

The independently sourced [two-player preference graph](direction_preference_game.md) gives an all-parameter elementary result: every full strict finite two-player improvement graph of positive minimum outdegree satisfies `minimum outdegree * girth <= number of vertices`. The source overlaps an earlier seven-by-eleven screen; the new row-maximum reduction closes the whole ordinary full-board family. Arbitrary profile deletion, arbitrary arc deletion and nonuniform weighted expansion remain outside that theorem. No game-family computation or neighboring scan was selected.

The [kernel boundary note](direction_kernel_boundary.md) separately proves a feasible rational extrapolation that can delete short-cycle arcs beyond an ordinary convex coefficient boundary. Its exact triangle control also shows why weighted-return descent may reject a useful topology change. Pure deletion cannot lower ordinary covering optimum. The note supplies a restricted support-deletion interface, with no archived endpoint continuation or competitive graph claim.

The overall adjustment therefore remains twofold: develop global generation that couples hard short-cycle constraints to covering structure, and keep independently motivated graph sources open. The completed scalar-kernel trajectory, local circulant repairs and the closed full-game family receive no automatic neighboring experiment. The full finite mother-CH counterexample remains the objective.

The [immutable batch audit](../output/cover-separation-check.json) binds this result, the frozen sources, all 265 artifacts, the separate acceptance and the 73 unchanged predecessor audits at commit `9f54753e6132b00346839f9e206ef8932932d756`. The supervisor terminal hash is `a8c2679e0a40771a73bf36761591ef3ffb02cdbdaa4e09a3c2c88ca4d1ee0441`; the acceptance hash is `c939599d9a14eb5b358e987e260c1155ac1e523d412ac0a540061ba20173f26b`.
