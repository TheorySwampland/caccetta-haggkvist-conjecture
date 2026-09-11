# Ownership on a positive support

This exact ownership search uses the frozen 48-row incidence system in [direction_constructive_result.json](direction_constructive_result.json), retaining all 48 indexed rows as choices for the 29 positive-support owners. The formula has 6,876 variables and 181,172 clauses. Its single authorized 30-second solve ended UNKNOWN. Neither a feasible ownership nor an exclusion has been established.

## Construction and scope

Write the original column set as \(V=\{0,\ldots,47\}\), the indexed incidence rows as \(H_i\subseteq V\), and the stored feasible fractional cover as \(x\). Its positive support \(S=\{v:x_v>0\}\) has 29 vertices. The independently checked certificate gives

\[
\sum_{v\in V}x_v=\frac{1105}{147},\qquad
\sum_{v\in H_i}x_v\ge1\quad(0\le i<48),
\qquad
\operatorname{lcm}_v\operatorname{denominator}(x_v)=441.
\]

Choose an injection \(f:S\to\{0,\ldots,47\}\). The resulting graph has vertex set \(S\), with

\[
N^+(u)=H_{f(u)}\cap S.
\]

Only this supported graph must be loopless and have girth at least nine. A row whose original index lies outside \(S\) is still an available row choice. Every row may be selected at most once; unused rows need no owner. Distinct original row identities remain distinct choices even when their supported neighborhoods coincide.

There are no variables for the 19 zero-weight owners. No loop, cycle, degree or completion condition is imposed on them. An injection can be extended abstractly to a full permutation of the 48 row identities, but that extension may create loops or short cycles outside the support. Such an extension is irrelevant to the construction and is never tested. Requiring a loopless extension would discard supported graphs without justification.

The cover remains feasible on every selected neighborhood because the omitted columns have weight zero. This does **not** assert that the supported graph's fractional optimum remains \(1105/147\): discarding unselected row constraints can lower its optimum. Feasibility of the fixed cover is the only covering fact required here.

This scope includes every supported graph obtained by an injective assignment from these particular 48 rows. It does not include arbitrary row systems, other covers, or assignments reusing a single indexed row. The independently identified square subsystem of 29 tight rows is contained within this family; the implementation does not restrict selection to that subsystem.

## Counterexample implication

For each \(v\in S\), set \(a_v=441x_v\). These are positive integers, totaling 3,315. Every selected row satisfies

\[
\sum_{v\in N^+(u)}a_v\ge441.
\]

Replace each supported vertex \(v\) by an independent cluster of \(a_v\) clones and replace every base arc by all arcs between the corresponding clusters. The resulting simple loopless digraph has

\[
N=3315,\qquad \delta^+\ge441,\qquad
\left\lceil\frac{3315}{441}\right\rceil=8.
\]

Positive blow-up preserves directed girth. A base cycle lifts by selecting one clone at each vertex. Conversely every cycle in the expansion projects to a positive closed base walk, which contains a base cycle no longer than that walk. Therefore a supported graph of girth at least nine would already produce a counterexample to the mother conjecture. Thinning every expanded row to exactly 441 targets cannot shorten its girth. No padding or theorem guaranteeing an anchored cycle is needed.

The frozen positive integer weights, in increasing original support-label order, are

\[
(61,23,86,35,118,59,75,144,121,98,323,21,102,220,176,
100,102,144,92,16,68,2,127,155,107,211,181,186,162).
\]

The original-label mapping and full exact certificate are recorded in [support_ownership_preparation.json](support_ownership_preparation.json).

## Exact formula

[support_ownership.py](support_ownership.py) defines SupportOwnershipEncoding with the original rows, exact cover, forbidden bound, and an optional fixed assignment for controls. It derives the positive support from the supplied coordinates and checks that every original row has covering sum at least one.

For supported owner \(u\), Boolean \(P_{ui}\) exists exactly when \(u\notin H_i\). These allowed choices exclude supported self-loops. Exactly one choice is selected per supported owner, using one positive disjunction and pairwise negative clauses. Pairwise negative clauses forbid two supported owners from selecting the same indexed row. There is no positive disjunction requiring a row to be used.

For distinct supported vertices \(u,v\), the arc variable satisfies

\[
E_{uv}\ \longleftrightarrow\
\bigvee_{i:v\in H_i}P_{ui}.
\]

Both implications are encoded. Thus a selected row supplies its entire supported neighborhood, rather than allowing independent deletion of some of its arcs.

For \(1\le k\le7\), let \(R_k(u,v)\), with \(u\ne v\), denote reachability by a positive path of length at most \(k\). Level one aliases \(E\). For every further level, encode persistence and one-edge extension:

\[
R_{k-1}(u,v)\Rightarrow R_k(u,v),\qquad
R_{k-1}(u,w)\land E_{wv}\Rightarrow R_k(u,v)
\]

for pairwise distinct \(u,w,v\). Finally forbid

\[
R_7(u,v)\land E_{vu}.
\]

Every simple directed cycle of length two through eight contains a path of length at most seven and its closing arc. Induction forces the corresponding path states, so no assignment of auxiliary variables can hide that cycle. Conversely a graph without these cycles extends to a model by assigning actual at-most-length reachability. Omitting diagonal states is safe: a shortest path between distinct endpoints is simple, and a forbidden closed walk always contains a forbidden simple cycle. This proves existential equivalence of the CNF and the stated supported-ownership family.

The generic implementation uses levels through one less than the forbidden bound, with loops already excluded by ownership domains. Bound one adds no closure clauses. The target uses 1,192 ownership variables, 812 arc variables, and 4,872 reach variables. It adds no anchor, connectivity assumption, degree equality, incidence filter, or restriction to tight rows.

## Acceptance

Decoding requires complete and consistent ownership and arc bits, one selected row per supported owner, injectivity, exact supported-neighborhood equality, and any explicitly pinned control assignment. It rechecks all inherited weighted demands and calls the independent graph verifier, requiring agreement of BFS and Boolean-matrix girths and a girth above the encoded bound.

The acceptance method passes the positive supported graph and exact integer weights to the separately implemented [verify_weighted.py](verify_weighted.py). Acceptance requires its construction-validity, required-girth and declared-model flags, and its target-counterexample predicate. This stage explicitly constructs the 3,315-vertex expansion and its exact-outdegree thinning; the expensive verification is reserved for an actual decoded candidate. An optional graph output is written and rechecked from its exact bytes. A small positive control uses the same acceptance path while explicitly permitting a noncounterexample.

Any future target runner should preserve the decoded supported graph and ownership before starting the potentially expensive expanded verification, then complete that verification before reporting a counterexample. No score, solver status or merely symbolic expansion is a replacement for acceptance.

## Test

Six no-solver tests in [support_ownership_test.py](support_ownership_test.py) passed in 0.332 seconds; independent replay took 0.318 seconds. Source review independently checked the injection, graph equivalence, reachability proof, weighted acceptance, and absence of constraints on deleted owners.

* All 3,888 two-support incidence/injection/bound cases enumerate every possible arc and reach auxiliary assignment for the fixed ownership. Their existential CNF answer matches direct graph girth.
* All 16,464 three-support cases compare the actual-reach full assignment and unit propagation from fixed ownership against an independent BFS oracle.
* One hundred directed-cycle boundary controls cover orders two through eleven and forbidden bounds one through ten, including a positive C9 at the actual target's forbidden bound eight.
* A supported C3 is accepted even though its one unused original row necessarily creates a loop at the deleted zero-weight owner. Arbitrary changes confined to zero-weight columns leave its entire CNF unchanged. Identical supported row contents retain their separate row identities.
* A rational-weight control exercises positive blow-up and exact-degree thinning. It is correctly rejected when falsely requested as a counterexample. Missing, contradictory or inconsistent models, a repeated row, a changed pinned ownership, and independent-verifier failure are rejected.
* The full frozen target's earlier loopless 48-vertex matching restricts to a supported graph of girth two. Its actual full model and unit propagation are both rejected. This is a negative control, not a target ownership search.

The [test record](support_ownership_test_result.json) binds these checks to their source. The preparation's raw CNF SHA256 is 54a51baf1985c40e00bc09c06cc56aa71099331c54cd919accf8266b1698acd0. Its source and frozen input hashes permit exact regeneration without a solver.

## Recorded bounded pilot

The source, six tests, and separate [runner](support_ownership_target.py) passed independent review before the research lead authorized one solve of the complete forbidden-bound-eight formula. The runner verified the exact prepared CNF hash before calling CaDiCaL 3.0.1 once, with a 30-second solver limit and a 32-second external wall limit.

| Formula | Variables | Clauses | Solver seconds | Total seconds | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| All 48 rows available to 29 supported owners; no cycles through length eight | 6,876 | 181,172 | 30.015693 | 30.879169 | UNKNOWN |

The authoritative process completed with return code zero and the solver's UNKNOWN log. The [terminal report](support_ownership_target.json), [compressed CNF](support_ownership_target.cnf.gz), [stdout](support_ownership_target.stdout.log), and [stderr](support_ownership_target.stderr.log) are retained with input, source and artifact hashes. The raw CNF is 3,128,907 bytes and matches the no-solver preparation exactly. No completed UNSAT proof exists; the partial internal trace was discarded. No graph was decoded and the potentially expensive expansion verifier was not invoked.

A verified SAT graph would have closed this construction route. Checked UNSAT would have excluded only this frozen 48-row injection family. UNKNOWN leaves that family unresolved. The declared pilot has stopped without a restart, a staged girth query, or replacement by the 29 tight rows.

## Reproduction

Reproduce the tests from the research unit:

    env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python -m unittest discover -s work -p support_ownership_test.py -v

Create a fresh preparation record, without running a solver:

    env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/support_ownership.py --output <new-preparation.json>

For independent CNF replay, import load_target and the unchanged sat_search.write_dimacs, then evaluate:

    write_dimacs(path, load_target()[0], [])

All graph labels in the resulting formula refer to the supported graph; the mapping back to original labels is explicit in its metadata.
