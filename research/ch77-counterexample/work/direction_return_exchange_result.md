# Balanced exchange from a fresh graph

The exact balanced-exchange trajectory raises actual girth from two to four while keeping all 77 vertices at incoming and outgoing degree seven. The first run stops at its sixty-second alarm after 171 strict moves. One continuation, selected after independent acceptance because four-cycle removal was still occurring, adds sixty strict moves and then reaches an exchange-local minimum with exactly one four-cycle left. No counterexample or new extremal benchmark results. The fixed trajectory is complete and no third run is selected.

The immutable [batch audit](../output/balanced-exchange-check.json) binds the source, protocol, complete trajectory and independent acceptance bytes at the commit introducing that audit path.

## Mechanism and limitation

The [entry](../ENTRY.md) retains the complete mother-conjecture counterexample as the objective. The preceding [unrestricted outgoing-row trajectory](direction_return_result.md) improved girth but ended in a known cyclic core with 25 acyclic exterior vertices. That trajectory remains sealed. The present diagnostic starts with a new complete graph and preserves both degree sequences, so no vertex can become an acyclic exterior vertex. This follows from equality of incoming and outgoing edge counts at every cut: the strongly connected component condensation has no arcs. Several disjoint cyclic components remain possible.

Incoming regularity is a restriction of this diagnostic, not a reduction of the full conjecture. Uniform primal and dual covering vectors of coordinate \(1/7\) certify full-graph cover exactly eleven throughout. The construction needs girth at least twelve to meet CH77. A complete graph of smaller girth at this fixed mass is not a new extremal benchmark merely because the trajectory improved.

The [signed rank-one theorem](direction_return_exchange.md) gives an exact update. Fix two destination columns. Choose equally many owners connected exclusively to the first and to the second, excluding any change that would introduce a loop, and exchange their destinations. Every affected row loses and gains one arc; the two columns lose and gain equal numbers. The complete matrix change has rank at most one even when several rows change. Lexicographic sorting of signed response profiles on the two owner pools optimizes every fixed exchange size. Comparing all sizes and all 2,926 destination pairs finds the exact best exchange in this neighborhood.

The objective is the lexicographic vector of integer traces at lengths two through eleven. Its rank-one coefficients can be negative and are not first-return counts. The formal inverse identity includes signed interaction terms; dropping them would give incorrect higher trace changes. The full graph and direct powers are checked after each selected move. Later trace coordinates can increase when an earlier coordinate decreases.

The nominal fourteen-row bound does not imply stronger escape capability. Root's additional derivation, independently reviewed before execution, proves that a block response is a sum of legal two-edge-switch responses on the same base graph. A strictly improving block therefore exists exactly when an improving two-edge switch exists. Moreover, any unrestricted outgoing-row local minimum is already a local minimum for these blocks. The present rule cannot escape the preceding certified row minimum. Its constructive question concerns a different invariant and trajectory from a new input; larger blocks can change the step and subsequent trajectory, but do not change the stationary set relative to two-edge switches.

A further observation, checked by two independent analysts, clarifies what a stationary balanced endpoint would mean. In a loopless simple balanced graph with positive outgoing degree at every vertex and nonzero cost, an exchange-local minimum must be strongly connected. Otherwise select an edge on a globally shortest cycle of length \(g\le11\), and an edge in a different strongly connected component of girth \(g_2\ge g\). Exchanging their heads is legal because the components have no external arcs. Every newly created simple cycle must use both new cross-component arcs; the old internal return paths have lengths at least \(g-1\) and \(g_2-1\), so its length is at least \(g+g_2>g\). At least one old shortest cycle disappears and no cycle of length at most \(g\) is added, strictly decreasing the objective. This proves the conditional statement, without assuming that a timed-out endpoint is stationary. Zero cost or zero-outdegree isolated vertices fall outside the conclusion.

Degree switches already appeared in the [earlier incidence proposal](direction_duality.md), and the [old exact-degree heuristic](regular_heuristic.md) explicitly discussed them. The new development is the exact signed trace optimization of the complete balanced destination-pair neighborhood. The old repair accepted only complete girth-twelve graphs from a fixed circulant seed. This diagnostic accepts complete cyclic intermediate states and supplies no cyclic order, old graph, connectivity condition or isomorphism filter. Because both input and admissible moves differ, the outcomes are not a controlled performance comparison between the two descent methods.

## First execution

The [frozen source](direction_return_exchange_run.py) and [protocol](direction_return_exchange_run.md) specify one Python 3.13.2 standard-library process, one sixty-second alarm for controls, initial construction and descent, and a maximum of 512 accepted moves. The initial graph is the union of seven disjoint perfect matchings chosen by a fixed randomized-priority augmenting-path algorithm with seed 20260913. At each round the unused bipartite domain is regular, so Hall's condition guarantees another matching. All root orders, priority lists and completed matchings are saved. No uniform sampling claim is made.

The semantic suite checks all 162 loopless four-vertex graphs with exact outgoing degree one or two, including unequal incoming degrees. Its 972 graph/pair cases contain 1,188 legal equal-cardinality subset choices and 1,188 fixed-cardinality optimum checks, with 13,068 recurrence-coordinate comparisons. A fixed six-vertex graph adds fifteen pairs, 48 subset choices and 31 fixed-size optima, including a four-row exchange. A directed twelve-cycle has zero objective and no strict improvement among its 120 optimized representatives. These controls run once in generation and are reconstructed once by independent acceptance.

The [raw result](direction_return_exchange_run.json) returns `UNKNOWN_LIMIT` after 60.00829808303388 seconds, with a normal zero exit and no error. Controls take 0.06222395796794444 seconds within that bound. Final finite persistence takes a separately measured 0.010955083998851478 seconds, retained in [stdout](direction_return_exchange_run.stdout.log); stderr is empty. The alarm interrupts scan 172 after 1,832 complete destination pairs and 13,329 candidate representatives. Those partial values are not retained or independently certified; the record keeps their exact domain-count bounds and phase chronology only.

| First state | Girth | Complete states at this girth |
| --- | --- | --- |
| 0 | 2 | 8 |
| 8 | 3 | 15 |
| 23 | 4 | 149 |

All 171 committed scans are complete. They contain 3,634,174 optimized destination-pair/cardinality representatives, each bound by its ordered candidate-stream checksum. This count is not the number of raw subset exchanges covered by the sorting theorem. The selected exchange sizes are

| Owners per side \(m\) | Changed rows | Accepted moves |
| --- | --- | --- |
| 1 | 2 | 129 |
| 2 | 4 | 20 |
| 3 | 6 | 14 |
| 4 | 8 | 4 |
| 5 | 10 | 4 |

Thus 42 accepted moves actually change more than two rows. No accepted move uses the theoretical twelve- or fourteen-row maximum. The first changed trace coordinate is length two in eight moves, length three in fifteen, length four in 135, and length five in thirteen.

The initial trace vector is

\[
(48,333,2388,16910,117567,824159,5759628,40351023,282523948,1977337549),
\]

and the last committed vector is

\[
(0,0,32,13510,133482,954436,6274208,40802049,276011220,1933309576).
\]

Since the terminal graph has girth four, its length-four closed walks are simple four-cycles with four choices of root. The trace 32 therefore means eight directed four-cycles, counted up to cyclic rotation. This is an exact consequence of the verified trace and girth; the run did not enumerate all those cycles separately.

The [independent acceptor](direction_return_exchange_accept.py) [passes](direction_return_exchange_accept.json) in 65.97162116703112 seconds under its own 120-second bound, allocated before its first execution for the full verification workload. It imports no generator and uses right matrix multiplication, formal inverse convolution and explicit-stack augmenting paths independently of the generator's left multiplication, signed recurrence and recursive matching. Every literal adjacency, both degree sequences, integer trace, scan checksum, selected step, actual changed-row count and state chronology passes. The strict verifier computes girth by BFS and Boolean powers. The frozen runtime executable is present and matches its recorded hash.

## Continuation selection

Root selected one continuation after independent acceptance of the first run. Its evidence is continued removal of four-cycles near the cutoff: states 163, 164 and 169 have fourth traces 40, 36 and 32 respectively. Intervening fifth-trace decreases had already been followed by renewed fourth-trace improvement. The first run therefore supplies evidence of an active trajectory, rather than a certified stationary endpoint.

The continuation starts only from the accepted final adjacency, with the same degree invariant, objective, sorting and tie rules. It has a new sixty-second bound and at most 341 further accepted moves, keeping cumulative strict moves at most the original 512-move cap. The original source, protocol, result and acceptance remain unchanged. Controls and initial matching construction are referenced through the accepted predecessor rather than rerun. No third invocation is automatically selected by the continuation's outcome.

## Continuation result

The [new driver](direction_return_exchange_finish.py) follows its separately frozen [protocol](direction_return_exchange_finish.md), importing the immutable original engine and changing only its in-memory move cap. Its sole [execution](direction_return_exchange_finish.json) returns `EXCHANGE_LOCAL_MINIMUM` in 23.320674457994755 seconds. It makes sixty strict moves and 61 complete scans, with 1,296,372 optimized representatives. All 61 stored states have girth four. Fifty-nine moves change two rows and one changes four rows. The run ends before either limit, with no alarm, pending work or error. Separate finite persistence takes 0.0031919159810058773 seconds; [stdout](direction_return_exchange_finish.stdout.log) retains that measurement and stderr is empty.

The terminal trace vector is

\[
(0,0,4,11075,124032,955843,6497004,42365826,280869675,1928373436).
\]

Thus exactly one directed four-cycle remains. The final complete scan finds no strict improvement among any of the permitted balanced destination-pair exchanges. By the reviewed theorem, this is also two-edge-switch stationarity. It does not certify stationarity for unrestricted row replacement, a different multirow operation or a different objective.

Together the two records contain 231 strict moves, 232 distinct labeled graphs and 232 committed complete scans. The shared checkpoint is stored twice, so there are 233 state occurrences across the files. The complete scans contain 4,930,546 optimized representatives; the first run's interrupted scan contributes only its separately scoped metadata. The combined girth histogram is eight states of girth two, fifteen of girth three and 209 of girth four. Forty-three moves change more than two rows. No semantic controls, matching construction or original trajectory are rerun by the continuation; its first complete scan necessarily recomputes the old unfinished scan from the accepted endpoint.

The [continuation acceptor](direction_return_exchange_finish_accept.py) [passes](direction_return_exchange_finish_accept.json) in 24.768525541003328 seconds under its own 120-second bound. It is a transparent fork of the original independent mathematical routines, with new provenance and endpoint adapters. It checks every new graph, trace, representative stream, selected move and the complete terminal minimum scan. Original controls and matching construction are referenced through their immutable accepted records, without reexecution. Both acceptance processes and both generation processes have terminal zero exits.

The final-only structural extraction, included in that same acceptance, proves the graph is strongly connected on all 77 vertices. Its rooted length-four counts are one at vertices 12, 55, 58 and 59, and zero at the other 73 vertices. Unequal rooted counts certify that the graph is not vertex-transitive; this is a positive invariant witness, not an isomorphism census. The whole graph remains seven-regular with exact cover eleven. No vertices have been discarded and no LP or support search is used in this evaluation.

The selected balanced trajectory and its one continuation are complete. Preserving both degrees prevented acyclic exterior loss, and the trajectory used genuine simultaneous exchanges, but it ended with a short cycle at a fully checked restricted minimum. This does not show that regularity caused the obstruction, because the corresponding unrestricted continuation was not tested, nor that balancing improves performance over the different earlier input. The final graph is not a new extremal benchmark. No third descent, seed change, neighboring block-size search or repair of this endpoint is selected automatically. A future constructive proposal must address actual short-return interaction or supply independently motivated graphs; incoming regularity must remain optional outside this diagnostic.

## Independent connection

The independently developed [coalition aggregation](direction_coalition.md) connects return control to the Nakamura number of a simple game. Its 78 parent graphs are indexed by pairs of thirteen labels. A child arc may be absent from parent indices contained in one star. Any eleven child arcs then coexist in a parent, so all parents having girth at least twelve guarantees the same for the child. The star rule accepts membership patterns that no single weighted threshold can reproduce, with explicit care to distinguish a Boolean-rule separation from a separation of obtainable graph classes.

The rule permits greater structured parent disagreement, but no competitive independent family of parents has been supplied. Its degree constraints and parent-fraction qualifications are stated in the separate note. No graph, solver invocation or parameter scan was selected from this connection. It remains a potential construction tool alongside the global graph experiment, rather than an additional admission condition on the mother-conjecture search.
