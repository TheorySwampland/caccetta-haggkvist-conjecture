# Complete-row return descent

The exact descent improved actual girth from four to eight while keeping all 77 rows at exact outdegree seven. Its first 128 strict transitions reached girth seven and the predeclared move limit. One continuation added 39 strict transitions, reached girth eight, and then certified a single-row local minimum. Independent acceptance verified every complete graph, trace and selected row. No counterexample or new extremal benchmark was obtained.

## Mechanism

The [entry](../ENTRY.md) retains the complete mother-conjecture counterexample as the objective. The preceding [incremental diagnostic](direction_incremental_order_result.md) supplied unplanted complete adjacency, but removing every reported short-cycle witness still left unreported and newly created four-cycles. The new method evaluates all short closed walks, while preserving complete outgoing rows even when the graph remains cyclic.

The cost is the lexicographic vector of exact integer traces at lengths two through eleven. It is zero exactly when the loopless graph has none of those short cycles. Later coordinates can increase after an earlier coordinate decreases. In particular, a lower vector is not a componentwise decrease or a lower sum of all coordinates. Its zero prefix, and therefore the achieved girth lower bound, cannot decrease.

The [reviewed row theorem](direction_return_row.md) makes a complete outgoing-row optimum inexpensive. Zero a chosen row to form \(B\); each possible destination receives the vector of counts \((B^t)_{vu}\) for \(0\le t\le10\). Select the seven lexicographically smallest vectors. The rank-one determinant identity expresses the global trace change through first-return counts, proving that this selection is optimal among all seven-element outgoing subsets for that row. Full count profiles are essential; shortest-return distances alone do not give the same optimization.

Each iteration evaluates this exact optimum for all 77 rows against the same current graph, selects the best strict trace decrease, and replaces one complete row. Thus the objective covers all short returns, but the move neighborhood remains one row at a time. The multirow determinant formula has cross terms and does not permit independent sorting of all replaced rows. No global-convergence or all-graph exclusion follows from exact coordinate optimization.

This differs from the [old ejection search](heuristic.md), whose states preserved girth twelve while suffering deficient rows, and from [exact-degree repair](regular_heuristic.md), which accepted only fully girth-twelve repaired graphs and discarded all recognized seed relabelings. The new method accepts complete cyclic intermediate graphs and has no supplied circulant parent, fixed arc, indegree condition, symmetry restriction or isomorphism filter. The first input is prescribed by position: the last graph of the accepted corrected incremental sequence. No earlier graph bank was screened for a favorable starting state.

## First diagnostic

The [frozen protocol](direction_return_descent.md) permits 128 accepted moves and sixty seconds for semantic controls plus descent, using standard-library Python 3.13.2. The [generator](direction_return_descent.py) was read and reviewed before its sole execution. It computes proposed trace differences by a first-return recurrence and checks each accepted full graph by separate integer matrix powers and BFS. Exact sorted adjacency, all 539 arcs, all trace coordinates and all 77 row proposals of every completed iteration are retained in the [raw record](direction_return_descent.json).

Before the target, the fixed semantic control examines all 162 loopless four-vertex graphs of exact outgoing degree one or two, every root, and every legal replacement row. The 1,944 replacement cases verify the trace recurrence against direct powers and the 648 row optima against exhaustive replacement comparison. A fixed directed twelve-cycle has zero cost and no strict improving move. These are semantic fixtures, not construction parents or new benchmark examples.

The target completes 128 strict moves in 4.060654291999526 seconds including 0.07965558295836672 seconds of controls. It stops normally at `MOVE_LIMIT`, with no alarm or pending work. Separate final persistence takes 0.019090791989583522 seconds. The [stdout log](direction_return_descent.stdout.log) records that duration and the final JSON hash; stderr is empty. There was no build-only call, replay, solver, optimizer or numerical correction.

| First state attaining girth | Girth | Number of retained states at this girth |
| --- | --- | --- |
| 0 | 4 | 56 |
| 56 | 5 | 46 |
| 102 | 6 | 20 |
| 122 | 7 | 7 |

The 129 retained states include the initial graph. Fifty-seven different row owners are selected during the trajectory. The initial trace vector is

\[
(0,0,2112,18365,129234,838138,5682416,39831705,281793795,1982065778),
\]

and the final vector is

\[
(0,0,0,0,0,17227,1598976,41646915,558470380,4869470496).
\]

Coordinates correspond to lengths two through eleven. The growth of some later counts is consistent with the declared lexicographic rule. The final graph has girth seven, below the twelve required for CH77. No covering LP, support selection or isomorphism classification was performed, and no new extremal benchmark is claimed.

The separate [acceptor](direction_return_descent_accept.py) returned [ACCEPTED](direction_return_descent_accept.json) in 3.5005414999905042 seconds, under a sixty-second SIGALRM bound. It independently reconstructs full integer powers, incoming-list first-return profiles, formal-series inverse convolution, every graph transition and all 9,856 complete row optima. The strict verifier computes actual girth by independent BFS and Boolean powers. The ordered finite-control checksum, label ties, input hashes, complete-state chronology and limit outcome also pass. No generator import or new search occurs in acceptance.

## Continuation

The first run stopped because of its move cap while already demonstrating a girth gain. After independent acceptance passed, Lacia selected one bounded continuation of the same exact rule from state 128. It permits at most 1,024 additional strict moves and sixty seconds, stopping earlier at a candidate or the first fully checked single-row minimum. This is a development decision supported by the observed gain, not another correction to the earlier SAT witness loop.

The continuation uses a new source and protocol. It imports the unchanged, hash-bound original engine and changes only its in-memory move cap; the stored original source, protocol, trajectory and acceptance remain immutable. The initial complete graph is fixed to the accepted endpoint. No tie move, randomization, alternate parent, changed degree or new short-cycle bound is introduced. Already accepted semantic controls are referenced rather than rerun by the continuation driver.

The [continuation driver](direction_return_finish.py) completes 39 additional moves and forty full scans in 1.1109268330037594 seconds. It first reaches girth eight at continuation state 22, cumulative state 150, then ends normally at `ROW_LOCAL_MINIMUM` with no alarm or pending work. Its forty stored states comprise 22 of girth seven and eighteen of girth eight. Final persistence takes 0.006330333009827882 seconds, retained in [stdout](direction_return_finish.stdout.log); stderr is empty. The complete [result](direction_return_finish.json) preserves every state and row proposal.

The final trace vector is

\[
(0,0,0,0,0,0,17160,3698604,158048800,3039888852).
\]

The separately reviewed [continuation acceptor](direction_return_finish_accept.py) is a transparent fork of the frozen original acceptor with unchanged mathematical routines. It [passes](direction_return_finish_accept.json) in 0.8879107079701498 seconds, checking all forty states and 3,080 row optima. It references the previously accepted finite-control record rather than repeating those semantic controls. The combined trajectory has 167 strict moves, 168 distinct graphs and 168 complete row scans; the shared checkpoint appears in both raw records. The total number of verified row optima is 12,936.

The terminal scan proves that no arbitrary seven-element replacement of any one outgoing row strictly improves the declared cost. All 77 exact best-row deltas are zero. Boundary-profile certificates further show that 52 rows have a unique optimal outgoing set and 25 admit cost-preserving alternatives. There are up to 2,186,189,400 optimal outgoing sets for one row, including its current set; these subsets are counted by the exact tie theorem, not generated or searched. They do not establish an escape trajectory or a simultaneous-row optimum.

## Retained component and decision

The final graph has six zero-indegree vertices. A separate [fixed component checker](direction_return_component.py) extracts every strongly connected component of this one accepted endpoint, checks their literal graph data and compares their labels against the terminal tie certificate. Its sole [execution](direction_return_component.json) passes in 0.015408959006890655 seconds. It finds one terminal cyclic component on 52 vertices and 25 singleton components forming an acyclic exterior. The cyclic component retains exact outgoing and incoming degree seven and actual girth eight.

The checker positively identifies the core as \(C_{52}(1,\ldots,7)\). At every core vertex it finds the unique outgoing neighbor whose outgoing row overlaps in six entries, follows these successors to a cycle through all 52 labels, and then verifies every complete row as the next seven vertices in that displayed order. This is an explicit isomorphism certificate; agreement of trace vectors alone was not used as proof. Its uniform primal and dual vectors of coordinate \(1/7\) certify exact core cover \(52/7\), rational gap \(3/7\) and integer slack three. The known same-degree, same-girth critical comparison has order 50 and cover \(50/7\). No new benchmark results.

The 25 alternative-bearing row labels equal the acyclic exterior exactly; every core row has a unique optimum in the full graph's one-row problem. All closed walks of the endpoint lie in its known core. This does not establish the covering optimum of the full graph, whose exterior rows retain their own demands. The full adjacency and extracted core are both kept; no LP or arbitrary support search is substituted for the component check.

This fixed strict-descent trajectory and its one continuation are complete. No additional continuation, tie scan, core repair, input bank scan or parameter change is selected. Rewiring only the exterior cannot destroy the existing core cycles. The present tie certificate does not settle later sequences that also change core rows, and the multirow interaction formula remains available as a tool rather than an implemented optimization method. A future constructive proposal must explain how it changes the active cyclic structure or supplies an independently motivated graph; the familiar terminal core does not justify returning to local circulant variants automatically.

The batch therefore achieves unplanted girth improvement and an exact description of the stopping obstacle, with no counterexample or new extremal object. The independent construction lane remains open. The [immutable record](../output/return-descent-check.json) binds both trajectories, both acceptances, the component certificate and the direction decision without changing earlier audits.

## Independent construction screen

The independent brief started from ENTRY before comparing the historical catalogue. Exact common outgoing-row sharing reduced to the existing weighted-blowup representation. A proposed shortest-cycle sharing rule overlapped the existing cycle-anchor criterion, and its one-branch return obstruction was already known here. These proposals were retired without computation.

A different complete-rule proposal used states in a seven-by-eleven grid, with independently chosen strict preference orders on every row and column and arcs for one-coordinate improvement. A sink in an eleven-state row has at most six column exits, so it cannot have minimum outgoing degree seven. Arc deletion and induced state deletion cannot fix that bound: choose a sink in a remaining nonempty row. A separate analyst checked this elementary obstruction. No graph generation, optimizer, source download or neighboring grid scan ran. The brief supplies no surviving independent construction lead and is recorded as portfolio context, not accumulated exclusion progress.

The analytical note also supplies an exact degree-one positive control and a five-vertex local trap for the cost containing only length two. The latter is explicitly not a trap for the full length-eleven objective: its displayed first move already lowers the length-three trace. Neither example predicts the CH77 endpoint in advance.
