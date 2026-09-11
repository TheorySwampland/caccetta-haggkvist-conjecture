# Fractional improvement for an outregular base

Preserving exact outdegree prevents the uniform fractional covering bound from deteriorating. Unequal indegree excludes the standard circulant's isomorphism class, but does not by itself improve that bound. The following exact criterion separates the two requirements.

## Equality criterion

Let \(A\) be the adjacency matrix of a finite loopless digraph on \(n\) vertices with every outgoing degree equal to \(d>0\). Define

\[
\tau(A)=\min\{\mathbf1^T x:Ax\ge\mathbf1,\ x\ge0\}.
\]

Then \(\tau(A)\le n/d\), with equality if and only if there is a vector \(y\ge0\) satisfying

\[
A^T y=\mathbf1.
\]

Indeed, \(x=\mathbf1/d\) is feasible and has total \(n/d\). The dual maximizes \(\mathbf1^T y\) subject to \(A^T y\le\mathbf1\) and \(y\ge0\). If the displayed equality holds, summing its coordinates gives \(d\mathbf1^T y=n\), so weak duality establishes equality of both optima. Conversely, suppose \(\tau(A)=n/d\), and take an optimal dual vector, which exists by finite linear-programming duality. Its nonnegative slack has total

\[
\mathbf1^T(\mathbf1-A^Ty)=n-d\mathbf1^Ty=0.
\]

Every slack coordinate therefore vanishes. This proves the criterion, including the equivalent statement that strict improvement occurs precisely when the incoming balancing equations have no nonnegative solution.

## Unequal-indegree control

The oriented graph with adjacency rows

~~~text
0: 1 2
1: 2 3
2: 3 4
3: 0 4
4: 0 5
5: 0 1
~~~

has exact outdegree two and indegrees \((3,2,2,2,2,1)\). Nevertheless, \(y=(1,0,1,0,1,0)\) satisfies \(A^Ty=\mathbf1\): the outgoing neighborhoods of vertices 0, 2 and 4 partition the vertex set. Its optimum is consequently \(3=6/2\). This is a control for the LP implication only; it is not a girth-twelve template. An independent reviewer supplied this control and checked the equality criterion.

## Search consequence

An exact-outdegree-seven graph on 78 vertices has \(\tau\le78/7\). Requiring unequal indegrees is a sufficient certificate of nonisomorphism to \(C_{78}(1,\ldots,7)\); it remains an optional restriction and does not establish \(\tau<78/7\). Every candidate still needs an exact covering certificate to determine whether it crosses the counterexample threshold eleven.

An indegree-zero vertex would be especially useful. Deleting it preserves every remaining outgoing degree and cannot create a short cycle. Thus a 78-vertex graph with exact outdegree seven, girth at least twelve and an indegree-zero vertex immediately yields a CH77 counterexample. Equivalently, set the source coordinate of the covering vector to zero and all other coordinates to \(1/7\); every row still has demand one, and the total is eleven. General candidate searches must not discard such vertices through an unjustified positive-indegree constraint.

The [regular repair experiment](regular_repair.md) enforces unequal indegrees but permits indegree zero. No new graph was returned, so the criterion has not yet certified any improvement in that family.
