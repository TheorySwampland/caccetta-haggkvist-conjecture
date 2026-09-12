# Feasible kernel extrapolation to a support boundary

## Status and scope

This paper result gives an exact rational move that can remove active short-cycle arcs while preserving every outgoing row demand and the shared-cap budget. It responds to the [adaptive diagnostic](direction_kernel_adaptive_result.md), whose scalar descent continued after its raw and threshold topologies stopped changing. Root selected this note after checking the derivation. No code, model, solver, or new graph computation was run for it. The archived endpoint is not selected for continuation.

The full finite mother-CH counterexample in [ENTRY](../ENTRY.md) remains the goal. The kernel–cover equivalence is already established in [stochastic factorization](direction_stochastic_factor.md). The contribution here is the boundary interface and its separation from nonnegative atom reweighting, not a globally new graph surgery or a new equivalence.

## Convex-hull obstruction

For fixed order \(n\) and rational budget \(W\), use the existing polytope

\[
\mathcal K_{n,W}=\left\{(P,x):
P_{ii}=0,\ P_{ij}\ge0,\ \sum_jP_{ij}=1,\quad
0\le x_j\le1,\ P_{ij}\le x_j,\ \sum_jx_j\le W
\right\}.
\]

An atom here means a rational feasible kernel/cap pair; no extreme-point assertion is needed. If \((P,x)=\sum_a\alpha_a(P^a,x^a)\), with positive coefficients summing to one, nonnegativity gives

\[
\operatorname{supp}P=\bigcup_a\operatorname{supp}P^a.
\]

Every active atom's directed cycle survives in the mixture. Hence every constituent has raw girth at least the mixture's raw girth. Some constituent also has cap mass at most \(\sum_jx_j\), because that mass is the coefficient-weighted average of the constituent masses. Thus a convex mixture cannot beat every constituent simultaneously in raw girth and retained cap mass. This is not a statement about threshold extraction or optimized replacement covers.

In particular, every nonempty convex mixture of the archived digon-containing oracle kernels still has a digon. Dropping coefficients, including ordinary away or pairwise coefficient drops, cannot overcome that obstruction while using only those atoms. An arc disappears under a coefficient drop only if every atom supporting it loses its entire coefficient.

## Exact boundary theorem

Suppose rational \(X,V,Z\in\mathcal K_{n,W}\) and \(0<\alpha<1\) satisfy

\[
X=\alpha V+(1-\alpha)Z,\qquad X\ne V.
\]

Consider the extrapolation \(Y(t)=X+t(X-V)\), for \(t\ge0\). The complete list of inequality slacks is

\[
\mathcal S=\{P_{ij},\ x_j,\ 1-x_j,\ x_j-P_{ij},\ W-\textstyle\sum_jx_j\},
\]

with the arc-indexed terms taken over \(i\ne j\) and the column terms over all \(j\). Define

\[
t_{\max}=\min_{s\in\mathcal S:\ s(V)>s(X)}
\frac{s(X)}{s(V)-s(X)}.
\tag{1}
\]

Then \(t_{\max}\) is positive, finite and rational, and \(Y(t)\) is feasible exactly for \(0\le t\le t_{\max}\). Moreover,

\[
t_{\max}\ge t_{\mathrm{atom}}:=\frac{\alpha}{1-\alpha},
\qquad Y(t_{\mathrm{atom}})=Z.
\tag{2}
\]

To prove this, the loopless diagonal and row-sum equalities hold along the entire line. Each affine slack satisfies

\[
s(Y(t))=s(X)-t\bigl(s(V)-s(X)\bigr).
\]

A nondecreasing slack adds no upper bound; each decreasing slack gives precisely its ratio in (1). If \(s(X)=0\), the positive decomposition forces \(s(V)=s(Z)=0\), so every ratio present is strictly positive. The ratio set is nonempty: otherwise the nonzero ray would remain in the bounded polytope for arbitrarily large \(t\). These observations prove (1), including exact maximality and rationality. Substituting (2) gives \(Z\), proving its feasibility and the stated lower bound. The excluded zero direction \(X=V\) should simply be skipped.

The move uses the actual kernel/cap inequalities to continue past the ordinary coefficient boundary when permitted. Its endpoint may therefore have a negative coefficient in the old atom representation while remaining a valid nonnegative kernel with a valid cap vector.

## Support and covering consequence

Write \(X=(P,x)\) and \(V=(R,v)\). The active decomposition implies \(P_{ij}=0\Rightarrow R_{ij}=0\). Consequently the extrapolation adds no raw arc. Every positive entry of \(P\) remains positive for \(0\le t<t_{\max}\): an earlier zero of a decreasing affine entry would make it negative before the alleged feasible endpoint. Actual raw topology can change only at the boundary.

Let \(A\) and \(A'\) be the raw adjacency matrices before and at that boundary. Then \(A'\le A\) entrywise, so \(\operatorname{tr}(A'^k)\le\operatorname{tr}(A^k)\) for every positive integer \(k\). If a removed arc belongs to a directed cycle of length at most \(L\), at least one coordinate of the complete short-walk vector \((\operatorname{tr}(A^2),\ldots,\operatorname{tr}(A^L))\) strictly decreases. Raw girth cannot decrease. A useful acceptance interface can require this strict graph change and retain the exact endpoint cover; weighted-return descent is a separate condition and need not hold.

All rows remain nonempty because their transition sums remain one. If \(x'\) denotes the endpoint caps, then

\[
\sum_{j\in N^+_{A'}(i)}x'_j
\ge\sum_jP'_{ij}=1,\qquad \sum_jx'_j\le W.
\]

Thus every output has a feasible rational outgoing cover without a new covering LP. It is not asserted optimal. If its mass is at most actual girth minus one, the existing positive-support expansion implication applies, subject to independent verification.

Pure deletion has a simultaneous cost limitation. For the full outgoing-cover optimum \(\tau(A)=\min\{\sum_jw_j:Aw\ge\mathbf1,w\ge0\}\), every cover of \(A'\) covers \(A\), so

\[
\tau(A')\ge\tau(A).
\]

Any gain must therefore come from sufficiently improved actual girth while keeping the increased or unchanged covering requirement feasible. Deletion alone cannot improve that optimal mass at fixed girth.

## Existing triangle control separates the boundaries

Reuse the directed triangle and its reverse from the [original mixture control](direction_kernel_global.md). On labels \(0,1,2\), let \(C\) have arcs \(0\to1\to2\to0\), and let \(R=C^\top\). Give every state caps \((1,1,1)\), with \(W=3\), and set

\[
U=\frac{3C+R}{4},\qquad
V=\frac{C+3R}{4},\qquad
X=\frac{U+V}{2}.
\]

Here the displayed symbols specify the kernels, with the same cap vector understood. Both atoms and their mixture have all six off-diagonal arcs and girth two. Moving away from \(V\) gives

\[
P(t)=\left(\frac12+\frac t4\right)C+
     \left(\frac12-\frac t4\right)R.
\]

The ordinary coefficient boundary is \(t=1\), reaching \(U\) and deleting nothing. The true feasible boundary is \(t=2\), reaching \(C\), removing three arcs shared by both atoms and raising raw girth to three at retained cap mass three. In the old representation, \(C=(3U-V)/2\), which lies outside their convex hull.

For \(a=1/2+t/4\) and \(b=1/2-t/4\), the three digons give \(\operatorname{tr}(P(t)^2)=6ab\); the two directed triangles give \(\operatorname{tr}(P(t)^3)=3(a^3+b^3)\). Therefore, on \(0\le t\le2\),

\[
\operatorname{tr}(P(t)^2)=\frac32-\frac{3t^2}{8},\qquad
\operatorname{tr}(P(t)^3)=\frac34+\frac{9t^2}{16},
\]

\[
4050\operatorname{tr}(P(t)^2)+243000\operatorname{tr}(P(t)^3)
=188325+\frac{540675}{4}t^2.
\]

The scalar objective rises to \(729000\) at the graph-improving endpoint. Requiring its strict descent would forbid this useful boundary move. The full-cover optimum also rises: the six-arc graph has optimum \(3/2\), by uniform half weights and the sum of its three row constraints, whereas the triangle's singleton rows force optimum three. This example proves the boundary distinction, not a competitive girth–cover gain or a counterexample. It is an analytical reuse of the existing control, not a newly generated graph.

## Limitation and relationship

A cap upper bound, shared-cap equality or budget bound may stop the ray before any arc disappears. Even an arc deletion need not hit every shortest cycle. Threshold graphs and weighted traces need not improve. Beyond (2), the old nonnegative atom decomposition generally fails; a later direction needs a valid new decomposition or direct feasibility checks. Merely retaining old atoms can give zero allowable step.

The [weighted SAT](sat_weighted.md) and [joint formulation](direction_joint.md) already select discrete supports. [Fractional search](fractional_search.md) already deletes arcs and saturates graphs before covering evaluation. The [row-return](direction_return_row.md), [balanced-exchange](direction_return_exchange.md) and [interaction](direction_return_interaction.md) methods already replace complete discrete rows. This note's narrower distinction is simultaneous rational movement of kernels and caps to an exactly certified boundary outside the old convex hull. It imposes no incoming or outgoing regularity, but its direction remains restricted and it introduces no missing support arcs.

No convergence theorem, globally new surgery, new extremal object or next run is claimed. Root and a separate reviewer checked the derivation before this note; the separate reviewer's full read of the written note also passed without a mathematical correction. The completed adaptive endpoint and all prior execution records remain unchanged.
