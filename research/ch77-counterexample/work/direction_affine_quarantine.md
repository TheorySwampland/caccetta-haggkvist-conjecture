# Affine short-period quarantine

## Status

This proposal gives an explicit finite graph rule and a global short-cycle certificate, but an additive bound excludes its entire near-reference ambient range. The proposal and its analytic rejection were developed together, before graph generation, an LP, a search, or a computational checker. The example below is part of that derivation, not the result of a separately preregistered experiment.

The exclusion applies to the specified rule that removes every ambient short-period point. It does not exclude larger prime fields outside the proved parameter range, arbitrary induced supports of affine transition graphs, or the full Caccetta–Häggkvist counterexample direction.

## Proposal

Fix a prime \(p\), an integer \(g\ge 3\), a multiplier \(a\in\mathbb F_p^\times\setminus\{1\}\), and a nonempty digit set \(S\subseteq\mathbb F_p\) of size \(r\). Thus \(1\le r\le p\). For each \(s\in S\), define the permutation

\[
T_s(x)=ax+s.
\]

Let \(B\) be the union of the fixed-point sets of every composition of between one and \(g-1\) of these maps, with repeated digits allowed:

\[
B=\bigcup_{k=1}^{g-1}\ \bigcup_{(s_1,\ldots,s_k)\in S^k}
\operatorname{Fix}(T_{s_k}\circ\cdots\circ T_{s_1}).
\]

Define the graph \(G\) by the exact rule

\[
V(G)=\mathbb F_p\setminus B,
\qquad
x\longrightarrow ax+s
\quad\Longleftrightarrow\quad
s\in S\text{ and }x,ax+s\notin B.
\]

This construction uses a common family of finite transition maps and a set containing all short-period points. Its proposed advantage was asymmetric sharing: many short returns might use the same removed points, while surviving vertices might retain most of their outgoing choices. The argument below measures the actual outgoing loss rather than estimating it solely by the number of removed points.

## Cycle certificate

Distinct digits give distinct heads from any fixed vertex, so the graph is simple. If \(T_s(x)=x\), then \(x\in B\), so there is no surviving loop.

Suppose there were a directed cycle of length \(k<g\), starting at a surviving vertex \(x\), and let \(s_1,\ldots,s_k\) be its edge digits. Following its arcs gives

\[
(T_{s_k}\circ\cdots\circ T_{s_1})(x)=x.
\]

The definition of \(B\) then puts \(x\) in \(B\), a contradiction. Thus every directed cycle has length at least \(g\). This argument does not assert that a cycle of length exactly \(g\) exists; the retained graph may be acyclic or empty.

## Outgoing cost

Write \(b=|B|\) and \(N=p-b\). If \(N=0\), there is no nonempty graph to expand into a counterexample. Otherwise define

\[
\lambda=\max_{x\notin B}|(ax+S)\cap B|.
\]

For every surviving \(x\), the outgoing degree is exactly

\[
d_G^+(x)=r-|(ax+S)\cap B|.
\]

Consequently the minimum outgoing degree is

\[
d=r-\lambda.
\]

The construction has positive minimum outgoing degree precisely when \(\lambda\le r-1\). The crude estimate \(d\ge r-b\) is generally inadequate: already the one-step fixed points \(-s/(a-1)\), for \(s\in S\), are distinct, so \(b\ge r\).

For \(d>0\), assigning weight \(1/d\) to each surviving vertex is an ordinary outgoing cover: every outgoing row receives weight at least one. Its exact total mass is

\[
M=\frac{p-b}{r-\lambda}.
\]

Thus the ordinary covering optimum satisfies \(\tau(G)\le M\); equality is not asserted. This is the least mass among constant vertex weights, because at least one outgoing row has exactly \(d\) heads.

This uniform witness has mass at most \(g-1\) exactly when

\[
p-b\le(g-1)(r-\lambda).
\tag{1}
\]

Together with the cycle certificate, positive \(d\) and (1) would already make \(G\) a counterexample, because \(\lceil N/d\rceil\le g-1\). Equation (1) is an exact criterion for this uniform witness; it is not a necessary condition for an arbitrary nonuniform cover to achieve that mass.

The causal construction hypothesis was that removing many shared short-period points could keep \(\lambda\) small enough for (1). At ambient order \(p=(g-1)r+1\), (1) becomes

\[
(g-1)\lambda\le b-1.
\tag{2}
\]

The obstruction below defeats this hypothesis throughout that ambient range, regardless of how favorable these intersections might initially appear.

## Matched reference

For any positive integer degree \(t\), let

\[
n_0=(g-1)t+1.
\]

On \(\mathbb Z/n_0\mathbb Z\), put an arc from \(x\) to each of \(x+1,\ldots,x+t\). The graph has both incoming and outgoing degree \(t\). A directed closed walk of length at most \(g-1\) would have a positive integer step sum at most \((g-1)t=n_0-1\), which cannot be divisible by \(n_0\). Conversely, \(g-1\) steps of size \(t\), followed by one step of size one, have total \(n_0\); their proper partial sums lie strictly between zero and \(n_0\). They therefore give a directed cycle of length \(g\).

The uniform ordinary cover has mass \(n_0/t\). Summing all outgoing-cover inequalities shows that every ordinary cover \(w\) satisfies \(t\sum_v w_v\ge n_0\), because every column occurs in exactly \(t\) outgoing rows. Thus its optimum is exactly

\[
\tau=\frac{n_0}{t}=(g-1)+\frac1t.
\]

For the retained affine graph, the matched degree is \(t=d=r-\lambda\), not the original number \(r\) of transition maps. At ambient order \((g-1)r+1\), inequality (2) is precisely what would put the retained graph at least one vertex below that degree-matched reference.

## Sumset lemma

The needed form of the Cauchy–Davenport inequality is proved here to make the additive obstruction self-contained.

**Lemma.** For nonempty subsets \(A,C\subseteq\mathbb F_p\),

\[
|A+C|\ge\min\{p,|A|+|C|-1\}.
\]

**Proof.** Write \(u=|A|\) and \(v=|C|\). For any nonempty finite set \(E\subseteq\mathbb F_p\), define

\[
\Delta_E(e)=\prod_{e'\in E\setminus\{e\}}(e-e').
\]

All these factors are nonzero; the empty product is one. Univariate Lagrange interpolation, followed by taking the leading coefficient, gives

\[
\sum_{e\in E}\frac{e^j}{\Delta_E(e)}
=
\begin{cases}
0,&0\le j<|E|-1,\\
1,&j=|E|-1.
\end{cases}
\]

It follows, by applying this identity to each monomial, that every polynomial \(P(X,Y)\) of total degree at most \(u+v-2\) satisfies the coefficient identity

\[
[X^{u-1}Y^{v-1}]P
=\sum_{x\in A}\sum_{y\in C}
\frac{P(x,y)}{\Delta_A(x)\Delta_C(y)}.
\tag{3}
\]

Indeed, a monomial whose \(X\)-degree is below \(u-1\), or whose \(Y\)-degree is below \(v-1\), contributes zero to the right side. Under the total-degree bound, the only monomial having neither deficiency is \(X^{u-1}Y^{v-1}\), which contributes one.

First suppose \(u+v-1\le p\), and put \(D=u+v-2\le p-1\). If \(|A+C|\le D\), extend \(A+C\) to a set \(E\subseteq\mathbb F_p\) of size \(D\), and form

\[
P(X,Y)=\prod_{e\in E}(X+Y-e).
\]

This polynomial vanishes on \(A\times C\), so (3) says that its coefficient of \(X^{u-1}Y^{v-1}\) is zero. On the other hand, that coefficient is

\[
\binom{D}{u-1},
\]

which is nonzero in \(\mathbb F_p\): every factorial involved has argument at most \(D<p\). This contradiction gives \(|A+C|\ge u+v-1\). In the case \(D=0\), the assumed bound would already contradict nonemptiness of \(A+C\), so that case also holds.

If \(u+v-1>p\), choose \(C'\subseteq C\) with \(|C'|=p+1-u\). This is possible because \(1\le p+1-u\le v\). The proved case applies to \(A,C'\), for which \(u+|C'|-1=p\), and yields \(|A+C'|\ge p\). Hence \(A+C=\mathbb F_p\). This proves the saturated case and the lemma. \(\square\)

## Analytic obstruction

Let \(m\) be the multiplicative order of \(a\). There are two cases.

If \(m<g\), then for every \(s\in S\),

\[
T_s^m(x)=a^m x+s(1+a+\cdots+a^{m-1})=x.
\]

Here the geometric sum vanishes because \(a^m=1\) and \(a-1\ne0\). Thus every point is fixed by an allowed composition of length less than \(g\), and \(B=\mathbb F_p\). This conclusion holds for every prime-field size in this multiplier-order case. It uses \(a\ne1\); a translation multiplier \(a=1\) has different period logic and is outside this proposal.

Now suppose \(m\ge g\). For \(1\le k<g\), every \(k\)-fold composition has the form

\[
T_{s_k}\circ\cdots\circ T_{s_1}(x)
=a^k x+a^{k-1}s_1+\cdots+as_{k-1}+s_k.
\]

Its translation term ranges over the sumset

\[
A_k=S+aS+\cdots+a^{k-1}S.
\]

Since \(a^k-1\ne0\), the union of its possible fixed points is exactly \(-(a^k-1)^{-1}A_k\). Each summand \(a^jS\) has size \(r\), so iterating the lemma gives

\[
|A_k|\ge\min\{p,k(r-1)+1\}.
\]

Taking \(k=g-1\) and using inclusion in \(B\) proves

\[
b\ge\min\{p,(g-1)(r-1)+1\}.
\tag{4}
\]

**Near-reference exclusion.** Under the proposal's assumptions, if

\[
p\le(g-1)r+1,
\]

then the retained graph is either empty or has at most \(g-1\) vertices and is acyclic.

To see this, the case \(m<g\) is already empty. In the other case, if the minimum in (4) is \(p\), the graph is again empty. Otherwise

\[
N=p-b\le p-\bigl((g-1)(r-1)+1\bigr)\le g-1.
\]

The cycle certificate excludes a directed cycle of length below \(g\), while every cycle in a graph with \(N\le g-1\) vertices would have such a length. Thus the graph is acyclic. Every nonempty finite acyclic digraph has a sink: starting from any vertex and repeatedly taking an outgoing arc would otherwise eventually repeat a vertex and give a cycle. Consequently \(d=0\), equivalently \(\lambda=r\), whenever the retained graph is nonempty in this parameter range. The positivity prerequisite for the uniform witness therefore fails.

The same conclusion excludes every nonempty induced positive support of this retained graph. Such a support remains acyclic and has a sink within the support. Its outgoing-cover row at that sink has mass zero, so it cannot satisfy a lower bound of one. An empty support gives no nonempty expanded graph and hence no Caccetta–Häggkvist counterexample.

## Fixed example

The example considered in this proposal is

\[
(g,p,r,a,S)=(12,89,8,2,\{0,1,\ldots,7\}).
\]

Its ambient order is the reference value \(89=11\cdot8+1\). Fourfold compositions already remove every point. Their translation terms are

\[
8s_1+4s_2+2s_3+s_4,
\qquad s_i\in\{0,\ldots,7\}.
\]

As an integer sumset, this is the full interval \([0,105]\). For completeness, if \(I_k=S+2S+\cdots+2^{k-1}S\) is formed over the integers, then

\[
I_k=\{0,1,\ldots,7(2^k-1)\}.
\]

The assertion holds at \(k=1\). If it holds at \(k-1\), then \(I_k=S+2I_{k-1}\) is the union of the intervals \([2t,2t+7]\) over consecutive integers \(t\in I_{k-1}\). These intervals overlap and fill exactly the claimed interval, proving the assertion by induction.

Since \([0,105]\) contains a representative of every residue modulo \(89\), the fourfold translation set is all of \(\mathbb F_{89}\). The multiplier of a fourfold composition is \(16\), and \(16-1=15\ne0\pmod{89}\). In fact \(15^{-1}=6\pmod{89}\). Thus the fixed points \(-6t\), as the translation \(t\) varies, fill the whole field. Because \(4<12\), every point belongs to \(B\), and the retained graph is empty.

There is also a multiplier-order explanation for the same example: \(2^{11}=2048=23\cdot89+1\), while \(2\ne1\pmod{89}\). As \(11\) is prime, the multiplicative order of \(2\) modulo \(89\) is exactly \(11<12\). The fourfold calculation gives the earlier short-period coverage; both calculations concern this same example, without a replacement instance or a parameter sweep.

## Scope and disposition

The analytic result closes this affine quarantine proposal in the near-reference ambient range \(p\le(g-1)r+1\), and closes every ambient size when the multiplier order is below \(g\). It also excludes nonempty positive-support cover expansions of the retained graph in those cases.

For \(p>(g-1)r+1\) and multiplier order at least \(g\), equation (4) alone does not force fewer than \(g\) surviving vertices. Nor does it determine the actual loss \(\lambda\) or exclude a nonuniform outgoing cover. Those larger-field cases are not excluded here. No enlargement of the field, replacement digit set, selective deletion rule, graph search, or LP is proposed as an automatic continuation of this failed example.

All arguments and the reference comparison above are proved directly. The proposal and analytic rejection preceded the finite proof control below.

## Finite proof control

The [companion program](direction_affine_quarantine.py) checks only the same fixed example. It forms the integer translation sumsets through length four and separately composes all 4096 four-letter words. For each word it computes a fixed point using \((1-16)^{-1}=83\pmod{89}\), then checks that point by applying the four maps literally. The [record](direction_affine_quarantine.json) retains one such word for each field element, as well as all fixed-point multiplicities and the order-eleven identity. No graph, adjacency list, LP, parameter sweep or candidate search is generated.

This control corroborates the fixed calculation; the arbitrary-parameter exclusion follows from the proof above. The empty retained graph is not treated as a counterexample, and no ordinary-cover value is claimed for it. Generation reserves the record before computation. Certificate-only replay from this research unit is:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_affine_quarantine.py --check
```
