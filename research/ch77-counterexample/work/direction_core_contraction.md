# Private-edge contraction

A hypothetical fractional counterexample of minimum order over **all girths** has minimum indegree and outdegree at least two. This is a reduction of the full mother-conjecture task. It does not justify these restrictions in a fixed-girth optimization, a fixed construction family, or every CH77 weighted representation.

## Premise

For a nonempty loopless digraph with no empty outgoing row, let

\[
\tau(G)=\min\{\mathbf1^Tx:Ax\ge\mathbf1,\ x\ge0\}.
\]

The fractional counterexample condition is \(\tau(G)\le g(G)-1\). The positive-support expansion gives a counterexample to the mother conjecture from any rational feasible vector satisfying this inequality. The equivalence and minimum-order positivity/nonsingularity argument are established in St-Louis, Gendron and Hertz, Theorem 6, printed pages 4–6 of the [author manuscript dated December 2, 2009](https://www.gerad.ca/~alainh/Caccetta.pdf). Its full relevant proof was reread for this note. The contraction argument below is derived here; no novelty claim is made.

Assume a fractional counterexample exists and choose one with the fewest vertices, allowing its girth to vary. Every optimal cover is positive, since deleting its zero coordinates and their row demands would give a smaller counterexample. The extreme-point argument in the [tight-row note](direction_joint_tight.md) then yields an invertible adjacency matrix and positive vectors

\[
Ax=\mathbf1,\qquad A^Ty=\mathbf1,\qquad
\mathbf1^Tx=\mathbf1^Ty=\tau(G).
\]

The positive-dual argument applies here too: if the uniquely determined optimal dual had a zero coordinate, a direction of constant objective would lead to a feasible cover with a zero coordinate. This contradicts minimum order. These prerequisites hold for a minimum-order counterexample, rather than for every graph with a favorable feasible cover.

Every loopless covered graph on \(k\ge2\) vertices satisfies \(\tau\ge k/(k-1)>1\): writing \(T=\sum_v x_v\), each outgoing row omits its own vertex and hence implies \(T-x_u\ge1\); sum over \(u\). Thus girth two cannot support a fractional counterexample, and the chosen graph has girth at least three.

## Exact contraction

Suppose \(N^+(u)=\{v\}\). Tightness gives \(x_v=1\). Any other row containing \(v\) would, by positivity of all coordinates and tightness, also equal \(\{v\}\). Invertibility excludes duplicate rows. Therefore \(u\) is the unique predecessor of \(v\), and the dual equation at column \(v\) gives \(y_u=1\).

Delete \(v\), retain the name \(u\), and replace the outgoing row of \(u\) by the old outgoing row of \(v\). All other rows remain unchanged. Call the resulting graph \(G'\). No old row other than \(u\)'s contained \(v\). The new row does not contain \(u\), because \(v\to u\) would have been a digon. It also does not contain \(v\), since the original graph was loopless. Consequently \(G'\) is simple and loopless with no empty row.

Let \(x'\) be \(x\) with coordinate \(v\) removed. Let \(y'_u=y_v\), and retain \(y'_w=y_w\) at every other surviving vertex. Direct substitution gives

\[
A'x'=\mathbf1,\qquad A'^Ty'=\mathbf1,\qquad
\mathbf1^Tx'=\mathbf1^Ty'=\tau(G)-1.
\]

For the dual identity, the old \(u\)-row contributed only to the deleted column; the contribution of the old \(v\)-row is transferred to the new \(u\)-row with its old coefficient \(y_v\). Thus

\[
\tau(G')=\tau(G)-1.
\]

Expansion of \(\det A\) along its singleton \(u\)-row shows that \(A'\), up to row order, is the corresponding invertible minor. The positive tight certificates and nonsingularity survive the contraction.

A simple cycle of \(G'\) avoiding \(u\) was already a cycle of \(G\). A simple cycle through \(u\) lifts to a simple cycle by replacing its outgoing edge \(u\to w\) with \(u\to v\to w\). Hence

\[
g(G')\ge g(G)-1.
\]

If \(G\) were a counterexample, then

\[
\tau(G')=\tau(G)-1\le g(G)-2\le g(G')-1,
\]

contradicting minimum order. The argument includes the possible girth-two output: that case would contradict the universal strict lower bound \(\tau>1\).

## Consequence and scope

The chosen minimum-order counterexample has minimum outdegree at least two. Its transpose has the same girth and exact optimum: \(y\) is a tight primal for \(A^T\), and \(x\) is a matching dual. Applying the same contraction to the transpose proves minimum indegree at least two. In this positive tight setting, a coordinate equal to one is equivalent to a private edge, so every coordinate of both certificates is strictly between zero and one.

Shen's published bound is \(g\le\max\{\lceil k/r\rceil,2r-2\}\) for minimum outdegree at least \(r\). At \(r=2\), this gives \(g\le\lceil k/2\rceil\), and therefore

\[
k\ge2g-1.
\]

The bound and its hypotheses were checked in the [primary publisher abstract](https://www.sciencedirect.com/science/article/pii/S0012365X99003234), *Discrete Mathematics* 211 (2000), 167–181, DOI 10.1016/S0012-365X(99)00323-4. The browser's direct fetch returned 403, but its indexed primary abstract displayed the complete bound. An independent reviewer also read the stronger primary Theorem 2 and proof in Shen, [*Short Cycles in Digraphs with Local Average Outdegree at Least Two*](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v10i1r26/pdf/), *Electronic Journal of Combinatorics* 10 (2003), R26.

Combining this with the cycle-cover argument in the [core note](direction_core.md), a globally minimum counterexample with \(k<2g\) must have exactly \(k=2g-1\) vertices and a Hamiltonian cycle. At girth twelve this conditional minimum-core regime has order 23. It does **not** exclude a girth-twelve fractional counterexample on fewer vertices: contraction could instead lead to a smaller counterexample of lower girth. No old fixed-girth SAT result is strengthened by this argument.

## Exact control

The [checker](direction_core_contraction.py) verifies two complete examples and all their contracted cycles. A directed four-cycle contracts to a directed three-cycle; both exact covering value and girth drop by one. The published five-vertex Figure 2 graph has primal \((1,1,1,3,2)/3\), dual \((1,1,1,2,3)/3\), and optimum \(8/3\). Contracting its private edge \(4\to3\) leaves four vertices with matching positive certificates of value \(5/3\) and girth two. This nonuniform control makes the loss of fixed girth explicit. Neither graph is a counterexample.

The [result](direction_core_contraction.json) binds this note, the checker and the independent graph verifier. It retains both complete adjacencies, exact primal/dual sums, determinants, and the lift of every contracted simple cycle. No optimization solver or graph search is used. The general argument requires mathematical review in addition to these finite controls.
