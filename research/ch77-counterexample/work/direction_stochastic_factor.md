# Stochastic factorization and its limit

This note records an exact covering reformulation, a return-preserving factor identity, and a rigidity obstruction. These statements do not supply a favorable construction. No graph generation or optimization was performed for this note.

## Covering cost

For a nonnegative row-stochastic matrix \(P\), define its column-max cost by

\[
C(P)=\sum_j\max_i P_{ij}.
\]

Let \(A\) be the adjacency matrix of a finite digraph without sinks, and let

\[
\tau(A)=\min\{\mathbf1^Tx:x\ge0,\ Ax\ge\mathbf1\}.
\]

**Proposition.** Among row-stochastic matrices supported on the arcs of \(A\),

\[
\min_{\substack{P\mathbf1=\mathbf1,\ P\ge0\\\operatorname{supp}P\subseteq\operatorname{supp}A}}C(P)=\tau(A).
\]

**Proof.** Given \(P\), put \(x_j=\max_iP_{ij}\). Every row of \(A\) then receives mass at least the corresponding row sum of \(P\), which equals \(1\). Thus \(x\) is a cover and \(\tau(A)\le C(P)\).

Conversely, given a cover \(x\), fill each row independently to total \(1\), using only its permitted columns and respecting capacities \(P_{ij}\le x_j\). This is possible because that row’s available capacities sum to at least \(1\). The resulting stochastic matrix satisfies \(C(P)\le\sum_jx_j\). Both feasible sets admit optima; alternatively, the two inequalities already identify their infima. Rational capacities permit rational row fillings. ∎

Consequently this cost is an exact reformulation of fractional covering, not a stronger bound. For a rational kernel whose support has girth \(g\), a certificate \(C(P)\le g-1\) would suffice for a full CH counterexample. Indeed, discard the zero column-max weights, clear denominators with \(m_j=D\max_iP_{ij}\), and replace vertex \(j\) by \(m_j\) independent copies. Complete bipartite arcs along the support give minimum outdegree at least \(D\), order \(D C(P)\), and girth at least \(g\). Primitive multiplicities and the actual minimum degree still need to be calculated for a concrete reported object.

## Factor shift

Let \(U\) be an \(n\times q\) nonnegative row-stochastic matrix and \(V\) a \(q\times n\) nonnegative row-stochastic matrix. Put

\[
P=UV,\qquad Q=VU.
\]

**Proposition.** Their support digraphs have precisely the same possible lengths of nonempty closed walks, and hence the same directed girth.

**Proof.** For every \(k\ge1\), cyclicity of the rectangular trace gives

\[
\operatorname{tr}((UV)^k)
=\operatorname{tr}\bigl(U(VU)^{k-1}V\bigr)
=\operatorname{tr}((VU)^k).
\]

For a nonnegative matrix, the trace of its \(k\)-th power is positive exactly when its support has a closed walk of length \(k\): each summand is a nonnegative product of entries along one such walk. The least possible length of a nonempty closed walk is the directed girth. ∎

The same row-stochastic assumptions yield

\[
C(UV)\le\min\{C(U),C(V)\},\qquad
C(VU)\le\min\{C(U),C(V)\}.
\]

For the first bound by \(C(V)\), every row of \(UV\) is a convex combination of rows of \(V\). For the bound by \(C(U)\), use

\[
\max_i(UV)_{ij}\le\sum_a\bigl(\max_iU_{ia}\bigr)V_{aj}
\]

and sum over \(j\). Interchanging the factors proves the second pair of bounds. These estimates do not compare \(C(UV)\) with \(C(VU)\), and do not establish a saving under factor shift.

## Latent-cycle obstruction

**Proposition.** If the common support girth of \(P\) and \(Q\) is \(g\), then \(q\ge g\). If \(q=g\), then

\[
C(P)=\tau(\operatorname{supp}P)=g.
\]

**Proof.** Every row of \(Q\) has positive sum, so its \(q\)-vertex support contains a directed cycle of length at most \(q\). This proves \(q\ge g\).

When \(q=g\), a shortest cycle uses all latent vertices. Any additional arc would close a shorter cycle along it. Thus the support is exactly a directed cycle, and stochasticity makes \(Q\) its permutation matrix. Index the latent vertices modulo \(g\) so that \(Q_{a,a+1}=1\).

Define

\[
B_a=\{j:V_{aj}>0\}.
\]

The equality \(Q_{ab}=\sum_jV_{aj}U_{jb}\) and nonnegativity imply that, for every \(j\in B_a\), the row \(U_j\) is concentrated at \(a+1\). Consequently the nonempty sets \(B_a\) are pairwise disjoint, and every visible row indexed by \(j\in B_a\) is

\[
P_j=V_{a+1}.
\]

Every row of \(P\), including a row indexed outside \(\bigcup_aB_a\), is a convex combination of the rows of \(V\). Every row of \(V\) also occurs as a row of \(P\), by choosing an index in the preceding nonempty block. Therefore their column maxima agree. Since the supports of the rows of \(V\) are disjoint,

\[
C(P)=C(V)=\sum_a\sum_jV_{aj}=g.
\]

For the covering lower bound, the visible rows just identified require mass at least \(1\) in each of the disjoint blocks \(B_a\). Hence \(\tau(\operatorname{supp}P)\ge g\). For the upper bound, choose one vertex in each \(B_a\) and give it weight \(1\). Every row of \(P\) contains the support of at least one row of \(V\), so these weights cover every visible row. This proves equality. ∎

Compression to exactly the girth therefore forces mass \(g\), above the counterexample target \(g-1\). The proposition does not assert this lower bound for larger latent orders. A useful factorization beyond this obstruction would still require an explicit pair and an independently verified improvement against the primitive matched control.
