# Geometry diagnostic result

The fixed \(W(3,4)\) experiment removes every two-color return shorter than ten, but **the complete graph still has girth four**. It has 85 vertices, indegree and outdegree ten, and ordinary covering optimum \(17/2\). It is not a CH counterexample.

A subsequent [trace identity](direction_geometry_obstruction.md) explains the failure throughout the full balanced host family: every balanced orientation of \(W(3,q)\)'s point graph without a directed triangle has a directed four-cycle. This is a separate analytic exclusion, not an inference from an unsuccessful search. Arbitrary restricted supports remain outside its hypotheses.

## Fixed experiment

The [proposal](direction_geometry.md) defines 85 projective points, 85 totally isotropic lines, five incidence colors, and transitive orientation of each line. Proper incidence coloring fixes both degrees at ten and makes the full-graph covering optimum exactly \(17/2\). Geometry excludes directed triangles for every allowed coloring.

The [pre-execution protocol](direction_geometry_protocol.md) and [construction code](direction_geometry.py) were reviewed before preparation. The code, protocol, independent checker, supervisor, existing graph verifier, and environment manifests stayed unchanged throughout all nine execution phases.

One seeded trajectory used whole alternating-cycle color switches. Its score was

\[
\left(\min\{10,\min\mathcal L\},
-\sum_{\ell\in\mathcal L,\ell<10}(10-\ell)^2,
-|\{\ell\in\mathcal L:\ell<10\}|\right),
\]

where \(\mathcal L\) contains all cycle lengths of the ten permutations \(\sigma_{ij}=f_j^{-1}f_i\), \(i<j\). Each such cycle is a directed cycle in the complete graph. Full directed girth did not enter the objective or candidate retention.

The initial coloring has score \((4,-172,-8)\). The only search invocation used seed 20260912, proposed 9032 switches, accepted 2296, and first reached score \((10,0,0)\) at proposal 9032. It stopped there, as required. Search time was 0.654762833 seconds, with zero deadline overrun; the complete search process took 0.715520084 seconds. Neither the 200000-proposal cap nor the thirty-second cap was reached. There was no restart, setup failure, parameter change, or second target invocation.

## Exact channel and mixed return

The complete pair-cycle spectra are:

| Incidence colors | Initial point-cycle lengths | Retained point-cycle lengths |
| --- | --- | --- |
| 0, 1 | 6, 11, 68 | 17, 19, 49 |
| 0, 2 | 5, 80 | 10, 13, 30, 32 |
| 0, 3 | 4, 81 | 11, 33, 41 |
| 0, 4 | 4, 6, 7, 25, 43 | 16, 31, 38 |
| 1, 2 | 7, 78 | 18, 67 |
| 1, 3 | 24, 61 | 21, 24, 40 |
| 1, 4 | 10, 21, 54 | 13, 32, 40 |
| 2, 3 | 85 | 38, 47 |
| 2, 4 | 11, 12, 18, 44 | 38, 47 |
| 3, 4 | 5, 80 | 85 |

Each row sums to 85. An incidence circuit has twice the listed length. The retained coloring therefore passes the necessary threshold of twenty for every bichromatic incidence circuit; it is not a perfect 1-factorization.

The independent complete-graph check nevertheless finds

\[
0\longrightarrow21\longrightarrow25\longrightarrow6\longrightarrow0.
\]

The joining line IDs are \(1,6,25,0\). The directed incidence color pairs are \((0,2),(0,2),(0,2),(1,4)\). With composition acting right to left,

\[
\sigma_{14}\sigma_{02}^{\,3}(0)=0.
\]

Both channels individually have every period at least ten. Their mixed word has a fixed point after four transitions. The geometry proof supplies girth at least four, and this explicit cycle gives the matching upper bound.

## Complete graph comparison

Both the [initial graph](direction_geometry.control.graph.json) and the [retained graph](direction_geometry.search.graph.json) have one strong component containing all 85 vertices. Uniform primal and dual coordinates \(1/10\) are positive and meet every row and column with equality. They certify the full ordinary optimum without an LP.

| Quantity | Initial graph | Retained graph |
| --- | ---: | ---: |
| Order and both degrees | 85, 10 | 85, 10 |
| Actual directed girth | 4 | 4 |
| Shortest individual channel period | 4 | 10 |
| Exact ordinary cover | \(17/2\) | \(17/2\) |
| Full positive expansion | \(N=85,r=10\) | \(N=85,r=10\) |
| Rational gap \(\tau-(g-1)\) | \(11/2\) | \(11/2\) |
| Integer slack \(N-r(g-1)\) | 55 | 55 |

All multiplicities in this full uniform expansion are one, and every row already has ten heads. At actual degree ten and girth four, the critical reference has order 31 and cover \(31/10\). Neither graph improves that reference. For fixed order 85, actual girth ten would instead cross the CH threshold nine; the experiment achieved only the necessary individual-channel condition for that target.

Positive uniform optima and a single strong component do not prove uniqueness of the optimum. No spectral nonsingularity, best proper support, or arbitrary-support exclusion is claimed.

## Acceptance and trace

The [separate checker](direction_geometry_independent.py) imports no construction or search helper. It checks the projective representatives with a fixed field multiplication table, verifies that the lines partition all 850 orthogonal point pairs, validates every color matching, reconstructs all arcs from line ranks, and traverses all alternating color cycles. It invokes the existing [graph verifier](verify.py) on the exported adjacency, compares BFS and Boolean matrix girth, computes strong components by mutual reachability, and checks the exact uniform primal and dual.

The [control acceptance](direction_geometry.control.independent.json) and [candidate acceptance](direction_geometry.search.independent.json) pass. Separate direct CLI calls to the existing verifier also produced the [control](direction_geometry.control.verify.json) and [candidate](direction_geometry.search.verify.json) records required by the protocol.

The construction program's additional check path rebuilds lines by common perpendiculars and arcs by ordered point-pair comparisons. Its [saved replay](direction_geometry.search.check.json) verifies all 9032 proposals, 2296 accepted events, twelve strict-best records including the initial state, and the retained matching hash. This deterministic replay shares the search helpers and random API; it is not an independently implemented search trajectory. It disables the clock, stops at the saved proposal count, and neither extends search nor selects a new graph.

The [supervisor](direction_geometry_run.py) preserves commands, interpreter version, external bounds, start/end times, standard streams, and source hashes for every phase. CPython 3.13.2 and only the standard library were used. External phase times were:

| Phase | Seconds |
| --- | ---: |
| Model preparation | 0.086850 |
| Control construction | 0.058539 |
| Independent control acceptance | 0.044306 |
| Control reconstruction | 0.079130 |
| Direct control graph verifier | 0.035241 |
| Search and final construction | 0.715520 |
| Saved-trajectory replay and reconstruction | 0.812045 |
| Independent candidate acceptance | 0.044624 |
| Direct candidate graph verifier | 0.037293 |

The last three checks ran independently in parallel. These are process times, not an additive wall-clock claim. Full input, source, matching, trace, graph, and log bindings appear in the phase and acceptance records.

## Analytic follow-through and decision

The measured mixed-return loss initially supported a possible bounded follow-up controlling all directed four-cycles at unchanged pure-channel threshold. Before any such protocol or search was launched, independent structural work established

\[
16\operatorname{tr}A^4
=nk\bigl((q-1)^3+4\bigr)+\operatorname{tr}K^4+\|BK-KB\|_F^2>0,
\]

where \(B=A+A^T\) is the full point-graph adjacency, \(K=A-A^T\), \(n=(q+1)(q^2+1)\), and \(k=q(q+1)\) is the **undirected** degree. Balance and absence of directed triangles are the essential orientation hypotheses. The [complete derivation](direction_geometry_obstruction.md) proves that the remaining four-cycles cannot all be removed within this family, for any allowed \(q\).

That new evidence withdraws the prospective mixed-return follow-up. No mixed-cycle target run, neighboring field, longer trajectory, or support LP was selected. A change of assumptions would require a new concrete mechanism, not merely an unchanged family with another objective.

The [post-test arithmetic record](direction_geometry_trace.json) corroborates the formula on both saved graphs and separately enumerates their four-cycles: 2631 in the control and 2630 in the candidate. All 2630 retained four-cycles involve more than two incidence colors. The count change was not the search objective and is not a renewal claim.

The full mother-conjecture objective remains active. The experiment supplies exact graph data and a genuine individual-return change; its failure at mixed returns is now explained by a separate full-family theorem with explicitly retained support exceptions.
