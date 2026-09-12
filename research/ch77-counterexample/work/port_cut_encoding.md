# Coupling cycle visits to ownership counts

A necessary integer count formulation can retain every shortest-cycle type order while coupling row capacity, two-edge return restrictions, and the existing type-cycle return bounds. It is weaker than a point-line-compatible ownership. No count feasibility solve, target CNF, or 144-owner search was performed.

The inexpensive cut consequence below independently excludes the second of the two girth-fourteen forms in [port_geometry.md](port_geometry.md). Its generalization adds no exclusion at girth twelve or thirteen. A separate symmetric exception filter removes 100 of the 2,143 prior girth-twelve visit profiles. These are local diagnostic results; stronger geometric filters developed separately supersede their profile counts.

## A count representation preserving all cycle orders

Use the complete eight-block family of [direction_alternative.md](direction_alternative.md), with field orders \(q_i\), block orders \(d_i=q_i^2+q_i+1\), and an actual shortest cycle \(C\) of length \(g\ge12\). Let \(c_i=|C\cap V_i|\), where \(0\le c_i\le3\), and define:

* \(n_{ij}\): owners in output block \(i\) assigned rows targeting block \(j\).
* \(p_{ij}\): edges of \(C\) from a point of type \(i\) to a point of type \(j\).
* \(a_{ij}\): outside owners in block \(i\) assigned rows with no out-neighbor on \(C\).
* \(b_{ij}\): outside owners in block \(i\) assigned rows with at least two out-neighbors on \(C\).

All arrays are nonnegative integers. Their exact margins and disjointness requirements are

\[
\sum_jn_{ij}=\sum_jn_{ji}=d_i,\qquad
\sum_jp_{ij}=\sum_jp_{ji}=c_i,
\qquad p_{ij}+a_{ij}+b_{ij}\le n_{ij}.
\tag{1}
\]

The support of \(p\) must be connected on the visited types. Together with balanced margins, this is exactly the condition for an Euler circuit through all its indexed transitions. Reading its vertex types gives a cyclic word with precisely \(c_i\) occurrences of type \(i\). Conversely every type word gives such a matrix. Thus no cyclic order or reversal is discarded. Different words can have the same \(p\); constraints requiring more order information cannot be inferred merely from its margins.

Each cycle predecessor row has exactly one cycle head. The numbers of zero-head and multiple-head row identities in block \(i\) are

\[
Z_i=(d_i,q_i+1,1,0)_{c_i},\qquad
m_i=
\begin{cases}
0,&c_i=0,1,\\
q_i^2-q_i,&c_i=2,\\
d_i-3,&c_i=3.
\end{cases}
\]

Therefore

\[
\sum_i a_{ij}=Z_j,\qquad
\sum_i b_{ij}=m_j.
\tag{2}
\]

The same local geometry counts exactly \(Z_i\) outside owners with no cycle predecessor and \(m_i\) outside owners with at least two cycle predecessors. Write \(Z=\sum_iZ_i\), \(M=\sum_i m_i\), and \(z_i=\sum_jb_{ij}\). The set \(H\) of all owners counted by \(b\) has size \(M\), with \(|H\cap V_i|=z_i\). It is not restricted to tripled-block rows.

These arrays retain every original row identity through its count class and every owner through its type count. They do not identify which point or line realizes a count. In particular (1)–(2) are not sufficient for a graph.

## Return and exception coupling

For a doubled type, put \(\delta_i=p_{ii}\). Connectedness implies \(\delta_i\in\{0,1\}\), and \(\delta_i=1\) means its two cycle points are consecutive. The two-edge return window permits two exceptional kinds of outside internal owner:

* \(\alpha_i\): one cycle predecessor and at least two cycle heads.
* \(\beta_i\): at least two cycle predecessors and one cycle head.

Both require a doubled type with consecutive cycle points. They are disjoint. There is already one internal cycle owner when \(\delta_i=1\), and girth at least four permits at most two internal owners in total. Hence

\[
\alpha_i+\beta_i\le\delta_i.
\tag{3}
\]

For every other type set \(\alpha_i=\beta_i=0\). The row classes give the additional necessary constraints

\[
\begin{aligned}
\alpha_i&\le b_{ii},\\
\beta_i&\le n_{ii}-p_{ii}-a_{ii}-b_{ii},\\
z_i&\le Z_i+\alpha_i,\\
\sum_j a_{ij}&\ge m_i-\beta_i,\qquad n_{ii}\le2.
\end{aligned}
\tag{4}
\]

For a tripled type, the last row sum is exactly \(d_i-3\), because all its outside owners must have zero cycle heads. Summing (2) and (4) forces both \(\sum_i\alpha_i\ge M-Z\) and \(\sum_i\beta_i\ge M-Z\). Thus

\[
2\max(0,M-Z)\le\sum_{i:c_i=2}p_{ii}
\le|\{i:c_i=2\}|.
\tag{5}
\]

This is the symmetric capacity observation developed independently by the parent agent, now expressed in the same ownership arrays. A singly visited type \(i\) has a unique successor type \(j\) specified by \(p_{ij}=1\). If \(c_j=2\), also require \(\sum_k a_{ik}\ge q_i^2-q_j-2\); if \(c_j=3\), require \(\sum_k a_{ik}\ge q_i^2-3\), by the single-boundary argument in [port_geometry.md](port_geometry.md).

There is a further exact order-dependent demand for rows avoiding \(C\cup H\). In a tripled type, \(p_{ii}\) is the number of consecutive pairs among its three cycle points. The owners with three cycle predecessors, and those with a nonconsecutive predecessor pair, cannot point to \(H\): a three-edge excursion cannot connect these entries to two cycle heads. Their number is

\[
E_i(p)=
\begin{cases}
(q_i-1)(q_i+2-p_{ii}),&c_i=3,\\
(q_i^2-q_i)(1-p_{ii}),&c_i=2,\\
0,&c_i=0,1.
\end{cases}
\tag{6}
\]

For example, the tripled expression counts \((q_i-1)^2\) owners with three entries and \(q_i-1\) owners for each of the \(3-p_{ii}\) nonconsecutive pairs. All these owners already require zero-head rows. Counts \(f_{ij}\) for their row allocation must therefore satisfy

\[
0\le f_{ij}\le a_{ij},\qquad
\sum_jf_{ij}=E_i(p),\qquad
\sum_if_{ij}\le U_j(z_j).
\tag{7}
\]

Here \(U_j(z)\) bounds the number of row identities avoiding \(C\cup H\):

| \(c_j\) | Upper bound \(U_j(z)\) |
|---|---|
| 0 | \(d_j\) at \(z=0\); \(q_j+1\) at \(z=1\); one at \(2\le z\le q_j+1\); zero thereafter |
| 1 | \(q_j+1\) at \(z=0\); one at \(z=1\); zero thereafter |
| 2 | One at \(z=0\); zero otherwise |
| 3 | Zero |

For \(c=1\), all \(H\) points lie on the excluded predecessor line, which omits the cycle point. For \(c=2\), every possible \(H\) point lies off the line through the two cycle points. These facts give the sharper middle rows of the table; a bound based only on \(|C\cup H|\) would lose them.

The existing [type-cycle recurrence](port_type_control.md) can additionally be applied to \(n\): for every simple type cycle and starting layer, iterate its exact lower-bound functions around all complete laps of length less than \(g\). Reaching the full starting pool is forbidden. Also impose the three-owner and four-owner cycle consequences from [port_expansion.md](port_expansion.md): flows at least three on a length-\(k\) type cycle require \(3k\ge g\), and a flow at least four on such a cycle with \(k\ge2\) requires \(2k\ge g\). These tests remain necessary, rather than a complete characterization of return-free ownership.

There is a useful limitation before implementing any model. Every favorable diagonal value \(p_{ii}=c_i-1\) is simultaneously realizable: arrange each type's cycle points consecutively, then cycle once through the visited types. This minimizes (6), maximizes the doubled-type exception allowance, and maximizes their allowed \(H\) capacities. Thus the diagonal refinements alone cannot improve the uniform \(H/E\) profile relaxation. Improvement requires their coupling to \(n,a,b,f\), return constraints, or additional geometry. No claim of a feasible assignment to those arrays has been made.

## An independent girth-fourteen cut exclusion

Let \(A\) be the visited types, \(U\) the unvisited types, and let \(B_i\) be the order-independent forced zero-head-owner bound from the geometry note. Put

\[
L=\sum_iB_i-\sum_{i\in A}Z_i,\qquad
K=\sum_{j\in U}d_j-L.
\]

At least \(L\) owners cross from \(A\) to row types in \(U\). Equal row and column margins force the same total reverse flow, so at most \(K\) owners in \(U\) receive row types in \(U\). Every visited type has outgoing cut flow at least \(B_i-\sum_{A}Z_i\); every unvisited type \(j\) has outgoing cut flow at least \(d_j-K\).

Write \(a=|A|\), \(u=|U|\). If these bounds exceed \(2u\) and \(3a\), respectively, every visited type has an outgoing cut entry at least three, and every unvisited type has one at least four. Choose one such arc at each type. The resulting bipartite directed graph has a directed cycle of length at most \(2\min(a,u)\), with a flow at least four. The expansion lemma forces an actual cycle of length at most \(4\min(a,u)\). The same argument works with the thresholds three and four exchanged.

In the second girth-fourteen profile

\[
(3,3,3)\mid(0,0,0,2,3),
\]

there are five visited and three unvisited types. The minimum visited cut flow is nine, and the minimum unvisited cut flow is sixteen: \(L=58\), \(K=5\), and the sole visited zero-head row accounts for the one-row allowance. Thus the selected type cycle gives an actual cycle of length at most twelve, contradicting girth fourteen. This excludes all twenty labeled profiles of this form without a count solver.

The first form has a doubled order-13 type whose cut quota can be only four. The chosen-arc argument can terminate there and does not exclude that form. The separate geometric proof treats both forms; this independent proof is retained with its narrower scope.

## Exact diagnostic and stopping point

[port_cut_encoding.py](port_cut_encoding.py) enumerates all \(4^8\) visit vectors using integer arithmetic. Among the earlier strengthened-capacity survivors, it obtains:

| Girth | Prior profiles | Pass scalar (5) | Rejected by the coarse cut argument |
|---|---:|---:|---:|
| 12 | 2,143 | 2,043 | 0 |
| 13 | 360 | 360 | 0 |
| 14 | 50 | 50 | 20 |

These columns apply the two new filters separately to the same prior set. They do not claim that any surviving profile is realizable, and they do not incorporate the stronger return-capacity filters developed elsewhere.

The checker also enumerates every balanced \(3\times3\) transition matrix of margins \((2,2,2)\) and every corresponding six-position type word. The connected balanced matrices agree exactly with those realized by words. A disconnected balanced matrix is retained as a strict negative control: margins alone do not specify one cycle.

[port_cut_encoding.json](port_cut_encoding.json) records every rejection certificate, the control counts, elapsed time, and source/input hashes, including this interpretation note. Reproduce only this diagnostic from the research unit:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/port_cut_encoding.py
~~~

The count-model expansion stops here because the parallel geometric return-capacity analysis supplies stronger necessary conditions and may settle the remaining profiles directly. No solver status, count-family infeasibility, or target graph is asserted by this batch.
