# Joint covering optimality and a surviving fractional control

Requiring a matching outgoing-cover primal and dual pair preserves every bounded-order binary-graph target when combined with the existing support normalization. It removes the unused covering weight in the previous control if all products are exact. Its natural McCormick relaxation, however, retains the exact lower value \(111/41\). A stronger explicit control also survives exact products: it has objective \(7/2<4\), a positive unique primal and dual, no zero column, nonsingular fractional adjacency, and one complete binary row with exactly three heads.

These facts assess the proposed optimality mechanism before any new execution. They do not give an integer graph or an exclusion. No code, model generation, solver, arithmetic program, graph scan or new pilot is selected or executed for this note. The full mother-conjecture objective in [ENTRY.md](../ENTRY.md) remains open.

## Existing model and proposed certificate coupling

Use the thirteen labels \(V=\{0,\ldots,12\}\). The base continuous polytope \(Q\) is precisely the [degree-projection model](direction_degree_projection.md): variables \(0\le E_{uv},z_{uv}\le1\) for every \(u\ne v\), weights \(0\le x_v\le1\), and \(W=\sum_vx_v\), with

\[
z_{uv}\le E_{uv},\qquad z_{uv}\le x_v,\qquad
z_{uv}\ge E_{uv}+x_v-1,
\qquad \sum_{v\ne u}z_{uv}=1,
\]

\[
x_0\ge\cdots\ge x_{12},\qquad W\le\frac{22}{5},
\qquad x_0+x_1+x_2\ge1,
\]

\[
2W+7(x_{10}+x_{11}+x_{12})\ge9,
\qquad x_4+\cdots+x_{12}\ge1.
\]

Every simple directed cycle \(C\) of length two, three or four has both rows

\[
\sum_{(u,v)\in C}E_{uv}\le |C|-1,
\qquad
\sum_{(u,v)\in C}z_{uv}
\le\sum_{v\in V(C)\setminus\{\max V(C)\}}x_v.
\]

Diagonal adjacency and products are zero. The sorted three-weight inequality uses the published degree-four theorem with the source-inspection scope recorded in the degree-projection note. The other weight and cycle inequalities, and their reliance on the checked small-order theorem, retain the [cover-lift note's](direction_cover_lift.md) proofs and scope. No additional degree, incoming balance, connectivity, positive-support or denominator restriction is part of \(Q\).

Introduce \(0\le y_u\le1\) and \(0\le w_{uv}\le1\), where \(w_{uv}\) is intended to equal \(E_{uv}y_u\). The dual weight belongs to the owner, whereas \(z_{uv}\) uses the head weight. The proposed linear coupling is

\[
w_{uv}\le E_{uv},\qquad w_{uv}\le y_u,\qquad
w_{uv}\ge E_{uv}+y_u-1,
\]

\[
\sum_{u\ne v}w_{uv}\le1\quad(v\in V),
\qquad \sum_uy_u=\sum_vx_v=W.
\]

Let \(\widetilde Q\) denote this continuous extension of \(Q\). At binary adjacency the two product systems are exact. The resulting primal and dual inequalities, together with equality of masses, certify the ordinary covering optimum. At fractional adjacency the displayed product envelopes alone need not supply such a certificate.

## Binary-graph threshold preservation

For a binary loopless sinkless adjacency \(A\), the ordinary covering primal and dual are

\[
\tau(A)=\min\{\mathbf1^Tx:Ax\ge\mathbf1,\ x\ge0\}
=\max\{\mathbf1^Ty:A^Ty\le\mathbf1,\ y\ge0\}.
\]

An optimal primal can be chosen in \([0,1]^n\): clipping a coordinate above one preserves every binary row containing it and lowers its mass. Every feasible dual is also in \([0,1]^n\), because an outgoing head of owner \(u\) has a dual column inequality containing the term \(y_u\). Sinklessness supplies such a head. Both finite rational optima are attained. These facts and their use as exact certificates are already established in [the covering-dual note](direction_cover_dual.md).

For a fixed binary graph, adding a matching dual while retaining primal inequalities preserves the existence of a cover below any inclusive or strict threshold: replace any feasible cover by an optimum and choose an attaining dual. It does not preserve every individual feasible cover. A cover of mass strictly larger than \(\tau(A)\) has no feasible dual of equal mass; excluding that particular cover is the intended effect.

The existing equality rows \(Ax=\mathbf1\) require a second quantifier distinction. A fixed graph need not have an optimal cover satisfying every row as an equality, as the [tight-row countercontrol](direction_joint_tight.md#a-fixed-graph-countercontrol) demonstrates. The following argument therefore concerns existence among all graphs of order at most a bound, rather than pointwise equivalence on a fixed graph.

Fix integers \(m\ge g\ge3\), and suppose some nonempty loopless sinkless graph of order at most \(m\) and girth at least \(g\) has covering optimum within the requested threshold. Among all graphs in that bounded class choose a global covering minimizer of minimum order. Its optimal extreme primal is positive: otherwise restricting to its positive coordinates gives a smaller global minimizer. At a positive extreme point only outgoing covering rows can be active, so all rows are tight and independent. Thus this graph has a tight optimal primal and an attaining dual of the same mass.

Pad to exactly \(m\) vertices by adding sources whose outgoing rows copy one old tight row, with no incoming arcs to the new vertices. Extend both certificates by zero. The new primal rows remain tight; the old dual columns are unchanged, and the new columns have load zero. The objective and girth are preserved. Simultaneously relabel adjacency and both certificate vectors to sort the primal weights. This proves existence in the joint certificate model without requiring positive weights, nonzero incoming columns, a uniform degree or a denominator bound on the padded graph.

Conversely, any binary feasible point with true products supplies a covered graph with the stated short-cycle exclusion and certified optimal mass. This gives the claimed bounded-order threshold equivalence. The additional inequalities defining \(Q\) are necessary in their stated thirteen-vertex, girth-five domain, so they do not invalidate this argument there. The proof preserves strict as well as inclusive attainable thresholds.

Dual columns must remain inequalities. Requiring every column to equal one would reject the zero columns used in source padding. Positivity and nonsingularity below are properties of a control, not imposed restrictions on the complete target domain. No identity \(x=y\), ordering of \(y\), or equality of incoming and outgoing degrees is required by the model.

## Exact weakness of the linear extension

The complete rational point attaining \(\min_QW=111/41\) extends to \(\widetilde Q\) as follows:

\[
x_0=x_1=x_2=\frac13,
\qquad x_3=\cdots=x_{12}=\frac7{41},
\qquad y=x,
\]

\[
E_{uv}=z_{uv}=w_{uv}=\frac1{12}\quad(u\ne v).
\]

Its complete \(Q\) feasibility and matching lower-bound proof are given in the degree-projection note. For the added constraints, \(w\le E\) is equality and \(w\le y_u\) follows from \(1/12\le7/41\). The lower product bound reduces to \(y_u\le1\). Every dual column sums to one, and the two objective masses agree. Consequently

\[
\boxed{\quad\min_{\widetilde Q}W=\frac{111}{41}.\quad}
\]

The lower bound follows because projection onto \((E,x,z)\) lies in \(Q\); the displayed extension proves attainment. This assignment even has all positive primal and dual coordinates and all formal dual column sums equal to one. Requiring the formal dual columns to be tight therefore does not remove it. Its \(w_{uv}\) are not the actual products \(E_{uv}y_u\), just as its \(z_{uv}\) are not generally \(E_{uv}x_v\). Equality of the formal masses is therefore not an optimality certificate for its fractional coefficient matrix.

The [earlier unused-weight control](direction_degree_projection.md#interpretation-and-review) illustrates an effect that true products would have. Its assigned mass is \(7/2\), but its fractional coefficient matrix has matching primal and dual vectors \((0,1/4,\ldots,1/4)\) of mass three. Weak duality prevents that particular assignment from extending to an equal-mass true dual. The next control shows why removing this one defect does not close the remaining relaxation gap.

## A control with exact products and a discrete small row

Partition the thirteen labels into

\[
H=\{0\},\qquad U=\{1\},\qquad
S=\{2,3\},\qquad T=\{4,\ldots,12\}.
\]

Set

\[
x=y=\left(\frac12,\frac14,\ldots,\frac14\right),
\qquad W=\frac72.
\]

The following table specifies every off-diagonal adjacency coordinate. All diagonal coordinates are zero.

| Owner class and head class | Adjacency |
| --- | ---: |
| \(U\) to \(H\) or \(S\) | \(1\) |
| \(U\) to \(T\) | \(0\) |
| \(H\) to \(U\) | \(0\) |
| \(H\) to \(S\) or \(T\) | \(4/11\) |
| \(S\) or \(T\) to \(H\) | \(3/11\) |
| \(S\) to \(U\) | \(0\) |
| \(T\) to \(U\) | \(4/9\) |
| One member of \(S\) to the other member | \(3/11\) |
| \(S\) to \(T\) | \(35/99\) |
| \(T\) to \(S\) | \(2/9\) |
| Distinct members of \(T\) | \(127/396\) |

Define every product by its actual value,

\[
z_{ij}=E_{ij}x_j,
\qquad w_{ij}=E_{ij}y_i.
\]

The \(U\)-row is a complete binary row with exactly the three heads \(H\cup S\), and its weighted sum is \(1/2+1/4+1/4=1\). All remaining rows contain fractional adjacency. In particular, this point has a genuine discrete small row, beyond merely satisfying the projected three-weight condition. No claim fixes that row to the largest-weight owner; its owner is label one, while the largest weight belongs to label zero.

## Exact primal and dual verification

Multiplying primal row loads and dual column loads by four makes the light coordinates have weight one and the heavy coordinate have weight two. The complete class calculations are:

| Class | Four times its primal row load | Four times its dual column load |
| --- | --- | --- |
| \(H\) | \(11(4/11)=4\) | \(1+11(3/11)=4\) |
| \(U\) | \(2+2=4\) | \(9(4/9)=4\) |
| \(S\) | \(2(3/11)+3/11+9(35/99)=4\) | \(2(4/11)+1+3/11+9(2/9)=4\) |
| \(T\) | \(2(3/11)+4/9+2(2/9)+8(127/396)=4\) | \(2(4/11)+2(35/99)+8(127/396)=4\) |

Thus \(Ex=\mathbf1\) and \(E^Ty=\mathbf1\). Both masses are \(7/2\), certifying the ordinary covering optimum of this fractional coefficient matrix. Every incoming column is nonzero, and both certificate vectors are positive. Because \(0\le E,x,y\le1\) and both product families are exact, all primal and dual McCormick inequalities hold. This assertion uses the displayed bounds; the general binary-graph clipping argument is not asserted for arbitrary fractional coefficient matrices.

The weights are sorted and give

\[
x_0+x_1+x_2=1,
\qquad
2W+7(x_{10}+x_{11}+x_{12})=\frac{49}{4}\ge9,
\]

\[
x_4+\cdots+x_{12}=\frac94\ge1,
\qquad W=\frac72\le\frac{22}{5}.
\]

These verify every weight constraint of \(Q\). The remaining cycle checks follow by the exhaustive cases below.

## Complete cycle check

Every adjacency outside the \(U\)-row is at most \(4/9\). A cycle avoiding \(U\) therefore has sum at most \(4k/9\le k-1\), for \(k=2,3,4\). A cycle whose outgoing \(U\)-arc is zero has a still smaller sum. A nonzero \(U\)-arc goes into \(H\) or \(S\), whose reverse arc into \(U\) is zero; this proves its digon constraint. At lengths three and four its adjacency sum is at most

\[
1+\frac{4(k-1)}9\le k-1.
\]

This covers every ordinary short-cycle inequality.

For weighted cycles avoiding \(H\), every vertex weight is \(1/4\), so the weighted inequality is exactly one quarter of the ordinary one. For a cycle containing \(H\), the weighted right side is

\[
\frac12+\frac{k-2}{4}=\frac{k}{4}.
\]

There are two possible types of incoming arc to \(H\).

* If its owner is \(U\), the incoming product is \(1/2\). At length two the reverse arc is zero, so the product sum is exactly \(1/2\). At lengths three and four, every remaining arc has a light head and an owner different from \(U\), so each remaining product is at most \(1/9\). The bounds are \(1/2+2/9=13/18\le3/4\) and \(1/2+3/9=5/6\le1\).
* If its owner lies in \(S\) or \(T\), the incoming product is \(3/22\). Among the remaining arcs at most one has owner \(U\), with product at most \(1/4\); all others have light heads and products at most \(1/9\). Their total is at most \(3/22+1/4+(k-2)/9\le k/4\), for each \(k=2,3,4\). This remains a valid upper bound when the cycle does not contain \(U\).

The cases exhaust every simple directed cycle of the three forbidden lengths and verify every weighted row. Hence the complete assignment satisfies \(Q\), true primal and dual products, equal-mass optimality, and the displayed binary three-head row.

## Nonsingularity and unique positive optima

The control has no alternative optimal cover supported on fewer coordinates. This follows from a direct nonsingularity proof and positivity, without evaluating a determinant by program.

Vectors supported on \(S\) whose coordinates sum to zero form a one-dimensional invariant subspace of \(E\), with eigenvalue \(-3/11\). Vectors supported on \(T\) with coordinate sum zero form an eight-dimensional invariant subspace, with eigenvalue \(-127/396\). The remaining four-dimensional invariant subspace consists of vectors constant on each of \(H,U,S,T\). On their four class values the matrix is

\[
R=\begin{pmatrix}
0&0&8/11&36/11\\
1&0&2&0\\
3/11&0&3/11&35/11\\
3/11&4/9&4/9&254/99
\end{pmatrix}.
\]

Expanding along its second column gives

\[
\det R=\frac49
\det\begin{pmatrix}
0&8/11&36/11\\
1&2&0\\
3/11&3/11&35/11
\end{pmatrix}
=\frac49\left(-\frac{388}{121}\right)
=-\frac{1552}{1089}\ne0.
\]

The three invariant subspaces have dimensions adding to thirteen and form a direct sum. All their indicated eigenvalues and the quotient determinant are nonzero, so \(E\) is invertible.

For any other optimal primal \(p\ge0\), the positive dual \(y\) gives

\[
0=\mathbf1^Tp-\mathbf1^Ty=y^T(Ep-\mathbf1).
\]

Every summand is nonnegative, hence \(Ep=\mathbf1\). Invertibility forces \(p=x\). Positivity of \(x\) gives the corresponding argument for any optimal dual, which must equal \(y\). Thus the fractional matrix has unique positive primal and dual optima. This is the same certificate logic used in the [earlier incidence-system note](direction_duality.md#a-certificate-that-prevents-optimum-support-collapse), applied here to a fully specified fractional control rather than a proposed graph family.

## Method comparison and remaining scope

The [old joint formulation](direction_joint.md) and [continuous-cover pilot](direction_separation.md) already represented globally free adjacency with continuous weights and no denominator cap. The tight-row and support normalization are existing results. The [earlier joint reflection synthesis](direction_switch_synthesis.md#exact-finite-model) also selected parent adjacency together with exact primal and dual certificates; its positive parent weights, fixed denominator, reflected block and prescribed parent value were genuine restrictions of that diagnostic. Matching certificates themselves are therefore not introduced as a new construction principle here.

The present assessment extends that familiar optimality condition to the unrestricted binary adjacency domain with zero-support padding allowed, then measures what survives its continuous representations. The linear McCormick extension has no root-value gain over \(Q\). Enforcing actual products removes the specific unused-weight assignment, but the new \(7/2\) control still survives with a unique positive optimum, full rank and a real binary row of degree three. These extra properties do not impose a coherent binary choice on the other rows.

The remaining matrix is fractional. Its support contains the explicit digon \(0\leftrightarrow2\), with \(E_{02}=4/11\) and \(E_{20}=3/11\), although their fractional adjacency sum is below one. Consequently no high-girth graph or counterexample follows from the displayed optimality certificate. The control is not claimed to lie in every separate complete-row hull, in a joint integer hull, or in any model with additional unlisted constraints. It establishes a limitation of the precise conditions verified above, not a general impossibility of useful optimality coupling.

Nor does a single global entry threshold extract a sinkless high-girth graph from this particular \(E\). Retain exactly the arcs with \(E_{ij}\ge\eta\), where \(\eta>0\). Each \(S\)-row has maximum entry \(35/99\), so sinklessness requires \(\eta\le35/99\). At every such threshold, for any \(t\in T\), the triangle \(U\to H\to t\to U\) survives because its entries are \(1\), \(4/11\) and \(4/9\). Thus every sinkless threshold extraction here has girth at most three; a larger threshold empties both \(S\)-rows. This direct property of the supplied control is related to the already recorded [kernel threshold-extraction analysis](direction_kernel_rounding.md#threshold-extraction). It is not a new rounding theorem, an exclusion of other extraction rules or a claim about all feasible matrices.

The next graph-discovery mechanism still needs an assessable consequence for compatible discrete adjacency and short returns. No further solve is selected merely because unused weight has been removed or a second set of certificate variables has been added. All theoretical controls and fixed-domain bounds leave the complete mother-conjecture counterexample goal unresolved.
