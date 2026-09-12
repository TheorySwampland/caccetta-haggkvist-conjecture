# Optimal support from an exact tiling

An exact translational tiling gives a constrained family of proper optimal supports in finite abelian Cayley digraphs. Its induced transitions are permutations, but they need not commute, even when both tiling factors have no nonzero translation period. The explicit family below has an 18-point support in a group of order 162. Every degree-six graph obtained from that support by the stated rule contains a directed cycle of length at most three.

The construction, transition identities, and exclusion were derived analytically before computation. This note records no executed trial, newly generated complete graph data, or verifier run. It does not exclude other tiling families or unrestricted CH graphs. The [Cayley-support note](direction_cayley_support.md) explains why arbitrary induced support alone supplies no restriction and distinguishes an optimal ambient cover from a cover whose constraints are imposed only on its support.

## Tiling theorem

Let \(G\) be a finite abelian group, written additively. An exact factorization

\[
G=P\oplus K
\tag{1}
\]

means that every element has a unique representation \(p+k\), with \(p\in P\) and \(k\in K\). Both factors are nonempty. Neither factor is assumed to be a subgroup. Write \(\pi_P(p+k)=p\). Exactness implies

\[
|P||K|=|G|,
\qquad
(P-P)\cap(K-K)=\{0\}.
\tag{2}
\]

Conversely, the two conditions in (2) imply (1): equality of two representations would give a nonzero common difference, and cardinality then gives every element of \(G\).

Choose labels \(t_1,\ldots,t_r\in G\), with \(r\ge1\), such that

\[
t_i-t_j\notin K-K\quad(i\ne j),
\qquad
t_i\notin K\quad(1\le i\le r).
\tag{3}
\]

Define the connection set and ambient digraph by

\[
B=\bigsqcup_{i=1}^{r}(t_i-K),
\qquad
C=\operatorname{Cay}(G,B),
\qquad
z\longrightarrow z+b\quad(b\in B).
\tag{4}
\]

The first condition in (3) is exactly the condition that the translates in (4) are pairwise disjoint. Thus \(|B|=r|K|\). The second condition is exactly \(0\notin B\), so \(C\) is simple and loopless.

For every \(z\in G\) and label \(t_i\), write \(z+t_i=p+k\) using (1). Then

\[
(z+t_i-K)\cap P=\{p\}.
\tag{5}
\]

Consequently every ambient outgoing row has exactly \(r\) distinct neighbors in \(P\), including rows indexed by vertices outside \(P\). The induced digraph \(D=C[P]\) has the transitions

\[
T_t(p)=\pi_P(p+t),
\qquad
p+t=T_t(p)+\kappa_t(p),
\qquad
\kappa_t(p)\in K.
\tag{6}
\]

Every \(T_t\), for every \(t\in G\), is a permutation of \(P\). Indeed, if \(T_t(p)=T_t(p')\), then \(p-p'=\kappa_t(p)-\kappa_t(p')\), which is zero by (2). Injectivity on the finite set \(P\) gives bijectivity. Disjointness in (4) makes the selected images \(T_{t_i}(p)\) pairwise distinct at every vertex. Therefore \(D\) has both indegree and outdegree exactly \(r\).

A transition \(T_t\) fixes a point if and only if \(t\in K\). In that case it fixes every point, because \(p+t\) is already its tiling representation. Thus the loop condition in (3) applies simultaneously to the ambient and induced graphs.

The minus sign in (4) follows directly from the convention \(G=P\oplus K\) and the outgoing arc convention. A plus-sign formulation is also possible: (2) implies \(G=P\oplus(-K)\), so replacing the tile by \(-K\) gives connection translates \(t_i+K\) and the corresponding projection along \(-K\). One must change the projection as well as the displayed sign.

## Exact cover certificate

For a digraph \(Q\), let

\[
\tau(Q)=\min\{\mathbf1^{\mathsf T}x:A_Qx\ge\mathbf1,\ x\ge0\}.
\tag{7}
\]

Equation (5) gives an ambient feasible vector

\[
x_z=\begin{cases}1/r,&z\in P,\\0,&z\notin P,\end{cases}
\qquad
A_Cx=\mathbf1,
\qquad
\mathbf1^{\mathsf T}x=\frac{|P|}{r}.
\tag{8}
\]

The ambient graph has indegree and outdegree \(r|K|\). Its constant dual vector \(y_z=1/(r|K|)\) satisfies \(A_C^{\mathsf T}y=\mathbf1\), and has total

\[
\mathbf1^{\mathsf T}y=\frac{|G|}{r|K|}=\frac{|P|}{r}.
\tag{9}
\]

Thus (8) and (9) certify \(\tau(C)=|P|/r\). The support is proper when \(|K|>1\).

On \(D\), the constant primal and dual vectors with coordinate \(1/r\) both satisfy their constraints with equality, since \(D\) is \(r\)-regular in both directions. Hence

\[
\tau(D)=\tau(C)=\frac{|P|}{r}.
\tag{10}
\]

This equality gives no girth comparison. A counterexample from this rule would still require the induced girth to exceed \(\lceil |P|/r\rceil\).

## Return identity

For a word of selected labels \(t_{i_1},\ldots,t_{i_\ell}\), start at \(p_0\in P\) and set \(p_j=T_{t_{i_j}}(p_{j-1})\). Telescoping (6) gives

\[
p_\ell-p_0
=\sum_{j=1}^{\ell}t_{i_j}
-\sum_{j=1}^{\ell}\kappa_{t_{i_j}}(p_{j-1}).
\tag{11}
\]

Thus the word returns precisely when its label sum equals the sum of its actual tiling residuals. The necessary condition \(\sum_j t_{i_j}\in\ell K\), where \(\ell K\) is the \(\ell\)-fold sumset, is not by itself sufficient: each residual must be the one dictated by its current support point. This dependence also prevents replacing a product of the permutations by a single projection of the total label sum without further proof.

If \(K=c-K\) for some \(c\in G\), there is an exact inverse identity

\[
T_t^{-1}=T_{c-t}.
\tag{12}
\]

Indeed, \(p+t=q+k\) implies \(q+(c-t)=p+(c-k)\), and \(c-k\in K\). An admissible selection containing such inverse transitions has a return of length two. This identity does not assert that all transitions commute.

## Aperiodic construction

For an integer \(m\ge2\), define

\[
\begin{aligned}
H&=(\mathbb Z_{m^2})^2,
&G&=H\times\mathbb Z_2,\\
A_0&=\{(a,ma):a\in\mathbb Z_{m^2}\},
&A_1&=\{(mb,b):b\in\mathbb Z_{m^2}\},\\
P&=(A_0\times\{0\})\cup(A_1\times\{1\}),
&K&=\{0,\ldots,m-1\}^2\times\{0\}.
\end{aligned}
\tag{13}
\]

Both \(A_0\) and \(A_1\) are subgroups of \(H\), each of order \(m^2\). If an element of \(A_0\) lies in the difference set of the square \(\{0,\ldots,m-1\}^2\), its second coordinate is divisible by \(m\) but has a representative in \([-(m-1),m-1]\). It is therefore zero. Its first coordinate is then divisible by \(m\) and in the same interval, so is zero as well. Interchanging the coordinates proves the corresponding assertion for \(A_1\). Cardinality and (2) show that each \(A_i\) complements the square in \(H\). Applying these decompositions separately in the two layers proves

\[
G=P\oplus K,
\qquad
|G|=2m^4,
\qquad
|P|=2m^2,
\qquad
|K|=m^2.
\tag{14}
\]

Both factors have no nonzero translation period. The cyclic interval \(\{0,\ldots,m-1\}\subset\mathbb Z_{m^2}\) has a unique point whose predecessor is outside the interval, namely zero, so a translation preserving the interval must fix zero. This proves the assertion for \(K\). Also \(A_0\cap A_1=\{0\}\): writing \((a,ma)=(mb,b)\) gives \(a=mb=m^2a=0\), then \(b=0\). A period of \(P\) preserving its two layers must lie in this intersection. A period exchanging the layers would translate \(A_0\) onto \(A_1\); distinct subgroups cannot be translates of one another. Hence \(P\) has no nonzero period either. In particular, neither \(P\) nor \(K\) is a subgroup or a coset of a subgroup.

Noncommutativity is explicit. Put

\[
o=(0,0,0),
\qquad
s=(0,m,0),
\qquad
t=(0,0,1).
\]

The unique decompositions give

\[
T_s(o)=(1-m,m,0),
\qquad
T_tT_s(o)=(-m,m-1,1),
\qquad
T_sT_t(o)=(0,m,1).
\tag{15}
\]

For the middle equality, subtract \((1,1,0)\in K\) from \((1-m,m,1)\). Its remaining first two coordinates are \((m(m-1),m-1)\) modulo \(m^2\), so the remainder lies in the upper layer. The two compositions in (15) are distinct.

These labels demonstrate the identity failure; they are not a proposed counterexample selection. The transition \(T_t\) exchanges the two origins and therefore already has a two-cycle. On the upper layer, \(T_s\) adds \((0,m)\), giving cycles of length \(m\); on the lower layer it adds the scalar \(1-m\) in the parametrization of \(A_0\), giving cycles of length \(m^2\). The latter follows from \(\gcd(m-1,m^2)=1\). Here the symmetric-tile constant in (12) is \(c=(m-1,m-1,0)\).

## Eighteen-point exclusion

Specialize the formula, without constructing a graph, to

\[
\begin{aligned}
G&=(\mathbb Z_9)^2\times\mathbb Z_2,\\
P&=\{(a,3a,0):a\in\mathbb Z_9\}
\cup\{(3b,b,1):b\in\mathbb Z_9\},\\
K&=\{0,1,2\}^2\times\{0\}.
\end{aligned}
\tag{16}
\]

This gives \(|G|=162\), \(|P|=18\), and \(|K|=9\). The packing condition is exactly \(t_i-t_j\notin\{-2,-1,0,1,2\}^2\times\{0\}\), with coordinates interpreted modulo nine and two. Six admissible labels would give ambient degree 54, induced degree six, and exact cover mass three on both graphs.

**Proposition.** Every choice of six labels satisfying (3) for (16) produces an induced graph with a directed cycle of length two or three.

**Proof.** Suppose instead that the graph has no directed cycle of length at most three. Let \(L=A_0\times\{0\}\) and \(R=A_1\times\{1\}\). Write \(r_0\) for the number of labels whose last coordinate is zero and \(r_1\) for the number whose last coordinate is one. Thus \(r_0+r_1=6\). The first kind preserves both layers, and the second exchanges them.

Within either layer, each of the \(r_0\) transitions is a constant translation of its subgroup. To see this, write the first two coordinates of the label as \(a_i+k\), with \(a_i\in A_i\) and \(k\) in the square tile. For \(p\in A_i\), its image is then \(p+a_i\). The selected translations are distinct by the packing condition. Thus each internal graph is a Cayley digraph of \(\mathbb Z_9\) of degree \(r_0\).

Such an internal graph has degree at most two under the assumed short-cycle restriction. Steps \(0,3,6\) give a loop or a triangle. Absence of digons permits at most one step from each opposite pair \(\{1,8\},\{2,7\},\{4,5\}\). If three steps were present, negation allows the member of the first pair to be \(1\). If \(7\) is present, \(1+1+7=0\). Otherwise \(2\) is present; the member of the third pair gives either \(1+4+4=0\) or \(2+2+5=0\). Each equality supplies a closed walk of length three and hence a directed cycle of length at most three. Therefore \(r_0\le2\).

Each cross transition is a permutation between the two layers, so every vertex has cross indegree and outdegree \(r_1\). Absence of digons makes its cross incoming and outgoing neighbor sets disjoint in a layer of size nine. Hence \(2r_1\le9\), so \(r_1\le4\). Together with \(r_0+r_1=6\), this forces

\[
(r_0,r_1)=(2,4).
\tag{17}
\]

The internal graph on \(L\) remains strongly connected after deleting any one vertex. For a direct proof, scale one of its two steps to \(1\); both original steps are units because \(0,3,6\) have been excluded. If the other step is \(d\), the digon and triangle restrictions exclude \(8,7,4\), leaving \(d=2\) or \(d=5\). Scaling \(\{1,5\}\) by two gives \(\{1,2\}\). The internal graph is therefore isomorphic to \(\operatorname{Cay}(\mathbb Z_9,\{1,2\})\). After deleting vertex zero it contains the Hamilton cycle

\[
1\longrightarrow2\longrightarrow3\longrightarrow4\longrightarrow5
\longrightarrow6\longrightarrow7\longrightarrow8\longrightarrow1,
\tag{18}
\]

where the final step is two. Translation gives the same assertion after deleting any vertex.

Let \(A\) be the \(9\times9\) cross adjacency matrix from \(L\) to \(R\), and let \(F\) be the cross adjacency matrix from \(R\) to \(L\). Each has row and column sum four. Absence of digons says \(A+F^{\mathsf T}\le J\), so

\[
C_0=J-A-F^{\mathsf T}
\tag{19}
\]

is a permutation matrix. Write \(c:L\to R\) for its matching: \(c(x)\) is the unique right vertex with neither cross arc between it and \(x\).

For an internal arc \(x\to x'\) in \(L\), absence of mixed triangles requires

\[
N_A(x')\subseteq N_A(x)\cup\{c(x)\}.
\tag{20}
\]

Indeed, every right vertex outside the right-hand side sends a cross arc into \(x\), and membership in \(N_A(x')\) would close the triangle \(x\to x'\to y\to x\).

Fix \(y\in R\), put \(z=c^{-1}(y)\), and let \(S=\{x\in L:A_{xy}=1\}\). Column regularity gives \(|S|=4\), while the matching definition gives \(z\notin S\). If \(x\notin S\) has an internal arc into some \(x'\in S\), equation (20) forces \(c(x)=y\), hence \(x=z\). It follows that in the internal graph with \(z\) deleted, no vertex outside \(S\) sends an arc into \(S\). But \(S\) is a nonempty proper subset of those eight vertices, contradicting the strong connectivity proved by (18). This contradiction proves the proposition. \(\square\)

The last argument uses only the two internal translation steps, cross regularity, and the one missing cross partner at each vertex. It therefore also excludes arbitrary cross permutations with these same conditions. For the tiling family (16), degree six has exact mass three but cannot have the girth at least four required for a counterexample. The general exact-tiling construction remains broader than this excluded case; no unrestricted CH conclusion follows.
