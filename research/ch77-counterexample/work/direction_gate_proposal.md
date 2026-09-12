# Shared destination gate proposal

This note records an analytic construction proposal developed on 2026-09-12. No graph generation, numerical optimization, or search was selected for this proposal. The calculations below are exact elementary derivations. They do not exclude a general construction class and do not produce a CH counterexample.

## Intended mechanism

An acyclic routing scaffold connects several reset gates. Routes to the same destination share suffixes, reducing the weight required to cover their predecessors. Distinct gates have incompatible return lengths, so the construction need not have a single cyclic layer structure. The proposed benefit was to retain the shared destination saving while preventing the optimal support from collapsing to a simple periodic subsystem.

The 23-state example below demonstrates the sharing saving before support reduction, but fails the latter requirement. Its fully specified saturation also fails after an exact support calculation. The small six-state calibration at the end exhibits a sharing saving between two strongly connected graphs that admit positive optimal covers. That weaker fact does not ensure a saving after arbitrary choices of optimal support followed by repeated component reduction and reoptimization; an explicit alternative optimum of its split control collapses to a four-cycle.

## Fixed scaffold

Take portals \(p_0,p_1,p_2\) and states \(x_{j,t}\), with heights

\[
(h_0,h_1,h_2)=(8,7,5),\qquad 1\leq t\leq h_j.
\]

The acyclic scaffold has countdown edges \(x_{j,t}\to x_{j,t-1}\) for \(t\geq2\), together with

\[
\begin{aligned}
p_0&\to x_{1,2},x_{2,5},\\
p_1&\to x_{0,8},x_{2,3},\\
p_2&\to x_{0,5},x_{1,7}.
\end{aligned}
\]

The three reset edges are \(x_{j,1}\to p_j\). Thus there are 23 vertices and 26 edges. Each portal reaches both other portals; every state lies on a portal-to-portal route. The full graph is strongly connected.

The return cost matrix, including the reset at the end of a route, is

\[
K=\begin{pmatrix}
\infty&3&6\\
9&\infty&4\\
6&8&\infty
\end{pmatrix}.
\]

Every two-gate return has length 12. The two three-gate returns have lengths 13 and 23. Consequently the graph has girth 12. The discrepancy \(K_{01}+K_{12}=7\ne6=K_{02}\) rules out an additive assignment of a single phase to these return costs. The gate-interface theorem is recorded separately; this note only uses its elementary cycle decomposition in this fixed instance.

Write \(\tau(D)\) for the minimum total nonnegative vertex weight such that every outgoing neighborhood has weight at least one. Countdown sources force weight at least one on each \(x_{j,t}\) with \(1\leq t<h_j\), giving 17 units. Reset sources force one unit on each portal. These 20 forced coordinates are distinct. Giving them weight one and giving the three top states weight zero is feasible: each portal has an outgoing edge to a forced coordinate. Hence

\[
\tau(D)=20.
\]

## Matched private route control

Replace each of the six routes \(p_i\to p_j\) by its own private path of length \(K_{ij}\), retaining the three common portals. This has

\[
3+\sum_{i\ne j}(K_{ij}-1)=33
\]

vertices, the same return matrix, the same girth 12, and one strongly connected component. Merging private states with the same destination and the same remaining countdown distance produces the 23-state scaffold.

The private paths force one unit on every portal and every internal path state except the first state of each path. This costs \(3+\sum_{i\ne j}(K_{ij}-2)=27\). At each portal, its two private first states have total weight at least one; these three pairs are disjoint and contribute another three units. Assigning one half to all six first states and one to the other 27 vertices is feasible and strictly positive. Thus the private control has \(\tau=30\). Suffix sharing saves exactly ten units before support reduction.

This saving does not yet meet the intended support requirement. Every optimal weighting of the merged graph has zero weight on \(x_{0,8},x_{1,7},x_{2,5}\). In the induced positive support, the unique sink strongly connected component is the 13-cycle using the forward portal order \(0\to1\to2\to0\). Restricting to it gives \(\tau=g=13\). The original ten-unit comparison therefore must not be presented as a saving that survives optimized support and sink-component reduction.

## Fixed saturation

There is a larger, explicit graph on the same 23 vertices whose short returns are still controlled exactly. Put \(x_{j,0}=p_j\), retain every countdown edge \(x_{j,t}\to x_{j,t-1}\) for \(t\geq1\), and add every cross-arm edge

\[
x_{j,t}\longrightarrow x_{k,s}
\quad\text{for }j\ne k,\quad
0\leq t\leq h_j,\quad 0\leq s\leq h_k,\quad
s\geq t+K_{jk}-1.
\]

This saturation need not preserve an acyclic scaffold, so it is a separate construction with a direct certificate. On a closed walk, every countdown decreases depth by one and every cross-arm edge increases depth by at least \(K_{jk}-1\). Balancing the total depth change shows that the walk length is at least the sum of the \(K_{jk}\) over its cross-arm transitions. The arm labels form a closed walk in the three-gate graph, whose minimum return cost is 12. The original length-12 cycles remain. Therefore the saturated graph has girth exactly 12.

Ten singleton outgoing neighborhoods force weight one on

\[
\{x_{0,5},x_{0,6},x_{0,7}\}
\cup\{x_{1,2},x_{1,3},x_{1,4},x_{1,5},x_{1,6}\}
\cup\{x_{2,3},x_{2,4}\}.
\]

The outgoing neighborhoods of \(x_{0,5},x_{1,2},x_{2,3}\) are respectively the three pairs

\[
\{x_{0,4},x_{1,7}\},\qquad
\{x_{1,1},x_{2,5}\},\qquad
\{x_{2,2},x_{0,8}\}.
\]

The pairs are disjoint from one another and from the ten forced coordinates, so they force three further units. Giving the ten forced coordinates weight one, the six pair coordinates weight one half, and every other coordinate weight zero covers every outgoing neighborhood. Thus the saturation has \(\tau=13\), two units above its unreduced target \(g-1=11\).

This optimal weighting has positive support

\[
\{x_{0,4},\ldots,x_{0,8}\}
\cup\{x_{1,1},\ldots,x_{1,7}\}
\cup\{x_{2,2},\ldots,x_{2,5}\}.
\]

These 16 states form one strongly connected component. Only the cross-arm directions \(0\to1\), \(1\to2\), and \(2\to0\) survive. Its girth is therefore at least \(3+4+6=13\), and the following cycle realizes equality:

\[
x_{0,4}\to x_{1,6}\to\cdots\to x_{1,1}
\to x_{2,4}\to x_{2,3}\to x_{2,2}
\to x_{0,7}\to\cdots\to x_{0,4}.
\]

The same ten singleton constraints and three disjoint pair constraints remain, proving \(\tau=13\) on this support. Scaling its weights by two yields a blow-up with 26 vertices and minimum outdegree two, with girth 13. Its ratio is exactly \(n/r=13\). The phase discrepancy of the original scaffold is removed by optimal support reduction.

The exact failure is specific: the vertices supporting the reverse gate transitions have zero weight at the optimum. A useful extension would need a mechanism that makes those transitions necessary to a positive optimal support without spending the available cover saving. No such extension is supplied here.

## Split and merge fact

An incoming-arc split replaces a vertex by copies indexed by a partition of its incoming arcs. Every copy inherits the original outgoing arcs. If several vertices are split at once, an original edge \(u\to v\) is routed, from every copy of \(u\), to the copy of \(v\) assigned to that original incoming edge.

This operation preserves directed girth exactly. Every original simple cycle lifts by choosing at each vertex the copy assigned to its preceding edge. Conversely, every cycle of the split graph projects to a closed directed walk of the original graph, which contains a cycle no longer than the projected walk. Looplessness is preserved. Summing the weights of the copies gives a feasible cover of the original graph with the same total weight, proving

\[
\tau(\text{merged graph})\leq\tau(\text{split graph}).
\]

Suffix merging in the control above can be performed through such operations. Girth preservation alone does not imply preservation of a strict cover advantage after support reduction.

## Six-state overlap calibration

Take roots \(a,b,c\), exits \(t_1,t_2,t_3\), scaffold edges

\[
a\to t_2,\qquad b\to t_3,\qquad c\to t_1,
\]

and reset sets

\[
t_1\to\{a,b\},\qquad
t_2\to\{b,c\},\qquad
t_3\to\{c,a\}.
\]

There are no two-cycles; a four-cycle exists. The graph is strongly connected and has girth four. The root constraints force \(w(t_i)\geq1\) for all three exits. Summing the three reset constraints gives \(2(w(a)+w(b)+w(c))\geq3\). This proves \(\tau\geq9/2\); weights \(w(a)=w(b)=w(c)=1/2\) and \(w(t_i)=1\) attain the bound and are all positive.

Split each root into its two incoming-gate copies, writing the incoming gate as a subscript. The exits still each require weight at least one. The three reset neighborhoods become disjoint pairs, each requiring total root-copy weight at least one. Thus the split control has \(\tau\geq6\), attained by weight one on each exit and one half on every root copy. It remains strongly connected, has girth four, and admits a strictly positive optimum. The exact sharing saving between these two full graphs is \(6-9/2=3/2\).

That saving is not robust under alternative optimal supports and subsequent reoptimization. Another optimal cover of the split control gives weight one to \(b_1,b_2,c_3,t_1,t_2,t_3\) and zero to all other copies. The three reset constraints are covered by \(b_1\), \(b_2\), and \(c_3\), respectively. In the induced positive support, the edges are

\[
t_1\to b_1\to t_3\to c_3\to t_1,
\qquad t_2\to b_2\to t_3.
\]

The second path feeds the four-cycle and receives no return. Restricting to the sink strongly connected component yields that four-cycle with \(\tau=g=4\). Repeated support reduction and reoptimization gives the same result: the first reoptimization sets \(w(t_2)=0\) and has total five, after which deleting \(t_2\) allows \(w(b_2)=0\) and total four. By contrast, the merged graph has a unique optimal cover: all three exit weights are one and all three root weights are one half. Hence the merged optimum has full support and does not undergo this reduction. A comparison of the displayed positive optima therefore cannot establish a sharing saving that persists through every optimal-support reduction chain.

The calibration remains an exact example of girth-preserving merging and a strict cover decrease on the full graphs. It is far from the counterexample target \(\tau\leq3\), and no search over its neighbors was proposed.
