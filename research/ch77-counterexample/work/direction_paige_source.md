# Paige-loop multiplication source

## Status

This note defines a complete finite directed-graph source using nonassociative octonion multiplication and excludes every graph in that source from being a Caccetta–Häggkvist counterexample. The exclusion also holds for every expansion that replaces every base vertex by a positive number of independent copies and every base arc by all arcs between the corresponding classes.

The result is a paper derivation, not a graph search. No candidate adjacency scan, solver, numerical control, or model run was used. The source was conceived before consulting earlier direction notes; the research lead subsequently reported that a bounded repository comparison found no earlier Paige, Moufang, octonion, or Zorn source. This records independence within this investigation and makes no claim of novelty in the mathematical literature.

The construction initially appeared useful because nonassociativity removes the usual automatic identification with a group Cayley graph. Its decisive obstruction is different: the nonidentity vertices partition into associative subgroup pieces, and Hamidoune's existing Cayley bound can be summed over those pieces.

## Complete row definition

Let \(q\) be any prime power, fix an explicit representation of \(F=\mathbb F_q\), and form the Zorn vector algebra

\[
\mathcal O(F)=\left\{
\begin{pmatrix}a&\alpha\\\beta&b\end{pmatrix}:
a,b\in F,\quad \alpha,\beta\in F^3
\right\}.
\]

For vectors, \(\alpha\cdot\beta=\sum_{i=1}^3\alpha_i\beta_i\), and

\[
\alpha\times\beta=
(\alpha_2\beta_3-\alpha_3\beta_2,
\alpha_3\beta_1-\alpha_1\beta_3,
\alpha_1\beta_2-\alpha_2\beta_1).
\]

The multiplication, including every sign, is

\[
\begin{pmatrix}a&\alpha\\\beta&b\end{pmatrix}
\begin{pmatrix}c&\gamma\\\delta&d\end{pmatrix}
=
\begin{pmatrix}
ac+\alpha\cdot\delta & a\gamma+d\alpha-\beta\times\delta\\
c\beta+b\delta+\alpha\times\gamma & \beta\cdot\gamma+bd
\end{pmatrix}.
\]

Write

\[
I=\begin{pmatrix}1&0\\0&1\end{pmatrix},\qquad
N\!\left(\begin{pmatrix}a&\alpha\\\beta&b\end{pmatrix}\right)
=ab-\alpha\cdot\beta,
\]

and define

\[
M=\{A\in\mathcal O(F):N(A)=1\},\qquad
Z=\{\lambda I:\lambda\in F,\ \lambda^2=1\},\qquad
L=M/Z.
\]

Thus \(Z=\{I\}\) in characteristic two and \(Z=\{I,-I\}\) otherwise. The equivalence class of \(A\in M\) is denoted \([A]\), and the identity class is \(e=[I]\). Bilinearity and the scalar action make \([A][X]=[AX]\) independent of representatives. This is the Paige loop \(M^*(q)\).

Choose an arbitrary nonempty, explicitly specified subset

\[
S\subseteq L\setminus\{e\},\qquad r=|S|.
\]

The graph \(D(q,S)\) has vertex set \(L\), and its entire adjacency matrix is defined by

\[
\boxed{\quad D(q,S)_{x,y}=1\ \Longleftrightarrow
\text{there exists }s\in S\text{ with }y=sx.\quad}
\]

Equivalently, \(N_D^+(x)=\{sx:s\in S\}\) for every \(x\in L\). A field representation and a finite list for \(S\) therefore determine every row; there is no vertex-dependent selection or omitted completion condition. The theorem below quantifies over all such lists \(S\).

The standard Zorn identities are \(N(AB)=N(A)N(B)\), the left and right alternative laws, and

\[
\overline A=\begin{pmatrix}b&-\alpha\\-\beta&a\end{pmatrix},\qquad
t(A)=a+b,\qquad
A^2-t(A)A+N(A)I=0,\qquad
\overline A=t(A)I-A.
\]

They can be checked from the displayed multiplication and vector identities; the consulted algebra source also states them and the norm-one loop construction. See [Nagy–Vojtěchovský, §3 and §4.1, arXiv:math/0701707v1](https://arxiv.org/html/math/0701707v1).

## Size and degree

The equation \(ab-\alpha\cdot\beta=1\) gives an elementary count. For \(a\ne0\), choose \(a,\alpha,\beta\) freely and then determine \(b\), obtaining \((q-1)q^6\) matrices. For \(a=0\), the equation requires \(\alpha\ne0\), gives \(q^2\) choices of \(\beta\) for each \(\alpha\), and leaves \(q\) choices of \(b\), obtaining \((q^3-1)q^3\) matrices. Hence

\[
|M|=q^3(q^4-1),\qquad
z_0=|Z|=\gcd(2,q-1),\qquad
\boxed{\quad n=|L|=\frac{q^3(q^4-1)}{z_0}.\quad}
\]

The scalar action of \(Z\) on \(M\) is free: in odd characteristic, \(A=-A\) would imply \(A=0\), contrary to \(N(A)=1\).

For \(A\in M\), the quadratic identity and left alternativity imply, for every \(X\in\mathcal O(F)\),

\[
\overline A(AX)
=t(A)(AX)-A(AX)
=(t(A)A-A^2)X=X.
\]

Also \(A(\overline AX)=X\). Right alternativity similarly gives \((XA)\overline A=(X\overline A)A=X\). Norm multiplicativity shows that these maps preserve \(M\); they descend to inverse left and right translations on \(L\). This establishes both cancellation laws without assuming associativity of three arbitrary elements.

For fixed \(x\), right cancellation shows that distinct \(s\in S\) give distinct vertices \(sx\), and \(sx=x=ex\) forces \(s=e\). Thus the graph is simple, loopless, and has outdegree exactly \(r\). For each \(y\in L\) and each \(s\in S\), the equation \(sx=y\) has one solution \(x\). Solutions from distinct labels cannot coincide by right cancellation. The indegree is consequently also exactly \(r\).

If an oriented graph is desired, its absence of directed two-cycles is equivalent to \(S\cap S^{-1}=\varnothing\). Indeed, \(x\to sx\to x\) has second label \(s^{-1}\), uniquely by the inverse translation and right cancellation. The exclusion theorem does not require this extra condition.

## Associative subgroup partition

Every nonidentity class \(x=[A]\in L\) has a nonscalar representative: the scalar norm-one matrices are precisely \(Z\). Define

\[
E_A=\operatorname{span}_F\{I,A\}.
\]

The quadratic identity makes this a two-dimensional subalgebra. More explicitly, multiplication of the basis \(I,A\) identifies it with

\[
F[T]/(T^2-t(A)T+1).
\]

It is therefore associative and commutative, including when the polynomial has a repeated root. This conclusion concerns this two-dimensional algebra and does not assert that the norm restricts nondegenerately to it.

Define its norm-one group and its image in \(L\) by

\[
G_A=E_A\cap M,\qquad H_A=G_A/Z.
\]

These expressions are valid because \(Z\subseteq G_A\). Multiplicativity of the norm gives closure. Conjugation preserves \(E_A\), and the inverse of \(B\in G_A\) is \(\overline B\in G_A\). Associativity and commutativity of \(E_A\) then show that \(G_A\), and hence \(H_A\), is an abelian group.

The algebra \(E_A\) depends only on \(x=[A]\), since replacing \(A\) by \(-A\) does not change its span with \(I\). Moreover, if \(E_A\cap E_B\) contains a nonscalar \(C\), then

\[
E_A=\operatorname{span}_F\{I,C\}=E_B.
\]

Consequently distinct such algebras have \(G_A\cap G_B=Z\). If their images in \(L\) shared a nonidentity class, representatives of that class in the two algebras would differ only by a scalar sign, giving a common nonscalar element and forcing the algebras to coincide. Thus the distinct nontrivial groups \(H_A\) form a collection \(\mathcal H\) with the disjoint partition

\[
\boxed{\quad L\setminus\{e\}
=\bigsqcup_{H\in\mathcal H}(H\setminus\{e\}).\quad}
\]

The possible pieces can also be identified directly. The polynomial defining \(E_A\) is either split with distinct roots, irreducible, or has a repeated root. On \(E_A\),

\[
N(uI+vA)=u^2+uv\,t(A)+v^2.
\]

It follows that the partition pieces have the following forms.

| Algebra \(E_A\) | Group \(H_A\) | Order |
| --- | --- | --- |
| \(F\times F\) | Cyclic | \((q-1)/z_0\) |
| \(\mathbb F_{q^2}\) | Cyclic | \((q+1)/z_0\) |
| \(F[\epsilon]/(\epsilon^2)\) | Additive group \((F,+)\) | \(q\) |

For the last row, the norm of \(u+v\epsilon\) is \(u^2\), and quotienting the norm-one units by \(Z\) leaves \(1+w\epsilon\), with multiplication corresponding to addition of \(w\in F\). This group need not be cyclic when \(q\) is not prime. The proof below only needs an abelian group, so no cyclicity assumption is imposed. Trivial pieces contribute no nonidentity vertices and are omitted.

## Exclusion by Hamidoune's theorem

The external graph-theoretic input is Hamidoune's established theorem: a finite loopless vertex-transitive directed graph of order \(m\), outdegree \(s>0\), and girth \(h\) satisfies \(m\ge 1+s(h-1)\). We use it only for ordinary group Cayley graphs. The author gives this exact inequality in [Hamidoune, Corollary 6, arXiv:math/0603504v1](https://arxiv.org/html/math/0603504v1); Corollary 7 states the associated finite-group consequence.

**Proposition.** For every prime power \(q\) and every nonempty \(S\subseteq M^*(q)\setminus\{e\}\), the directed girth \(g\) of \(D(q,S)\) satisfies

\[
\boxed{\quad (g-1)r\le n-1,\qquad
g\le\left\lceil\frac nr\right\rceil.\quad}
\]

**Proof.** Since \(D(q,S)\) is finite with positive outdegree, it has a directed cycle, so \(g\) is finite. For each \(H\in\mathcal H\), put \(S_H=S\cap H\) and \(r_H=|S_H|\). If \(r_H>0\), retain only the vertices \(H\) and the arcs \(x\to sx\) with \(s\in S_H\). Because multiplication within \(H\) is associative, this is a group Cayley graph. Its right translations are automorphisms, so it is vertex-transitive. Its girth \(g_H\) is at least \(g\), since all of its arcs belong to \(D(q,S)\). Hamidoune's theorem gives

\[
(g-1)r_H\le(g_H-1)r_H\le |H|-1.
\]

When \(r_H=0\), the inequality \((g-1)r_H\le|H|-1\) holds directly; no girth is assigned to the edgeless graph. The subgroup partition also partitions the labels \(S\). Summing the inequalities gives

\[
(g-1)r
=(g-1)\sum_{H\in\mathcal H}r_H
\le\sum_{H\in\mathcal H}(|H|-1)
=n-1.
\]

Thus \(g-1<n/r\), and integrality of \(g\) gives the stated ceiling bound. No multiplication involving vertices outside \(H\) is reassociated anywhere in this argument. ∎

The general mechanism is a subgroup partition: if a finite loop has its nonidentity elements partitioned by associative subgroup nonidentity sets, the same argument proves this CH bound for every graph \(x\to sx\) with a global nonidentity label set \(S\). The construction above proves that the Paige loop has the required partition.

## Outgoing fractional cover

For this section, \(D=D(q,S)\), \(r=|S|>0\), and \(n=|L|\). Define the outgoing fractional-cover number using constraints at every vertex of the full graph:

\[
\tau^+(D)=\min\left\{
\sum_{y\in L}w_y:
w_y\ge0\text{ for all }y,\quad
\sum_{y\in N_D^+(x)}w_y\ge1\text{ for every }x\in L
\right\}.
\]

Every vertex appears in exactly \(r\) outgoing neighborhoods, by in-regularity. Summing all constraints therefore gives

\[
n\le\sum_{x\in L}\sum_{y\in N_D^+(x)}w_y
=r\sum_{y\in L}w_y.
\]

The uniform choice \(w_y=1/r\) is feasible by out-regularity and attains this bound. Consequently

\[
\boxed{\quad\tau^+(D)=\frac nr>g-1.\quad}
\]

This proves that nonuniform vertex weights cannot improve the outgoing cover while retaining the constraints from all base vertices. Zero weights in this linear program do not delete those vertices or remove their constraints.

## Positive expansion

Choose any positive integer \(m_x\ge1\) for every \(x\in L\). Replace \(x\) by an independent class \(C_x\) of size \(m_x\), and replace each base arc \(x\to y\) by every arc from \(C_x\) to \(C_y\). There are no other arcs. Write \(D_m\) for this expansion and

\[
N_m=\sum_{x\in L}m_x,\qquad
R_m=\delta^+(D_m)=\min_{x\in L}\sum_{y\in N_D^+(x)}m_y.
\]

The minimum is over every \(x\in L\) because all classes are nonempty. In-regularity gives

\[
nR_m\le\sum_{x\in L}\sum_{y\in N_D^+(x)}m_y=rN_m.
\]

The directed girth of \(D_m\) equals \(g\). A shortest base cycle lifts by selecting one vertex from each of its nonempty classes. Conversely, projecting any directed cycle in \(D_m\) produces a closed directed walk of the same length in \(D\), and every such walk contains a directed cycle of no greater length. Both inequalities follow, hence \(g(D_m)=g\).

Combining the degree estimate with the proposition yields

\[
(g-1)R_m
\le\frac{(g-1)r}{n}N_m
\le\frac{n-1}{n}N_m
<N_m.
\]

As the quantities are integers, this proves

\[
\boxed{\quad(g(D_m)-1)\,\delta^+(D_m)\le |V(D_m)|-1.\quad}
\]

Therefore every positive expansion also satisfies CH. The fractional-cover identity describes the same degree limitation without requiring an optimization run.

## Scope

The exclusion covers every full Paige-loop graph \(D(q,S)\) with one global \(S\), and every positive expansion defined above. It supplies a complete argument for a bounded source and no counterexample to the mother conjecture.

The argument does not establish an exclusion for arbitrary induced state sets, expansions with empty classes interpreted as deleted states, vertex-dependent label sets, or selected transition deletion. Such operations may remove subgroup cycles, invalidate the partition of available states, change the constraints defining the minimum degree, or increase girth. They are outside this result; no neighboring construction is selected here.

## Source and consultation

Consultation date: 2026-09-13. All source checks were targeted paper reading through the web tool. No source files or candidate data were downloaded into the research unit.

* Gábor P. Nagy and Petr Vojtěchovský, *Octonions, simple Moufang loops and triality*, [arXiv:math/0701707v1](https://arxiv.org/abs/math/0701707v1), submitted 2007-01-24; the arXiv record identifies the journal version as *Quasigroups and Related Systems* 10 (2003), 65–93. Consulted the version record and HTML §3, especially the quadratic identity, and §3.2–§4.1, including the Zorn multiplication, alternativity, norm-one loop, and scalar quotient. These are the algebraic source facts used above. No classification theorem for finite simple loops is used.
* Yahya Ould Hamidoune, *On the size of spheres of relations with a transitive group of automorphisms*, [arXiv:math/0603504v1](https://arxiv.org/abs/math/0603504v1), submitted 2006-03-21. Consulted the version record and HTML introduction, Corollary 6 with its proof, and Corollary 7. Corollary 6 supplies the existing vertex-transitive CH inequality, which is applied only to subgroup Cayley graphs. The paper credits Hamidoune's earlier 1981 result; that earlier article was not independently consulted for this note.
* Initial orientation also consulted Melvyn B. Nathanson, *The Caccetta–Häggkvist conjecture and additive number theory*, [arXiv:math/0603469v1](https://arxiv.org/abs/math/0603469v1), submitted 2006-03-20, specifically its Cayley theorem and attribution. The final proof uses Hamidoune's primary paper above rather than relying on the exposition.

The subgroup partition, its summation over the generator set, the elementary vertex count, the outgoing fractional-cover equality, and the positive-expansion argument are derivations in this note. Hamidoune's theorem and the Zorn algebra facts retain their source attribution. No assertion is made that the resulting Paige-loop exclusion is new to the literature.

## Review

Before assembly, the research lead and the independent child agent separately checked the two-dimensional algebra partition and its Cayley-bound sum, including the sign quotient and the additive dual-number piece.

On 2026-09-13, the independent child agent reviewed the complete assembled argument and independently consulted the primary passages cited above. The review found no necessary mathematical correction. It checked the multiplication signs, cancellation, degree, two-cycle equivalence, degenerate quadratic algebra, subgroup partition after the scalar quotient, Hamidoune's applicability, outgoing fractional cover, and positive expansion. The research lead also read the complete argument and agreed with the proof.

An inline-math delimiter formatting issue found during the first read was corrected. The final artifact digest is reported with the completion message, outside this file.
