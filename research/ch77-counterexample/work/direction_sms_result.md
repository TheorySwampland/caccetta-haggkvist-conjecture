# Directed SMS result and source assessment

## Outcome

The [selected SMS diagnostic](direction_sms.md) is complete and independently accepted. Its four-vertex control covers exactly all 218 directed isomorphism classes. The ten-vertex target produces 16 complete graphs with girth five, but every full outgoing cover exceeds four. No counterexample, new extremal benchmark, order-ten census or unrestricted exclusion follows.

This implements the change in generation requested by Owner's broader-direction review: all arcs vary, and native minimality checks operate during search. No circulant seed, prescribed automorphism, positive full support or indegree balance was supplied. The outcome still reveals a familiar covering obstruction, which informs the next generation question rather than justifying a continuation of this endpoint.

## Control

The sole control invocation ends normally in 0.5126948750112206 seconds, below its separate 30-second/8-MiB allocation. Native enumeration returns code 20 and 218 graphs. Independent acceptance derives the same orbit set from all 4,096 loopless labeled digraphs and all 24 vertex permutations. It checks each native output is actually strip-minimal and occurs once, and checks all 92 native symmetry witnesses against every canonical representative: 20,056 graph/witness checks.

The exact orbit-size histogram is `1:2, 3:2, 4:6, 6:8, 8:4, 12:60, 24:136`. Four deliberately malformed witnesses are rejected. The directed four-cycle verifies the inclusive covering boundary at four, while correctly failing the girth-five requirement. No LP or extra native solver is invoked by acceptance. The control does not exercise the patched single-SAT model export; that export is checked on each subsequent target model.

The [control receipt](direction_sms_control_accept.json) reports `CHECKED_SAVED_EVIDENCE` and `control_passed=true`; acceptance takes 0.20227079204050824 seconds before serialization. Its exact hash is the sole input to the target freeze. Sources and all five runtime tool files, including the two private Boost libraries, are identical between phases.

## Target

The sole target invocation completes all 16 prescribed rounds and reports `ROUND_LIMIT`. It makes 16 native SAT calls, 32 exact PPL LP solves, 16 matched primal-dual pairs and 16 sound cuts. Every native return is SAT. Its supervised worker lifecycle is 4.654659541964065 seconds, below the separate 60-second/32-MiB allowance. The leader is reaped and its process group is absent. No time or byte limit is reached, and there is no restart, signal or incomplete publication.

The [independent target receipt](direction_sms_target_accept.json) checks all 16 cumulative input CNFs by exact reconstruction, all native full assignments against input and symmetry clauses, all complete adjacencies, 16 feasible primal vectors, 16 feasible dual vectors and equality of each pair. It validates 4,238 symmetry witnesses and 4,848 weighted-column assignments. Graph and positive-support girths agree between independent BFS and Boolean reachability. It invokes no solver or optimizer and reuses the accepted control without replaying it. Acceptance takes 0.17024679097812623 seconds before serialization.

| Full cover | Round | Full girth | Positive support | Primitive expansion |
| --- | --- | --- | --- | --- |
| 5 | 0, 1, 3–7, 9–13, 15 | 5 | Five vertices, girth five | Order 5, minimum outdegree 1 |
| 6 | 2, 8 | 5 | Six vertices, girth five | Order 6, minimum outdegree 1 |
| 7 | 14 | 5 | Seven vertices, girth six | Order 7, minimum outdegree 1 |

The best full cover is five, with gap one above the selected gate. The girth-six support in round 14 still has actual CH ceiling seven. Support-cover optimality is not claimed. These are complete irregular graph outcomes, not evidence that support selection or a fixed coefficient template should define subsequent discovery.

The first input has 90 variables and 1,555 clauses; the last queried input has 240 variables and 2,281 clauses. The last saved cut is unqueried. The retained base plus cut deltas replace redundant copies of complete cumulative formulas. The control archive has 13 files/70,043 bytes; the target archive has 89 files/1,106,743 bytes, including their terminal records. Neither original archive is changed after termination.

Independent witness acceptance proves that every saved symmetry clause preserves every strip-minimal graph. Full canonical orbit coverage is proved only for the four-vertex control. The acceptor explicitly makes no independent proof of target model minimality or target orbit distinctness. No target UNSAT occurs, and no UNSAT proof checker is invoked.

## Next generation question

Every saved target dual has only zero and one coordinates. This supplies a specific reason to change initialization rather than extend the 16-round endpoint. For any sinkless graph and feasible integral dual \(y\), each coordinate is at most one: choose a destination in that owner's nonempty row, whose dual column constraint includes \(y_i\). Thus an integral dual with mass above four contains at least five unit owners, and their outgoing neighborhoods are pairwise disjoint. Conversely, five such owners define a feasible dual of mass five.

Consequently all \(\binom{10}{5}=252\) five-owner conditions capture every integral dual obstruction above the closed threshold. Each condition requires some pair among the selected owners to share an outgoing destination. Every observed target graph fails at least one such condition. This is the earlier integral-packing mechanism recalibrated to the new gate, not a new theorem or independently new construction source. Four-owner exclusions cannot be transferred from the old strict gate: their mass-four bound is compatible with the present inclusive boundary.

A fresh initialization with all these necessary conditions is a concrete next development question. It preserves every graph satisfying the closed full-cover gate, but does not eliminate fractional obstructions or guarantee a better cover. This batch selects no additional solver run, limit increase, target census, saturation or arithmetic scan. The accepted generator remains available for further global development.

## Independent construction

The separately conceived [Paige-loop note](direction_paige_source.md) defines every outgoing row by left multiplication with an arbitrary global nonidentity generator set in the norm-one octonion quotient. Root compared its actual state and multiplication rule with earlier mechanisms; it is a different source within this investigation, with no claim of literature novelty. Nonassociativity does not justify an automatic vertex-transitivity assertion in either direction.

Every nonscalar octonion determines a unique two-dimensional associative commutative algebra. Distinct such algebras meet only in scalars. Their norm-one groups, after the sign quotient, therefore partition the nonidentity Paige states into abelian subgroup pieces. The repeated-root case gives the additive group of the whole finite field, which need not be cyclic. Applying Hamidoune's existing Cayley inequality to each generator intersection and summing proves `(g-1)r<=n-1` for every full graph in this source.

The exact row and column degrees are both `r`, so the full outgoing cover is `n/r`. The note also proves CH for every positive expansion retaining all original states. Arbitrary retained states, vertex-dependent labels and selected transition deletion are outside the exclusion. No field, generator-set, graph, solver or numerical control is executed for this paper lane. The complete note and its final formatting passed independent review; root checked the full derivation and the primary Zorn-algebra and Hamidoune statements.

The result broadens the structural comparison while closing this specified family before an unproductive scan. A competitive independent complete input remains outstanding. The previous quadratic `{1,2,3}` subfamily and the completed girth-four trajectory remain closed at their documented scope.

## Record

The native build pins SMS `63958bd09a871e484c59270a1d0f22d482dc5770` and adapted CaDiCaL `b023aaf059babf867a7fdfc5fb342d52ffbccb25`. Three independently reviewed source repairs address directed partition boundaries, exact full-model export and missing standard stream includes. The [build receipt](direction_sms_build.json) preserves dependency pins, patches, complete build recipe and compiler history. Compilation and compiler probes were separate from the two explicitly selected research invocations.

Root read ENTRY.md in full, verified the preceding audit's 19 sources at its unique introducing commit and in the initial worktree, and saved hashes of all 78 preceding audits before changing shared documents. The baseline is `e4615c217c6399e9f9c0d66c2b4edcb7f8a8b839`. An internal goal continuation arrived during result publication; the preceding stage was classified as progress, ENTRY.md and current state were checked again, and no execution was repeated.

The worker, supervisor, protocol, build and independent acceptor received complete scope-appropriate static review before the first freeze. Both actual acceptance invocations pass. An independent result reviewer checked the saved outcomes and the five-owner interpretation; the construction note has a separate complete mathematical review. The [immutable batch audit](../output/sms-generation-check.json) binds the result at its unique introducing commit and preserves historical audit bytes. The full finite mother-counterexample goal remains active.
