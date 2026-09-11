# Research assessment

As of 2026-09-11, no counterexample has been constructed. The full target remains an exact finite graph violating the mother conjecture, initially CH77: 77 vertices, seven distinct outgoing neighbors per vertex, and no directed cycle of length at most 11. None of the partial graphs or restricted exclusions below meets that target.

## Established result

The independently reviewed [deleted-circulant analysis](../work/structure.md) completely describes additions to the standard degree-7 circulant on 78 vertices after one vertex is deleted. Exactly nine absent arcs are individually safe for directed girth at least 12, and all nine coexist. Their union is the unique maximal extension retaining every original arc. It still has seven vertices of outdegree six, so even its 541 total arcs do not satisfy the required minimum degree. None of the 63 legal replacements of one outgoing arc by another enables a deficient vertex to receive an additional arc.

The independently reviewed [outgoing-row obstruction](../work/row_obstruction.md) concerns the different baseline on 77 vertices with forward steps 1 through 7. No replacement of at most seven arbitrary outgoing rows can meet the target. No replacement of at most thirteen consecutive outgoing rows can meet it either. These arguments allow unrestricted simultaneous changes within the chosen rows and minimum outdegree at least seven. The bounds are necessary conditions on that repair strategy, not exclusions of general CH77 graphs.

Separate SAT certificates verify the seven- and eight-row suffix cases. The research lead regenerated the full CNFs from the code, matched the archived hashes and data, and reran the independent proof checker; see the [certificate audit](sat-certificate-check.json). Inspection shows that the deleted-78 suffix repair family and the 77-circulant suffix family have exactly the same fixed rows, so these certificates corroborate subcases of the row theorem.

The [independent acceptance program](../work/verification-note.md) checks exact data using separate directed BFS and Boolean matrix powers. All 16 tests passed under the pinned Python version, including comparisons with simple-cycle enumeration on all 4,165 small loopless digraphs. Both algorithms reject the degree-7 circulant on 77 vertices because its girth is 11, and reject the 78-vertex circulant because its girth 12 equals its CH threshold. The input snapshots' eight stored SHA-256 digests were also checked and match.

The same acceptance basis now supports positive weighted constructions. A separately implemented verifier expands clusters, thins outgoing rows to the exact demand, applies the correct ceiling check before optional padding, and exports and reverifies the complete graph bytes. Its 16 tests passed, including 216 small expansions checked against an independent product definition. This prepares acceptance for the weighted search; no construction has passed the counterexample predicate.

## Computational progress

A reproducible [ejection search](../work/heuristic.md) made ten million proposals while maintaining directed girth at least 12 and maximum outdegree at most seven. The [saved graph](../work/heuristic_ejection_best.json) has 532 arcs, seven degree-six vertices, and 70 degree-seven vertices. It is not isomorphic to its seed: its indegrees range from 3 to 11, whereas the seed's indegrees are six or seven. Thus the method did explore different graph structure, but it did not improve the best arc count or obtain a counterexample.

Both independent cycle algorithms give girth 12 for this graph. All 241 individually safe missing arcs have full-degree tails, so additions alone cannot repair it. The complete search was replayed with identical graph and trace bytes in the recorded compiler environment. A failed bounded search does not prove that 532 is optimal, that 539 is impossible, or that the mother conjecture holds.

The [full SAT formulation](../work/sat-note.md) has 68,068 variables and 1,948,408 clauses before optional anchoring. The unrestricted 30-second run returned UNKNOWN. A lazy alternative added 937 cycle cuts over 30 rounds and still produced triangles. A 14-row repair run also returned UNKNOWN at its conflict limit. The same full encoding accepted the fixed degree-seven 78-vertex circulant, and independent verification confirmed its girth. Seven additional semantic tests passed, including exhaustive small fixed-graph cases and positive controls at the girth boundary.

The [weighted route](../work/weighted.md) evaluates whether replacing each base vertex with a cluster can produce a counterexample. Exact rational primal and dual certificates, checked independently with standard-library arithmetic, give the following results for positive weights on these fixed templates:

| Template | Fractional covering optimum | Minimum expanded order at outdegree at least seven |
| --- | ---: | ---: |
| Deleted circulant | 67/6 | 79 |
| Its maximal safe extension | 67/6 | 79 |
| Saved heuristic graph | 12 | 84 |

All three have girth 12. The fractional threshold for a mother counterexample through this construction is at most 11, so none passes. The fixed-degree minima are attained by integral stored witnesses. Deleting zero-weight vertices and discarding their constraints would define a different base problem and is not excluded by these certificates. The heuristic preserved the degree deficit but moved away from the fractional target, giving a reason to track both objectives in future searches.

## Mathematical direction

Exact outdegree seven is a valid existence restriction, since deleting surplus arcs cannot create short cycles. Equal indegree and vertex transitivity are additional restrictions and are not imposed on general search. The [structural note](../work/structure.md) documents primary-source theorem statements excluding vertex-transitive graphs and bounding a possible CH77 counterexample's girth to exactly 12, with the extent of source inspection stated explicitly.

The independently reviewed [cycle decomposition](../work/cycle_anchor.md) gives an exact formulation around a shortest 12-cycle. It classifies all 48 mixed attachment patterns while retaining the pure attachment cases. A short cycle either lies among the 65 external vertices or violates one of the proved bounds on an excursion through them. A finite audit checked all 7,445 local attachment patterns and 27,556 smaller graphs, with no discrepancy. The proof also supports reachability from just the 12 cycle entry points for the excursion constraints.

The resulting [anchored SAT implementation](../work/sat_anchor.md) has 70,012 variables and 1,708,084 clauses, about 12.3% fewer clauses than the first full encoding, with more auxiliary variables. Its 90-second CH77 run returned UNKNOWN. Eight additional tests passed, covering exhaustive small anchored graphs, excursion horizons, outside cycles and independent-verifier rejection. A fixed 78-vertex control again passed independent graph verification. The research lead regenerated all three recorded CNFs and independently checked the tiny UNSAT proof; see the [artifact audit](anchor-check.json). These results establish a usable exact formulation, not a solved CH77 instance or a demonstrated runtime improvement.

The weighted analysis additionally rules out nonuniform positive blowups of vertex-transitive bases and bases of maximum outdegree two. A separately reviewed [small-base lemma](../work/weighted_small_base.md) excludes sink components of order at most 14 using ten exact finite certificates. The new [three-outsider enumeration](../work/weighted_three.md) strengthens the structural boundary to **16 vertices in every sink component**. It covers all six acyclic digraph types on the three vertices outside a shortest 12-cycle, examines 25,552 normalized entry families, and certifies twelve pairwise-disjoint outgoing neighborhoods for all 2,614 maximal compatible graphs. Summing their demands forces total weight at least 84. The proof explains why every original graph is covered and why certificates survive deletion of compatible exits.

A separate program independently reconstructed the complete family and checked every certificate with Boolean cycle verification. An additional reviewer used all outside paths and all nonempty cycle subsets to check the coverage argument. The lead regenerated the result identically apart from runtime; see the [artifact audit](weighted-three-check.json). Together with the earlier lemma, this excludes every base of order at most 15 and girth at least 12, including bases formed by deleting vertices. It makes no structural claim about four or more vertices outside the cycle.

Weighted SAT on asymmetric bases is now being implemented and reviewed, with integer weights from one through seven, total weight at most 77, weighted outdegree at least seven, and girth at least 12. Exact fractional covering is an additional objective for larger asymmetric bases. Neither the smaller representation nor a bounded unsuccessful search implies that a counterexample exists or that the unrestricted target is impossible. Any parameter change must retain exact graph data, the correct ceiling threshold, and independent verification of the connection to the mother conjecture.

## Remaining gap

The central gap is still the complete object. No complete CH77 adjacency table with girth at least 12 has passed verification, and no counterexample at other parameters has passed it either. No unrestricted CH77 exclusion has been proved. Continued research must distinguish a verified witness, a proved exclusion of an explicitly restricted family, a solver limit, and a heuristic failure.
