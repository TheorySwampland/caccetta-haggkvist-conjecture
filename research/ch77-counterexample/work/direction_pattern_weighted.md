# Weighted transfer of the forbidden-pattern theorem

A nonempty oriented triangle-free graph with nonempty outgoing rows that avoids all three of Razborov's forbidden induced patterns has ordinary covering optimum strictly greater than three. Therefore a weighted counterexample at the threshold \(\tau\le3\) must contain at least one of these patterns **on its retained positive support**. The implication is one-way and does not make a containing graph promising.

## Primary input and pattern property

Theorem 3.1 of [Razborov, arXiv:1107.2247v2](https://arxiv.org/pdf/1107.2247v2), printed page 7, states that an oriented graph on \(N\) vertices with no directed triangle and no induced copy of any of the three Figure 1 patterns has a vertex of outdegree at most \((N-1)/3\). The three patterns must all be absent. The theorem does not assert the same conclusion when just one of them is absent.

The [pattern transcription](direction_pattern.md) preserves the exact labels and arrows from Figure 1. With those labels, their outgoing rows are

~~~text
Twisted Circle: [[1,3], [2], [3], []]
In-Pendant:    [[1,2], [2], [], [1]]
Out-Pendant:   [[1,2], [2,3], [], []]
~~~

The saved primary PDF's figure was independently inspected at high resolution. In particular, each pendant includes the upper horizontal arc. The theorem statement and all-absent quantifier were read separately.

Two distinct nonadjacent vertices are false twins when their incoming and outgoing adjacencies to every other vertex agree. None of the three patterns has such a pair. The [exact checker](direction_pattern_weighted.py) verifies every nonadjacent pair and retains an explicit vertex and direction distinguishing it. This weaker property suffices below; a claim about every kind of graph module is unnecessary.

## Independent-fiber expansion

For a digraph \(G\) and positive integers \(w_v\), replace each vertex \(v\) by an independent fiber of \(w_v\) vertices. Put every arc from one fiber to another exactly when the corresponding base arc is present.

Suppose an induced copy of one of the patterns appeared in the expansion. If two pattern vertices lay in the same fiber, they would be nonadjacent and have identical incoming and outgoing adjacency to the other vertices of that copy. They would be false twins in the pattern, which is impossible. Thus the four vertices occupy distinct fibers, and their base vertices induce the same pattern in \(G\).

Consequently expansion preserves simultaneous absence of the three patterns. Taking an induced support also preserves their absence. Orientedness is preserved by both operations. A triangle in the expansion would occupy three distinct fibers and project to a triangle of the base, so triangle-freeness is preserved too.

## Covering consequence

Use the ordinary covering problem

\[
\tau(G)=\min\{\mathbf1^Tx:A_Gx\ge\mathbf1,\ x\ge0\}.
\]

If it is feasible, a rational optimum exists because its coefficients are rational and coordinates can be clipped at one. Suppose for contradiction that \(\tau(G)\le3\). Let \(S\) be the positive support of an optimal rational vector. Every surviving row is still covered using only \(S\), so \(G[S]\) has no empty outgoing row. It retains triangle-freeness and all three pattern exclusions.

Choose a positive integer \(d\) clearing the denominators and expand each \(v\in S\) into \(dx_v\) independent copies. The resulting graph has

\[
N=d\sum_{v\in S}x_v\le3d,
\qquad \delta^+\ge d.
\]

The preceding argument permits application of Theorem 3.1 to this exact finite graph. Its conclusion gives a vertex with

\[
d^+\le\frac{N-1}{3}<d,
\]

contradicting its minimum outdegree. Therefore \(\tau(G)>3\).

No nonsingularity, unique optimum, positive dual or equality constraint is assumed for the original graph. Only its positive support and ordinary feasible cover enter the construction. The argument is the standard rational expansion implication, with the additional induced-pattern inheritance proved above.

## Search scope

For a hypothetical weighted counterexample with girth at least four, the positive support of every feasible cover of total weight at most three must contain at least one of the three induced patterns. A search restricted to that actual counterexample threshold can use their disjunction as a complete requirement, provided the pattern lives on the retained support. A containing pattern in deleted vertices does not satisfy it.

The theorem proves only a strict lower bound three. It does not justify requiring a pattern when seeking a benchmark improvement in \(3<\tau<10/3\), and it supplies no girth-twelve threshold-eleven exclusion for CH77. A known extremal graph can avoid all the patterns while approaching three from above; the [64-vertex non-circulant control](direction_extremal.md) is an explicit example. No new solver run is selected just because these necessary patterns are now available.

## Exact control

The checker expands a directed four-cycle with fiber sizes \((2,1,3,2)\). The resulting eight-vertex graph has girth four and none of the forbidden patterns. Assigning total mass one to each fiber, uniformly within it, gives matching positive primal and dual certificates of value four. The test checks ordinary row and column masses; the unequal fiber sizes are not themselves asserted to be an optimal base cover.

For each pattern separately, a second tiny control doubles its first vertex. Every induced embedding of that same pattern in the five-vertex expansion uses four distinct fibers. This tests the actual induced-adjacency implication, while the general no-false-twins proof establishes its unrestricted scope. The [saved result](direction_pattern_weighted.json) binds the note, checker, graph verifier and unchanged primary PDF. It records no target graph or optimization solve.
