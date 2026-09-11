# Exact representation through a critical cycle

The critical transversal gives an exact change of variables for the supported ownership problem: choose its directed cyclic order, choose one row for each successor head, then assign rows to the twenty remaining supported owners. All 48 original row identities remain available. This note proves that reduction and separates local return restrictions from the complete girth condition. It implements no target CNF and makes no target solver call.

The proposed diagnostic gate was sent to the research lead before writing the checker. During this review, a separate necessary-condition certificate was developed for the frozen family. That certificate takes priority over another solver experiment; the representation here is retained as a reusable exact reduction and a check on what the local clauses do and do not imply.

## The forced cycle

Use the frozen rows \(H_i\), positive support \(S\), and projected rows \(R_i=H_i\cap S\) from [support_ownership.md](support_ownership.md). The 29 supported owners still choose 29 distinct indexed rows among all 48, and the graph is \(N^+(u)=R_{f(u)}\). No condition is imposed on deleted zero-weight owners.

The set

\[
T=\{10,12,17,20,21,38,44,45,47\}
\]

lies in \(S\) and meets every available row. Hence every owner in \(T\) has an outgoing neighbor in \(T\). Its induced graph contains a directed cycle. Under the desired girth bound nine, that cycle must span all nine vertices. Any additional nonloop arc within \(T\) would close a cycle of length at most eight along this spanning cycle. Thus every candidate induces exactly one chordless directed C9 on \(T\).

This deduction applies directly to the support graph and requires neither a loopless completion on the original 48 columns nor an independently assumed shortest-cycle theorem.

## Complete ownership coordinates

Let

\[
J_v=\{i:R_i\cap T=\{v\}\}\quad(v\in T).
\]

The head-group sizes, in the displayed order of \(T\), are

\[
(4,3,5,3,3,4,2,3,2).
\]

There are 29 singleton-head rows and 25,920 ways to choose one row from each group. The groups are disjoint sets of original row identities.

The exact representation is:

1. Choose \(C=(c_0,\ldots,c_8)\) with \(c_0=10\) and \((c_1,\ldots,c_8)\) an arbitrary permutation of \(T\setminus\{10\}\).
2. For each head \(v\in T\), choose a row \(i_v\in J_v\) and assign it to the predecessor of \(v\) on \(C\).
3. Each \(u\in X=S\setminus T\) chooses an original row avoiding \(u\), distinct from all nine chosen rows and from every other exterior owner's row.

The twenty exterior owners have 831 loopless owner-row choices before cross-owner row conflicts. Rows meeting \(T\) twice or three times remain available to those owners. They must not be removed globally.

Fixing \(c_0=10\) removes only the choice of where to start writing an existing directed cycle. All \(8!=40,320\) directed orders remain represented. Reversal is not normalized: it usually changes which original row an owner receives, and the frozen incidence system provides no reversal symmetry. A single pinned order would be a narrower family.

For completeness, start from any valid full injection \(f\). Its unique induced cycle on \(T\) gives exactly one order starting at 10. The row at the predecessor of \(v\) meets \(T\) exactly in \(v\), so it determines \(i_v\in J_v\). The remaining values of \(f\) give step 3. Conversely these coordinates reconstruct one injection with exactly the prescribed T-cycle. Enforcing the remaining supported girth conditions then recovers precisely the original candidate family. The product 25,920 by 40,320 is a representation count before exterior feasibility, not a completed target enumeration.

An exact Boolean implementation could use position variables for all eight unfixed cycle positions, one row-choice variable for each of the 29 singleton rows, and the 831 exterior choices. Each head group chooses one row; exterior owners choose one each; row identities are used at most once globally. Arc bits must be equivalent to the complete selected neighborhoods. All links from variable cycle positions to attachments must be exact as well. Allowing selected rows to lose individual arcs would no longer preserve this ownership family or its inherited weighted demand.

## Complete girth condition

Once the variable order \(C\) is chosen, index attachments by its positions. Write \(A_{jx}\) for \(c_j\to x\), \(B_{xy}\) for exterior arcs, and \(U_{yi}\) for \(y\to c_i\). These are derived from ownership and the selected order, rather than independent freedoms.

An exterior excursion \(c_j\to x\leadsto y\to c_i\), with \(t\) internal exterior arcs, has length \(t+2\). If \(t\le6\), absence of cycles of length at most eight requires

\[
1\le(i-j)\bmod9\le t+2. \tag{1}
\]

This follows by closing the excursion along \(C\): zero advance closes in \(t+2\) arcs, while positive advance \(s\) closes in \(t+2+9-s\) arcs. A short positive closed walk contains a short simple cycle.

The complete graph has girth at least nine **if and only if** its exterior has no cycle of length at most eight and every relevant excursion satisfies (1). To prove sufficiency, decompose a hypothetical short cycle meeting \(T\) into successor arcs and exterior excursions. Each segment has strictly positive cyclic advance at most its length. Their advances sum to a positive multiple of nine, but their total length is at most eight, a contradiction. This argument includes cycles making several excursions.

Define \(P_t(j,y)\) to mean one entry arc from \(c_j\) followed by at most \(t\) exterior arcs, with

\[
P_0(j,y)=A_{jy},\qquad
P_{t+1}(j,y)=P_t(j,y)\lor
\bigvee_{x\in X}\bigl(P_t(j,x)\land B_{xy}\bigr).
\]

The exact excursion exclusions are

\[
\neg P_6(j,y)\lor\neg U_{yj},
\]

and, for \(s=3,\ldots,8\),

\[
\neg P_{s-3}(j,y)\lor\neg U_{y,j+s}.
\]

There is no exclusion for advances one and two. Forward persistence and extension suffice for reachability auxiliaries: actual paths force every required state, and assigning actual reachability supplies a satisfying extension for every valid graph.

The exterior girth system can be smaller than a seven-layer recurrence. Let \(D_1=B\), and propagate at-most reachability through \(D_2\) and then \(D_4\) by persistence and composition. For distinct \(x,y\), forbid

\[
D_4(x,y)\land D_4(y,x).
\]

Every exterior cycle of length two through eight splits into two nonempty paths of length at most four. Conversely a forbidden pair gives a positive closed walk of length at most eight. These clauses are therefore exact. Off-diagonal states suffice by the shortest-simple-path argument.

For twenty exterior vertices, these two reach levels need 760 variables. Prefix levels one through six need \(6\cdot9\cdot20=1080\), totaling 1,840 girth auxiliaries, compared with 4,872 in the previous all-29-vertex layered system. This is not a complete new model-size claim: variable-order and ownership-to-attachment links add their own variables and clauses, and no such target CNF is emitted here.

## What two-edge returns miss

Here “two-edge return” means precisely a single-outside-vertex excursion \(c_j\to x\to c_i\). It requires advance one or two. The term does not mean a stronger pair-owner kernel that also searches arbitrary paths through already selected anchor rows.

Because every exterior row meets \(T\), this local condition already implies a useful necessary gate. If an exterior vertex occurs in two of the nine selected anchor rows, their singleton heads must be consecutive on the cycle. It cannot occur in three selected anchor rows. Thus the graph joining singleton heads whose chosen rows share an exterior vertex must embed in C9: maximum degree two and no proper cycle component. This is still only a necessary gate; actual exterior row choices and longer excursions remain relevant.

A strict control uses C5 on \(0,\ldots,4\), plus vertices 5 and 6, with adjacency

~~~text
0:[1,5], 1:[2], 2:[3], 3:[4], 4:[0], 5:[2,6], 6:[4].
~~~

Every row meets \(T=\{0,\ldots,4\}\), and the exterior is a DAG. The only single-outside-vertex return is \(0\to5\to2\), whose advance two is allowed. Nevertheless

\[
0\to5\to6\to4\to0
\]

is a forbidden 4-cycle. Its three-edge excursion has advance four, exceeding its length three. Deleting \(5\to6\) produces a positive girth-five control. Hence the single-outside return clauses, even together with an acyclic exterior, cannot replace the full excursion system. Conversely, excursion constraints alone cannot replace exterior-cycle exclusion.

## Semantic audit and decision

[critical_cycle_encoding.py](critical_cycle_encoding.py) performs no SAT call and enumerates no target ownership, row-choice tuple or cyclic order. It checks the actual head-group and exterior-choice counts, verifies the strict control, and exhaustively checks 12,675 oriented graphs consisting of C4 and two exterior vertices whose rows meet C4. The full decomposition agrees with direct BFS on every graph: 2,403 have girth at least four. The narrow local-only test has 480 false positives.

A separate five-row, four-owner tiny injection system compares all 120 injections with the reduced order/head representation. There are eight reduced loopless assignments and six valid girth-three assignments; the two representations give identical sets. Both directed orders starting at vertex zero occur, explicitly demonstrating why reversal cannot be removed.

The [result](critical_cycle_encoding.json) binds the input and checker source. The run took 0.481323 seconds. Reproduce from the research unit with:

    env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/critical_cycle_encoding.py

This establishes representation completeness and the precise gap between local and full girth conditions. It supplies no target feasibility result. The separate finite necessary-condition certificate for the frozen instance should be reviewed before any new solver work; if that exclusion passes, a new CNF for this already excluded family has no search justification.
