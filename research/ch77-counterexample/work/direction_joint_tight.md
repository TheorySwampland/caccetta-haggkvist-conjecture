# Tight covering rows in joint graph optimization

For a search over all digraphs of bounded order and prescribed minimum girth, requiring every weighted outgoing sum to equal one preserves the minimum fractional covering value. This is a statement about free adjacency and support reduction. It is false for an arbitrary fixed graph. The distinction strengthens the proposed [joint optimization diagnostic](direction_separation.md) without fixing an incidence system or imposing a weight denominator.

The [entry mandate](../ENTRY.md) remains the construction of an actual mother-conjecture counterexample. Equality normalization makes a finite search smaller; it supplies no evidence that a counterexample exists in that search.

## Statement and proof

Fix integers \(m\ge g\ge3\). Consider nonempty loopless simple digraphs of order at most \(m\), girth at least \(g\), and no empty outgoing row. For adjacency matrix \(A\), define

\[
\tau(A)=\min\{\mathbf1^Tx:Ax\ge\mathbf1,\ x\ge0\}.
\]

Coordinates exceeding one can be clipped to one without violating a row demand. Each such linear program has a rational optimal extreme point. There are finitely many graphs in the class, and the directed \(g\)-cycle belongs to it, so a global minimum exists.

Choose a globally minimizing graph of minimum order \(k\). Every optimal cover on that graph is positive in all \(k\) coordinates. Otherwise restrict to its nonempty positive support: each retained row still has covering mass at least one, the objective does not increase, and induced restriction cannot lower girth. The restricted graph would be a smaller global minimizer.

At a positive optimal extreme point, no nonnegativity constraint is active. There are only \(k\) outgoing-row inequalities in \(k\) variables. Extremality therefore forces all of them to be tight and linearly independent. Consequently

\[
\det A\ne0,\qquad Ax=\mathbf1,\qquad x>0.
\]

To represent this graph at exactly \(m\) vertices, add \(m-k\) vertices of weight zero. Give each new vertex the outgoing neighborhood of any old vertex, and give no vertex an arc into a new vertex. Each new row has mass exactly one. The new vertices are sources, so no new cycle appears. Thus the minimum over graphs on at most \(m\) vertices is attained by a graph on exactly \(m\) vertices with a cover satisfying

\[
Ax=\mathbf1,\qquad 0\le x\le\mathbf1.
\]

Conversely every such equality cover is an ordinary feasible cover. The two joint minima are therefore equal. Every objective threshold is preserved as well: the inequality search has a feasible point below a threshold exactly when the common global minimum is below that threshold. No positive lower bound on individual weights or fixed expansion denominator is imposed.

A constructive alternative starts with any covered graph, optimizes its cover, takes an optimal extreme point and restricts to its positive support whenever that support is smaller. Reoptimize after each deletion; the objective never increases and girth never decreases. After finitely many deletions a positive optimal extreme point remains, giving the same tight-row conclusion, followed by source padding. The adjacency changes during this argument. One cannot obtain the result merely by deleting selected edges at unchanged weights.

The smallest global minimizer also has a strictly positive unique optimal dual. Complementary slackness and invertibility give \(y=A^{-T}\mathbf1\ge0\). If \(y_i=0\), let \(d=A^{-1}e_i\). Then \(\mathbf1^Td=y_i=0\); because \(d\ne0\), it has both positive and negative coordinates. For \(t\ge0\),

\[
A(x+td)=\mathbf1+te_i\ge\mathbf1,
\qquad \mathbf1^T(x+td)=\mathbf1^Tx.
\]

Increase \(t\) to the first zero coordinate. This produces an optimal cover of smaller support, a contradiction. Hence \(y>0\), and every optimal primal has all rows tight and equals \(A^{-1}\mathbf1\). This last rigidity claim concerns a minimum-order global minimizer; it is not imposed on the padded search and is not needed for the pilot.

The support and basic-solution reasoning is related to the minimal-counterexample argument in [St-Louis, Gendron and Hertz, Theorem 6, author version dated December 2, 2009](https://www.gerad.ca/~alainh/Caccetta.pdf). The bounded-order optimization, explicit padding and fixed-graph distinction above are the formulation used here. No novelty claim is made.

## A fixed-graph countercontrol

Take six vertices with outgoing rows

```text
0: 1,2
1: 2
2: 3
3: 4
4: 0
5: 1
```

This graph has girth four. Its five singleton rows force \(x_0,x_1,x_2,x_3,x_4\ge1\), so its exact optimum is five, attained by \((1,1,1,1,1,0)\). A matching dual is \((0,1,1,1,1,1)\). The row-zero sum is two. The equality system is infeasible: rows one and five force \(x_2=x_1=1\), while row zero would require \(x_1+x_2=1\).

Delete zero-weight vertex five and reoptimize. The five-vertex graph has optimum four, with primal \((1,0,1,1,1)\) and dual \((0,1,1,1,1)\). Deleting its zero-weight vertex leaves the directed four-cycle on original labels \(0,2,3,4\). Its all-one primal and dual have value four. Padding that cycle with two zero-weight sources copying one cycle row gives an equality-covered graph on six vertices, still of girth four.

The [checker](direction_joint_tight.py) and [record](direction_joint_tight.json) verify these exact primal/dual certificates, girths and padding. They are controls of the quantifiers, not a graph search or a new benchmark. Independent reviews accepted the complete proof. The equality constraint still has the weak uniform fractional-arc relaxation described in the [potential formulation assessment](direction_joint.md); no claim of a stronger linear relaxation is made.
