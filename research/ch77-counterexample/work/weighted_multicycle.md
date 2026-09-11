# Weighted base with a cyclic exterior

The order 24 cyclic-exterior branch is an exact structural regime that the earlier exterior-DAG searches did not cover. The formula and positive controls below are verified. One authorized 30-second target SAT call returned UNKNOWN, leaving the branch open. One exploratory saturation produced no fractional progress, but a separate supplied control proves that this branch can have covering optimum below 12. No counterexample or family exclusion was obtained.

## Scope

Let a weighted base have 24 vertices, girth at least 12, and a labeled directed 12-cycle \(C=(0,1,\ldots,11)\). Its exterior has 12 vertices. If the exterior is cyclic, its shortest cycle must use all 12 exterior vertices, so a relabeling makes it \(D=(12,13,\ldots,23)\). Thus the cyclic-exterior branch is exactly the class of such anchored bases containing two vertex-disjoint directed 12-cycles. The exterior-acyclic branch remains separate; graphs without any directed 12-cycle are outside this anchored formulation.

Any further arc between two vertices of the same prescribed cycle would create a cycle of length at most 11. Consequently the only optional arcs in this branch run between the two cycles, in either direction. All 288 such directed cross arcs are free Boolean variables. No degree equality, indegree bound, strong connectivity, or particular cross-arc pattern is imposed.

The existing `WeightedEncoding` already distinguishes this boundary correctly: an exterior of order 11 can be normalized topologically, whereas an exterior of order 12 cannot generally be. Its order 24 default is already non-topological, and explicitly asking for topological normalization there raises an error. This experiment activates that existing complete girth encoding and supplies a second prescribed cycle; it does not repair a bug in the earlier source.

## Formula

`MulticycleEncoding(2, 7, 77)` in [weighted_multicycle.py](weighted_multicycle.py) subclasses `WeightedEncoding(24, 7, 77, 12, topological=False)`. It adds exactly 12 positive unit clauses for the exterior successor arcs and no new variables. The target has 41,277 variables and 172,602 clauses.

For every vertex \(v\), the unary weight is an integer \(1\le w_v\le 7\). The remaining weighted constraints are

\[
\sum_{v=0}^{23}w_v\le 77,
\qquad
\sum_{v\in N^+(u)}w_v\ge 7
\quad\text{for every }u.
\]

The inherited structural clauses forbid every directed cycle of length at most 11, including cycles wholly in the exterior and cycles making several excursions between the two parts. They use the previously audited exterior-reach and anchor-prefix formulation. No adjacency row or weight vector is fixed. The complete interface retains both required cycles explicitly at acceptance, because the inherited decoder checks only the original anchor.

[weighted_multicycle_accept.py](weighted_multicycle_accept.py) checks every forced cycle arc after decoding and then invokes the independent weighted verifier. Acceptance requires `valid_construction`, `meets_required_girth`, and `satisfies_declared_model`; counterexample acceptance additionally requires `is_target_counterexample`. The verifier expands all positive weights into independent clusters, checks directed girth by BFS and Boolean matrix methods, thins to exact outdegree 7, and pads to 77 only when its independent ceiling check permits it. Any target model must pass this full construction check; a solver status or weighted score alone is insufficient.

## Control

The initial controls are built directly from two or three disjoint directed 12-cycles. For each adjacent pair of cycles starting at \(a=12 k\) and \(b=12(k+1)\), add \(a\to b\) and \(b\to a+1\). These graphs are strongly connected, retain girth 12, and contain a directed 13-cycle. The explicit 12- and 13-cycles rule out a homomorphism to any directed cycle of length at least 2: its length would have to divide both 12 and 13. This demonstrates escape from a cyclic layering constraint, but does not imply a smaller covering optimum.

Both controls have exact rational primal and dual certificates. For \(c\in\{2,3\}\) cycles, their ordinary covering optimum is \(11 c+1\), namely 23 or 34. Their positive-weight demand 7 LP minimum, also attained integrally, is \(78 c+5\), namely 161 or 239. Full models satisfy every actual clause of the corresponding formulas. Adding the chord from the first vertex to the third vertex of the last exterior cycle creates an 11-cycle, and the actual exterior clauses reject the resulting assignment. Complete graphs, weights, certificates, and model hashes are in [weighted_multicycle_result.json](weighted_multicycle_result.json).

A separate calibration supplied by the research lead duplicates vertex 0 of the directed graph on \(\mathbb Z_{23}\) with steps 1 and 2. Both copies have outgoing neighbors 1 and 2, and both receive all original incoming arcs from 21 and 22. It is used solely to test the formula, never as a retained search seed or an imposed row pattern. Its labeling is

\[
(0,2,4,\ldots,22,\;23,1,3,\ldots,21),
\]

where old label 23 is the duplicate. The first 12 and last 12 labels are disjoint directed 12-cycles. Give the two copies fractional primal and dual weight \(1/4\), and every other vertex weight \(1/2\). Every primal row sum and dual column sum is exactly 1, proving \(\tau=23/2<12\). This is still larger than the earlier benchmark \(78/7\), and larger than the counterexample threshold 11.

For integer demand 7, give old vertex 0 weight 3, its duplicate weight 1, ordinary odd labels weight 3, and ordinary even labels weight 4. The total is 81; every weighted outgoing sum is at least 7. The fractional lower bound gives \(\lceil 7(23/2)\rceil=81\), so 81 is the exact positive integer minimum for this fixed calibration graph. Its complete assignments satisfy all actual formula clauses at budgets 81 and 83. At budgets 77 and 80 those same assignments violate the budget clause; this is not an UNSAT claim for the all-free formula.

The calibration also tests an acceptance defect that the independent review identified. Removing old arc \(21\to 23\) breaks the prescribed second cycle while retaining the first cycle, girth 12, and all demand 7 inequalities. The inherited decoder accepts this mutant, but the new explicit second-cycle guard rejects it. Requiring counterexample acceptance also rejects the intact 81-weight calibration. [weighted_multicycle_calibration.json](weighted_multicycle_calibration.json) stores the full controls and regression data.

## Exploratory diagnostic

One deterministic safe saturation, with seed 240712, started from the directly constructed two-cycle control. It added 35 arcs, checking the directed return distance before every insertion, and ended at a maximal girth 12 graph with 61 arcs. An exact LP gives \(\tau=13\). The stored dual has 13 unit entries with pairwise disjoint outgoing neighborhoods, providing a direct packing lower bound 13; the primal attains it. Its positive support induces a directed 13-cycle.

The proposed novelty gate was an optimum below 12 together with failure of the existing critical-circulant support recognition. This sample fails the first condition, and it does not improve the benchmark \(78/7\). It limits that single saturation trajectory only. In particular, the duplicated-vertex calibration above proves that a universal lower bound 12 for the two-cycle family would be false.

The construction, exact LP, and first control checks took 1.434 seconds after Sage setup. The independent replay took approximately 1 second, and the added exact calibration took 1.697 seconds. No further saturation was run.

## Bounded target run

After the independent formula and acceptance review passed, the research lead authorized exactly one all-free target run with budget 77, demand 7, and the two prescribed cycles. [weighted_multicycle_target.py](weighted_multicycle_target.py) ran CaDiCaL 3.0.1 with seed 240712 and a 30-second solver wall limit. It returned UNKNOWN with exit code 0 after 30.018714 solver seconds, or 33.114068 seconds including formula writing and archive creation. The solver reported 220,533 conflicts, 799,525 decisions, and 363,918,417 propagations. There was no restart.

The compressed CNF, full stdout and stderr, source and artifact hashes, command, and metadata are retained with [weighted_multicycle_target.json](weighted_multicycle_target.json). The raw CNF SHA-256 is `aa398033a6bd72cd29f8eeb759e8bb3629707ed9abf5c98cf640f25e670ecf85`. The retained compressed `.drat.gz` archive contains the incomplete 50,212,474-byte solver trace. It is not an UNSAT certificate, and no DRAT check was performed or warranted for this UNKNOWN result. The all-free cyclic-exterior branch remains open, as does the separate acyclic-exterior branch.

[weighted_multicycle_target_verify.py](weighted_multicycle_target_verify.py) independently rebuilt the entire retained formula, clause by clause, using the plain weighted encoding plus the 12 exterior-cycle unit clauses. It checked all source and artifact hashes and the recorded terminal status without repeating the solver. Its report is [weighted_multicycle_target_verification.json](weighted_multicycle_target_verification.json).

## Verification

[weighted_multicycle_verify.py](weighted_multicycle_verify.py) independently reconstructs the controls, uses Boolean exterior closure instead of the generator's BFS construction for the full CNF assignments, checks every clause, validates exact Fraction certificates, replays every saturation insertion, and checks maximality. Its report is [weighted_multicycle_verification.json](weighted_multicycle_verification.json). [weighted_multicycle_calibration.py](weighted_multicycle_calibration.py) checks the supplied graph and its explicit exact certificates without LP optimization, compares both complete-model constructions, exercises the acceptance guard, and records source hashes. The separate exact-search agent independently reviewed the unchanged formula and reconstructed the duplicated-vertex calibration before any solve.

From the research unit, the existing artifact audit and the new calibration can be reproduced with:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/weighted_multicycle_verify.py
DOT_SAGE=/private/tmp/ch77-weighted-sage UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run /usr/local/bin/sage -python work/weighted_multicycle_calibration.py
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/weighted_multicycle_target_verify.py
```

The original bounded construction and saturation are reproducible with the same Sage command applied to `work/weighted_multicycle.py`; they need not be rerun to inspect or independently verify the persisted data. Source hashes bind each computational record to its generating and verifying code.
