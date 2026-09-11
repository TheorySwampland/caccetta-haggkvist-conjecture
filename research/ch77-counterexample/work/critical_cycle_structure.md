# Attachment geometry at a critical cycle

A critical transversal \(T\) of size \(g\) does more than force a spanning directed cycle. Short paths outside \(T\) constrain where they can return to that cycle. For the frozen 48-row, 29-owner target, these constraints give a complete parametrization of the possible cycle-row choices and orders, exact individually safe outside-row domains, and a weighted aggregate inequality.

The original choice set remains all 48 projected rows. Only the 29 positive owners are vertices; no condition is imposed on deleted zero-weight owners. The finite row-choice and ownership audits are separate from the proofs here.

## Critical cycle and notation

Let \(G\) be a directed graph of girth at least \(g\ge3\), and suppose every outgoing neighborhood meets a set \(T\) with \(|T|=g\). The [critical-transversal lemma](critical_transversal.md) gives

\[
G[T]=C_g.
\]

Write the cycle as \(t_0\to t_1\to\cdots\to t_{g-1}\to t_0\), let \(\sigma(t_i)=t_{i+1}\), and write \(O=V(G)\setminus T\). Indices on the cycle are taken modulo \(g\).

For an outside vertex \(u\), define its direct cycle heads and cycle predecessors by

\[
A(u)=N^+(u)\cap T,\qquad I(u)=N^-(u)\cap T.
\]

The hypothesis gives \(A(u)\ne\varnothing\). It does not require \(I(u)\ne\varnothing\), nor does it require every outside vertex to be reachable from \(T\).

## Exact return window

Suppose

\[
t_i\to u_0\to u_1\to\cdots\to u_d\to t_j
\]

is a walk whose \(d+1\) internal vertices are outside \(T\), with total length \(\ell=d+2<g\). Repeated outside vertices are allowed. Its forward cyclic advance is

\[
s=(j-i)\bmod g,\qquad 0\le s<g.
\]

Then absence of short cycles requires exactly

\[
\boxed{1\le s\le\ell.}
\tag{1}
\]

If \(s=0\), the walk itself is a short positive closed walk. If \(s>\ell\), append the cycle path from \(t_j\) to \(t_i\), of length \(g-s\). The resulting positive closed walk has length \(\ell+g-s<g\). Either case contains a forbidden simple cycle. Conversely, if \(1\le s\le\ell\), this particular return along the cycle has length at least \(g\). The converse concerns this return only, not all cycles in the graph.

For fixed entrance \(t_i\to u_0\) and outside path to \(u_d\), every head of \(u_d\) must therefore lie in the forward window

\[
A(u_d)\subseteq\{t_{i+1},\ldots,t_{i+d+2}\}.
\tag{2}
\]

Multiple entrances and outside paths impose intersections of these windows. For a pair of outside vertices \(u,v\), only their shortest distance inside \(G[O]\) is needed: its window is contained in every longer applicable window with the same entrance and exit. Distances for which the total excursion length is at least \(g\) impose no restriction through (1).

### Complete cycle criterion

Suppose \(G[T]=C_g\). Then \(G\) has girth at least \(g\) if and only if both of the following hold:

* \(G[O]\) has no directed cycle shorter than \(g\).
* Every outside excursion of total length less than \(g\) satisfies (1).

Necessity was proved above. For sufficiency, suppose a directed cycle of length \(L<g\) meets \(T\). Split it at its visits to \(T\) into cycle arcs and outside excursions. Each part has a positive modular advance no larger than its length: a cycle arc advances by one, and an excursion satisfies (1). The sum of these advances is a positive multiple of \(g\), since the walk returns to its starting cycle vertex. Therefore

\[
L\ge\sum\text{advances}\ge g,
\]

a contradiction. A cycle not meeting \(T\) is excluded by the first condition.

The outside-cycle condition cannot be omitted merely because every row hits \(T\). The checker preserves the following oriented, strongly connected graph with \(T=\{0,1,2,3\}\):

~~~text
0: 1,4
1: 2
2: 3
3: 0
4: 1,5
5: 1,6
6: 1,4
~~~

Every outside excursion from \(T\) starts at 0 and ends at 1, so every short return satisfies (1). Nevertheless \(4\to5\to6\to4\) is an outside triangle. The graph's transversal number is 4: rows 1, 2 and 3 force columns 2, 3 and 0, and a fourth column is needed to hit row 0; \(T\) itself is a transversal.

## Direct attachments and capacity

For one outside vertex \(u\), set \(d=0\) in (2). Thus

\[
A(u)\subseteq
\bigcap_{t_i\in I(u)}\{t_{i+1},t_{i+2}\}.
\tag{3}
\]

Equivalently, for any fixed nonempty head set \(A\), the permitted cycle predecessors are

\[
E(A)=\bigcap_{t_j\in A}\{t_{j-1},t_{j-2}\}.
\]

Its exact cardinality is

\[
\kappa(A)=|E(A)|=
\begin{cases}
2,&|A|=1,\\
1,&|A|=2\text{ and the heads are consecutive on }C_g,\\
0,&\text{otherwise}.
\end{cases}
\tag{4}
\]

In particular, \(d_T^-(u)\le2\). Two cycle predecessors must be consecutive and force a unique head. Two heads permit a predecessor only when the heads are consecutive, while three or more heads permit no incoming arc from \(T\). A vertex with no cycle predecessor is still allowed to have any nonempty head set.

Because every outside vertex has a direct edge to \(T\), all vertices can reach the cycle. Its strongly connected component is the unique sink component: every other component has an edge toward it. This component consists of \(T\) and exactly the outside vertices reachable from \(T\). Outside feeder components are permitted; treating all outside vertices as immediate or eventual descendants of \(T\) would change the search.

## Cycle-head overlap and complete order coverage

For the frozen target, let

\[
T=\{10,12,17,20,21,38,44,45,47\},
\]

using original column labels. The [support certificate](support_ownership_structure.md) gives 29 positive owners \(P\), the projected rows \(R_i\), and the fact that every one of the 48 rows hits \(T\).

In any girth-nine ownership, each cycle owner has exactly one head in \(T\). As every head has exactly one predecessor on the cycle, a legitimate assignment chooses exactly one available singleton-head row \(r_h\) for each \(h\in T\). The nine head groups are disjoint. Their sizes, in the displayed order, are

\[
4,3,5,3,3,4,2,3,2,
\]

so there are exactly

\[
4\cdot3\cdot5\cdot3\cdot3\cdot4\cdot2\cdot3\cdot2=25920
\]

initial row selections. This counts the cycle rows only, not complete ownerships.

For a selected collection \((r_h)_{h\in T}\), define for each outside positive owner \(u\in P\setminus T\)

\[
J(u)=\{h\in T:u\in R_{r_h}\}.
\]

These labels are the heads of the selected rows containing \(u\), not their still-unknown owners. Once a cycle successor \(\sigma\) is fixed, row \(r_h\) belongs to owner \(\sigma^{-1}(h)\). Consequently \(J(u)=\sigma(I(u))\), and (3) becomes

\[
\boxed{
A(u)\subseteq
\bigcap_{h\in J(u)}\{h,\sigma(h)\}.
}
\tag{5}
\]

This proves two order-independent rejection conditions:

* If some \(|J(u)|\ge3\), the row selection is impossible.
* For each \(J(u)=\{h,k\}\), the two heads must be adjacent in the underlying undirected cycle.

Form a simple undirected overlap graph \(F\) on \(T\) by putting an edge \(\{h,k\}\) for every outside owner with \(J(u)=\{h,k\}\). Repeated occurrences give the same required edge. Any legitimate cycle must contain \(F\), so every vertex of \(F\) has degree at most two and \(F\) has no proper cycle component. A proper cycle component would already use both incident cycle edges at all its vertices and could not connect to the remaining vertices of \(T\).

These conditions are also sufficient for the existence of a cycle order containing the required undirected edges. If \(F\) is the full spanning cycle, there are its two orientations. Otherwise \(F\) is a disjoint union of paths, including isolated vertices. Treat each path as a block, cyclically order the blocks, and independently orient every nontrivial path. This generates every compatible directed cycle: an internal path vertex already uses both required adjacencies, so a compatible cycle must traverse the entire path consecutively.

If there are \(c\) path components, of which \(p\) are nontrivial, the number of directed cycle orders up to cyclic rotation is

\[
(c-1)!\,2^p.
\tag{6}
\]

For example, components of sizes \(4,1,4\) give eight orders. This is an example of the formula, not an assertion about every surviving row selection of the frozen instance.

The construction is complete for the intended ownership search. Every legitimate assignment determines one of the 25920 selections and one of its generated cycle orders. Conversely, every generated pair fixes the nine cycle-owner rows unambiguously by \(\sigma^{-1}(h)\mapsto r_h\). It is then necessary to assign the remaining 20 positive owners injectively to unused rows among the original 48 and check the remaining cycle constraints. Passing the overlap test does not assert that this extension exists.

## Exact outside-row domains and propagation

Initially fix only the nine cycle-owner rows, leaving all outside rows empty. For an outside owner \(u\), a remaining original row \(i\) is individually safe precisely when

\[
u\notin R_i,\qquad
R_i\cap T\subseteq
\bigcap_{h\in J(u)}\{h,\sigma(h)\}.
\tag{7}
\]

When \(J(u)=\varnothing\), the intersection imposes no restriction. Used cycle rows are unavailable by injectivity.

Necessity follows from loops and (5). For sufficiency, adding only \(u\)'s row can create a new simple cycle only through \(u\), because every other outside vertex still has no outgoing row. Such a cycle exits \(u\) to \(T\), follows the cycle, and returns from a predecessor in \(I(u)\). Condition (7) is exactly the return-length restriction. Outside targets other than \(u\) are dead ends at this stage.

There is also an exact domain test after any further partial ownership has been fixed. Assume the partial graph \(D\) has girth at least \(g\), and that unassigned owner \(u\) has no outgoing arcs yet. Adding its entire projected row \(R_i\) is safe if and only if

\[
d_D(v,u)+1\ge g\qquad\text{for every }v\in R_i,
\tag{8}
\]

where unreachable distances are infinite and \(d_D(u,u)=0\). Every new simple cycle must use exactly one outgoing arc of \(u\), followed by a return path already in \(D\). Thus checking all these arcs is sufficient for adding the whole row; one must not infer the same statement for rows at several different owners.

Equation (8), together with unused-row availability, justifies exact necessary domains for each remaining owner. An empty domain excludes that partial case. A set of owners whose domain union has smaller cardinality is a Hall deficiency and also excludes it. If an owner has exactly one row in its domain, every valid completion must use that row; fixing it, removing it from the other domains and recomputing distances preserves every possible completion. These are necessary propagation rules. An injection matching of nonempty domains alone is not a girth certificate.

All rows and paths in these tests are within the positive owner set \(P\). No loopless completion or short-cycle requirement is imposed on the deleted zero-weight owners.

## Aggregate weight restriction

Let \(w_u>0\) be any positive vertex weights. If \(W_i=\sum_{v\in R_i}w_v\) is the weight of a selected cycle-owner row, summing the outgoing weights of the cycle owners gives the exact identity

\[
\sum_{\text{selected cycle rows }i}W_i
=
W(T)+\sum_{u\in O}d_T^-(u)w_u.
\]

Every cycle vertex contributes once through the cycle successor relation. Applying (4) gives the general necessary bound

\[
\sum_i W_i\le W(T)+\sum_{u\in O}\kappa(A(u))w_u.
\tag{9}
\]

For the frozen 48-row incidence, every projected row hits \(T\) in \(m_u\in\{1,2,3\}\) vertices. Since \(\kappa(A(u))\le3-m_u\), (9) implies

\[
\sum_iW_i+\sum_{u\in O}(m_u-1)w_u
\le W(T)+2W(O).
\tag{10}
\]

In the exact integer weights from the support certificate,

\[
W(T)=1631,\qquad W(O)=1684,\qquad W_i\ge441.
\]

Thus every legitimate assignment satisfies

\[
\boxed{\sum_iW_i+\sum_{u\in O}(m_u-1)w_u\le4999,}
\]

or equivalently

\[
\boxed{
\sum_i(W_i-441)+\sum_{u\in O}(m_u-1)w_u\le1030.
}
\tag{11}
\]

Only nine rows occur in the first sums. An order-independent preliminary consequence is \(\sum_iW_i\le4999\). Nonconsecutive double-head rows have capacity zero rather than one, so (9) can be stronger once the cycle order is known.

Replacing weights by one similarly gives

\[
\sum_i(|R_i|-1)+\sum_{u\in O}(m_u-1)\le40.
\]

These inequalities are necessary aggregate checks, not a complete characterization. In particular, a triple-head row is not globally forbidden: it may belong to an outside owner with no incoming arc from \(T\).

## Exact control and scope

The [standard-library checker](critical_cycle_structure.py) and [source-bound result](critical_cycle_structure_result.json) retain all 48 projected row records, their head sets and integer weights, the singleton-head groups, and the numerical constants in (11). No row-choice enumeration is performed by this checker.

Its finite controls include:

* All 2256 endpoint/length cases for the return-window equivalence at \(3\le g\le10\).
* All 1009 nonempty head sets at \(3\le g\le9\), checking the exact predecessor capacity.
* All 10640 partial graphs consisting of a cycle of length three through six and one outside row, checking the individually safe domain, including loop rejection.
* All 1096 undirected graphs on three through five heads, comparing the overlap criterion and path-block count with every directed cycle order.
* A positive graph and the strict outside-triangle control above, demonstrating why outside-only cycles remain a separate condition.

The final run took about 0.090 seconds, below the five-second allocation. No SAT solver, full ownership search, outer incidence search or old-file modification was used.

From the research unit:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run work/critical_cycle_structure.py --output /private/tmp/ch77-critical-cycle-structure-replay.json
~~~

The mathematical fields and input/source hashes should agree with the saved result; elapsed time may differ. These lemmas justify complete finite parametrization and sound pruning of the frozen injection family. Any claim that all resulting cases are excluded requires the separate case enumeration and its independently checked certificates.
