# Joint reflection and covering synthesis

This is a frozen proposal for one global construction diagnostic, recorded before any solver execution. It asks for a complete parent with certified outgoing cover four whose literal block reflection admits a cover below four. All eligible parent arcs and all certificate coordinates are chosen together. The target does not prescribe a circulant, a cyclic order, a parent example or uniform outgoing degrees.

## Measured question and prior analytic screen

The [fixed reflection calibration](direction_switch.md) lowered full cover from \(9/2\) to \(25/6\), but both graphs had an induced four-cycle of lower cover four. Its entire viable induced-subgraph comparison therefore removed the apparent candidate gain. The next question explicitly asks to cross that calibration floor. It does not require beating the known critical examples in its first diagnostic.

The [strict-gain lemma](direction_switch_gain.md) gives one sufficient route through invertibility and transported certificates. These are not required features of all useful reflected graphs. Here the desired child cover is constructed directly, so singular matrices and a transported primal with negative coordinates remain eligible.

Before selecting this finite model, an analytic subtask investigated twelve vertices, an independent reflected block of size four, and uniform outgoing degree three. A uniform positive primal then has mass four. The [parent screen](direction_switch_parent.md) excludes every strict-gain example with a nonnegative tight dual in that domain, without a denominator restriction. Rank-deficient incidence blocks permit a nonnegative permuted dual transfer; the remaining incidence pattern either violates the tight dual or forces a regular bipartite graph. No solver or control was run on that domain. An unexecuted draft was revised before model construction.

The present diagnostic removes the uniform-row restriction and synthesizes certificates alongside adjacency. Its order sixteen gives twelve outside vertices for irregular incidence and routing; this order and the denominator below are selected finite construction parameters, not a completeness theorem or an enlargement of a timed-out call.

## Exact finite model

Use \(n=16\), \(X=\{0,1,2,3\}\), and \(Y=V\setminus X\). The binary parent adjacency \(A\) has no loops or arcs inside \(X\), no digon and no directed triangle. Each column of \(B=A[X,Y]\) and each row of \(C=A[Y,X]\) has zero, two or four ones. Set

\[
Q=\frac12J_4-I_4,\qquad
S=\operatorname{diag}(Q,I_{12}),\qquad
H=SAS.
\]

The literal child complements each half-sized incidence, keeps each zero or full incidence, and keeps all outside arcs. The half-count selectors and every child arc are equivalent to these rules in both directions. A one-sided implication allowing extra child arcs would be invalid. The exact similarity proves binary loopless adjacency, preservation of all closed-walk counts and equality of actual girth. Literal graphs and both girths will still be checked on any returned witness.

Choose integer certificate coordinates

\[
1\le p_i\le12,\qquad
0\le q_i\le12,\qquad
0\le z_i\le12.
\]

Impose

\[
Ap=12\mathbf1,\qquad
A^{\mathsf T}q=12\mathbf1,\qquad
\mathbf1^{\mathsf T}p=\mathbf1^{\mathsf T}q=48,
\]

and

\[
Hz\ge12\mathbf1,\qquad
\mathbf1^{\mathsf T}z\le47.
\]

Thus \(p/12,q/12\) certify the full parent's exact optimum four, with positive primal and tight dual. The explicit child cover \(z/12\) has mass at most \(47/12\), saving at least \(1/12\). The child cover need not be optimal. No inversion or sign test substitutes for the displayed feasibility inequalities.

The equalities imply nonempty parent rows and columns; no separate indegree balance or connectivity restriction is imposed. Outgoing degrees vary. Invertibility, uniqueness, positivity of the dual or child cover, an anchored cycle, asymmetry and rooted cuts are not imposed. The order, certificate denominator, positive tight parent primal, tight dual and gain of at least \(1/12\) are genuine restrictions on this diagnostic; infeasibility would not exclude the general reflection mechanism.

Each binary-times-integer term is represented exactly: its product equals the certificate coordinate when its arc is present and zero otherwise. All products, row constraints and column constraints are included in the saved model. Denominator twelve permits the degree-four uniform control and several smaller rational units. The coordinate upper bounds do not further restrict certificates at this denominator: a tight covered row bounds each participating positive primal coordinate, each nonempty source row bounds its dual weight, and child cover coordinates above one can be clipped to one.

## Fixed control

Start with four independent layers of four vertices, with all arcs from each layer to its successor modulo four. Original labels are \(4a+b\), \(0\le a,b<4\). Relabel the vertices in the order

\[
(0,1,8,9,2,3,4,5,6,7,10,11,12,13,14,15),
\]

so that \(X\) consists of two twins in each of two opposite layers. Every relevant incidence has zero or two ones. Reflection exchanges these two twin pairs; it gives an isomorphic four-in/four-outregular graph. Both full graphs have actual girth four and exact cover four, with all primal and dual numerators three.

Pin only parent adjacency for two calls using the same variable-certificate model. With child numerator sum at most 48, the control is feasible. With child numerator sum at most 47, it is infeasible: the reflected graph's uniform dual gives the exact lower bound 48 in numerator units. This mathematical negative certificate does not require trusting a target solver's infeasibility report.

## Execution and acceptance

Use ephemeral OR-Tools 9.15.6755 under pinned CPython 3.13.2, with one CP-SAT worker, random seed zero and no objective. The [official limit example](https://developers.google.com/optimization/cp/cp_tasks) documents the internal time-limit parameter; the [published package](https://pypi.org/project/ortools/9.15.6755/) supplies the selected version. These primary tool references were checked on 12 September 2026. Installed API inspection is permitted during implementation; it is not a solver call.

* Review the complete source and frozen proposal before execution. Require the reviewed source hash at launch. Save the original model, source and protocol hashes, integer domains and complete returned assignment.
* Make one positive control and one negative control call, each with a five-second internal solve limit and a seven-second external deadline beginning at the worker's ready marker. Allow twenty seconds separately for worker startup.
* Only after both controls pass, make one unplanted target call with a 120-second internal limit and a 122-second external deadline from the ready marker, using one worker. Terminate and reap the worker if the external deadline is reached. Refuse existing output paths and do not restart automatically.
* Save terminal status, version, timing, resource information and solver response. A returned feasible assignment must satisfy every original variable domain, enforcement condition and model constraint before graph decoding is accepted. MODEL_INVALID is an implementation failure. UNKNOWN is unresolved; solver-reported INFEASIBLE without an independent target proof is not a mathematical exclusion.
* On a witness, independently reconstruct \(H\), check all literal graph conditions and exact rational certificates, compute actual girth by BFS and Boolean powers, and retain both complete graphs. Check an explicit shortest cycle in each and compare their induced cycle controls.
* Evaluate the two full graphs and prescribed successive positive-support reductions with exact primal/dual certificates, using at most forty paired LP evaluations under a separate sixty-second cap if no explicit matching certificates make an LP unnecessary. Retain materially different actual-girth–mass outcomes and cyclic strong-component comparisons; do not treat one LP support as exhausting either parent's induced graphs.
* Any feasible mass at most actual girth minus one triggers the existing exact support, expansion and final ordinary-graph acceptance. A partial mechanism gain remains a partial result, even if it crosses the previous calibration's floor.

The first witness, solver-reported infeasibility, UNKNOWN or the wall deadline completes this fixed target call. A further test would need a specific returned graph or measured failure to support a falsifiable correction. This protocol does not select a parameter sweep or resume an older UNKNOWN.
