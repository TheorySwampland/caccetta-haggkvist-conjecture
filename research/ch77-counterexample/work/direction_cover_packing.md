# Complete unit-four packing initialization

## Selection and exact scope

The [preceding global diagnostic](direction_cover_dual_result.md) completed 64 exact graph/cover evaluations but learned 61 distinct labelings of the same unit-four packing obstruction. Root selects one fresh diagnostic addressing that observed loss. It begins with every four-owner packing constraint, then continues exact full-cover separation. It retains order ten, girth at least four, strict full cover `tau<10/3`, at most 64 queried graphs, a 60-second supervised worker limit and a 32 MiB artifact cap.

This is a new initial constraint system, with no graph seed or inherited learned cuts. It does not restart the old process or extend its saved round sequence. All 90 loopless arcs remain free. Zero-source duplicate-demand padding continues to cover existence on every smaller order. There is no fixed degree, incoming balance, graph automorphism or positive-support requirement. Every added condition is necessary for the same strict full-cover gate.

The previous result already proves validity, permutation invariance, unit-five dominance and incompleteness of the 210 unit-four conditions. The [earlier packing note](packing_boundary.md) supplies the existing invariant and the `C7(1,2)` limitation. The implementation here changes how the complete family is represented and supplied to the solver; it makes no novelty or performance claim.

## Shared conjunction encoding

For distinct owners `a<b` and a destination `v` different from both, introduce

\[
q_{abv}\ \longleftrightarrow\ (E_{av}\land E_{bv}).
\]

Use exactly the three clauses

\[
(\neg q_{abv}\lor E_{av}),\qquad
(\neg q_{abv}\lor E_{bv}),\qquad
(q_{abv}\lor\neg E_{av}\lor\neg E_{bv}).
\]

Each complete arc assignment has exactly one satisfying assignment of these conjunction variables, namely whether the two owners share the stated destination. There are `binomial(10,2)*8=360` conjunctions. Variables 1–90 are the original ordered off-diagonal arcs; variables 91–450 enumerate owner pairs in lexicographic order and eligible destinations in ascending order.

For each four-owner subset `S`, add

\[
\bigvee_{\{a,b\}\subseteq S}\ \bigvee_{v\notin\{a,b\}} q_{abv}.
\]

This is a 48-literal clause: six owner pairs and eight possible common destinations per pair. Destinations belonging to the other two owners in `S` remain eligible. There are exactly `binomial(10,4)=210` such clauses. They say that the four outgoing neighborhoods are not pairwise disjoint; different four-sets may use different pairs and destinations.

For soundness, four disjoint neighborhoods make the unit dual on those owners feasible, giving full cover at least four and contradicting `tau<10/3`. Conversely, a graph with no such four-row packing has a true conjunction in every required clause, so its unique conjunction assignment satisfies the complete initialization. Thus the auxiliary representation imposes exactly the stated packing condition, alongside the unchanged graph constraints.

The initial master has 450 variables and `295+3*360+210=1585` clauses. The first 295 clauses are the ten nonempty rows, 45 digon exclusions and 240 oriented-triangle exclusions. The next 1,080 define the conjunctions; the last 210 impose packing. Learned dual cuts use fresh selectors starting at `451+10*k` for zero-based round `k`, without overlap with the shared conjunction variables.

## Necessary condition and control

All full-cover targets survive this initialization. It also makes an integral rejecting optimal dual impossible: a nonnegative integral feasible dual in a sinkless graph has coordinates zero or one; an optimum rejecting `tau<10/3` would have at least four unit coordinates and hence four disjoint rows. A rejected graph can still have integer optimum with a fractional dual attaining it. No integrality conclusion about the primal or the objective follows from this observation.

The full unit-four family remains insufficient. The known `C7(1,2)`, padded by three zero-indegree sources copying its first row, has girth four, packing three and exact full cover `7/2`; it passes every initial clause but fails the requested gate. The directed four-cycle padded by six duplicate-row sources has a four-row packing and fails the initial system. These are controls for the new model's semantics, not candidate seeds or new graph discoveries.

Only the new conjunction truth table's eight assignments and the two complete literal initial-model assignments are evaluated before target querying. Both controls have girth four; only the packing condition separates them. There is no fixed-control SAT or LP solve. The predecessor's five weighted-column fixtures are not replayed; independent acceptance still checks every newly generated weighted-column encoding on all its local assignments.

## Target and acceptance

[The worker](direction_cover_packing.py) is a small derivative of the frozen [cover-dual worker](direction_cover_dual.py). Apart from the initial system, selector offset, new controls and provenance, it keeps the preceding graph/cover pipeline: a fresh CaDiCaL process for each full CNF, separate exact PPL primal and dual LPs, rational inequality and objective checks, complete graph publication before covering work, and atomic partial-stage records. All graphs and all exact certificates are retained.

For any rejecting dual `y`, let `D` be its least denominator and `a=D*y`. The next adjacency must satisfy `sum_i a_i E_ij>=D+1` in at least one column. The existing maximal-false-subset encoding remains exact. No fixed primal denominator or numerical tolerance is used. A complete SAT assignment includes every conjunction and selector; no cut, old graph or old solver state is loaded from the predecessor archive.

Stop at the first full-cover improvement, a compact weighted counterexample predicate, a non-SAT/invalid return, or after 64 complete graph/oracle pairs. At most 64 master calls and 128 LP solves are selected. Actual full and positive-support girths and the exact clone-expansion order and minimum outdegree are evaluated separately. Support weights are inherited rather than reoptimized. Those checks are opportunistic: the cuts preserve the strict full-cover gate, without establishing complete coverage of higher-girth or other induced-support witnesses.

CaDiCaL proof logging remains disabled. A reported UNSAT is unverified as an exclusion; an interrupted or invalid return proves no exclusion. A complete finite-domain proof would require an independently checked final infeasibility certificate. A lower full cover than the selected `10/3` reference is not by itself a new benchmark across all orders.

[The independent acceptor](direction_cover_packing_accept.py) is a separate derivative of the frozen [old acceptor](direction_cover_dual_accept.py). It reconstructs all 360 conjunctions and 210 four-sets, checks each conjunction truth table, directly checks outgoing intersections for every four-owner set in every target graph, and validates every cumulative CNF and SAT assignment. It retains the exact primal/dual, support, BFS/Boolean girth, compact-expansion and atomic-stage checks. No worker import or solver call occurs in acceptance. Its [own protocol](direction_cover_packing_accept.md) fixes one invocation and a 120-second alarm including output writing.

## Resource and provenance

[The supervisor](direction_cover_packing_run.py) retains the previously reviewed process-group lifecycle, including source validation and Sage startup inside the 60-second worker allowance. A 32 MiB artifact cap is sampled while the worker lives. Limits are observed at polling boundaries; cleanup and any overshoot are reported explicitly. A TERM grace of one second and a KILL/reap interval of two seconds precede posttermination inventory. Any live tool handle is polled to termination, never restarted merely because an observation timed out.

The nine frozen source bindings are this note, the new worker, supervisor, acceptor and acceptance protocol, the old worker and acceptor, the preceding result note, and the unchanged cleanup helper `direction_kernel_global_run.py`. The three tool bindings remain the Sage launcher, Sage Python and CaDiCaL. The baseline is commit `2c1135dd2aece5f2f29521314e89a8d0023332ad`; all 74 existing output audits retain their bytes. Writing this protocol does not execute the selected diagnostic or claim an outcome.

From the research unit, root owns the sole invocation:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_cover_packing_run.py --freeze <reviewed-freeze-json>
~~~

The result and any evidence-supported next decision are recorded separately. No larger parameter, renewed round limit or additional follow-up is selected by this protocol.
