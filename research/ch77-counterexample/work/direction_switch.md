# Directed block reflection

A simultaneous incidence switch preserves every directed closed-walk count while allowing the outgoing covering optimum to change. The fixed calibration below lowers that optimum from \(9/2\) to \(25/6\), with girth four in both graphs. After their prescribed positive supports are expanded to the same minimum outdegree six, their orders are respectively 27 and 25. Both graphs also contain an induced directed four-cycle of cover four. Consequently this is a cost-response calibration of an operator, not an improvement of the best retained girth–cover tradeoff and not a counterexample.

## Source and independent scope

Godsil–McKay switching is an established spectral construction. A primary reference is Aida Abiad, Andries E. Brouwer and Willem H. Haemers, [*Godsil-McKay switching and isomorphism*, arXiv:1406.4170v1](https://arxiv.org/abs/1406.4170v1), submitted 16 June 2014, accessed 12 September 2026. The paper studies the preservation of adjacency spectrum and possible isomorphism of the resulting undirected graphs. The directed block calculation, covering transport condition and explicit calibration below are derived here; no novelty claim is made.

This brief began from ENTRY before reading the historical direction catalogue. Its initial total-order idea overlapped the existing majority lane and was not rerun. A later keyword check found no earlier Godsil–McKay or cospectral switching construction in the unit. The present operator uses similarity, unlike the existing arbitrary row-ownership permutation, which need not preserve a single return length.

## Exact adjacency rule

Let \(X\) be an independent vertex set of positive even size \(k\). Write the adjacency matrix, with rows indexing sources, as

\[
A=\begin{pmatrix}0&B\\ C&D\end{pmatrix}.
\]

Require every column of \(B\) and every row of \(C\) to have either \(0,k/2\), or \(k\) ones. There is no regularity requirement on \(D\), the outside induced graph. Put

\[
Q=\frac2kJ-I,\qquad S=\operatorname{diag}(Q,I),\qquad A'=SAS.
\tag{1}
\]

Because \(Q^2=I\), \(Q\mathbf1=\mathbf1\), and multiplication by \(Q\) fixes an all-zero or all-one incidence vector while complementing a half-one vector, \(A'\) is again a zero-one adjacency matrix. Its rule is concrete: complement every half-sized set of arcs from \(X\) into one outside vertex, and every half-sized set of arcs from one outside vertex into \(X\), simultaneously. Keep all other arcs. In particular, the outside rows may change together with all rows in \(X\); no cyclic order, fixed return gate or vertex-transitive parent is required.

The zero diagonal is preserved: both induced diagonal blocks are unchanged. For every positive integer \(\ell\),

\[
\operatorname{tr}((A')^\ell)=\operatorname{tr}(A^\ell).
\tag{2}
\]

For a nonnegative adjacency matrix, this trace counts closed walks. The smallest positive length with a nonzero count is exactly the directed girth. Hence (1) preserves actual girth, including acyclicity, and preserves absence of digons. This return guarantee concerns the complete graphs; it need not transport a particular induced support.

The degree vector changes by

\[
d'_v=2\overline d_X-d_v\quad(v\in X),\qquad d'_v=d_v\quad(v\notin X),
\tag{3}
\]

where \(\overline d_X=k^{-1}\sum_{v\in X}d_v\). Thus a constant degree vector is fixed. A graph with both degrees constantly \(r\) has \(\tau=n/r\) before and after the switch, certified by the unchanged uniform primal and dual vectors. Such a parent cannot provide a covering gain.

## Cover transport obstruction

Let \(x,y\ge0\) be exact optimal primal and dual certificates for \(A\):

\[
Ax\ge\mathbf1,\qquad A^{\mathsf T}y\le\mathbf1,
\qquad \mathbf1^{\mathsf T}x=\mathbf1^{\mathsf T}y=\tau(A).
\]

Write their nonnegative slacks as \(p=Ax-\mathbf1\) and \(q=\mathbf1-A^{\mathsf T}y\). If

\[
Sx\ge0,\quad Sy\ge0,\quad Sp\ge0,\quad Sq\ge0,
\tag{4}
\]

then \(Sx,Sy\) are primal and dual certificates for \(A'\) with the same common objective, so \(\tau(A')=\tau(A)\). Indeed, their slacks are exactly \(Sp,Sq\), and \(\mathbf1^{\mathsf T}S=\mathbf1^{\mathsf T}\).

There is a stronger one-sided screening rule when only a decrease is sought: \(Sy\ge0\) and \(Sq\ge0\) alone imply \(\tau(A')\ge\tau(A)\), because they transport the old optimal dual. Conversely, \(Sx\ge0\) and \(Sp\ge0\) imply \(\tau(A')\le\tau(A)\). A strict gain must therefore fail the dual transport test for every old optimal dual certificate. If \(A^{\mathsf T}y=\mathbf1\), this necessary failure is simply a negative coordinate of \(Sy\).

For any nonnegative vector \(z\), the only condition to check is

\[
\max_{v\in X}z_v\le\frac2k\sum_{v\in X}z_v.
\tag{5}
\]

When both old certificates are tight, \(Ax=\mathbf1\) and \(A^{\mathsf T}y=\mathbf1\), the two slack tests disappear. Nonnegativity of the two transported certificates alone proves invariance. A covering improvement therefore requires failure of at least one applicable test for every old optimal certificate pair. Failure is necessary, not sufficient. This supplies a named gain requirement before any target optimizer is considered, and explains why the prior uniform positive-core constructions are irrelevant parents for this operation.

For ordinary transposition, tight primal and dual certificates already imply equal cover without a block-reflection hypothesis: exchange \(x\) and \(y\). This was recorded in the [core-contraction note](direction_core_contraction.md). The calibration below has zero optimal coordinates and slack full rows, so that previous equality does not apply to its sixteen-vertex parents. After selecting its respective positive supports, all rows become tight, but these are different vertex sets; transposition does not identify one selected support with the other.

## Fixed calibration domain

The only selected computation is reconstruction and exact checking of the following prescribed pair, their prescribed supports, their degree-six expansions, and one four-cycle in each. Its cap is 60 seconds. There is no parent enumeration, parameter sweep, optimizer, or target search. The [standard-library checker](direction_switch.py) records complete adjacency data and rational primal/dual certificates in [the result](direction_switch.json).

Let \(Y=\{q_1,q_2,q_3,q_4\}\). The twelve vertices in \(X\) have the following labels and subsets \(R_x\subset\{1,2,3,4\}\):

| Vertex | Index | Subset \(R_x\) |
| --- | --- | --- |
| \(s_i\) | \(1\le i\le3\) | \(\{i\}\) |
| \(t_a\) | \(1\le a\le3\) | \(\{1,2,3\}\) |
| \(p_{ia}\) | \(1\le i\le3,\ 1\le a\le2\) | \(\{i,4\}\) |

The control contains exactly

\[
x\to q_j\iff j\in R_x,\qquad q_j\to x\iff j\notin R_x.
\tag{6}
\]

Both parts are independent. For each \(j\), precisely six of the twelve sets contain \(j\), so (1) applies with \(k=12\). In this special pair the switched graph is the complete converse \(A'=A^{\mathsf T}\). Transposition itself always preserves spectrum; this calibration does not show an advantage of non-converse switching. The general rule (1) has a broader domain because it preserves arbitrary outside arcs \(D\).

Both sixteen-vertex graphs are strongly connected. In the control, for any distinct \(q_a,q_b\), choose an \(x\) with \(b\in R_x\) and \(a\notin R_x\). If \(b\le3\), choose \(s_b\). If \(b=4\), choose \(p_{i1}\) with \(i\ne a\). This gives a two-edge path \(q_a\to x\to q_b\). Every \(X\) vertex has a nonempty proper subset, so every vertex communicates with \(Y\). Reversal preserves strong connectivity. Both graphs have girth four: they are oriented and bipartite, and the control contains \(s_1\to q_1\to s_2\to q_2\to s_1\); its reversal belongs to the switched graph.

All omitted certificate coordinates in the next table are zero. A chosen clone index is literal, not a symmetry averaging convention.

| Graph | Primal \(x\) | Dual \(y\) | Common objective |
| --- | --- | --- | ---: |
| Control \(A\) | \(x(s_i)=1/2,\ x(q_i)=1\), \(i\le3\) | \(y(s_i)=1,\ y(q_i)=1/2\), \(i\le3\) | \(9/2\) |
| Switched \(A'\) | \(x(t_1)=2/3,\ x(p_{i1})=1/3,\ x(q_i)=1/2,\ x(q_4)=1\), \(i\le3\) | \(y(t_1)=1,\ y(p_{i1})=1/2,\ y(q_i)=1/3,\ y(q_4)=2/3\), \(i\le3\) | \(25/6\) |

For the control, row \(s_i\) receives primal mass one; row \(t_a\) receives three; row \(p_{ia}\) receives one. Rows \(q_i\), \(i\le3\), receive one from the two other \(s\) vertices; row \(q_4\) receives \(3/2\). For the dual, columns \(q_i\) receive one and column \(q_4\) zero; columns \(s_i,p_{ia}\) receive one, and columns \(t_a\) zero.

For the switched graph, rows \(s_i\) receive two, and every \(t_a,p_{ia},q_j\) row receives one. Its dual column loads are respectively \(1/3\) on \(s_i\), one on \(t_a,p_{ia},q_j\). Thus both displayed primal/dual pairs are valid on all sixteen original rows and columns. Equality of their objectives proves exact optimality without an LP run. The old control primal already violates (5): its total mass on \(X\) is \(3/2\), so the bound is \(1/4\), below \(x(s_i)=1/2\).

## Prescribed support and matched expansion

The control's positive support has six vertices \(\{s_i,q_i:1\le i\le3\}\), with complete rule

\[
s_i\to q_i,\qquad q_i\to s_j\quad(j\ne i).
\]

The switched positive support has eight vertices \(\{t_1,p_{11},p_{21},p_{31},q_1,q_2,q_3,q_4\}\), with complete rule

\[
t_1\to q_4,\quad q_4\to p_{i1},\quad
p_{i1}\to q_j\ (j\ne i,\ j\le3),\quad
q_i\to t_1,p_{i1}\ (i\le3).
\tag{7}
\]

Both supports are strongly connected and have girth four. Their restricted primal and dual certificates are positive and tight, proving that their full covering optima remain \(9/2\) and \(25/6\). This is one explicitly selected optimum for each full graph; no uniqueness or exhaustive support statement is claimed.

Multiply the prescribed primal weights by six and replace each support vertex by that many independent twins, with complete bipartite arcs over each old arc. Every expanded row has exactly six outgoing neighbors because its supported weighted row sum was exactly one. The control has \(3\cdot3+3\cdot6=27\) vertices. In the order \((t_1,p_{11},p_{21},p_{31},q_1,q_2,q_3,q_4)\), the switched multiplicities are \((4,2,2,2,3,3,3,6)\), totaling 25. Clone expansion preserves directed girth. The exact cover difference is \(1/3\), and at matched degree six the order difference is two.

| Retained graph | Order | Minimum outdegree | Girth | Cover | Cover minus \(g-1\) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full control | 16 | 1 | 4 | \(9/2\) | \(3/2\) |
| Full switched graph | 16 | 1 | 4 | \(25/6\) | \(7/6\) |
| Control support | 6 | 1 | 4 | \(9/2\) | \(3/2\) |
| Switched support | 8 | 1 | 4 | \(25/6\) | \(7/6\) |
| Control expansion | 27 | 6 | 4 | \(9/2\) | \(3/2\) |
| Switched expansion | 25 | 6 | 4 | \(25/6\) | \(7/6\) |
| Induced four-cycle in either graph | 4 | 1 | 4 | \(4\) | \(1\) |

The expansion cover values follow by distributing a base certificate across each clone fiber; its dual feasibility follows by the same fiber-sum calculation. The integer slacks \(n-3r\) are nine and seven. Both remain above the degree-six critical control of order 19.

## Strongest calibration obstruction and stopping point

Every viable oriented bipartite graph has cover at least four, even with arbitrary positive rational weights. Given a feasible cover \(x\), let \(p,q\) be its total weights on the two parts. Multiplying each row inequality by its source weight and summing gives

\[
p+q\le\sum_{u\to v}x_ux_v\le pq\le\frac{(p+q)^2}{4}.
\]

The middle bound uses that at most one direction occurs for each cross-part pair. Hence \(p+q\ge4\). The bound remains valid for viable induced subgraphs. Here both full graphs and both selected supports contain induced directed four-cycles, so their best retained cover at actual girth four is already four. The saving \(1/3\) does not improve that common retained control.

For this fixed pair the stronger induced-support scope also closes analytically. Every induced subgraph remains a bipartite tournament. Any cyclic bipartite tournament has a directed four-cycle: on a shortest cycle \(v_0\to\cdots\to v_{2m-1}\to v_0\) of length at least six, the cross-part chord between \(v_0\) and \(v_3\) either gives a directed four-cycle or shortens the chosen cycle by two. Thus every viable induced subgraph of either parent, either support, or either expansion has actual girth four. Their entire viable induced-subgraph envelope therefore has minimum cover exactly four. This conclusion uses the complete bipartite orientation of this calibration and does not apply to the general reflection operator.

The fixed pair proves that an exact switch can lower outgoing cover while leaving all full-graph return counts unchanged. It does not overcome the bipartite floor, nor does its converse special case demonstrate the efficiency of the broader operator. One possible continuation would use an irregular nonbipartite parent, fail the applicable certificate-transport obstruction, and supply a specific cover gain hypothesis. The bipartite bound alone does not exclude a general reflected bipartite parent of girth at least six. No further parent, neighboring bipartite scan or target search is selected by this calibration.

The historical command was `uv run python work/direction_switch.py`, executed from the research unit. Its interpreter version was not recorded and is not inferred from the unit's pin. The checker writes its result unconditionally, so rerunning that command would overwrite execution metadata. Preserve the saved checker and result; a future replay should use a separate temporary copy and output. The recorded execution checks integer-scaled similarity, closed-walk traces, direct girth, strong connectivity, every rational certificate, the two chosen supports, the two expansions, and the two induced four-cycles. It does not solve an optimization problem.

The one recorded run finished in 0.006669 seconds inside the checker, below its 60-second soft cap, with every check passing. The cap is checked at matrix multiplication and graph inspection boundaries; it is not an external process deadline. Exact matrix traces through length sixteen are saved in the result; their first positive entry is 300 at length four. The mathematical derivation and prescribed certificates were independently audited before the run, and the written note and checker received a separate read-only review afterward. The saved result binds the checker SHA-256; the stronger induced-envelope scope and this provenance clarification were added to the note after execution, without rerunning the checker or modifying its result.

The subsequent [sufficient strict-gain lemma](direction_switch_gain.md) turns a negative transported dual coordinate into an explicit feasible covering improvement when the parent is invertible and its transported tight primal is strictly positive. This supplies a conditional quantitative construction rule. The fixed calibration does not satisfy those hypotheses, and no qualifying parent has been found.
