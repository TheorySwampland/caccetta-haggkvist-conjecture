# Rectangle representation and its scope

This note establishes completeness and return control for a rectangle representation of a fixed digraph. It does not assert that the representation improves the covering mass of the fixed [24-vertex template](direction_tiling_launch.candidate.json), nor that it produces a Caccetta–Häggkvist counterexample. No graph generation or optimization was performed for this note.

## Definition

Let \(A\) be a finite simple loopless digraph. For a digraph \(D\) without sinks, write

\[
\tau(D)=\min\left\{\sum_{v\in V(D)}x_v:x_v\ge0,\quad \sum_{w\in N_D^+(v)}x_w\ge1\text{ for every }v\in V(D)\right\}.
\]

A **rectangle** of \(A\) is a pair \(i=(S_i,T_i)\) of nonempty vertex sets such that \(S_i\times T_i\subseteq E(A)\). For a family \(\mathcal F\) of rectangles, define \(R_A(\mathcal F)\) by

\[
i\longrightarrow j\quad\Longleftrightarrow\quad T_i\cap S_j\ne\varnothing.
\]

Let \(\mathcal M(A)\) be the family of rectangles maximal under coordinatewise inclusion, and write \(R_{\max}(A)=R_A(\mathcal M(A))\).

The rectangle and intersection rule is the nonempty portion of the right adjoint \(\delta_R\) of the directed arc-graph construction, as defined by Foniok and Tardif in §3.2 of [Hedetniemi’s Conjecture and Adjoint Functors in Thin Categories](https://d-nb.info/1129145859/34), DOI 10.1007/s10485-017-9484-0. The covering statements below are proved directly here.

## Return lift

**Proposition.** Every directed closed walk of length \(k\) in \(R_A(\mathcal F)\) gives a directed closed walk of length \(k\) in \(A\). Consequently, every induced subgraph of the rectangle graph has directed girth at least \(g(A)\).

**Proof.** For a closed walk \(i_0,\ldots,i_{k-1},i_0\), choose

\[
v_a\in T_{i_a}\cap S_{i_{a+1}},
\]

with indices modulo \(k\). Then \(v_a\in S_{i_{a+1}}\) and \(v_{a+1}\in T_{i_{a+1}}\), so \(v_a\to v_{a+1}\) is an arc of \(A\). A nonempty closed walk contains a directed cycle of no greater length. This also excludes loops in the rectangle graph: a rectangle loop would put a vertex in \(S_i\cap T_i\), forcing a loop in \(A\). ∎

The proof concerns actual directed returns. No cycle condition has to be imposed separately when selecting an induced rectangle support.

## Maximal completion

**Proposition.** Every cover on an induced graph of arbitrary rectangles can be transferred, without increasing its mass, to an induced graph of maximal rectangles.

**Proof.** First discard zero-weight vertices. Enlarge each remaining rectangle \(i\) to a maximal rectangle \(f(i)\), so that both its source and target sets increase. If \(i\to j\), then

\[
T_i\cap S_j\subseteq T_{f(i)}\cap S_{f(j)},
\]

and hence \(f(i)\to f(j)\). Thus \(f\) is a digraph homomorphism. On its image, put

\[
x'_u=\sum_{i:f(i)=u}x_i.
\]

For any image vertex \(u=f(i)\), the outneighbors of \(u\) include the images of all outneighbors of \(i\). Therefore their total pushed weight is at least the original outgoing mass of \(i\), which is at least \(1\). The total mass is unchanged. The image graph is taken with all arcs inherited from \(R_{\max}(A)\); additional arcs only help the covering constraints. Rational weights remain rational. ∎

This is completeness for minimizing covering mass under the inherited lower bound \(g(A)\). Enlargement can introduce additional arcs and need not preserve a selected graph's larger actual girth. Thus it is not a completeness claim for all higher-girth counterexamples among arbitrary rectangle selections. It does not require an injective assignment of rectangles to template vertices or to original incidence rows.

If \(A\) has a directed cycle, then \(R_{\max}(A)\) has girth exactly \(g(A)\). To obtain the upper bound, take a shortest cycle in \(A\), represent its vertices by the column stars defined below, and enlarge those stars to maximal rectangles. Their images form a closed walk of length \(g(A)\). The return lift supplies the reverse inequality. A proper induced selection can have larger girth.

## Column-star completion

Assume every vertex of \(A\) has positive indegree and positive outdegree. For each \(v\), let

\[
c_v=(N_A^-(v),\{v\}).
\]

Let \(\mathcal C\) contain all these column stars and any additional rectangles.

**Proposition.** The full completed graph satisfies

\[
\tau(R_A(\mathcal C))=\tau(A),\qquad g(R_A(\mathcal C))=g(A).
\]

**Proof.** For the primal upper bound, take a cover \(x\) of \(A\) and place weight \(x_v\) on \(c_v\), with zero weight on other rectangles. The column-star outneighbors of rectangle \(i\) correspond exactly to

\[
\bigcup_{t\in T_i}N_A^+(t).
\]

Because \(T_i\) is nonempty, their total weight is at least \(1\).

For the dual lower bound, let \(y\ge0\) satisfy

\[
\sum_{v\in N_A^-(t)}y_v\le1\quad\text{for every }t\in V(A).
\]

Place dual row weight \(y_v\) on \(c_v\). The dual mass entering an arbitrary rectangle column \(i\) is \(\sum_{v\in S_i}y_v\). For any \(t\in T_i\), rectangle validity gives \(S_i\subseteq N_A^-(t)\), so this sum is at most \(1\). Applying primal-dual equality for the finite covering programs proves the claimed equality of optima.

Finally, the column stars induce a copy of \(A\), since \(c_u\to c_v\) precisely when \(u\to v\). Combine this with the return lift to obtain the girth equality. ∎

Positive indegree is needed for every displayed column star to be a permitted nonempty rectangle. The claim is not asserted unchanged for templates with sources. Column stars provide an exact full-graph control, while maximal rectangles alone suffice for mass optimization at the inherited girth lower bound by the preceding proposition.

## Inverse of the line graph

Let \(H\) be a finite simple loopless digraph without sources or sinks, and let \(L(H)\) be its directed line graph: vertices are the arcs of \(H\), and two vertices are adjacent precisely when the corresponding arcs can be traversed consecutively.

**Proposition.** There is a canonical isomorphism

\[
R_{\max}(L(H))\cong H.
\]

**Proof.** In any nonempty rectangle of \(L(H)\), the head of every left arc must equal the tail of every right arc. There is therefore one common vertex \(v\) of \(H\). The rectangle lies inside

\[
(E_H^-(v),E_H^+(v)),
\]

and these pairs are exactly the maximal rectangles. Moreover,

\[
E_H^+(u)\cap E_H^-(v)\ne\varnothing
\quad\Longleftrightarrow\quad u\to v\text{ in }H.
\]

This is the required isomorphism. ∎

In contrast, \(\tau(L(H))=|V(H)|\): the distinct covering constraints require mass at least \(1\) in each of the disjoint sets \(E_H^+(v)\). More strongly, any nonempty sink-free induced subgraph on an arc set \(F\subseteq E(H)\) has covering optimum equal to the number of vertices reached by arcs of \(F\), and this number is at least its directed girth. The same disjoint-block argument proves the equality.

Thus rectangle transformation can lower mass substantially even when every feasible induced support of the template has covering mass at least its girth. A universal theorem transferring the CH threshold from templates with that property to their rectangle selections would imply unrestricted weighted CH: apply it to \(L(H)\). Any usable exclusion for the fixed 24-vertex template must consequently use additional structure of that template.

## Diagnostic scope

For a fixed finite rectangle universe, the activation model

\[
0\le x_i\le z_i,\qquad
\sum_{j:i\to j}x_j\ge z_i,\qquad
z_i\in\{0,1\},\qquad
\sum_i z_i\ge1
\]

exactly represents nonempty induced supports admitting covers. An active vertex with zero weight can be discarded; the constraints force at least one positive coordinate. Conversely, any cover can be truncated coordinatewise at \(1\) without invalidating a demand of \(1\), and then encoded by activating its positive support. No artificial positive lower bound on active weights is necessary.

The fixed template’s saved result has \(n=24\), \(r=7\), girth \(4\), and exact covering optimum \(24/7\). Those facts come from the existing [acceptance record](direction_tiling_launch.acceptance.json), not a new verification in this note. They give a matched full-completion control. Lowering \(24/7\) alone would be a representation improvement; a counterexample requires comparison with the actual selected girth, and any benchmark comparison must use the degree of the primitive integer expansion. In particular, the same-degree critical reference at degree \(7\) and girth \(4\) has mass \(22/7\).

The construction justifies one bounded diagnostic on the frozen template. Representation completeness and the absence of a transferable general obstruction are not evidence that this particular diagnostic will improve the control or reach a counterexample.
