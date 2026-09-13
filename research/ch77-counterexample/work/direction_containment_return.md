# Containment memory and complement return

2026-09-13. A complete set-memory mechanism around a transitive tournament has an exact covering reduction to an oriented bipartite graph. Every viable induced support has actual girth four and outgoing-cover value at least four. Thus neither the full mechanism nor positive-support selection can reach the triangle-counterexample threshold three. The bipartite covering value can be strictly greater than four; equality with the reduced problem does not assert a universal optimum of four.

The initial construction idea was to share destinations across different histories: a memory can grow directly to any retained strict superset, and many memories can reset to the same unrecorded atom. The complete rule permits arbitrary branching, merging, chain length, incidence and weight values. Its failure is precise: the growth arcs can create a long transitive tournament, but they cannot improve the ordinary covering optimum over the maximal-memory bipartite graph. This recovers a covering obstruction already used in [shared transit and complement return](direction_concatenation_return.md), rather than supplying a new competitive construction.

No graph instance was computationally materialized, and no mathematical program, enumeration, optimizer or solver was executed. This is a paper derivation of one complete mechanism and a sharp schematic control, not a new benchmark or a counterexample. No neighboring mechanism is selected automatically.

## Complete rule

Let \(L\) be a finite label set, let \(J\subseteq L\) be the retained atom labels, and let

\[
\mathcal F\subseteq\{S\subseteq L:|S|\ge2\}
\]

be a finite family of distinct memory sets. The vertices are distinct atom states \(a_j\), for \(j\in J\), and memory states \(v_S\), for \(S\in\mathcal F\). A label outside \(J\) can still occur in a memory; it has no atom vertex. This allowance makes arbitrary induced vertex restriction part of the same definition.

Specify every outgoing row by

\[
N^+(a_j)=\{v_S:S\in\mathcal F,\ j\in S\},
\tag{1}
\]

\[
N^+(v_S)=
\{v_R:R\in\mathcal F,\ S\subsetneq R\}
\;\cup\;
\{a_j:j\in J\setminus S\}.
\tag{2}
\]

There are no other arcs. An atom enters any memory recording it. A memory either grows to a strict superset or resets to an atom it does not record. The rule imposes no symmetry, fixed layer count, fixed memory-family size, row tightness, positivity, dual certificate or restriction on weight values.

The exact outgoing degrees are

\[
d^+(a_j)=|\{S\in\mathcal F:j\in S\}|,
\]

\[
d^+(v_S)=|\{R\in\mathcal F:S\subsetneq R\}|+|J\setminus S|.
\tag{3}
\]

The two sets counted in the second formula consist of different kinds of vertices. Distinct memories remain distinct states even when their intersections with \(J\) coincide. All containment comparisons use the original subsets of \(L\); deleting atoms does not replace a memory label \(S\) by \(S\cap J\), identify states or change their containment arcs.

Call an induced subgraph viable when it is nonempty and every outgoing row is nonempty. Such a graph has a feasible outgoing cover, since unit weight at every vertex suffices. Conversely, a graph with an empty outgoing row has no feasible cover. Viability forces both an atom and a memory to be present: atoms alone have no arcs, and memories alone form an acyclic graph.

## Transitive interface

To place the prescribed transitive pattern in this mechanism, require five retained memories

\[
S_1\subsetneq S_2\subsetneq S_3\subsetneq S_4\subsetneq S_5
\]

and put \(t_i=v_{S_i}\). They induce exactly the forward tournament \(T_5\). The construction does not claim that an arbitrary memory family contains this chain, nor that an arbitrary cover gives its five vertices positive weight. Those are separate conditions when using the pattern as a construction input. The covering obstruction below holds whether or not they are imposed.

For an outside atom and an outside memory, respectively, the actual attachment sets are

\[
I(a_j)=\{i:j\notin S_i\},\qquad
O(a_j)=\{i:j\in S_i\},
\tag{4}
\]

\[
I(v_R)=\{i:S_i\subsetneq R\},\qquad
O(v_R)=\{i:R\subsetneq S_i\}.
\tag{5}
\]

Membership along the chain in (4) changes at most once, from absence to presence. In (5), any index in \(I\) precedes every index in \(O\). Thus these are disjoint attachment sets satisfying the ordering condition in [the transitive interface](direction_transitive.md). The complete triangle proof below also verifies the outside-arc compatibility condition and excludes triangles using no tournament vertex. The published necessary-pattern theorem is background for choosing the question; none of its external conclusions is needed for the present proof.

## Triangle exclusion

The graph is loopless. Two memory states cannot point both ways because strict containment is antisymmetric. Each atom-memory pair has exactly one direction, determined by membership, and there are no atom-atom arcs. Thus the graph is oriented.

Memory-only arcs form an acyclic graph. A directed triangle would therefore use a reset arc. It cannot use two reset arcs: their heads are atoms and their tails are memories, whereas every pair of edges in a directed triangle shares an endpoint with one entering and the other leaving it. Consequently a triangle must have the form

\[
v_R\to a_j\to v_S\to v_R.
\]

The reset requires \(j\notin R\); the other two arcs require \(j\in S\subsetneq R\). This is impossible. Every graph defined by (1)-(2), and every vertex-and-arc subgraph of it, is directed-triangle-free.

## Covering obstruction

For a viable graph \(G\) defined by (1)-(2), use the ordinary outgoing-cover problem

\[
\tau(G)=\min\left\{\sum_{v\in V(G)}x_v:
x_v\ge0,\quad
\sum_{w\in N^+(v)}x_w\ge1\text{ for every }v\in V(G)\right\}.
\]

Take any feasible nonnegative cover, not necessarily optimal or tight. Write

\[
A=\sum_{j\in J}x_{a_j},\qquad
B=\sum_{S\in\mathcal F}x_{v_S},\qquad
a(S)=\sum_{j\in J\cap S}x_{a_j}.
\]

The atomic rows force \(B>0\). For every positive-weight memory \(S\), choose a positive-weight memory \(R\supseteq S\) maximal under containment among positive-weight memories. Such an \(R\) exists by finiteness. Its strict-superset destinations all have weight zero, so its outgoing row gives

\[
1\le A-a(R),\qquad a(S)\le a(R)\le A-1.
\tag{6}
\]

In particular, \(A\ge1\). Multiply each atom-row inequality by that atom's weight and sum. Interchanging the finite sums yields

\[
A
\le\sum_{j\in J}x_{a_j}\sum_{S\ni j}x_{v_S}
=\sum_{S\in\mathcal F}x_{v_S}a(S)
\le(A-1)B.
\tag{7}
\]

Zero-weight memories do not contribute to the last sum. Since \(A\ge1\), (7) forces \(A>1\). Therefore every feasible cover satisfies

\[
\boxed{
A+B\ge A+\frac{A}{A-1}
=2+(A-1)+\frac1{A-1}\ge4.
}
\tag{8}
\]

Every viable induced subgraph has exactly the same rule with the retained \(J\) and \(\mathcal F\). The proof therefore applies to all of its feasible covers, including a new optimum obtained after deleting vertices. It does not merely reuse the original weights or retain the deleted row demands. In particular, the positive support of any feasible cover is viable and satisfies the same obstruction.

## Actual girth

Let \(G\) be any viable graph with the full rule (1)-(2), including any viable induced restriction. Let \(\mathcal M\) be the inclusion-maximal members of its retained memory family.

The projected sets

\[
\{J\cap R:R\in\mathcal M\}
\]

cover \(J\). Indeed, every atom has a memory outneighbor, and every such memory extends to an inclusion-maximal retained memory. Each projection is also a proper subset of \(J\): a maximal memory has no memory outneighbor, so its nonempty outgoing row must reset to an atom outside it.

A finite family of proper subsets covering \(J\) cannot be totally ordered by inclusion. Otherwise its largest member would equal its union \(J\). Choose incomparable projections of \(R,Q\in\mathcal M\), and choose

\[
i\in J\cap(R\setminus Q),\qquad
j\in J\cap(Q\setminus R).
\]

The four distinct retained vertices form

\[
a_i\to v_R\to a_j\to v_Q\to a_i.
\tag{9}
\]

Orientation and triangle exclusion now give

\[
\boxed{g(G)=4,\qquad\tau(G)\ge4}
\tag{10}
\]

for every viable induced graph in the complete rule. Hence the full graph and every viable induced support fail the girth-four counterexample gate \(\tau\le3\). No strong-connectivity hypothesis is used or asserted.

For completeness, replace each vertex \(v\) of any such retained base by an independent fiber of positive integer size \(b_v\), using complete directed connections between fibers prescribed by the base. Let the expanded order be \(N=\sum_v b_v\) and its actual minimum outdegree be \(\delta>0\). The weights \(b_v/\delta\) cover every base row, so

\[
\frac{N}{\delta}\ge\tau(G)\ge4=g(G).
\]

Every base four-cycle lifts because all fiber sizes are positive. Any shorter expanded directed cycle projects to a closed directed walk of the same length in the base, which would contain a shorter base directed cycle. Thus the expanded actual girth is also four, and \(4\le\lceil N/\delta\rceil\). This excludes the complete positive expansion at the mother's actual-degree, rounded threshold; it does not assume that a previously supplied covering denominator equals \(\delta\).

## Exact maximal-memory reduction

Let \(H\) be the subgraph induced by all retained atoms and the inclusion-maximal retained memories \(\mathcal M\). The maxima are mutually incomparable, so \(H\) is an oriented bipartite graph, with exactly one arc between every atom and every maximal memory. For viable \(G\), this \(H\) is viable by the same covering and properness argument used above.

There is an exact equality

\[
\boxed{\tau(G)=\tau(H).}
\tag{11}
\]

To prove the first inequality, fix for every retained memory \(S\) a maximal extension \(m(S)\supseteq S\), choosing \(m(R)=R\) for maximal \(R\). Given any feasible cover of \(G\), keep all atom weights and move the weight of every memory \(S\) to \(m(S)\), adding weights when destinations coincide. Total weight is unchanged. An atomic row cannot lose coverage because \(j\in S\) implies \(j\in m(S)\). A maximal-memory row depends only on the unchanged atom weights. This constructs an \(H\)-cover of equal total mass and proves \(\tau(H)\le\tau(G)\).

Conversely, extend any feasible \(H\)-cover to \(G\) by assigning weight zero to every nonmaximal memory. Atomic and maximal-memory rows stay covered. For any remaining memory \(S\), choose \(R=m(S)\). Since

\[
J\setminus S\supseteq J\setminus R,
\]

the atomic reset part of the \(S\)-row already has at least the unit mass required by the \(R\)-row. Thus every added row is covered and total weight is unchanged. This proves \(\tau(G)\le\tau(H)\).

The reduction uses all maximal retained memories, not only the positive ones. It allows zero weights and missing atoms, so it applies afresh after every viable induced restriction. It is an equality of covering optima, not a claim that the value always equals four.

On the reduced bipartite graph, weighting and summing the atom and memory rows gives

\[
A+B\le AB,
\]

because each atom-memory pair contributes in exactly one direction. Since \(AB\le(A+B)^2/4\), this recovers (8). This is the same oriented-bipartite mass argument already used as an auxiliary obstruction in [shared transit and complement return](direction_concatenation_return.md). The containment structure contributes the exact reduction to that old obstruction.

## Sharp transitive control

One eight-state paper control shows that the lower bound can be attained while retaining a positive optimal cover on a prescribed \(T_5\). Let

\[
J=\{i,j\},\qquad L=\{i,j,b_1,b_2,b_3,b_4,b_5\},
\]

\[
S_k=\{i,b_1,\ldots,b_k\}\quad(1\le k\le5),\qquad
Q=\{j,b_1\},\qquad
\mathcal F=\{S_1,S_2,S_3,S_4,S_5,Q\}.
\]

Apply precisely the full rule (1)-(2). The vertices \(v_{S_1},\ldots,v_{S_5}\) induce \(T_5\), and \(S_5,Q\) are the maximal memories. Set

\[
x_{a_i}=x_{a_j}=x_{v_Q}=1,\qquad
x_{v_{S_k}}=\frac15\quad(1\le k\le5).
\]

Every weight is positive and total mass is four. Atom \(a_i\) sees the chain's total mass one, and \(a_j\) sees \(v_Q\). Each chain state resets to \(a_j\), whose weight is one; \(v_Q\) resets to \(a_i\). These statements verify all eight outgoing demands, with any forward chain contribution adding slack.

A matching dual puts unit weight on owners \(a_i,a_j,v_{S_5},v_Q\) and zero on the other owners. Their outgoing neighborhoods are, respectively,

\[
\{v_{S_1},\ldots,v_{S_5}\},\qquad
\{v_Q\},\qquad
\{a_j\},\qquad
\{a_i\}.
\]

They partition the vertex set, so every dual column load is exactly one and the dual total is four. Hence \(\tau=4\). Replacing the five chain weights by any nonnegative numbers summing to one gives another optimum; strictly positive choices retain the whole \(T_5\). The displayed positive optimum is therefore not unique.

The reduced graph is the directed four-cycle

\[
a_i\to v_{S_5}\to a_j\to v_Q\to a_i.
\]

The full control is also a member of the old two-bank class after taking \((a_i,v_{S_1},\ldots,v_{S_5})\) as its transitive tournament and \(\{a_j\},\{v_Q\}\) as its two banks. This exact agreement with an existing class is part of the calibration: positive retention of \(T_5\) does not invalidate the reduction or establish a new extremal example. The control was specified and checked on paper, without instance generation or mathematical execution.

## Arc-deletion scope

The lower bound \(\tau\ge4\) survives arbitrary vertex and arc deletion whenever the retained graph is nonempty and has a feasible cover. In the proof of (6), a positive-support-maximal memory still has no positive outgoing memory destination, and its retained atom destinations form a subset of \(J\setminus R\). Its covering row therefore still implies \(A-a(R)\ge1\). Retained atomic rows use subsets of the containing memories, which preserves the first inequality in (7). No complete-return assumption is needed for this lower bound.

Arbitrary arc deletion does not preserve the proof of the four-cycle (9) or the equality (11). The transfer of memory mass needs every atom-to-memory incidence arc, and zero-extension needs every complement-reset arc. A subgraph can have larger actual girth. Thus the bound four alone does not exclude every higher-girth vertex-and-arc subgraph at its own mother-conjecture threshold.

Deleting only memory-to-memory containment arcs is a more limited operation: if every atom-memory incidence and reset arc is retained, both directions of the proof of (11) still work. The bipartite four-cycle also remains present. Such deletions preserve the exact reduced covering value and actual girth four. The containment arcs themselves are consequently unnecessary for either value, although they supply the displayed transitive tournament when retained.

## Prior comparison

The full rule was developed before reading the existing return-bank note. The subsequent comparison is substantive rather than a naming distinction.

* [The transitive interface](direction_transitive.md) permits much more general exterior graphs than this construction. Equations (4)-(5) describe one actual compatible interface; they do not exhaust the permitted attachment geometry. The obstruction here comes from the complete memory update and reset rule, not from the presence of \(T_5\) alone.
* [Two independent return banks](direction_transitive_bus.md) studies a literal partition into a transitive tournament and two independent external banks, with only the three indicated interpart directions. The present source is defined by an arbitrary memory-inclusion partial order, without prescribing one transitive part and two independent banks. This difference in the defining rule does not assert that every instance lies outside the old class; the sharp control above belongs to it explicitly. Equation (11) gives the covering obstruction for the full present rule regardless of whether an individual instance admits the old partition.
* [Shared transit and complement return](direction_concatenation_return.md) already proves the relevant oriented-bipartite covering inequality inside its separate three-part, girth-six construction. The present graph is not that full three-part graph, but its exact maximal-memory reduction brings back the same mass obstruction. No novelty claim is made for the bipartite inequality.
* [Reset age](direction_reset_age.md), [its deterministic quotient classification](direction_reset_congruence.md) and [its support bound](direction_reset_support.md) use modular coordinate increments and reset maps. Those state updates differ from set containment and excluded-atom return. Their exclusions are not invoked in this proof.
* [Pure edge and word memory](direction_memory.md) and [acyclic processing with one reset](direction_independent.md) likewise have different complete state or reset rules. The present conclusion follows from (6)-(11), rather than from their line-graph or single-reset packing theorems.

Targeted text searches for reset, containment, inclusion, set-memory and support-maximal terminology did not identify an earlier record of this exact full update rule. That search does not establish novelty. The explicit bipartite correspondence is sufficient to prevent treating this result as a new viable direction.

## Review and decision

Two independent contributors reviewed the final written note, including the complete adjacency, triangle exclusion, support-maximal mass argument, all viable induced-support quantifiers, the incomparable-projection four-cycle, both covering transfers in (11), the actual-degree expansion argument, the sharp transitive control and the prior-note comparison. Both identified the need to state nonemptiness explicitly in the arbitrary arc-deletion claim; that quantifier was corrected before final acceptance. The review distinguishes equality with the bipartite optimum from equality with four, and arbitrary arc deletion from the full induced rule. No mathematical execution was used for the review.

The remaining construction gap is a complete return mechanism whose shared destinations save mass after all outgoing demands and support reduction are retained. Here every smaller memory is dominated, for atomic incidence, by a maximal one whose reset demand remains unchanged. No update escaping that domination with a competitive exact cover has been supplied in this brief. No second mechanism, instance generation or mathematical execution is selected.

The mother-conjecture objective in [ENTRY.md](../ENTRY.md) remains unresolved. This record preserves an exact limitation of one construction source and credits its reduction to an existing obstruction; it supplies no improving graph.
