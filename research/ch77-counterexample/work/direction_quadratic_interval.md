# Circular interval covering

If every outgoing neighborhood is a cyclic interval in one common vertex order, the ordinary outgoing covering optimum satisfies \(g(D)\le\lceil\tau(D)\rceil\). The row owners and interval lengths can be arbitrary. This excludes the complete finite-field source \(x\to x^2+\{1,\ldots,r\}\), even though an arithmetic argument proves that it can have arbitrarily long directed returns at suitable primes. The interval obstruction also survives induced state restriction and positive vertex expansion.

No numerical prime, adjacency data, counterexample, or competitive covering input was obtained. No polynomial list was constructed, graph generated, source imported, prime scanned, or solver executed. The source is specified exactly below, and its existence is proved qualitatively. No mathematical novelty claim is made.

## Covering theorem

Let \(D=(V,E)\) be a nonempty finite loopless digraph with no sinks. A cyclic interval means a consecutive set in a fixed cyclic ordering of \(V\), allowing an interval to cross the displayed end of the order. Suppose every \(N^+(v)\) is a cyclic interval in the same order. There is no condition relating the position of \(v\) to the start of its interval, beyond looplessness, and different rows may have different lengths.

Retain every outgoing row demand and define

\[
\tau(D)=\min\left\{\sum_{u\in V}z_u:
z_u\ge0,\quad
\sum_{u\in N^+(v)}z_u\ge1\quad(v\in V)\right\}.
\tag{1}
\]

The minimum exists: the all-one vector is feasible, and restricting to feasible vectors of total mass at most \(|V|\) gives a nonempty compact feasible set.

**Theorem.** Under these hypotheses,

\[
\boxed{g(D)\le\lceil\tau(D)\rceil.}
\tag{2}
\]

**Proof.** First fix any feasible vector \(z\), and put

\[
M=\sum_{u\in V}z_u,\qquad k=\lceil M\rceil.
\]

Since there is at least one outgoing demand, \(M\ge1\). Partition an oriented circle of circumference \(M\) into consecutive vertex segments of lengths \(z_u\), using the common cyclic vertex order. A vertex of zero weight has a segment of zero length; such a segment contributes a boundary position but has no interior.

Place \(k\) markers at equal circular spacings

\[
\delta=\frac{M}{k}\le1.
\]

Choose their common rotation so that no marker lies at a vertex-segment boundary. This is possible because only finitely many rotations are forbidden. Every marker therefore lies in the interior of exactly one positive-length vertex segment. Let \(U\) be the set of vertices containing at least one marker; repeated markers in one segment contribute only one vertex, so \(|U|\le k\).

For a row \(N^+(v)\), its consecutive segments form a circular arc of length

\[
\ell_v=\sum_{u\in N^+(v)}z_u\ge1.
\]

If \(\ell_v=M\), the row contains every positive-length segment, and hence meets \(U\). Otherwise its arc has length less than \(M\), and its endpoints are segment boundaries, so neither endpoint is a marker. Were this arc marker-free, it would lie strictly inside one gap between consecutive markers, forcing \(\ell_v<\delta\le1\), a contradiction. This covers wrapped intervals and equality \(\ell_v=\delta=1\); the boundary-avoiding rotation supplies the required strict inequality for a marker-free arc.

Thus \(N^+(v)\cap U\ne\varnothing\) for every \(v\in V\). In particular \(D[U]\) has no sinks. Following outgoing arcs within the finite nonempty set \(U\) gives a directed cycle of length at most \(|U|\). Therefore

\[
g(D)\le |U|\le\lceil M\rceil.
\]

Apply this to an optimal cover to obtain (2). \(\square\)

In particular,

\[
\tau(D)>g(D)-1.
\tag{3}
\]

The strict inequality in (3), rather than \(\tau(D)\ge g(D)\), is the consequence of the ceiling in (2). It suffices to exclude the outgoing-cover counterexample gate \(\tau(D)\le g(D)-1\).

For an ordinary graph of order \(n\) and minimum outdegree at least \(r\ge1\), the uniform vector \(z_u=1/r\) is feasible. Hence this entire interval-row class satisfies

\[
g(D)\le\lceil\tau(D)\rceil\le\left\lceil\frac nr\right\rceil.
\tag{4}
\]

## Inherited scope

Let \(S\subseteq V\) be nonempty and retain its inherited cyclic order. Intersecting a cyclic interval with \(S\) gives a cyclic interval in that order or the empty set. Consequently, if \(D[S]\) has no sinks, its own complete outgoing covering problem satisfies (2). If it has a sink, that covering problem is infeasible and it cannot supply positive minimum outdegree. This applies the theorem anew to every induced graph; it does not retain an old covering lower bound after deleting row demands.

Replacing each vertex by a positive integer number of clones also preserves the hypothesis when each clone block is placed consecutively and an original arc is replaced by all arcs between its two clone blocks. The outgoing neighborhood of a clone is the union of the consecutive blocks belonging to the original interval. Thus the expanded graph itself satisfies (2) and (4). In particular, a positive rational vertex expansion cannot evade this obstruction.

Arbitrary transition deletion can destroy the common interval property and is outside the theorem unless that property is separately established for the resulting graph. The theorem makes no claim about digraphs lacking a common cyclic order for their outgoing neighborhoods.

## Arithmetic source

The construction perspective is noninvertible polynomial dynamics over finite fields: distinct starting points can share all their destinations, while the absence of fixed points of mixed compositions certifies long directed returns. The functional-graph interpretation is described in [Konyagin, Luca, Mans, Mathieson, Sha and Shparlinski, *Functional Graphs of Polynomials over Finite Fields*, arXiv:1307.2718v3](https://arxiv.org/abs/1307.2718v3), dated 2015-05-26. Its indexed abstract and version history were inspected on 2026-09-13; no result from that paper is used as a counterexample or exclusion theorem here.

Fix integers \(r,L\ge1\), and put

\[
f_i(X)=X^2+i\qquad(1\le i\le r).
\]

For a word \(w=(i_1,\ldots,i_\ell)\) over \(\{1,\ldots,r\}\), define

\[
F_w=f_{i_\ell}\circ\cdots\circ f_{i_1}.
\]

Let \(p_{r,L}\) be the least prime \(p>\max\{r,2\}\) satisfying the following finite set of polynomial conditions:

\[
\gcd\bigl(F_w(X)-X,\ X^p-X\bigr)=1
\quad\text{in }\mathbb F_p[X]
\quad(1\le |w|\le L).
\tag{5}
\]

Existence is proved in the next section. The complete finite digraph is

\[
V(D_{r,L})=\mathbb F_{p_{r,L}},\qquad
x\longrightarrow x^2+i\quad(1\le i\le r).
\tag{6}
\]

There are exactly \(r\) distinct outgoing destinations because \(p_{r,L}>r\). A length-\(\ell\) closed walk is exactly a field element \(x\) and a word \(w\) of length \(\ell\) with \(F_w(x)=x\). Since \(X^p-X\) has exactly the elements of \(\mathbb F_p\) as its roots, (5) forbids all closed walks of lengths one through \(L\). In particular, the graph is loopless and has

\[
g(D_{r,L})\ge L+1.
\tag{7}
\]

When \(L\ge2\), it has no digons. The exact target \((r,L)=(7,11)\) therefore specifies one finite seven-outregular graph of girth at least twelve. This is a symbolic specification, not a numerical adjacency certificate.

The sharing mechanism is explicit:

\[
N^+(x)=N^+(-x).
\tag{8}
\]

No quotient is taken; every field element remains a separate vertex.

## Existence of the prime

For every real \(x\) and every \(i\ge1\),

\[
f_i(x)-x=(x-\tfrac12)^2+i-\tfrac14>0.
\tag{9}
\]

Successive application of (9) shows that \(F_w(x)>x\) for every nonempty word. Thus none of the finitely many integer polynomials \(F_w(X)-X\), \(1\le |w|\le L\), has a real root.

Let

\[
P(X)=\prod_{1\le |w|\le L}\bigl(F_w(X)-X\bigr),
\]

and let \(Q\in\mathbb Z[X]\) be its monic squarefree part. These are mathematical definitions only; neither polynomial was constructed. The polynomial \(Q\) has no real roots and has nonzero discriminant. Let \(K\subseteq\mathbb C\) be its splitting field over \(\mathbb Q\). Complex conjugation restricts to an element \(c\in\operatorname{Gal}(K/\mathbb Q)\) that fixes no root of \(Q\).

Chebotarev gives a positive-density set of unramified rational primes with Frobenius conjugate to \(c\). Remove the finitely many primes dividing \(\operatorname{disc}(Q)\) and those at most \(\max\{r,2\}\). For each remaining prime, Frobenius has no fixed root of \(Q\). The correspondence between Frobenius cycles and irreducible factor degrees shows that \(Q\bmod p\) has no linear factor, and therefore no root in \(\mathbb F_p\).

Repeated roots or repeated factors in \(P\) do not create a separability gap. There is an integer \(a\ge1\) such that

\[
Q\mid P\mid Q^a\qquad\text{in }\mathbb Z[X].
\]

After reduction modulo any prime these divisibilities imply that \(P\) and \(Q\) have identical root sets. Thus none of the factors \(F_w-X\) has a root at the chosen primes, and all conditions (5) hold. There are infinitely many such primes, proving that the least-prime specification terminates mathematically.

The external inputs are the Frobenius factorization correspondence and Chebotarev's theorem. Their statements and the factorization explanation were inspected in [J. S. Milne, *Algebraic Number Theory*, v3.08, 2020-07-19](https://www.jmilne.org/math/CourseNotes/ANTc.pdf), §8, Corollary 8.22, Theorem 8.23 and Theorem 8.31, on 2026-09-13. Theorem 8.31 refers to Milne's class-field-theory notes for its proof; that proof was not independently reconstructed here. The application to the displayed mixed-composition product is the argument above.

## Quantitative obstruction

Write \(p=p_{r,L}\). In the natural cyclic order \(0,1,\ldots,p-1\), every outgoing row in (6) is the interval

\[
x^2+\{1,\ldots,r\}\pmod p.
\]

Its owner \(x\) need not occupy any prescribed position relative to that interval, which is why the arbitrary-ownership scope of (2) matters. Uniform weights give \(\tau\le p/r\), and the covering theorem yields

\[
L+1\le g(D_{r,L})\le\lceil\tau(D_{r,L})\rceil
\le\left\lceil\frac pr\right\rceil.
\tag{10}
\]

In particular,

\[
\tau(D_{r,L})>L,\qquad p>rL.
\tag{11}
\]

For \((r,L)=(7,11)\), the prime must exceed 77. More generally, existence of a prime avoiding returns through \(L\) supplies no estimate of the form \(p/r\le L\); the present source provably cannot satisfy that estimate. Nor does the existence proof supply the exact girth or a useful upper bound on the least prime. The obstruction (2) holds at the actual girth, so an unexpectedly longer girth would not rescue this construction.

There is also an elementary quantitative bound reflecting its limited destination sharing. Each column has indegree at most \(2r\), because each equation \(x^2=v-i\) has at most two solutions. Summing all row constraints in (1) gives \(\tau\ge p/(2r)\).

Counting only distinct row constraints slightly strengthens this bound. There are \((p+1)/2\) square values in \(\mathbb F_p\), including zero, and their interval translates are distinct: a proper nonempty interval \(\{1,\ldots,r\}\) has a unique first element whose predecessor is outside it, so has no nonzero translation period. A column belongs to at most \(r\) of these distinct rows, since its row start must equal \(v-i\) for some \(1\le i\le r\). Therefore

\[
\frac{p+1}{2r}\le\tau(D_{r,L})\le\frac pr.
\tag{12}
\]

The stronger conclusion relevant to the mother conjecture remains (2), including every sink-free induced state restriction and every positive vertex expansion described above. No change of constants, quotient, transition rule, or nearby parameter scan is selected.

## Relation and review

An initial independent particle/exclusion idea was stopped after comparison with the already recorded [conservative resource-transfer construction](direction_construction_input.md). That source and its existing obstruction are not counted again as a new result.

The arithmetic mechanism was selected before a targeted overlap search for quadratic dynamics, finite-field polynomials, Chebotarev and common circular-interval covering. That bounded search found no existing note containing this source or the global rounding proof; it is not a literature-priority claim.

The earlier [local turn-dynamics note](direction_independent_source.md) proves a decomposition into independent exit-coordinate covering problems and gives a linear-interval integrality argument within each local block. It expressly does not cover circular intervals. The present theorem instead assumes one common cyclic order for all vertices and all outgoing rows. It neither asserts integrality of a local circular covering problem nor automatically extends the earlier result to arbitrary independently ordered circular blocks.

The preliminary proofs were checked by `/root/independent_complete_source/quadratic_chebotarev_check`; that reviewer obtained a separate analytic interval-rounding check from its `interval_cover_check` subagent. The same primary reviewer subsequently read this complete note and accepted its mathematics without correction, including the arbitrary \(r,L\) specification, squarefree reduction, boundary and zero-weight cases, induced and clone scope, and distinct-row covering bound. The reviewer checked that the citation scope matches the reported consultation, without separately fetching the external documents. The confirmed mathematical result is a restricted incidence-class obstruction and the qualitative existence of the displayed arithmetic source, with no mother-conjecture counterexample or all-graph exclusion.
