# Integral packing generation result

The [fresh packing-initialized allocation](direction_sms_packing.md) completed normally and its [independent acceptance](direction_sms_packing_accept.json) passed. It produced 23 complete graphs and exact primal/dual pairs, followed by a solver-reported UNSAT query. No counterexample, new extremal benchmark or independently certified domain exclusion follows. The full objective in [ENTRY](../ENTRY.md) remains active.

## Accepted execution

Root froze seven reviewed source files, five unchanged tool files and the earlier accepted four-vertex control receipt at baseline `a11afb1742ee033ee2a3334b2b7212b4bbca8689`. The [freeze](direction_sms_packing_freeze.json) has SHA-256 `3bd33fd60e0f010fd1bfe8e1cc0e1225b88bc895784479a0bb338d8badaecff2`. The selected formula keeps all 90 arcs free and adds all 252 necessary five-owner packing conditions through shared auxiliary variables. No old graph or endpoint is an input. Both new literal controls run before the first native call; the old four-vertex enumeration is reused by its accepted hash without replay.

The sole supervisor invocation finishes in 13.248501624970231 seconds, with 24 native calls, 46 exact PPL solves, 23 complete pairs and 23 completed cuts. Queries zero through 22 return SAT; query 23 returns code twenty. Its worker status is `solver_UNSAT_UNVERIFIED`. The 64-call allowance is not exhausted. No deadline or byte limit is reached, and there is no restart, interruption or incomplete publication. The worker leader is reaped and the process group is absent. The [terminal record](direction_sms_packing_artifact/terminal.json) has SHA-256 `8b3431f202b4743d6f63c9d7bb247f220c3607afcca5009af5eb095ae08585e9`.

The archive contains 129 files totaling 2,474,948 bytes including the terminal record. Maximum observed live storage is 2,544,160 bytes, including transient cumulative formulas, under the 32 MiB allowance. Base-plus-delta reconstruction gives 495 variables and 3,292 clauses for the first query and 725 variables and 6,115 clauses for the final query. Every completed cut is included in that last query. These are supplied clauses before the native symmetry clauses.

## Independent acceptance

The sole new standard-library acceptor returns `CHECKED_SAVED_EVIDENCE`, with both literal controls checked and no compact counterexample. Its recorded duration before serialization is 0.5323301250464283 seconds; the 120-second alarm also covers exclusive result serialization. Receipt SHA-256 is `115354b6ac698aa3b096903b799654a9f681038ac7031c064db1dab1ec83fc52`.

Acceptance reconstructs all 24 supplied CNFs, verifies all 23 complete signed models against their original and symmetry clauses, checks every full graph by BFS and Boolean reachability, and verifies every exact primal/dual pair, cut and positive-support expansion. It checks 9,227 symmetry witnesses, including 706 in the final query; 62,400 weighted-column assignments; and 5,796 target five-owner conditions. The new auxiliary definitions pass 2,880 conjunction assignments and 23,040 eight-input disjunction assignments. Both complete literal-control assignments are checked against all 3,292 clauses and all 252 owner sets. The positive initialization control has cover `9/2` and no failed clause; the negative control has cover five and exactly six failed packing clauses.

No solver or optimizer is called by acceptance. No historical mathematical acceptance is replayed. Old control provenance is validated against the old worker and acceptor identities and their nested source/tool bindings, while the derivative uses its own frozen identities. All historical audit and execution bytes remain unchanged.

## Cover and graph

Every returned full graph and every selected positive support has actual girth five. Every selected support contains nine vertices. The frozen acceptor transfers a feasible support covering certificate without claiming support optimality; the separate structural argument below supplies matching support duals afterward. The exact full-cover outcomes are:

| Full cover | Count | Round | Primitive support expansion | CH ceiling |
| --- | ---: | --- | --- | ---: |
| `9/2` | 6 | 0, 1, 2, 6, 7, 15 | Order 9, minimum outdegree 2 | 5 |
| `24/5` | 17 | All other SAT rounds | Order 24, minimum outdegree 5 | 5 |

The best full cover is below the preceding uninitialized diagnostic's five and remains above the inclusive target four. The literal initialization control already supplies cover `9/2`, so this is no new extremal benchmark. The changed hard conditions and different query counts also preclude a matched performance comparison.

All saved rejecting duals are nonintegral, as the new initialization requires for mass above four. Five of the six mass-`9/2` duals put one half on nine owners and zero on one. Round seven instead has three unit coordinates, three half coordinates and four zeros, illustrating that the same objective does not determine a unique selected dual pattern. Every mass-`24/5` dual has three unit coordinates, one coordinate `4/5`, five coordinates `1/5` and one zero. Thus the observed remaining obstruction is not exclusively half-integral. This finite list does not classify all fractional obstructions.

Full arc counts range from 19 to 27, and individual outgoing degrees range from one to nine. The search did not impose a circulant backbone or degree balance. No independent global-minimality proof for the returned target labelings, target isomorphism census or orbit-distinctness claim is made.

## Support structure

Independent manual analysis identifies every saved support, with literal relabelings rather than a permutation search. Root separately checks all 23 proposed maps against every outgoing row and verifies the displayed rational primal/dual pairs. The [standalone support certificate](direction_sms_packing_support.json), SHA-256 `65efe2dc2d407d3caac279379b5db756e53d521b386f6e6b7c3fe8f14cd3547f`, binds each original round and records both support-index and original-label maps. This additional certificate comparison calls no SAT solver or optimizer and does not modify the frozen acceptance.

The six mass-`9/2` supports are exactly the directed circulant `C9(1,2)`. Uniform half-weights independently certify both primal and dual feasibility, so each support optimum is `9/2`. The seventeen mass-`24/5` supports are a directed five-cycle with one vertex replaced by another directed five-cycle. Write the internal cyclic block as `B`, and its four external singleton positions in order as `s1,s2,s3,s4`. Every block vertex points to its next block vertex and `s1`; the remaining rows are `s1→s2→s3→s4→B`, with the last row containing all five block vertices.

On this latter nine-vertex graph, give each block vertex primal and dual weight `1/5`. The singleton primal weights are `(4/5,1,1,1)` and singleton dual weights are `(1,1,1,4/5)`. Every primal row and dual column is tight, and both masses are `24/5`. Internal and external cycles have length at least five, and the internal block itself supplies a five-cycle. This proves the exact support optimum and girth directly. The two support families are nonisomorphic, as their outgoing degree sequences differ.

Thus the selected supports have exactly two isomorphism classes, both using familiar cyclic or vertex-substitution structure; the substitution operation already appears in the earlier [half-integral result](direction_cover_half_result.md). The unrestricted generator discovered these objects without being restricted to their families. Their recurrence is evidence about this finite output, not a reason to return to local circulant repair. The discarded zero-primal-weight vertex need not be acyclic in the full graph, and no classification of the full ten-vertex graphs follows.

## Meaning of the final query

Every genuine ten-vertex graph satisfying girth at least five and full cover at most four has a labeling that survives the final supplied formula and all 706 saved final-query symmetry clauses. Packing initialization is necessary; every rational cut has rejecting dual mass strictly above four; and each checked symmetry witness preserves every strip-minimal labeling. These implications have been checked separately from the native UNSAT report.

The missing step is an independently checked proof that this concrete final formula, together with those final-query symmetry clauses, is unsatisfiable. A fixed formula with 725 variables and 6,821 clauses can be reconstructed from already saved evidence. A checked proof for that formula would exclude the specified ten-vertex covering domain. It would not exclude arbitrary graph order, arbitrary girth/cover gates or the full mother conjecture. No such proof generation or checking occurs in this batch, and the current result remains solver-reported UNSAT only.

This concrete proof question takes priority over automatically adding another denominator family or extending the finished trajectory. The next allocation should first establish a reproducible fixed-formula proof route and its bounds. The broader construction objective remains global adjacency generation together with independently motivated complete sources; a small-order exclusion would be a checkpoint, not its replacement.

## Independent source comparison

A source brief conceived without the old catalogue proposed cycle gluing on a linear hypergraph. Its state set is the hypergraph vertex set; each block has an arbitrary cyclic ordering, and a vertex points to its successor in every incident block. Distinct blocks intersect in at most one vertex, so these successors are distinct and the outgoing degree equals the incident-block count.

If every vertex belongs to at least \(r\) blocks and the resulting graph has girth \(g\), every block has at least \(g\) vertices. At any vertex \(v\), the other vertices in its incident blocks are disjoint, giving

\[
n-1\ge\sum_{B\ni v}(|B|-1)\ge r(g-1).
\]

Thus every complete graph from this source satisfies CH. Semantic comparison found the existing [rooted cycle-packing condition](direction_root_cut.md#necessary-condition): a counterexample requires fewer than \(r\) internally disjoint cycles through every root. Here the supplied block cycles attain exactly the outgoing degree, so the argument is a direct application of that earlier obstruction. The [complete-lift return-cycle lemma](direction_complete_lift.md#return-cycle-lemma) already contains the same counting step. This is a rediscovered application, not a new obstruction theorem or competitive construction mechanism.

The earlier [geometric line construction](direction_geometry.md) has different updates: each block carries a transitive tournament, rather than a cycle supplying one successor. The block-cycle argument therefore does not exclude it; its recorded [trace obstruction](direction_geometry_obstruction.md) is separate. Likewise, the [ownership hypergraph](direction_duality.md#a-hypergraph-with-unassigned-rows) treats hyperedges as entire outgoing rows, not supports of supplied cycles. No numerical graph, new solver, parameter scan or neighboring cycle-gluing variant is developed for this brief.
