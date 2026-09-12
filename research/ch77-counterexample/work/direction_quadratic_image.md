# Quadratic common image

This is a related arithmetic-dynamics variation of the existing [quadratic interval source](direction_quadratic_interval.md), not an independently new construction mechanism. Noninvertible quadratic maps, shared opposite-point fibers, and fixed points of mixed compositions already occur there. The difference studied here is a simultaneous common image of half the field and the resulting multiplicative-translate incidence problem.

The earlier common-cyclic-interval theorem immediately excludes consecutive multiplicative coefficient sets. It does not cover every coefficient set in the present family: a paper construction below has three outgoing rows that cannot be intervals in any common cyclic order. For a specified symbolic prime class, the same construction also has outgoing cover strictly below its uniform value. Neither statement controls its actual girth sufficiently for a Caccetta–Häggkvist counterexample. No competitive construction input, numerical benchmark, or counterexample is claimed.

This note uses paper derivations only. No graph was generated, coefficient set enumerated, prime scanned, polynomial composed computationally, or solver executed. The previously supplied six-vertex hand control was not rerun and is not used to establish the new statements.

## Complete graph

Let \(p\) be an odd prime, let \(\chi\) be its quadratic character with \(\chi(0)=0\), and put

\[
s=\chi(-1),\qquad \varepsilon=-s,\qquad m=\frac{p-1}{2}.
\]

Define the vertex set and admissible coefficient pool by

\[
H=\{x\in\mathbb F_p:\chi(x-1)=\varepsilon\},
\qquad
E=\{a\in\mathbb F_p^\times:
\chi(a)=\varepsilon,\ \chi(1-4a)=-1\}.
\tag{1}
\]

Choose a nonempty \(A\subseteq E\), write \(r=|A|\), and specify every outgoing row by

\[
N^+(x)=\{ax^2+1:a\in A\}\qquad(x\in H).
\tag{2}
\]

There are exactly \(m\) vertices. Moreover, \(0\notin H\), since \(\chi(-1)=s\ne\varepsilon\). For any nonzero \(x\) and any admissible \(a\),

\[
\chi\bigl((ax^2+1)-1\bigr)=\chi(a)=\varepsilon.
\]

Thus all maps \(f_a(x)=ax^2+1\) have the same image set \(H\) when their domain is \(\mathbb F_p^\times\); each square class is attained as \(ax^2\). In particular they preserve \(H\). At a fixed nonzero source, distinct coefficients give distinct destinations, so (2) has exact outdegree \(r\). Its fixed-point equation \(ax^2-x+1=0\) has nonsquare discriminant \(1-4a\), proving looplessness. These conditions do not exclude digons or any longer cycle.

For a word \(w=(a_1,\ldots,a_\ell)\), put \(F_w=f_{a_\ell}\circ\cdots\circ f_{a_1}\). The exact finite return test on this graph is

\[
g(D)>L
\quad\Longleftrightarrow\quad
\gcd\bigl(F_w(X)-X,(X-1)^m-\varepsilon\bigr)=1
\quad(1\le |w|\le L).
\tag{3}
\]

Indeed, the second polynomial has exactly the elements of \(H\) as its roots. Every closed walk supplies a mixed word fixing its initial vertex, and every such fixed point supplies a closed walk. A closed walk contains a cycle of no greater length. The finite graph has positive outdegree, so its actual girth exists; (3) with \(L\le m\) is a complete condition, not a claimed efficient computation or an established girth bound for the coefficient sets below.

## Exact incidence comparison

Let \(Q=(\mathbb F_p^\times)^2\), a cyclic group of order \(m\). Fix \(e\in\mathbb F_p^\times\) with \(\chi(e)=\varepsilon\), and write \(A=eB\), where \(B\subseteq Q\). Relabel the vertices by the bijection

\[
\psi:H\longrightarrow Q,\qquad \psi(x)=\frac{x-1}{e}.
\]

For every original source \(x\), its relabeled outgoing neighborhood is

\[
\psi(N^+(x))=x^2B.
\tag{4}
\]

Consequently the full outgoing covering problem has all columns \(y\in Q\), while its row multipliers range over

\[
T=H^2=\{x^2:x\in H\}\subseteq Q.
\tag{5}
\]

Duplicate source rows do not change the constraints. With every original outgoing demand retained, the exact cover is therefore

\[
\tau(D)=\min\left\{\sum_{y\in Q}w_y:
w_y\ge0,\quad \sum_{b\in B}w_{tb}\ge1\quad(t\in T)\right\}.
\tag{6}
\]

This is a relabeling and removal of duplicate inequalities, not deletion of graph vertices or of original row demands.

If \(B=\{q^c,q^{c+1},\ldots,q^{c+r-1}\}\) for some generator \(q\) of \(Q\), every row \(tB\) is an interval in the same logarithmic cyclic order. The earlier theorem applies despite the nonlinear relation between a row owner and its multiplier. It gives

\[
g(D)\le\lceil\tau(D)\rceil\le\left\lceil\frac mr\right\rceil,
\qquad \tau(D)>g(D)-1.
\tag{7}
\]

Its induced-restriction and positive-clone conclusions apply unchanged to this interval subclass. Thus replacing additive intervals by consecutive powers does not evade the old obstruction.

## Multiplier count

Write \(c=\chi(2)\), and let \(K=|H\cap(-H)|\). Squaring identifies exactly the opposite pairs lying wholly in \(H\), so

\[
|T|=m-\frac K2.
\tag{8}
\]

The character identity \(\sum_x\chi(1-x^2)=-s\) follows by counting \((x-y)(x+y)=1\): there are \(p-1\) pairs \((x,y)\), hence \(\sum_x\chi(x^2-1)=-1\). Using the indicator

\[
\mathbf1_H(x)=\frac{1+\varepsilon\chi(x-1)-\mathbf1_{x=1}}2
\]

and its reflected version gives

\[
K=\frac{p-s-2+2c}{4},
\qquad
\boxed{|T|=\frac{3p+s-2-2c}{8}.}
\tag{9}
\]

In this expansion the two exceptional terms at \(x=\pm1\) each subtract \(1+\varepsilon\chi(-2)=1-c\) before division by four. In particular, for \(p\ge11\),

\[
\frac{2m}{3}<|T|<m,
\qquad |T|\ge\frac{3m}{4}-\frac14.
\tag{10}
\]

The upper inequality follows from \(K\ge(p-5)/4>0\). The lower one follows from \(3m/4-1/4>2m/3\) when \(m>3\).

For later existence, a similar character calculation gives

\[
\boxed{|E|=\frac{p-2+s}{4}.}
\tag{11}
\]

Indeed \(\sum_a\chi(a(1-4a))=-s\). Summing \((1+\varepsilon\chi(a))(1-\chi(1-4a))/4\) gives \((p-1)/4\); the value at \(a=0\) is already zero, and the exceptional value at \(a=1/4\) is \((1-s)/4\), which must be subtracted.

## Escape from every common circle

Call \(B\) multiplicatively Sidon when every nonidentity ordered ratio \(b/b'\), with \(b,b'\in B\) distinct, occurs at most once. If \(t\ne u\), then

\[
|tB\cap uB|\le1.
\tag{12}
\]

Otherwise two common elements would supply two representations of the same nonidentity ratio \(u/t\).

Suppose \(p\ge11\) and \(B\) is Sidon with \(r\ge3\). Choose distinct \(b_1,b_2,b_3\in B\). By (10), the three subsets \(b_iT\) of \(Q\) have nonempty intersection: the union of their complements has size at most \(3(m-|T|)<m\). Choose \(y\) in this intersection and put \(t_i=y/b_i\in T\). The three distinct outgoing rows \(t_iB\) all contain \(y\), and (12) says that their pairwise intersections are exactly \(\{y\}\).

Such three rows cannot all be intervals in any common cyclic order. Each has size at least two and contains \(y\), so each must contain at least one of the two vertices adjacent to \(y\) in that order. Two of the three rows would contain the same adjacent vertex, contradicting their singleton intersection. This proves failure of the old theorem's hypothesis under every relabeling, not merely under one displayed order.

Admissible Sidon triples exist for every prime \(p\ge47\). Fix the ordinary order on field representatives \(1,\ldots,p-1\). By (11), \(|E|\ge11\). Let \(a_1\) be the least element of \(E\), and let \(a_2\) be the least element of \(E\setminus\{a_1,-a_1\}\). Their two ordered ratios are distinct. To select \(a_3\), exclude the at most four values

\[
a_i\{a_1/a_2,a_2/a_1\}\qquad(i=1,2)
\]

and the at most six solutions of

\[
a_3^2\in\{a_1^2,a_1a_2,a_2^2\}.
\]

These exclusions cover every possible equality among the six nonidentity ordered ratios of the proposed triple, including equality with its inverse. They also exclude reuse of \(a_1\) or \(a_2\). At most ten elements are forbidden, so define \(a_3\) to be the least remaining element of \(E\). This specifies \(A=\{a_1,a_2,a_3\}\) completely for every such prime. Scaling by \(e^{-1}\) preserves the Sidon property. No coefficient selection was executed here.

## Cover bound and strict improvement

Every column in (6) occurs in at most \(r\) multiplier rows: for each \(b\in B\), the equation \(y=tb\) specifies at most one \(t\). Uniform dual mass \(1/r\) on \(T\) and uniform primal mass \(1/r\) on \(Q\) therefore give

\[
\boxed{\frac{|T|}{r}\le\tau(D)\le\frac mr.}
\tag{13}
\]

In particular the full counterexample gate \(\tau(D)\le g(D)-1\) requires

\[
r\bigl(g(D)-1\bigr)\ge|T|.
\tag{14}
\]

The possible improvement over the uniform cover is bounded by \((m/r)/\tau(D)\le m/|T|\), whose upper expression tends to \(4/3\) as \(p\) grows. This limits the benefit of the remaining repeated-source fibers after passing to the common image.

There is also a sufficient condition for strict improvement. The following step is a general linear-algebra observation for a regular incidence matrix with some row inequalities omitted, applied to the exact original-graph formulation (6). Let \(C\) be the full translate incidence matrix on \(Q\), including multiplier rows outside \(T\):

\[
C_{t,y}=\mathbf1_{y\in tB}\qquad(t,y\in Q).
\tag{15}
\]

Its row and column sums are \(r\). Suppose \(C\) is invertible over \(\mathbb Q\) and \(T\ne Q\). Choose \(t_0\in Q\setminus T\), and set

\[
h=-C^{-1}\mathbf e_{t_0},\qquad
M=\max_y|h_y|>0,\qquad
\delta=\frac1{2rM}.
\]

Then \(Ch=-\mathbf e_{t_0}\), so every retained row of

\[
w=\frac1r\mathbf1+\delta h
\]

has sum exactly one. All its entries are at least \(1/(2r)>0\). Column regularity of \(C\) gives \(r\sum_yh_y=-1\), and consequently

\[
\boxed{\tau(D)\le\sum_yw_y
=\frac mr-\frac{\delta}{r}<\frac mr.}
\tag{16}
\]

This is an exact rational existence and construction formula for a feasible cover; its matrix inverse was not computed. The assertion concerns the full graph's cover, with every source constraint retained.

For \(r=3\), a convenient sufficient condition for invertibility is \(3\nmid m\). The character eigenvalues of the group circulant \(C\) are, up to conjugation, the sums \(\sum_{b\in B}\eta(b)\) over characters \(\eta\) of \(Q\). Three unit complex numbers can sum to zero only if they form an equilateral triple: after division by the first, \(|1+z|=1\) forces \(\operatorname{Re}z=-1/2\). Their ratios would therefore include a primitive third root of unity. This is impossible among \(m\)-th roots of unity when \(3\nmid m\). Thus every eigenvalue is nonzero.

Combining the results gives the following complete paper-level statement. For every prime

\[
p\ge47,\qquad p\equiv5\pmod6,
\]

the deterministic admissible Sidon-triple specification above defines a loopless three-outregular graph on \(m=(p-1)/2\) vertices. Its outgoing rows admit no common cyclic-interval order, and

\[
\frac{3p+\chi(-1)-2-2\chi(2)}{24}
\le\tau(D)<\frac{p-1}{6}.
\tag{17}
\]

No useful value of \(g(D)\), no numerical size of the strict gain, and no satisfaction of \(\tau(D)\le g(D)-1\) follow from this argument. The mixed return condition (3) remains the unresolved requirement. The result separates the incidence mechanism from the old interval obstruction and proves a limited covering benefit; it does not establish a new counterexample candidate meeting the mother conjecture's test.

## Review

The earlier quadratic-interval note was read in full before this comparison. Its mechanism and theorem are credited above; this note does not count their rediscovery as independent progress. As background, the abstract and version record of [Mans, Sha, Shparlinski and Sutantyo, *On Functional Graphs of Quadratic Polynomials*, arXiv:1706.04734v1](https://arxiv.org/abs/1706.04734v1), submitted 2017-06-15, were inspected on 2026-09-13. That source studies individual quadratic functional graphs; no theorem from it is used here as a mixed-return guarantee, cover bound, or exclusion theorem.

The independent paper reviewer `/root/fresh_source_third/quadratic_image_comparison` confirmed the normalization, character counts, Sidon-triple existence, obstruction to every common cyclic order, and strict-cover perturbation. That reviewer supplied the sufficient invertibility condition for triples when \(3\nmid m\), and separately obtained a circle-incidence check from its own reviewer. The reviewer then read the complete assembled note and accepted its mathematics without correction. The requested wording precision—making the first-eligible coefficient choices mandatory and crediting the general row-restriction algebra—has been incorporated. The confirmed outcome is the incidence separation and limited strict-cover result above, with the actual-girth and counterexample requirements unresolved.
