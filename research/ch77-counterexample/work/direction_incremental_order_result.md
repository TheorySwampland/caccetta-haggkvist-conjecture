# Unplanted incremental construction result

The two finite CH77 diagnostics produced 64 complete model occurrences, representing 63 distinct labeled adjacency matrices, and every graph has exact outdegree seven and actual girth four. No counterexample, new extremal benchmark or target exclusion resulted. The one correction eliminated every previously reported short-cycle witness, while later models exposed other four-cycles. This completes the selected diagnostic and its correction; it does not settle unrestricted incremental search.

## Direction

The [entry](../ENTRY.md) asks for a complete mother-conjecture counterexample, with CH77 preferred and other parameters available. The previous state-elimination batch had completed inverse calibrations of known children without an independent source of unknown graphs. This batch therefore allowed every off-diagonal arc of a 77-vertex graph to change, with no supplied parent, cyclic order, seed, fixed target row, indegree condition or symmetry restriction.

The choice addressed three recorded limitations. The [coordinated fractional search](new_fractional.md) completed only two of 64 repairs and repeatedly encountered empty outgoing rows. The [old lazy SAT run](sat-note.md) still returned triangles after 937 cuts and thirty rounds, while process replacement discarded learned state. The [induced-order proposal](direction_separation.md) already had a general proof, but its executed pilot enforced only the girth-four condition. These are methodological observations, not exclusions of the underlying graph representations.

The new diagnostic keeps exact degree globally, includes every digon and triangle clause initially, and retains one incremental solver while adding stronger induced-subgraph constraints. The mathematics of local orders is reused openly. Locality of a constraint on eleven vertices does not prescribe a local perturbation of a circulant: all 5,852 arc variables remain free throughout.

## Frozen model

The [original protocol](direction_incremental_order.md), [source](direction_incremental_order.py) and [independent mathematical review](direction_incremental_order_review.md) specify the exact model. Each row has a fully defined threshold counter enforcing exactly seven outgoing arcs. The initial target has 50,512 variables and 321,552 clauses, including 2,926 digon and 146,300 triangle clauses. The counter itself contributes 44,660 variables and 172,326 clauses.

After each complete model, all-root BFS supplies a canonical shortest cycle for each root lying on a directed cycle, deduplicated into the reported witness pool. For each short witness, greedy incidence padding proposes an eleven-set. Proposals are deduplicated and ranked by reported-witness coverage, induced arc count and labels. At most eight are selected. Each selected set gets its own 55 pair-order variables, 330 transitivity clauses and 110 arc-to-order clauses. No order variable is shared between sets. The block excludes every cyclic induced graph on that set while preserving every valid CH77 graph.

Both runs use CPython 3.13.2, ephemeral python-sat 1.9.dev15 and Glucose 4.2.1 through `glucose42`, with incremental mode enabled, warm start disabled and no supplied phases or assumptions. Each target has one solver object, at most 32 complete graphs, at most eight new blocks per graph and at most 256 blocks overall. The internal interruption is 117 seconds after ready and the parent deadline is 120 seconds. Startup is separately limited to twenty seconds. Both target workers exited normally at the graph limit; no deadline, hard kill, pending block, partial file or orphan affected these results.

Each invocation first runs two fixed controls, each with an internal two-second interruption and an external five-second deadline. The fixed directed eleven-cycle with its full order block is UNSAT. The fixed directed twelve-cycle with all twelve eleven-subsets is SAT and has girth twelve. Controls have respectively 374 variables / 1,661 clauses and 1,044 variables / 6,794 clauses. Both pairs passed. There was no separate build-only or preparation-only invocation.

## Measured correction

In the original run's 31 consecutive transitions, the preceding models reported 1,842 short-cycle occurrences, of which 1,831 were four-cycles. Selected order blocks covered 458, including 454 four-cycles. Although every covered witness disappeared, 1,098 old witnesses survived in the next graph, including 1,092 four-cycles. Coverage means that all vertices lie in one selected block, not merely in the union of several blocks.

The saved [diagnosis](direction_incremental_order_diagnosis.json) checks these occurrences against the actual committed blocks and consecutive full adjacencies. Its one formal execution took 0.16075083403848112 seconds without a solver. Root and a contributor had also performed read-only extraction before this formal record. The correction was selected after inspecting the original saved graphs; its execution waited for the original independent acceptance to pass.

The [correction protocol](direction_incremental_complete.md) and [source](direction_incremental_complete.py) retain the initial CNFs, backend, selector, graph cap, block cap and time limit. For every reported short cycle not contained in one selected order block, they add its direct negative arc-cycle clause. These are global supplement clauses, serialized after the first selected block's 440 order clauses; the other blocks carry an empty supplement. No new variables are needed. A complete selected batch therefore excludes every reported short witness, including those missed by block selection. It does not enumerate every cycle of the parent graph.

The two runs have byte-identical initial CNFs and the same first adjacency. The resulting paths differ after the first constraint batch, so wall-time differences are not a general solver-performance comparison.

| Measurement | Original | Correction |
| --- | --- | --- |
| Target SAT calls / complete graphs | 32 / 32 | 32 / 32 |
| Actual girth of every graph | 4 | 4 |
| Changed rows between consecutive graphs | 5–36 | 33–52 |
| Committed order blocks | 248 | 248 |
| Direct residual clauses | 0 | 1,438 |
| Final variables / clauses | 64,152 / 430,672 | 64,152 / 432,110 |
| Sum of target solve wall seconds | 0.388864706 | 0.402181121 |
| Observed seconds from solver ready | 7.418326917 | 6.418645166 |
| Artifact finalization seconds | 0.989735833 | 0.856425042 |
| Preceding reported short witnesses | 1,842 | 1,934 |
| Covered by selected order blocks | 458 | 496 |
| Preceding reported witnesses surviving next model | 1,098 | 0 |

All 1,934 preceding witnesses in the corrected run disappear, with 496 covered by order blocks and 1,438 by the residual supplement. Of the 1,935 four-cycle occurrences reported in the next graphs, 411 already existed in the preceding adjacency but were unreported, while 1,524 contain at least one newly added arc. Thus the observed obstacle combines unreported existing cycles and newly created cycles. It is inaccurate to describe all subsequent witnesses as newly created. These are occurrence counts across model transitions, not a census of all cycles or counts of distinct cycles across the run.

The separately reviewed [archived comparison](direction_incremental_comparison.py) checks the accepted artifact hashes and actual edge presence and saves the per-transition index partitions in [its result](direction_incremental_comparison.json). Its sole run took 0.427105541981291 seconds. The 63 distinct adjacency hashes are labeled graphs; no isomorphism classification was performed.

## Independent acceptance

The [original acceptor](direction_incremental_order_accept.py) returned [ACCEPTED](direction_incremental_order_accept.json) in 5.604790165962186 seconds. The separate [correction acceptor](direction_incremental_complete_accept.py), a transparent fork preserving the original source, returned [ACCEPTED](direction_incremental_complete_accept.json) in 5.705215041001793 seconds. Each ran once under pinned Python with a sixty-second SIGALRM bound, imported no generator and called no solver.

Each acceptor independently rebuilds the complete initial encoding, including the threshold counters, and every selected order block. It verifies all saved assignments against their exact active original-clause prefixes, checks numerical counter meanings, reconstructs all complete graphs, and invokes the strict verifier's independent BFS and Boolean-power girth calculations. It also independently reconstructs the witness pool, greedy padding, full proposal ranking, block chronology and stored clause inventories. The correction acceptance additionally reconstructs every residual clause, checks exact witness coverage and confirms disappearance in each next graph. The respective assignment-clause check counts are 12,042,378 and 12,064,820.

Both acceptances verify a 305-unit input propagation refutation of the fixed negative control, with each reason and final conflict replayed. This certifies that control only. They also check all sixteen generic threshold-gate assignments and all 729 oriented four-vertex graphs against 64 pair-order assignments each: 543 graphs are acyclic and 1,536 graph/order pairs satisfy the encoding. The general order equivalence rests on the separate proof, not on this finite semantic control alone.

Each acceptance binds all 312 files of its artifact tree. Complete SAT assignments, all 539 graph arcs, block clauses, original initial/final CNFs, frozen source and protocol, events and worker outcomes are retained. The source files of the executed generators and acceptors remain unchanged. The runtime source hashes were locally available and checked during acceptance; an absent historical cache is explicitly distinguishable from a changed locally present file during later archive verification.

## Decision

This batch supplies unplanted complete graphs and a falsifiable causal correction, meeting the completed calibration branch's input-generation requirement. It does not show an improved girth–mass tradeoff. More changed rows and successful removal of all reported witnesses are measured intermediate effects, not evidence of a counterexample or of eventual convergence to girth twelve.

The selected development window is complete. A third correction, a graph/block/time increase and a direct four-cycle encoding run are not selected. The next global-method question is how to control an entire short-return relation while preserving feasible complete outgoing rows, rather than following a bounded sample of witnesses. The opposite-two-step-path encoding in [the exact review](direction_exact.md) and the full `power11` encoding in [the SAT note](sat-note.md) already exist; rediscovering them is not a new mechanism or sufficient reason to rerun them. A renewed global experiment needs a concrete comparison with that existing coverage and a measurable proposed gain.

The independent construction lane remains available and must not become another encoding variant of this run. State-elimination operators now have possible unplanted inputs, but the existence of these girth-four graphs alone does not justify a suppression scan: a proposal must identify a favorable mass/return tradeoff on the final retained graph. New parameters, arbitrary topology and independently sourced mechanisms remain available under ENTRY. No historical UNKNOWN status is changed, and no family is excluded by these two finite sequences.

The [immutable batch audit](../output/incremental-order-check.json) binds the complete record at its introducing commit. The mother-conjecture counterexample objective remains active.
