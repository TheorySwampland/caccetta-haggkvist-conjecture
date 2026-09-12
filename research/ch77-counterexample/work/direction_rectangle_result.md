# Rectangle-state diagnostic result

The fixed rectangle-state test returned the original 24-point template through its column-star representation. Exact support reduction and full graph acceptance give \((N,r,g)=(24,7,4)\), covering mass \(24/7\), rational gap \(3/7\), and integer slack three. There is no counterexample or benchmark improvement. The one bounded optimization did not establish a global optimum or exclude other rectangle selections.

## Mechanism and scope

The [theory](direction_rectangle_theory.md) changes what a graph vertex represents: a state is a complete directed rectangle \((S,T)\) of the fixed template, and one state points to another when its target set intersects the other's source set. A new closed walk maps to a template closed walk of the same length, protecting the inherited girth lower bound. This intersection rule is the known right adjoint of the directed arc-graph construction; the cited primary source supplies the definition, while the note proves the covering claims directly.

The full column-star completion has exactly the template's cover, so merely adding states cannot improve it. Binary activation instead chooses which states impose outgoing covering demands. This changes both the positive columns and the row demands, without a covering denominator bound. The causal hypothesis was that intersecting rectangles could share mass after unnecessary demands were removed.

Maximal rectangles suffice for minimizing mass under the inherited girth bound. Enlarging a rectangle can nevertheless lower a selected support's larger actual girth; there is no completeness claim for every higher-girth rectangle counterexample. The identity \(R_{\max}(L(H))\cong H\) also shows that representation generality is not favorable construction evidence. It prevents transferring old incidence-support exclusions without an additional argument about the actual template.

## Fixed execution

The [protocol](direction_rectangle_protocol.md) selected only the previously committed [24-point graph](direction_tiling_launch.candidate.json). Its tiling and seven selected labels were unchanged. An earlier suggestion to use the unrestricted order-22 output as a distinct template was corrected before selection or computation: the existing result identifies that output with the standard circulant. No noncirculancy claim is made for the selected 24-point graph.

Dependency preflight imported Sage's Python 3.14.3, SciPy 1.17.1, its MILP interface and the exact PPL interface before graph generation, without constructing a model. Static independent review checked the mathematical model and acceptance source. Before execution, it prompted atomic certificate checkpoints, early persistence of completed certificates, explicit final-girth comparisons, and the maximal-enlargement scope qualification. These were pre-execution corrections; no target process needed a setup restart.

The single preparation took 0.014952792 seconds and produced 126 maximal rectangles, already including every column star, 4638 arcs and 254 constraints on 252 variables. The [independent preparation checker](direction_rectangle_check.py) enumerated tail subsets of incoming columns, dual to the producer's head-subset enumeration. Its [record](direction_rectangle_check.prepare.json) verifies all rectangles, arcs, exact constraint coefficients, source bindings, girth four by Floyd–Warshall, the full primal/dual control and an explicit feasible star activation. It took 0.107126250 seconds and made no optimizer call.

The single SciPy/HiGHS call ran for 30.012452834 solver seconds, 30.790372541 seconds externally, and returned a time-limit incumbent. Its floating objective was approximately 24/7, with 125 activated states. The recorded numerical lower bound is approximately one and has no role as a certified mathematical bound. Six internal restarts occurred within this one call; no second target call was made. The complete vector, status and log remain in the [raw result](direction_rectangle.raw.json) and [run record](direction_rectangle.solve.run.json).

## Exact acceptance

The [acceptance record](direction_rectangle.acceptance.json) took 4.560263583 seconds externally. Two graph stages each received an exact PPL primal and dual solve, four LP solves in total. Every rational constraint and equality of primal and dual objectives was checked with Fraction arithmetic.

| Stage | State count | Exact cover | Actual girth | Strong component count |
| --- | --- | --- | --- | --- |
| Returned activation | 125 | 24/7 | 4 | 1 |
| Positive support | 24 | 24/7 | 4 | 1 |

The first exact certificate satisfies every saved activation-model row. Deleting its zero weights leaves exactly the 24 column-star states. Their positive weights are all 1/7. The prescribed support chain therefore returns the original template, up to vertex ordering; no sink-component restriction is needed. This records one deterministic chain and does not classify every optimal support of every selected graph.

Clearing denominators gives 24 unit multiplicities and demand seven. Full expansion and deterministic thinning retain that graph. The exported [graph data](direction_rectangle.graph.json) is checked from its own bytes by independent cycle algorithms. Its actual girth is four, so the final rational gap is 3/7 and the final integer slack is three. The critical same-degree, same-girth reference has order \((4-1)7+1=22\), with mass 22/7. This result only matches the template's 24/7 and remains worse than that reference.

The separate [outcome checker](direction_rectangle_outcome_check.py) passed in 0.076054459 seconds. Its [saved record](direction_rectangle_outcome_check.json) independently reconstructs the rational certificates, selected labels, support chain, star-template isomorphism, integer expansion, thinning and final graph. The [batch audit](../output/rectangle-direction-check.json) records its completed result and bindings. No optimizer is invoked by that check.

## Direction decision

Independent strategic review accepts this as a meaningful first test of changed state and demand selection, even though it reuses a known fixed template. It does not accept universality, state count or graph appearance as construction progress. A genuine saving relative to 24/7 would first be a template-relative improvement, requiring comparison at the final primitive degree and girth before any stronger claim. Here the returned positive graph is the original control, so this diagnostic provides no renewal evidence. Do not automatically extend runtime, vary templates or enumerate neighboring rectangle subfamilies.

Two independent analytic briefs remain useful without selecting another computation. The [coordinate-priority assessment](direction_priority_return.md) proves an unavoidable loss after deleting a point and a complete digon/triangle obstruction in two coordinates; its higher-dimensional face condition is necessary only. Its parity example is conditional and reuses the existing tensor construction. The [stochastic-factor assessment](direction_stochastic_factor.md) proves that column-max cost is exactly a covering reformulation, that factor exchange preserves return lengths, and that compression to exactly the girth forces cost equal to the girth. It supplies no improving factor pair.

The full mother-conjecture objective remains active. The next constructive brief should supply a concrete rule for sharing outgoing mass and delaying return, supported by an explicit loss calculation or bounded first test. A new representation may be useful, but it must earn further investment through what its actual graph does. The paused circulant, tiling, small-weight and solver lanes receive no automatic restart from this outcome.
