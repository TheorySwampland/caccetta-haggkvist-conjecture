# An amalgamation calibration with an induced-cover gain

A single amalgamation takes the fully specified eight-vertex graph below to the familiar seven-vertex circulant with steps one and two. It preserves every positive-length closed-walk count and improves the best induced covering gap from one to one half. This distinguishes preservation of return counts from invariance of the covering envelope. It supplies no new extremal benchmark or counterexample: the construction is the inverse of a split of an already known critical graph, and does not justify a new search.

## Existing scope

The [rectangle theory](direction_rectangle_theory.md) already proves the line-graph inverse and the stronger fact that every viable induced line-graph support has covering mass at least its actual girth. Those results already prevent an exclusion based solely on that parent property; neither is new here. The [cut-fusion note](direction_cut_fusion.md) gives the general girth and degree formula for identifying an independent block. The special incidence condition below strengthens its return guarantee to equality of all closed-walk counts.

The [shear comparison](direction_shear.md) remains valid for the full shear child and for supports retaining both distinguished vertices. The present amalgamation is its branch that retains the enlarged vertex and omits its donor when their original incoming sets coincide. The new calibration concerns that branch and explicitly compares every viable induced parent graph. It does not invalidate the full-child comparison or settle the uninstantiated [reflection gain criterion](direction_switch_gain.md).

## A regular-parent limitation

If a nonnegative adjacency matrix \(A\) has constant outgoing degree \(r\), then its spectral radius is \(r\). Any nonnegative adjacency matrix \(H\) with the same spectrum satisfies

\[
\delta^+(H)\le\rho(H)=r.
\]

Indeed, a nonzero nonnegative left Perron vector \(y\) gives \(\rho(H)y^{\mathsf T}\mathbf1=y^{\mathsf T}H\mathbf1\ge\delta^+(H)y^{\mathsf T}\mathbf1\). Thus a same-order cospectral operation cannot increase the minimum outdegree of a regular parent. For the block reflection, the stronger identity \(S\mathbf1=\mathbf1\) directly keeps every row degree equal to \(r\).

This limitation does not make covering mass a spectral invariant. It also does not exclude a weighted gain followed by clone expansion, whose spectrum need not equal the parent's, or a reduction of order by amalgamation.

## Exact amalgamation

Let \(D\) be a finite simple loopless digraph without sinks, with two vertices \(u,v\) satisfying

\[
N_D^-(u)=N_D^-(v),\qquad N_D^+(u)\cap N_D^+(v)=\varnothing.
\]

Equal incoming sets and looplessness imply that neither arc between \(u,v\) exists. Identify the pair to \(w\), take the union of its outgoing rows, and identify both destinations in every other row. Denote the resulting simple loopless graph by \(C\), and its vertex map by \(\pi\).

Let \(A\) be the parent adjacency, let \(R_{a,p}=1\) exactly when \(a=\pi(p)\), with other entries zero, and define the rectangular matrix \(B\) by

\[
B_{p,w}=A_{p,u}=A_{p,v},\qquad B_{p,j}=A_{p,j}\quad(j\ne w).
\]

Then

\[
A=BR,\qquad A_C=RB.
\]

The second identity uses disjointness of the two outgoing rows, so their sum is their binary union. For every integer \(k\ge1\), cyclicity of the rectangular trace gives

\[
\operatorname{tr}(A^k)
=\operatorname{tr}\bigl(B(RB)^{k-1}R\bigr)
=\operatorname{tr}((RB)^k).
\]

Consequently \(D\) and \(C\) have the same number of closed walks of every positive length, and the same directed girth. Their orders differ by one; this is not a same-size similarity claim.

## Complete calibration

The child \(C\) has vertex set \(\mathbb Z_7\) and exactly the arcs

\[
i\longrightarrow i+1,\ i+2\pmod7.
\]

The parent replaces \(0\) by \(u,v\), partitions its two outgoing arcs, and duplicates its incoming arcs. Its complete adjacency is:

| Vertex | Outneighbor set |
| --- | --- |
| \(u\) | \(\{1\}\) |
| \(v\) | \(\{2\}\) |
| \(1\) | \(\{2,3\}\) |
| \(2\) | \(\{3,4\}\) |
| \(3\) | \(\{4,5\}\) |
| \(4\) | \(\{5,6\}\) |
| \(5\) | \(\{6,u,v\}\) |
| \(6\) | \(\{u,v,1\}\) |

Here the common incoming set is \(\{5,6\}\), and the outgoing rows of \(u,v\) are disjoint singletons. The preceding factorization applies literally.

Both graphs have girth four. A closed walk of at most three steps in \(C\) advances by an integer between one and six, so cannot return modulo seven. The cycle \(0\to1\to3\to5\to0\) has length four; its parent counterpart is \(u\to1\to3\to5\to u\).

For a sinkless graph \(F\), write

\[
\tau(F)=\min\{\mathbf1^{\mathsf T}x:x\ge0,\ A_Fx\ge\mathbf1\}.
\]

The child is both inregular and outregular of degree two. Uniform primal and dual weights \(1/2\) certify \(\tau(C)=7/2\). The parent has \(\tau(D)=4\): unit primal weights on \(1,2,4,6\) cover every row, while unit dual weights on rows \(u,v,2,4\) are feasible because their four outgoing sets are pairwise disjoint.

## Every induced support

For either graph define its induced covering gap by

\[
\Gamma(D)=\min_{\substack{\varnothing\ne W\subseteq V(D)\\D[W]\text{ has no sinks}}}
\bigl(\tau(D[W])-g(D[W])+1\bigr).
\]

The full comparison is

\[
\Gamma(D)=1,\qquad \Gamma(C)=\frac12.
\]

To prove the parent assertion, fix any nonempty sinkless induced graph \(F=D[W]\). Set absent weights to zero and aggregate whichever copies are present as \(z_0=x_u+x_v\). If neither is present, set \(z_0=0\). This is an exact projection of its covering problem: when at least one copy is present, any aggregate weight can be assigned entirely to one present copy, because their incoming columns coincide. The objective is unchanged.

Every included row now demands either a singleton weight or the sum at the ends of an edge of the path

\[
2-3-4-5-6-0-1.
\]

The rows \(u,v\), when present, demand \(z_1\ge1,z_2\ge1\), respectively. The other rows use the six displayed path edges. Absent coordinates can reduce edge demands to singletons; sinklessness excludes an empty demand. Thus the remaining pair constraints form a forest, with possible additional forced singleton weights.

For completeness, such a covering problem has an integral optimum. Truncate every feasible weight to at most one, and bipartition its forest into \(L,R\). For \(0<t<1\), select the vertices in \(L\) whose weights are at least \(t\), and those in \(R\) whose weights exceed \(1-t\). Every edge is covered: if its left endpoint is not selected, its right weight is greater than \(1-t\). Every forced singleton of weight one is selected. The expected number selected, for uniform \(t\), equals the total fractional weight, so some choice gives an integral cover of no greater mass. Lifting the aggregated coordinate to one present copy therefore gives an integral optimum for \(F\).

If an integral cover has mass \(m\), its positive support contains at most \(m\) vertices. Every vertex in that support has an outneighbor in the support, since its original row was covered. The support consequently contains a directed cycle of length at most \(m\). Therefore

\[
g(F)\le\tau(F).
\]

This proves \(\Gamma(D)\ge1\); the full parent, with \(g=\tau=4\), attains equality.

For a proper induced child graph, each surviving row likewise gives a singleton or a pair constraint from the cycle on the seven weight coordinates. At least one original row is absent, so at least one edge of this constraint cycle is absent. Its pair constraints therefore form a forest. The same rounding and support arguments prove \(\tau(F)\ge g(F)\) for every proper viable induced child. The full child has \(\tau(C)-g(C)+1=1/2\), proving the second equality.

## Consequence and verification scope

The gain survives every viable induced parent comparison, including supports with a larger actual girth. Preservation of all return counts alone therefore does not prevent an improvement of this covering envelope. The example does not show that a general reflection achieves such a gain, and its derivation from a prescribed child does not supply a new construction principle for the mother conjecture.

The child has order seven, exact outgoing degree two, and girth four: \(7=2(4-1)+1\) and \(\lceil7/2\rceil=4\). It is the familiar critical graph one vertex above the degree-two counterexample threshold. Its envelope improvement is a calibration, not a benchmark improvement or evidence supporting another target search.

The complete adjacency, trace factorization, exact cover certificates and both induced-envelope arguments received independent analytic review before this note was written. No graph-generation, search, solver, optimizer or verification program was executed for this note. The Caccetta–Häggkvist counterexample objective remains unresolved.

A subsequent [separately frozen verification](direction_state_calibration_result.md) checks the literal factorization and all induced masks. Its result supplements the analytic proof and does not change this control's known-child scope.
