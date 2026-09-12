# Fixed exact-tiling diagnostic

This protocol is fixed before graph generation, formula preparation or solver execution. The [general tiling construction](direction_tiling_support.md) preserves an exact cover while replacing ambient translations by state-dependent permutations on a proper support. Its potential gain is to delay returns without paying for all ambient vertices. This is a global construction hypothesis: no retained circulant graph is repaired. Neither nonperiodicity of the factors nor noncommutativity of some transitions establishes a competitive graph.

The independently developed 18-point construction is already excluded at degree six by its two-layer obstruction. The present 24-point factorization was derived separately from Theorem 12 of Franck Jedrzejewski, [*On the Enumeration of Vuza Canons*, arXiv:1304.6609v2](https://arxiv.org/html/1304.6609v2), using parameters \((n_1,n_2,n_3,p_1,p_2)=(2,3,4,2,3)\). It is the factorization given by that formula, not the different support displayed in the paper's Example 7. The [self-contained derivation](direction_vuza144.md) proves exactness, nonperiodicity and a degree-eight obstruction before computation. Consequently no degree-eight SAT trial is selected. No novelty claim is made for the source tiling.

## Fixed instance

All arithmetic is in \(G=\mathbb Z_{144}\), unless a set is explicitly specified in \(\mathbb Z_{36}\). Fix

\[
\begin{aligned}
K&=\{0,16,32,36,52,68\},\\
C_0&=\{0,2,12,14,24,26\},\\
C_1&=\{0,3,6,18,21,24\},\\
P&=4C_0\cup(1+4C_1)\cup(2+4C_1)\cup(3+4C_1).
\end{aligned}
\]

There are exactly 24 support vertices and six tile elements. For every one of the 144 labels \(t\), define the permutation \(T_t(p)=q\) by the unique equation \(p+t=q+k\), with \(q\in P\) and \(k\in K\). Select exactly seven labels, requiring pairwise disjoint translates \(t-K\) and no directed cycle of length at most three on the complete induced support graph. Every support row then has seven distinct outgoing and incoming neighbors. Uniform primal and dual weights \(1/7\) certify exact ordinary cover \(24/7\), including an ambient optimum supported on \(P\).

The causal test is whether these state-dependent transitions can retain girth four at degree seven; a returned graph's actual girth is measured in full. Girth at least five on the full support would already violate CH. Girth four would match the same-order, same-degree reference, not improve it. No assumption of irreducibility, Hamiltonicity, graph nontransitivity or a prescribed label count per residue class is encoded.

## Control and formula

The sole positive calibration uses the six labels \(P\cap(1\bmod4)\). Their connection translates fill the entire residue class \(1\bmod4\), giving the directed four-cycle with each vertex replaced by an independent set of six points. It has order 24, both degrees six, girth four and exact cover four. Check it against the same packing and forbidden-label conditions, without requiring it to satisfy the target's degree-seven cardinality constraint.

The matched reference is \(\operatorname{Cay}(\mathbb Z_{24},\{1,\ldots,7\})\), with degree seven, girth four and exact cover \(24/7\). The critical same-degree reference on 22 vertices has cover \(22/7\); matching \(24/7\) is not an overall extremal improvement. Both supplied graphs are controls, not target seeds or additional searches.

Use 144 primary Boolean variables, one per label. Forbid each inclusion-minimal set of one, two or three labels whose joint use creates a loop, digon, triangle or packing collision. Repeated labels in a closed walk are permitted and collapse to one Boolean variable. A sequential-counter encoding imposes exactly seven selected labels. No symmetry restriction, analytic residue-count restriction or externally chosen candidate label set narrows the formula. The independent checker reconstructs the forbidden label sets from vertex cycles and compares them with the permutation-product construction. It also checks the frozen control and the exact cardinality encoding before any target launch.

## Resource and stopping rule

* Prepare the fixed projections, complete formula and two controls once, with a 30-second external wall limit. Reserve artifacts before construction; do not overwrite or automatically restart a partial preparation.
* Run the independent finite semantic check once with a 30-second external wall limit. A failed check stops the target launch. Code or documentation corrections before any execution remain permissible and must be recorded when material.
* After successful review and semantic checking, make one CaDiCaL call with a ten-second solver limit and a twelve-second external process-group limit. Preserve the original CNF, solver output, proof stream, command, source hashes and terminal status. A reservation prevents an automatic second call.
* If the solver returns UNSAT, make one DRAT-trim check with a fifteen-second checker limit and a seventeen-second external process-group limit. Claim a restricted exclusion only on verified refutation of the original complete formula. UNKNOWN, timeout, operational failure and unverified UNSAT stop this diagnostic without exclusion.
* If SAT, reconstruct the exact 24-vertex graph, check every row and every selected translate, and run both BFS and Boolean-power girth verification. Record its strongly connected components and exact uniform certificates. Test its actual girth, rather than treating the encoded lower bound as its final girth.
* If the returned SAT adjacency is nonsingular over the rationals, uniform optimality is unique because every optimum satisfies all rows with equality. If it is singular, solve one ordinary covering problem retaining all 24 demands, using exact PPL primal and dual solves. Allow forty seconds including Sage startup, under a forty-five-second external process-group limit. Interpret only that returned optimum: retain its positive support and, if necessary, its sink component with the smallest original vertex label. Do not reoptimize, enumerate alternate optima, or search other subsets. Check inherited row masses and actual support girth, then the exact primitive expansion and deterministic thinning. The explicit-expansion guard is 4096 vertices; larger exact specifications remain pending full acceptance, not rejected by their base girth. This acceptance work has an additional ten-second internal interpretation allowance within the same forty-five-second external limit.

These are separate bounded phases on a fixed instance, not a global compute budget. A timer expiry is never an answer to a mathematical question. Failed operational work is not restarted automatically. The protocol contains no degree-eight call, neighboring tiling, changed support, higher degree, alternate seed or follow-up target.

## Decision criterion

Report the actual graph, support, cover and girth behind any apparent gain, with rational gap \(\tau-(g-1)\) and primitive integer slack \(N-r(g-1)\). A verified CH counterexample requires complete exact graph data and independent final acceptance. A degree-seven graph of girth four with no qualifying returned support is at most a mechanism control. A checked degree-seven exclusion closes exactly this fixed label-selection family; it does not exclude arbitrary induced supports, all Vuza tilings, all optimal Cayley supports, or unrestricted CH graphs.

Failure or a matched control alone does not select a neighboring tiling. Preserve the exact-tiling theorem and the new structural obstruction as reusable results, then return construction selection to the full objective. In particular, replacing a circulant backbone by a fixed group tiling must not become another automatic local family sweep.
