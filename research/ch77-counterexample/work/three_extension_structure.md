# Three extra steps beyond a fixed four-step backbone

Let \(n\in\{77,78\}\). In a simple loopless directed graph on \(\mathbb Z_n\), require every row to contain the four forward steps \(1,2,3,4\) and exactly three other distinct forward steps. If the graph has directed girth at least twelve, every extra step is at most eighteen at order 77, and at most twenty-two at order 78.

The preceding bounds follow from the independently checked iteration below. A subsequent maximum-step argument, currently being written and independently reviewed, will be kept separate from this iteration. These are necessary conditions on a prescribed-backbone family, not an exclusion of all CH77 graphs or a construction in this family.

## Family and positive lift

Write the three extra steps in row \(u\) as

\[
5\le a(u)<b(u)<h(u)\le n-1.
\]

Thus \(h(u)\ge7\), and \(h(u)=7\) forces \((a(u),b(u),h(u))=(5,6,7)\). Extend these functions periodically to the integers. Every edge lifts to a positive step in \(\{1,2,3,4,a(u),b(u),h(u)\}\). The map \(u\mapsto u+h(u)\) need not be monotone; the proof assumes no monotonicity.

Suppose a lifted directed path has \(k\le11\) edges and total advance \(S\) satisfying

\[
n-4(11-k)\le S\le n.
\tag{1}
\]

The remaining advance \(n-S\), if positive, can be supplied using at most \(11-k\) of the fixed steps \(1,2,3,4\). If it is zero, no additional edge is needed. The resulting closed walk is a simple directed cycle of length at most eleven: every lifted step is positive, the total advance is exactly \(n\), and all vertices before the final endpoint lie at distinct integer positions in an interval of length \(n-1\), hence have distinct residues modulo \(n\).

Consequently, under the no-short-cycle hypothesis, every such path whose advance has first been shown to satisfy \(S\le n\) obeys

\[
S\le n-45+4k.
\tag{2}
\]

This implication does not apply to a path that overshoots \(n\). Applied to one extra edge, whose defining range is below \(n\), it gives

\[
5\le a(u)<b(u)<h(u)\le n-41.
\tag{3}
\]

In particular, the initial global upper bound on \(h\) is 36 at order 77 and 37 at order 78.

## Uniform iteration

Suppose \(h(u)\le M\) for every row, where \(7\le M\le n-41\), and set

\[
K=\min\left\{11,\left\lfloor\frac{49-M}{4}\right\rfloor\right\}.
\tag{4}
\]

For an arbitrary integer starting point \(u\), follow only the largest extra edges:

\[
v_0=u,\qquad v_{i+1}=v_i+h(v_i),\qquad S_k(u)=v_k-u.
\]

For every starting point, induction proves

\[
S_k(u)\le n-45+4k\qquad(1\le k\le K).
\tag{5}
\]

The case \(k=1\) follows from (3). For \(2\le k\le K\), assume the preceding case. The global bound on \(h\) gives

\[
S_k(u)\le n-45+4(k-1)+M
=n-49+4k+M\le n.
\]

The final inequality includes equality: if the advance were exactly \(n\), it would itself give a forbidden cycle. In either case the implication (2) applies and yields (5).

Because each of the other \(K-1\) largest extra steps advances at least seven,

\[
h(u)+7(K-1)\le S_K(u)\le n-45+4K.
\]

The starting row was arbitrary. Therefore the new global bound is

\[
h(u)\le \min\{M,n-38-3K\}\qquad\text{for every }u.
\tag{6}
\]

Repeated application gives the following complete arithmetic chains. A row with equal input and output certifies where this particular iteration stops; it makes no claim that the terminal bound is attainable.

| Order \(n\) | Input \(M\) | \(K\) | Output bound |
| --- | --- | --- | --- |
| 77 | 36 | 3 | 30 |
| 77 | 30 | 4 | 27 |
| 77 | 27 | 5 | 24 |
| 77 | 24 | 6 | 21 |
| 77 | 21 | 7 | 18 |
| 77 | 18 | 7 | 18 |
| 78 | 37 | 3 | 31 |
| 78 | 31 | 4 | 28 |
| 78 | 28 | 5 | 25 |
| 78 | 25 | 6 | 22 |
| 78 | 22 | 6 | 22 |

The bounds apply to every extra step because \(a(u)<b(u)<h(u)\). In particular, restricting all three extra choices to \(\{5,\ldots,18\}\) at order 77, or to \(\{5,\ldots,22\}\) at order 78, preserves every possible girth-twelve graph in the stated family.
