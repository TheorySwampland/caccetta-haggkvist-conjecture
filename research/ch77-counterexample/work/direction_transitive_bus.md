# Two independent return banks around a transitive tournament

2026-09-12. The natural shared return network with two independent external banks cannot lower the ordinary outgoing-cover optimum below four. This answers one concrete construction question raised by the [necessary transitive-pattern interface](direction_transitive.md) and the [current direction](direction.md). The statement concerns a specified complete adjacency class, not all return networks around \(T_5\). No novelty claim, numerical search, optimizer call, or selected neighboring relaxation accompanies it.

## Complete class and conclusion

Let \(D\) be a finite digraph whose vertex set is partitioned into \(T,U,V\). Let \(T=(t_1,\ldots,t_m)\) be a nonempty transitive tournament, with \(t_i\to t_j\) exactly when \(i<j\), and let \(U,V\) be independent sets. Besides the tournament arcs, allow arbitrary subsets of arcs of the forms

\[
T\longrightarrow U,\qquad U\longrightarrow V,\qquad V\longrightarrow T.
\]

These are the only permitted arcs. Assume every outgoing row is nonempty and the graph is directed-triangle-free. Then

\[
g(D)=4,\qquad
\tau(D):=\min\{\mathbf1^Tx:A_Dx\ge\mathbf1,\ x\ge0\}\ge4.
\tag{1}
\]

In particular, (1) applies when \(T=T_5\). The external incidence and return subsets need not be nested or complete. There is no maximal-complement assumption, fixed interface size, degree regularity, or restriction on the number of weight values.

## Actual girth

The last tournament vertex \(t_m\) has an outneighbor \(u\in U\). That vertex has an outneighbor \(v\in V\), and \(v\) has a return neighbor \(t_j\in T\). Triangle-freeness forces \(j\ne m\), hence \(j<m\). Therefore

\[
t_m\to u\to v\to t_j\to t_m
\]

is a four-cycle. The class has no loops or opposing arcs, and directed triangles are excluded by hypothesis, so its actual girth is exactly four. This also shows that the hypotheses force \(m\ge2\) and both external banks to be nonempty.

## Covering lower bound

Take any feasible nonnegative cover \(x\), and write

\[
a=x(T),\qquad b=x(U),\qquad c=x(V).
\]

The last tournament row gives \(b\ge1\). Every \(U\)-row is covered inside \(V\), so \(c>0\).

Fix \(v\in V\), and let \(O(v)=N^+(v)\subseteq T\). Its row requires \(x(O(v))\ge1\). Choose the largest index \(j\) in \(O(v)\). The tournament vertices after \(t_j\) consequently have total weight at most \(a-1\). The row of \(t_j\) therefore requires at least \(2-a\) weight in its outgoing \(U\)-neighbors:

\[
x(N^+(t_j)\cap U)\ge2-a.
\]

No such neighbor can point to \(v\), because \(t_j\to u\to v\to t_j\) would be a triangle. Thus

\[
x(N^-(v)\cap U)\le b-(2-a)=a+b-2.
\tag{2}
\]

The inequality remains valid if \(2-a\) is negative; no case distinction is needed.

Multiply each \(U\)-row covering inequality by its own vertex weight and sum. Reordering the finite sums and using (2) gives

\[
b
\le\sum_{u\in U}x_u\sum_{v\in N^+(u)}x_v
=\sum_{v\in V}x_v\,x(N^-(v)\cap U)
\le c(a+b-2).
\]

Since \(b\ge1\) and \(c>0\),

\[
\mathbf1^Tx=a+b+c
\ge2+\frac bc+c
\ge2+\frac1c+c
\ge4.
\]

This proves (1) for every feasible cover, without row tightness or positivity assumptions.

## Sharp positive seven-vertex control

Take \(T=T_5\), \(U=\{u\}\), \(V=\{v\}\), and add precisely

\[
t_i\to u\quad(2\le i\le5),\qquad u\to v,\qquad v\to t_1.
\]

Together with all ten forward tournament arcs, these define the complete graph. It is triangle-free: the only possible triangle crossing all three parts would require the absent arc \(t_1\to u\). Its displayed return four-cycle proves actual girth four.

The strictly positive primal vector

\[
x_{t_1}=x_u=x_v=1,\qquad
x_{t_2}=x_{t_3}=x_{t_4}=x_{t_5}=\frac14
\]

has mass four and covers every row. For a matching dual certificate, put unit weight on rows \(t_1,t_5,u,v\) and zero on the other rows. Their outgoing neighborhoods are respectively

\[
\{t_2,t_3,t_4,t_5\},\qquad \{u\},\qquad\{v\},\qquad\{t_1\},
\]

which partition the vertex set. Every dual column load is exactly one, proving \(\tau=4\). This is a sharp control within the specified class, not a CH counterexample or benchmark improvement.

## Induced-support scope and review

Consider any nonempty induced subgraph whose outgoing rows remain nonempty. It must meet all three parts: a retained \(U\)-vertex forces a retained \(V\)-vertex, which forces a retained tournament vertex; the last retained tournament vertex forces a retained \(U\)-vertex. Its tournament part is again transitive, its two banks remain independent, and its permitted arc directions are unchanged. Hence the entire proof applies again: its actual girth is four and every feasible cover has mass at least four. In particular, selecting a positive optimal support and reoptimizing cannot bypass this bound.

The [weighted forbidden-pattern condition](direction_pattern_weighted.md) remains a separate necessary condition at the counterexample threshold. Merely retaining \(T_5\) or a forbidden-pattern witness does not override the cost inequality proved here.

Two contributors independently checked the degree-free mass argument, the negative-\(2-a\) case, the explicit primal/dual control, the four-cycle witness, and the induced-support scope. No graph enumeration or computational optimization was used. The conclusion closes this natural two-bank sharing mechanism; it does not select an alteration of its hypotheses for further work.
