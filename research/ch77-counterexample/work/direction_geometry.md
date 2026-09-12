# Geometry construction

This proposal uses the incidence geometry of a symplectic generalized quadrangle to share outgoing targets globally while preventing directed triangles. The fixed diagnostic is the order-four geometry: 85 vertices, exact indegree and outdegree 10, full-graph weighted cover cost \(17/2\), and a qualifying directed girth of at least 10. This note preserves the pre-execution proposal. The [completed diagnostic](direction_geometry_result.md) and subsequent [full-family obstruction](direction_geometry_obstruction.md) record what happened.

## Definition

Let \(F=\mathbb F_4=\mathbb F_2[a]/(a^2+a+1)\), with the ordered encodings \(0,1,a,a+1\leftrightarrow0,1,2,3\). Addition is bitwise exclusive-or. On \(F^4\), use

\[
B(x,y)=x_0y_1+x_1y_0+x_2y_3+x_3y_2.
\]

A point is a one-dimensional subspace represented by its unique vector whose first nonzero coordinate is 1. Order the 85 representatives lexicographically. A line is the set of five point IDs in a two-dimensional totally isotropic subspace; order lines by their sorted point-ID tuples. These are the points and lines of \(W(3,4)\). The geometric construction and the generalized-quadrangle property are described in [Simeon Ball, *An Introduction to Finite Geometry*, Section 4.3](https://web.mat.upc.edu/simeon.michael.ball/IFG.pdf).

Each point lies on five lines, and each line contains five points. The point-line incidence graph therefore admits a decomposition into five perfect matchings. The initial coloring is fixed by repeatedly finding a perfect matching with an augmenting-path procedure that processes points in increasing ID order and explores still-available incident lines in increasing ID order. The five successive matchings have colors 0 through 4.

For each line, order its five points by their incidence colors. Add an arc from each earlier point to every later point on that line. Any two distinct points share at most one line, so this defines a simple digraph without loops or opposite arcs.

## Degree and cover

A point is incident with every color exactly once. Its outgoing contribution on its color-\(i\) line is \(4-i\), and its incoming contribution is \(i\). Consequently,

\[
n=85,\qquad d^+(v)=d^-(v)=0+1+2+3+4=10.
\]

For the full graph, let

\[
\tau(D)=\min\left\{\sum_vw_v:w_v\ge0,\ \sum_{u\in N^+(v)}w_u\ge1\text{ for every }v\right\}.
\]

Summing all 85 constraints and using indegree 10 gives \(10\sum_vw_v\ge85\). The uniform vector \(w_v=1/10\) attains equality. Hence every coloring in this diagnostic has exactly

\[
\tau(D)=\frac{17}{2}=8.5.
\]

The CH threshold is \(\lceil85/10\rceil=9\). A full graph from this construction qualifies only if its actual directed girth is at least 10. Changing the balanced coloring cannot improve the full-graph cover cost; it can only improve directed return control.

This statement does not determine the best induced support. In particular, zero weights could delete vertices carrying short cycles, and dropping the constraints of deleted vertices is a different optimization problem. A singular adjacency matrix could also admit nonuniform full-cover equality solutions. This diagnostic neither calculates that spectrum nor searches supports, and failure of the full uniform graph must not be reported as a support exclusion.

## Return

Three mutually collinear points span a totally isotropic subspace of dimension at most two, because the form is nondegenerate on a four-dimensional space. Thus every triangle in the point graph lies on one line. Each line is ordered transitively, so a directed triangle is impossible. This proves directed girth at least four for every proper incidence coloring.

A directed cycle can be described by points \(p_0,\ldots,p_{k-1}\) and their joining lines \(L_0,\ldots,L_{k-1}\), where

\[
c(p_i,L_i)<c(p_{i+1},L_i)\qquad(i\bmod k).
\]

This is an exact return criterion. A shortest directed cycle cannot use two consecutive arcs on the same line: transitivity supplies a shortcut. The generalized-quadrangle axiom supplies the exclusion at length three; further directed girth must come from the incidence-color comparisons on longer incidence circuits.

Let \(f_i:P\to L\) be the matching of color \(i\). For each pair \(i<j\), the permutation

\[
\sigma_{ij}=f_j^{-1}f_i
\]

is an outgoing channel of the digraph. A cycle of length \(\ell\) in this permutation is a directed \(\ell\)-cycle, corresponding to a bichromatic incidence circuit of length \(2\ell\). Therefore girth at least 10 requires every cycle in all ten such permutations to have length at least 10.

The selected modification is a **long-cycle factorization** of the incidence graph, obtained by whole-cycle Kempe switches. An ideal perfect 1-factorization would make every union of two matchings a single incidence circuit of length 170. That stronger property is not assumed to exist. The bounded test seeks only the necessary threshold of 20 for bichromatic incidence circuits. Even attaining that threshold leaves coherent returns involving three or more incidence colors; the final graph must receive a complete directed-girth check.

This is a point graph built from a global incidence geometry. The matching description is an analysis of its exact regularity and its return channels; no small base graph or fiber lift is used.

## Sharing

Every target receives arcs from exactly 10 sources. On one ordered line, two source points of colors \(i,j\) share exactly \(4-\max(i,j)\) successors. Two noncollinear source points have five possible common geometric neighbors, of which the line orders select their common successors. Thus targets are reused both within and across lines.

Across all unordered source pairs there are \(85\binom{10}{2}=3825\) source-pair/common-target incidences. Collinear source pairs account for \(85\binom{5}{3}=850\). The other 2975 are spread across 2720 noncollinear source pairs, giving average common-successor count \(35/32\). These identities hold for every balanced coloring; the search does not need to rediscover them.

## Loss and diagnostic

For general prime-power \(q\), replace the characteristic-two form by \(B(x,y)=x_0y_1-x_1y_0+x_2y_3-x_3y_2\) over \(\mathbb F_q\). The same incidence construction then has

\[
n=(q+1)(q^2+1),\qquad r=\frac{q(q+1)}2,\qquad \tau=2q+\frac2q.
\]

The named cost is **incidence expansion**. Any linear incidence system with \(q+1\) points on each line, \(q+1\) lines through each point, and no Berge triangle has at least \(1+q(q+1)+q^3\) points. Starting at a point, there are \(q(q+1)\) distinct points at incidence distance two. There are \((q+1)q^3\) continuations to distance four, none ending in the first two layers, and each endpoint is reached at most \(q+1\) times. The symplectic generalized quadrangle attains the resulting bound.

Consequently, changing geometry while retaining these three incidence requirements cannot reduce this loss. The selected q=4 test instead asks whether longer directed return control can compensate for the fixed cost. It distinguishes a short return confined to two color matchings from a return requiring several colors. This is meaningful at degree 10 even if the final girth remains noncompetitive. No outcome of this bounded search will prove that the factorization family is exhausted.

The execution contract, fixed objective, stopping rule, and artifact boundary are recorded in [the protocol](direction_geometry_protocol.md). The construction code is [direction_geometry.py](direction_geometry.py).
