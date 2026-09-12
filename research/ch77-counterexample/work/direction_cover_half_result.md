# Complete half-integral separation result

The [selected global diagnostic](direction_cover_half.md) completed 54 exact graph/cover pairs before the archive reached its prescribed capacity. Independent acceptance passed the entire saved prefix. All returned graphs have actual girth four, strictly positive optimal primal and dual weights on all ten labels, and no feasible rejecting half-integral dual. The best full cover is `24/7`, below the preceding batch's `7/2` but still `2/21` above the strict `10/3` comparison. There is no counterexample, new extremal benchmark or domain exclusion.

## Complete initialization

The new base represents every half-integral rejection, not only the two patterns motivating it. Sinklessness bounds each half-integral coordinate to `0,1/2,1`; a rejecting vector can be reduced to mass `7/2`. Three unit owners and one half owner are already covered by the four-owner family. The remaining cases have zero, one or two unit owners and respectively seven, five or three half owners.

All 3,900 resulting cuts and all 210 packing constraints are present from the start, using shared pair and triple intersections. The exact base has 1,455 variables, 9,370 clauses and 57,585 literals. Every one of the 90 loopless arcs remains free. No graph seed, old learned cut, prescribed support, incoming degree, symmetry or primal denominator is imposed. Subsequent exact PPL duals remain unrestricted rational vectors.

Both selected literal controls passed their expected verdicts. The padded seven-cycle fails the half-integral family. The ten-cycle with steps one through three passes it and has exact cover `10/3` by its uniform rational primal and dual certificate. Equality is not the selected strict gain. Neither control calls SAT or LP, and the old fixture suite was not replayed.

## Execution and incomplete publication

The sole supervisor invocation used execution session `48869`; root polled that same handle to terminal exit zero. It made 54 CaDiCaL calls, all SAT, and 108 exact PPL LP solves. All 54 graph/cover pairs and their 54 cuts were committed. The original limits were 64 pairs, 60 supervised worker seconds and 33,554,432 archive bytes.

The supervisor reported `ARTIFACT_CAP`, observing 33,694,856 bytes, an observation overshoot of 140,424 bytes. It sent SIGTERM at worker lifecycle `15.84372587496182` seconds, reaped the worker with native return code `-15`, and confirmed that the process group was absent. Total worker lifecycle was `15.873852499993518` seconds. No time limit fired, no KILL was required and no process was restarted.

Round 54, the attempted fifty-fifth round, contains only `{round:54, stage:"cnf_writing"}`. Its raw `round_054.cnf` file has 748,022 bytes, but no committed CNF binding, SAT entry or solver log exists for that round. These bytes remain archived as incomplete publication; they are not accepted as an additional queried formula or graph. The worker produced no `result.json`, so it did not report `ROUND_LIMIT` or a normal mathematical terminal status. The supervisor owns the recorded stop.

The artifact inventory contains no `.tmp` or `.part` suffix. That filename observation does not make round 54 complete. Progress and round records agree on 54 SAT calls, 108 LP calls and 54 pairs/cuts, with no atomic-checkpoint lag. The 54th cut is saved but has not received a subsequent solver query.

There are 226 artifact files totaling 33,723,900 bytes including the 29,044-byte terminal record. All 54 solver stderr files and the worker stderr are empty. The first queried CNF has 1,455 variables and 9,370 clauses; the last queried one has 1,985 variables and 29,398 clauses. Terminal SHA-256: `e26c42f4c24da4a226d9af00a1d7d05d4c6144e2dfe8a3269038afd582ff05ca`.

## Independent acceptance

The sole [independent acceptance](direction_cover_half_accept.json), execution session `46732`, was also polled to terminal exit zero. It reports `CHECKED_SAVED_EVIDENCE`: 54 complete CNFs and native SAT assignments, 54 complete graphs, 54 feasible primals, 54 feasible duals, 54 equal-objective pairs and 54 sound general-dual cuts. The interrupted formula publication remains explicitly incomplete. Acceptance makes no solver or optimizer call.

All 70,080 local auxiliary assignments passed: 2,880 for pair conjunctions, 23,040 for pair-intersection disjunctions, 13,440 for triple conjunctions with independently derived pair values, and 30,720 for triple-intersection disjunctions. Every saved graph also passed direct checks of all 210 four-owner intersections and all 3,900 half-integral column-load conditions. The 540 learned weighted columns passed 276,480 local truth assignments. All actual full/support girths agree between BFS and Boolean powers, and the compact expansion parameters pass exact arithmetic.

The acceptance record measures `2.351713874959387` seconds before output serialization. Its own 120-second alarm covered exclusive output writing as well; that metric is not a complete wall-time measurement. Acceptance SHA-256: `65191e73d14440b2fbc2d182030d56c4613dd684dea0be75eb135dfa980d3c93`.

Root fully read the worker, supervisor, combined protocol, acceptor and acceptance protocol before the freeze. Independent source and mathematical reviews passed. The four manifest maps and exact OR-clause literal ordering were aligned before execution. All nine frozen source and three tool bindings remained unchanged afterward; the [binding record](direction_cover_half_artifact/bindings.json) retains their bytes and identities. No preflight model, research-source import, solver or separate control execution occurred.

## Covering and topology

All 54 literal full adjacency hashes are distinct. Every saved primal is strictly positive, so its selected support is the same ten-label graph, with the same adjacency and full optimum. The frozen `optimality_claimed:false` support fields remain unchanged; here equality of the full and support graph independently transfers the already checked full optimum. Strict positivity was an observed outcome, not a model constraint. Every saved dual is also positive on all ten owners.

| Full optimum and primitive `(order, minimum outdegree)` | Occurrence | Least dual denominator |
| --- | --- | --- |
| `24/7`, `(24,7)` | 9 | 7 |
| `7/2`, `(14,4)` | 2 | 4 |
| `57/16`, `(57,16)` | 5 | 16 |
| `18/5`, `(18,5)` | 38 | 5 |

All full and support girths are four; full arc counts range from 24 to 33. The best rounds are 5, 10, 22, 23, 38, 39, 40, 42 and 49. No full-cover gain or compact counterexample predicate is true. In particular, the mass-`7/2` outcomes do not contradict half-integral rejection: their quarter-integral duals have eight weights `1/4` and two weights `3/4`. An objective being half-integral does not imply existence of a half-integral optimizer.

Exactly four sorted denominator/coefficient patterns appear. They are `(7;1,1,1,1,3,3,3,3,4,4)`, `(4;1,1,1,1,1,1,1,1,3,3)`, `(16;3,3,3,3,4,4,4,4,13,16)` and `(5;1,1,1,1,1,1,1,2,4,5)`, with the respective counts in the table. These are observed certificates, without a classification of all possible duals or graph isomorphism classes.

## Representative identification

Root and an independent reviewer checked one complete representative at each covering value by literal row identities. In the table below, a tuple of four vertices specifies its internal directed four-cycle. Outer arcs mean every arc between the corresponding blocks. Singletons have no internal arc.

| Round | Exact construction |
| --- | --- |
| 5 | Outer `C7(1,2)` with cyclic blocks `(0),(1),(2,6,8,3),(4),(5),(7),(9)` |
| 25 | Outer `C4` with blocks `(0,3,1,2),(4),(5,8,9,6),(7)` |
| 16 | Outer `C4` with adjacent expanded blocks `(0,3,1,2),(4,5,7,8),(6),(9)` |
| 0 | Outer `C4` with blocks `(0,3,2,1),(4,5,9,6),(7),(8)`, with arc `1 -> 9` deleted |

Thus the best representative substitutes a four-cycle for one vertex of the known seven-cycle control. It improves that control's cover by `1/14`, while remaining above the already known ten-cycle boundary control at the same girth. The two mass-`7/2` representatives were not both classified; round 25 demonstrates opposite four-cycle substitutions, and its selected ten-label graph is not the previous seven-vertex core.

For round 16, per-vertex primal weights on the four displayed blocks are `(1/4,3/16,13/16,1)` and dual weights are `(3/16,1/4,1,13/16)`. Every row and column load equals one and both masses are `57/16`. For round 0, the saved numerator vectors

\[
p=(2,1,1,1,1,1,1,4,5,1),\qquad
q=(1,1,1,1,1,2,1,5,4,1)
\]

satisfy `A*p=A^T*q=5*1`, with both numerator sums 18. Deleting its single cross-block arc therefore increases the full optimum from `57/16` to `18/5`, by `3/80`. The deletion breaks the two large blocks' module property; no formal primeness conclusion was made.

These are representative identifications and exact certificate readings, not an isomorphism classification of all 54 graphs. No new solver, graph verifier or enumeration ran for the paper checks. The graphs were generated with global adjacency freedom; recognizing familiar construction patterns afterward does not justify another local repair of those patterns.

## Evidence storage and next allocation

The observed capacity bottleneck is concrete: the 55 CNF files occupy 28,049,701 of the archive's 33,723,900 bytes. Every successive file repeats the full base and all prior cuts. Round JSON contributes 3,908,065 bytes; all other evidence contributes 1,766,134. The capacity stop supplies no stationarity, exhaustion or solver difficulty conclusion.

A reviewed possible correction preserves every exact queried formula through lossless compression. After a solver releases its plain CNF, stream a deterministic gzip copy inside the same counted archive, counting both copies during conversion. Close and publish the compressed file, then atomically commit its compressed binding together with the original formula's byte count and hash before removing the redundant plain copy. Before that commitment the old plain binding remains authoritative; afterward both copies may temporarily remain. An independent acceptor would check both hash layers, decompress and reconstruct the complete formula, and validate the same native assignment. Storage state must remain separate from mathematical round stages.

This is a future implementation question, not an executed compression trial, a promised size reduction or an authorization to enlarge the cap. All transient and compressed files would remain inside the same capacity scope, and compression would consume the same worker time allowance. The current archive and interrupted record remain unchanged. No post-stop compression, restart, extra round or second diagnostic is selected here.

The global method now removes all half-integral rejection families and reaches a lower observed covering minimum, with unrestricted later rational certificates. The comparison uses 54 new completed pairs versus 64 in the preceding batch; it is not a matched performance experiment. Before further computation, address the repeated formula storage or another concrete mechanism bottleneck, without automatically escalating denominators or enumerating all coefficient permutations.

The separately briefed source work produced a [projective-action analysis](direction_projective_action.md). Final audit review identified overlap with the earlier [projective-dynamics diagnostic](direction_trial.md), which already gives fractional-linear updates, regular covering certificates, positive-word/discriminant tests and non-vertex-transitive graphs. The initial keyword search had missed that note. This independently rediscovered mechanism is not new to the repository; the current six-vertex control does not establish source diversification.

The new scoped analysis is a general odd-field formulation and a reviewed subgroup argument: at target ceiling at least five, any counterexample from the collision-free source must generate full `PSL2(q)` or `PGL2(q)`. That remaining source is open; no competitive high-girth input or larger-field computation was obtained. Obtaining a different complete construction input remains outstanding. Future overlap checks must compare defining maps and state spaces, as well as terminology; no larger-field scan is selected here.

The full finite mother-conjecture counterexample remains the objective. The [new immutable audit](../output/half-integral-check.json) preserves all 75 historical audits at baseline `a01b41383c6f6ae0966d66bcea6fe1d74153f6b1`, including the preceding packing archive. Historical UNKNOWN results remain UNKNOWN.
