# Completed exact-tiling diagnostic

The fixed global label-selection test returned a complete graph with 24 vertices, incoming and outgoing degree seven, girth four and exact ordinary cover \(24/7\). It matches the same-order, same-degree reference, without improving the degree-seven critical reference \(22/7\). Its unique optimal cover has full support. Final expansion and thinning retain the same graph and girth, so this is a mechanism control, not a CH counterexample or a benchmark improvement.

The [graph](direction_tiling_launch.candidate.json), [direct verification](direction_tiling_launch.acceptance.json) and [complete support acceptance](direction_tiling_accept.json) preserve exact data. The [batch audit](../output/tiling-direction-check.json) records the independent reviews and their scope.

## Construction and analytic result

The [exact-tiling theorem](direction_tiling_support.md) starts with a finite abelian factorization \(G=P\oplus K\). Pairwise disjoint connection translates \(t-K\) give permutation transitions \(p\mapsto\pi_P(p+t)\) on the support. For \(r\) selected labels, the support has both degrees \(r\), and uniform weights \(1/r\) on \(P\) satisfy every ambient outgoing row exactly. Writing \(C\) for that ambient Cayley graph, uniform dual certificates prove

\[
\tau(C)=\tau(C[P])=|P|/r.
\]

The return identity retains the actual state-dependent tile residuals. Such projected transitions need not commute even when both tiling factors have no nonzero period. This supplies a possible mechanism for changing support girth at a known covering cost; it does not itself predict an improvement.

Two independently developed examples failed at the counterexample threshold before computation. The 18-point support in \((\mathbb Z_9)^2\times\mathbb Z_2\) cannot have degree six and girth four: its internal graphs force strong connectivity after deleting any vertex, contradicting the required cross-layer separation. The separate [24-point Vuza support](direction_vuza144.md) in \(\mathbb Z_{144}\) cannot have degree eight and girth four. Every label divisible by four already gives a short cycle, and a general obstruction for three six-point sheets excludes the remaining degree-eight distributions. Neither theorem uses a solver. Their specified tilings and block relations are essential hypotheses.

The degree-seven diagnostic retained the same fixed Vuza factorization, with all 144 labels available and no encoded analytic residue-count or symmetry restriction. The [protocol](direction_tiling_protocol.md) was fixed before graph or formula construction. Its six-label positive control is the four-cycle with six independent vertices replacing each vertex; the matched reference is \(\operatorname{Cay}(\mathbb Z_{24},\{1,\ldots,7\})\).

## Complete formula and run

The selector represents each label by one Boolean variable, excludes packing collisions and all loops, digons and triangles, and imposes exactly seven labels. Closed walks with repeated labels are included. The [independent checker](direction_tiling_independent.py) reconstructs arc labels directly as \(q-p+K\), then enumerates actual vertex cycles rather than reusing the selector's permutation-product code.

It checked all 144 permutations and 874,368 triangle-color choices. Inclusion minimization gives 46 unary, 2445 binary and 2250 ternary forbidden sets: 4741 semantic clauses. The exact-seven sequential counter adds 3836 clauses, for 8577 clauses and 2062 variables in the [original formula](direction_tiling_selector.cnf). The cardinality block is reproduced using the same PySAT API with independently reviewed application code; that part is shared-library regeneration, not an independent encoder or an audit of the library internals. Both independently reconstructed controls have Floyd–Warshall girth four and exact rational primal/dual certificates.

Two operational corrections were necessary, and both are preserved as explicit exceptions to the protocol's original no-relaunch wording. The first preparation process failed while importing missing PySAT, before any graph or formula construction. The [dependency correction](direction_tiling_setup.md) supplies pinned packages through `uv`; the successful mathematical preparation took 0.139298 seconds, or 0.237173 external seconds. The independent semantic check took 0.281874 seconds, or 0.391417 external seconds.

The first CaDiCaL process then rejected its proof descriptor path as unwritable, returning code one in 0.006009 seconds with empty standard output and proof. The [proof-path correction](direction_tiling_launch.md) preserved that failed invocation and reused the unchanged checked formula with an owned regular proof file. The corrected process returned SAT in 0.130322 external seconds under the original ten-second solver and twelve-second external limits. Thus there were two target process invocations, including the recorded startup rejection, and one successful search. No result, partial search trace, changed formula, seed or extended target limit motivated the correction. No DRAT checker ran because the result was SAT; the solver's SAT proof stream is not an UNSAT certificate.

The complete witness satisfies every original clause, including cardinality auxiliaries. The selected labels are

\[
T=\{10,21,23,70,82,93,95\}\subset\mathbb Z_{144}.
\]

They have residue counts \((m_0,m_1,m_2,m_3)=(0,2,3,2)\), one of the analytically retained degree-seven patterns. Their disjoint translates give ambient degree 42 and support degree seven. Every one of the 144 ambient rows sees seven support vertices, proving the exact inherited covering certificate directly.

## Actual support acceptance

Both BFS and Boolean matrix powers give girth four on the complete 24-vertex graph. It has a single strongly connected component. Exact rational elimination gives

\[
\det A=-123039\ne0.
\]

Every optimal cover satisfies \(Ax=\mathbf1\): summing the 24 constraints and using indegree seven leaves no slack at objective \(24/7\). Nonsingularity therefore makes \(x=\mathbf1/7\) the unique optimum. No alternate optimal positive support exists for this returned graph. This is not a claim about arbitrary nonoptimal covers or arbitrary other induced supports.

The protocol's conditional singular-matrix LP branch was unnecessary: zero covering problems and zero PPL solves ran. The unique positive support is all 24 vertices, with no sink restriction. Clearing denominators gives 24 unit-weight vertices and demand seven. The full graph already has exact outdegree seven, so deterministic thinning changes no row. The [acceptance process](direction_tiling_accept.run.json) completed in 0.072283 external seconds and confirms

\[
(N,r,g)=(24,7,4),\qquad
\tau-(g-1)=3/7,\qquad
N-r(g-1)=3.
\]

The [independent outcome audit](direction_tiling_outcome_check.json) reproduces the determinant by integer Bareiss elimination and girth by Floyd–Warshall. It checks all 8577 clauses of the original witness, 55 embedded source/artifact bindings, the tiling relation, cover, full support and final graph. It completed in 0.057025 external seconds, with no target solver, LP or alternate support search.

The selected coloring does exhibit the proposed noncommutativity: on the group-labeled support, \(T_{10}T_{21}(15)=86\), whereas \(T_{21}T_{10}(15)=14\). Thus noncommuting projected transitions actually occur in this control. This observation concerns that coloring only; it does not exclude another presentation of the uncolored graph as a circulant or establish a covering improvement.

## Direction decision

This test changes the construction mechanism from a retained circulant repair to a global exact-tiling projection. It still imposes equal incoming/outgoing degree and, for this instance, an equitable cyclic four-sheet partition. Nonperiodic factors do not remove that partition. The degree-eight obstruction arises from its regular cross relations, while the degree-seven control supplies no qualifying gain. Aperiodicity or a noncommuting edge coloring alone cannot establish that the returned uncolored graph is non-circulant.

Close this fixed diagnostic and do not select a neighboring tiling, group order, support or label count automatically. Preserve the factorization theorem, the two scoped exclusions and the verified graph as reusable results. The next construction brief returns to the complete mother-conjecture objective, with a compact benchmark and obstruction summary. It should explain how shared outgoing neighborhoods can save covering mass while controlling their short returns. That question does not require a group representation, nor does it prohibit one or require irregular degrees. The current result does not justify a general exclusion of Vuza tilings, optimal Cayley supports, or CH graphs.
