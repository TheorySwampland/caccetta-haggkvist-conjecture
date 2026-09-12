# Elementary adjacency shear

This analytic proposal gives an exact operation that transfers outgoing degree while preserving every directed closed-walk count. Its full-graph comparison is unfavorable: deleting one vertex from the parent already gives at least the child's minimum outdegree and no smaller girth, with covering optimum no larger. The same conclusion holds for child-induced graphs retaining both distinguished vertices. It does not cover every induced child graph.

The proposal and its comparison were checked independently by the lead and an additional analytical reviewer. No graph generation, numerical computation, enumeration, optimization or search was performed. No parent or finite diagnostic is selected. The complete counterexample objective in [ENTRY.md](../ENTRY.md) remains unresolved.

## Construction

Let \(D\) be a finite simple loopless digraph without sinks, with adjacency matrix \(A\), where rows index sources. Choose distinct vertices \(u,v\) satisfying

\[
N_D^-(u)\subseteq N_D^-(v),
\qquad
N_D^+(u)\cap N_D^+(v)=\varnothing.
\]

Write \(E=E_{uv}\) for the matrix whose only nonzero entry is \(E_{uv}=1\), and put \(T=I+E\). Since \(E^2=0\), its inverse is \(T^{-1}=I-E\). Predecessor containment and looplessness imply \(A_{vu}=0\): an arc \(v\to u\) would also require the loop \(v\to v\). Consequently \(EAE=0\), and

\[
A'=TAT^{-1}=A+EA-AE.
\]

The operation has the following explicit adjacency rule.

* Replace the outgoing row of \(u\) by \(N_D^+(u)\cup N_D^+(v)\).
* For every \(p\in N_D^-(u)\), delete the arc \(p\to v\).
* Retain every other arc.

The two original outgoing rows are disjoint, so the additions remain binary. Every deleted arc exists by predecessor containment. The addition and subtraction do not interfere at \((u,v)\), since \(A_{uu}=A_{vv}=0\). No loop appears because \(A_{vu}=0\). Every row losing an arc retains its arc to \(u\); the enlarged row of \(u\) and the unchanged row of \(v\) remain nonempty. Thus \(A'\) defines another simple loopless digraph \(D'\) without sinks.

## Return and degree

Similarity gives, for every integer \(k\ge1\),

\[
\operatorname{tr}((A')^k)=\operatorname{tr}(A^k).
\]

For a nonnegative adjacency matrix, this trace counts directed closed walks of length \(k\). The least positive length with a nonzero trace is the directed girth, since every nonempty closed walk contains a directed simple cycle. Hence

\[
g(D')=g(D).
\]

The outgoing degree changes are exact:

\[
d_{D'}^+(u)=d_D^+(u)+d_D^+(v),
\qquad
d_{D'}^+(p)=d_D^+(p)-A_{pu}\quad(p\ne u).
\]

The apparent mechanism is to enlarge a deficient row while charging one outgoing arc to each of its predecessors. The induced comparison below accounts for that charge without retaining the enlarged vertex.

## Induced control

Put \(H=D-u\). For every remaining vertex \(p\),

\[
d_H^+(p)=d_D^+(p)-A_{pu}=d_{D'}^+(p).
\]

Therefore \(H\) has no sinks and

\[
|V(H)|=|V(D')|-1,
\qquad
\delta^+(H)\ge\delta^+(D'),
\qquad
g(H)\ge g(D)=g(D').
\]

In particular, if the child were a CH counterexample, the parent's induced graph \(H\) would already be a smaller counterexample. The outgoing-degree improvement over the full parent supplies no improvement over this control.

The analogous covering comparison holds without uniform weights. For any digraph \(F\), write

\[
\tau(F)=\min\left\{\sum_j x_j:x\ge0,\ A_Fx\ge\mathbf1\right\}.
\]

Let \(x\) cover every row of \(D'\). Define weights on \(H\) by

\[
y_v=x_u+x_v,
\qquad
y_j=x_j\quad(j\ne u,v).
\]

For each \(p\ne u\), direct comparison of the two row sums gives

\[
(A_Hy)_p-(A'x)_p
=(A_{pv}-A_{pu})x_u+A_{pu}x_v
\ge0.
\]

The inequality follows from predecessor containment and nonnegative weights. Thus \(y\) is feasible and has exactly the same total mass as \(x\), proving

\[
\tau(H)\le\tau(D').
\]

A saving relative only to the full parent's covering optimum would therefore miss this explicitly available induced control.

## Support scope

Let \(W\subseteq V(D)\) contain both \(u\) and \(v\). Restricting the matrices to \(W\) gives

\[
A'[W]=T_WA[W]T_W^{-1},
\qquad
T_W=I_W+E_{uv}.
\]

This follows directly from the displayed row and column operations; they use only the two distinguished indices, which remain in \(W\). Hence \(D'[W]\) and \(D[W]\) have identical closed-walk counts and actual girth. The induced graph \(H_W=D[W\setminus\{u\}]\) therefore satisfies

\[
g(H_W)\ge g(D'[W]).
\]

The degree identity and the same cover transfer also restrict to these graphs. Whenever \(D'[W]\) admits a cover, so does \(H_W\), with

\[
\delta^+(H_W)\ge\delta^+(D'[W]),
\qquad
\tau(H_W)\le\tau(D'[W]).
\]

This argument requires that both distinguished vertices remain available. If \(W\) omits both, its adjacency is unchanged. If \(W\) omits \(u\) but retains \(v\), the child is obtained by deleting some arcs from \(D[W]\); that deletion can increase actual girth, so the parent-induced girth need not match. If \(W\) retains \(u\) but omits \(v\), its row at \(u\) still receives destinations copied from the omitted donor. The preceding induced-control proof does not settle that branch, and no specific gain or qualifying parent has been established for it.

The full-graph mechanism is closed before computation by the proved comparison. The remaining support cases are limits of this argument, not selected continuations or an exclusion of the mother conjecture.
