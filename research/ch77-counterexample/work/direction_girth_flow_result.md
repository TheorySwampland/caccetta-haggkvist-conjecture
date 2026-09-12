# Degree-preserving girth completion

The selected diagnostic constructs and independently verifies a complete graph whose girth rises from four to five through a degree-preserving update of exact rank two. The [theory](direction_girth_flow_theory.md) gives the exact finite completion domain. The [generation protocol](direction_girth_flow.md) and [independent acceptance protocol](direction_girth_flow_accept.md) define its single bounded run and evidence boundaries.

## Allocation

The previous balanced trajectory and its stopping certificate remain immutable. A new calculation is justified here by three additional facts: its terminal graph has exactly one four-cycle; every two-row degree-preserving change is covered by the existing rank-one stationarity argument; and the new three-root threshold reduction makes the first potentially stronger row interaction exactly checkable without a general optimizer.

The input is the accepted complete 77-vertex graph with seven incoming and seven outgoing neighbors at every vertex. The question is whether changing at most three outgoing rows, while retaining all these degrees, can raise its actual girth from four to at least five. The input has no supplied cyclic order and is not vertex-transitive, but the question remains local and imposes an incoming-degree invariant. It does not itself resolve Owner's broader concern about concentrated construction sources.

There are 73,150 root triples. The 62,196 triples missing the unique four-cycle retain it and are excluded analytically. Every other triple clears all remaining cycles of length below five. Its complete row-completion domain is the union of 56 threshold profiles, each decided by seven exact Hall cut inequalities on at most 21 destinations. A passing profile can be decoded by an integral flow into a full graph.

## Decision boundary

The selected calculation stops after its first fully checked construction proposal, complete finite exhaustion, or its single 60-second alarm. Generation and independent acceptance are separate invocations. Independent acceptance must verify any full returned graph, or reconstruct the complete recorded negative domain before a finite exclusion is reported. A timeout leaves uncommitted work unknown.

No outcome automatically selects four rows, girth six, a new seed, a plateau walk, another endpoint, or an increased limit. An exhaustive negative result concerns only this input and degree-preserving changes to at most three rows that eliminate every four-cycle. It is not a local minimum of the entire short-trace objective: later trace coordinates might improve while the fourth trace stays four.

The parallel [conservative resource-transfer source](direction_construction_input.md) starts from a different complete state construction. Its disjoint outgoing demands certify cover at least girth; rotation compression introduces loops or digons. That analytic diagnosis selects no trial or neighboring variant. Independently motivated complete adjacency generation, with arbitrary incoming degrees and joint return and outgoing-cover control, remains an open allocation beyond these two scoped questions.

## Execution

The sole generator returned `FOUND_COMPLETION` in 9.960035791969858 seconds, including 0.19130904198391363 seconds of semantic controls. It stopped normally at its first successful profile, without an alarm, pending block or error. Its separate finite persistence took 0.07004587497795 seconds. The process handle was polled to terminal zero exit, and stderr is empty.

The controls passed all 15,625 root-cost tables, including 6,771 safe tables; all 1,536 tiny allowed-mask instances; and the six demand-compatible completions and 56 profiles of the fixed three-digon graph. Exactly two of those six completions have girth at least five, and eight profiles pass. Each Hall family enumerated 27 raw row tuples, with respectively six, six and three compatible assignments. The family feasible-mask counts are 247, 34 and 19. These are finite semantic fixtures, not target inputs.

The target committed 7,739 root blocks and 433,354 profile checks. The first 7,738 blocks are completely negative. In block 7,739, roots `(28,38,58)`, the 26th profile `(2,4,2)` admits a full integral flow of value 21. The final graph has 77 vertices, 539 arcs, exact incoming and outgoing degree seven and actual girth five. The complete graph is available as [standalone adjacency data](direction_girth_flow_graph.json), a literal extraction of the already accepted solution.

Only these three arcs change:

| Source | Removed destination | Added destination |
| --- | --- | --- |
| 28 | 38 | 69 |
| 38 | 69 | 12 |
| 58 | 12 | 38 |

All other adjacency entries are unchanged. The move removes the original four-cycle's arc `58→12`, while its coordinated redistribution creates no shorter cycle. The new graph has the five-cycle `0→1→7→16→19→0`. These are consequences of full adjacency verification, not a check limited to the removed witness.

## Independent acceptance

The sole independent acceptor returned `ACCEPTED` in 14.374998791026883 seconds under its separately frozen 120-second bound. Its process handle was polled to terminal zero exit, with empty stderr. It imports no generator and reruns no previous descent. It reconstructs the input certificate, every selected control, every committed root domain and distance using forward BFS, and all 433,354 profile records and cut capacities. The first-failed-mask histogram, in mask order one through seven, is `(253055,137095,7267,34659,672,321,284)`, summing to 433,353 negative profiles. The remaining profile supplies the positive flow certificate.

Full BFS and Boolean-power verification independently agree on girth five and the exact CH77 degree parameters. The accepted adjacency SHA-256 is `ef433e1ef3fa952acdb838f118a90cf6d89b1acb44ac345270d5b7375e1afc56`. The generator result SHA-256 is `82a41d3e705ed9e3d53723c7644616593f443824203963a7d10cbe10dcdebe5c`; the acceptance result SHA-256 is `8c7672b869b5367a2375380c31d871d9e563f8622a8028329b2e5c34d9bbeaa8`. The standalone export has SHA-256 `ef9d199d64cea259de2a0f913699dcd7ff730b8a7ba8d25894e0934d6eeb400b`, with adjacency entry-for-entry equal to the accepted object.

The actual changed rows are precisely the three selected roots. On difference rows `(28,38)` and columns `(12,38)`, the minor is

\[
\begin{pmatrix}0&-1\\1&0\end{pmatrix},
\]

with determinant one. Three changed rows with zero column sum give rank at most two, so the update has exact rank two. Its girth gain strictly lowers the fourth trace from four to zero. Together with the immutable predecessor stationarity certificate, this demonstrates an actual escape from that graph's two-edge-switch minimum. It does not establish escape from an unrestricted outgoing-row minimum, which was never certified for this input. It also does not exclude eventual improvement through a sequence of rank-one ties or establish stationarity of the new graph.

## Assessment

The diagnostic answers its selected question positively: coordinated three-row interaction can remove a short cycle that the entire earlier rank-one exchange domain could not improve. This is a method result on a complete graph, with genuine girth gain and preserved degree sequences. Its exact full outgoing cover remains eleven by uniform primal and dual weights `1/7`. It is not a mother-conjecture counterexample, a new extremal benchmark or a controlled performance comparison between construction methods.

The later 3,215 root triples and later profiles of the successful block were not checked. No full three-row neighborhood exclusion or three-row trace-stationarity certificate is claimed. There was one new generation process and one independent acceptance process, with no target restart, second target, LP, SAT, general optimizer, source correction after execution, or continuation on the returned graph. The generator's integral-flow routines ran only in the selected tiny controls and once for the positive target; independent acceptance used direct tiny incidence enumeration and checked the target flow literally.

The selected local diagnostic ends with this result. Broader complete-graph construction remains necessary; neither this success nor the independent resource-transfer obstruction selects a neighboring repair or source scan. The [batch audit](../output/girth-flow-check.json) binds the exact sources, protocols, accepted graph and reporting decision while preserving every historical audit.
