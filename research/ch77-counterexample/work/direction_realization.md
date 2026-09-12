# Boolean realization of the remaining spectra

The proposed search is one disjunction of all 81 remaining spectra: 171 Boolean variables and 274,260 clauses. It keeps every possible arc of each selected graph free and imposes only exact weighted outgoing sums, looplessness, and exclusion of digons and directed triangles. This file records preparation and semantic controls. No target solver has run in this preparation.

## Admission and mathematical scope

The [combined catalogue](direction_spectrum_combined.json) records 255 disjoint, complete exclusions from the original 336 exact spectra: 121 by universal transversals of size at most three, 127 by the critical four-transversal argument, and seven by the unit-weight argument. The 81 remaining spectra include 69 with supplied cover value at most three and twelve with value strictly between three and \(10/3\). This new structural evidence provides a finite exact weight domain in place of the previous joint pilot's continuous variables. The proposed solve does not repeat or extend that MILP run.

The catalogue's completeness concerns the branch in which an **unrestricted minimum-order strict-threshold core** of girth at least four and order at most ten has exactly two distinct optimal cover values. Other weight branches remain outside the catalogue. The realization formula deliberately has a wider scope within each spectrum: it requires a feasible tight cover, without requiring that cover to be optimal, that the adjacency be nonsingular, that the dual be positive, or that the graph be strongly connected.

In particular, the formula omits the old \(n-3\) row-size cap. That cap was justified for the minimum-order strong core; it is unnecessary for accepting a feasible improving graph. No regularity, indegree restriction, minimum unweighted degree beyond that implied by positive weighted demand, cycle anchor, fixed graph row, or extra graph symmetry is imposed. Labels only identify the low and high weights prescribed by the spectrum.

Consequently, a verified SAT witness with supplied cover value \(W/D<10/3\) improves the bounded-order benchmark even if its reoptimized cover has another form. It proves \(\tau(G)\le W/D\), not equality. A proof-checked UNSAT result would exclude every realization of all 81 listed spectra, and therefore every remaining minimum core in this two-value branch. Neither result would settle other optimal-weight branches by itself.

## Exact formula

Let \(K=10\), the maximum branch order. Use a shared variable \(E_{uv}\) for each \(u\ne v\) in \(\{0,\ldots,K-1\}\), and one selector \(s_i\) per spectrum. Require

\[
\bigvee_{i=1}^{81}s_i.
\]

There is no at-most-one selector condition. For each unordered pair, exclude the digon. For each unordered triple, exclude both directed triangle orientations. These are exactly 45 binary clauses and 240 ternary clauses on the shared graph.

In branch \(i\), the first \(k_i\) labels have fixed positive integer weights \(w^{(i)}\) and demand \(D_i\). For each owner \(u<k_i\), enumerate all assignments \(M\) to its \(k_i-1\) **internal** off-diagonal arc bits. Whenever the assigned weighted sum differs from \(D_i\), emit

\[
\neg s_i\ \lor\!
\bigvee_{v\in M}\neg E_{uv}\ \lor\!
\bigvee_{\substack{v<k_i,\ v\ne u\\v\notin M}} E_{uv}.
\]

This clause forbids exactly that row assignment when \(s_i\) is true. No arc to an outside label occurs in it, so an irrelevant outside arc cannot satisfy a violated internal row equation. Because \(k_i\le10\), a branch uses at most \(10\cdot512\) such clauses.

If the complete formula has a model, select any true selector and restrict the shared graph to its first \(k_i\) vertices. All its rows have weighted sum exactly \(D_i\), and the common cycle clauses imply girth at least four. Conversely, any realization of any branch extends to a formula model: use its internal arcs, set outside arcs false, select that branch and set other selectors false. Thus sharing arc variables and applying the common cycle clauses loses no branch realization. Multiple selectors may also be true when their constraints are compatible; acceptance must not reject that case.

## Size and schedule

The [preparation module](direction_realization.py) constructs the formula directly from the frozen remaining-index list. The [preparation result](direction_realization.json) retains every branch's weights, demand, clause count and label.

| Item | Exact count |
| --- | ---: |
| Shared arc variables | 90 |
| Branch selectors | 81 |
| Total variables | 171 |
| Selector disjunction plus common cycle clauses | 286 |
| Guarded weighted-row clauses | 273,974 |
| Total clauses | 274,260 |
| Canonical DIMACS bytes | 10,112,510 |

The branches have orders seven, eight, nine and ten with multiplicities 2, 9, 20 and 50. Their weighted-row clause counts range from 338 to 5,042. The canonical DIMACS SHA-256 is \(\texttt{a3673cfbb1ab1c1e18cafe1484c1485668836202991032c059a3920e2bff6707}\).

The chosen schedule is **one target call with a total solver limit of 30 seconds**, one CPU, and a 32-second external limit. It is not 30 seconds per branch. Sharing the arcs retains one graph choice throughout the disjunction and avoids 81 separate solver initializations or an arbitrary first slow branch consuming a sequential schedule. This size comparison does not predict solver success.

The separately reviewed runner will retain the exact CNF, complete solver output, proof trace and terminal metadata under a new immutable prefix. A reported UNSAT result requires checking the full retained proof against this exact CNF, with a separately bounded 120-second checker budget. A timeout or UNKNOWN excludes no individual branch. An incomplete trace is not an UNSAT certificate. There is no automatic retry, enlarged list or second target call.

## Acceptance and control

The decoder requires a complete Boolean assignment satisfying every actual clause. It accepts any nonempty selector set, deterministically chooses the first true branch, and independently checks that branch's full internal adjacency and exact weighted row sums. It invokes the existing independent weighted verifier, including BFS and Boolean-matrix girth checks on the base and the positive integer expansion. Since every weighted row sum is exactly \(D\), the expansion already has exact outdegree \(D\); no optimization claim is inferred from the SAT model.

A supplied value at most three with girth at least four is a mother-conjecture counterexample. Every witness must also be assessed using its actual verified girth: a branch with supplied value above three can still satisfy the general counterexample predicate if its girth is larger. Complete model and graph data must be retained before any later acceptance or optional exact LP calculation. The parent-owned runner handles artifact persistence; this module's CLI only prepares and validates formulas.

The fixed diagnostic includes:

* All 4,096 labeled loopless graphs on four vertices, every weight vector in \(\{1,2\}^4\), and demands 1–6: 393,216 complete CNF assignments, compared with an independent bounded-walk oracle and direct integer row sums. This covers graphs with digons and triangles as well as the positive cases.
* A disjunction containing the regular \(C_{10}(1,2,3)\) benchmark and the existing [nonuniform eight-vertex control](direction_spectrum_unit.json). The respective exact supplied values are \(10/3\) and \(9/2\). Their complete assignments satisfy every clause and pass independent weighted expansion verification. The second control retains its singleton outgoing row and high coordinate of value one, even though neither condition is required in the target.
* Two compatible selectors simultaneously true; all selectors false; a smaller branch extended by isolated extra labels; a harmless nonzero outside arc; an outside arc attempting to repair a wrong internal row; and an incomplete model. These test the disjunction and decoder endpoints directly.

These are explicit satisfying assignments and semantic checks, not hidden solver runs. Neither positive-control adjacency is supplied as a seed or fixed row in the 81-branch target.

## Reproduction

From the research-unit directory, this command performs preparation only:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_realization.py
~~~

The result binds this note, source, verifier and frozen catalogue files. The target CNF is regenerated by iterating the returned encoding's canonical DIMACS lines. Mathematical fields and hashes must match; diagnostic elapsed time may vary. Target execution remains conditional on root and independent-review acceptance.
