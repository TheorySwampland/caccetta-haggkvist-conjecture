# Shortest-cycle geometry of the projective port family

Every complete wiring of the three order-13 and five order-21 projective-complement blocks has directed girth at most fourteen. This applies to arbitrary mixed ownership, without fixing a type-flow matrix. It narrows a possible counterexample in this family to girth twelve, thirteen, or fourteen; it does not exclude those three possibilities or produce a wiring.

The bound comes from counting available rows that avoid a shortest cycle. When a projective block contributes three vertices to that cycle, every other owner in the block must receive a row avoiding the entire cycle. A block contributing two vertices also forces many such owners. Full bijective ownership then imposes a capacity inequality.

The base data and ownership convention are those of [direction_alternative.md](direction_alternative.md): a vertex in output block \(V_i\) receives exactly one distinct row, whose outgoing neighborhood is the complement of its assigned line in some output block. The block orders are \(d_i=q_i^2+q_i+1\), with three \(q_i=3\) and five \(q_i=4\). All 144 owners and every original row remain present. No support deletion or restricted row selection is used.

## A shortest cycle and its return window

There is a directed cycle because every row is nonempty. If the girth is at most three, the claimed bound is immediate. Otherwise let

\[
C=(v_0,v_1,\ldots,v_{g-1},v_0),\qquad g\ge4,
\]

be a shortest directed cycle, with indices modulo \(g\). The induced graph on its vertices is exactly this cycle: any extra arc would close along the cycle to produce a shorter one. Put \(C_i=V_i\cap V(C)\) and \(c_i=|C_i|\).

For each \(p\in C_i\), its cycle predecessor owns a distinct row of block \(i\). The excluded line \(L_p\) of that row contains every point of \(C_i\setminus\{p\}\), and does not contain \(p\).

Consequently \(c_i\le3\). If four cycle points occurred in one block, the distinct lines associated with two of them would share the other two points, contradicting unique intersection of projective lines. If \(c_i=3\), the three points are noncollinear: the unique line through two cannot also contain the third. In this case the three predecessor rows are precisely the complements of the triangle's three sides.

There is also a return restriction for every vertex \(u\notin C\). If

\[
v_a\longrightarrow u\longrightarrow v_b,
\]

then

\[
(b-a)\bmod g\in\{1,2\}.
\tag{1}
\]

Advance zero gives a 2-cycle. An advance \(s>2\) closes along \(C\) to a closed walk of length \(2+g-s<g\), which contains a shorter directed cycle.

If an outside vertex has at least two cycle predecessors and also has a cycle out-neighbor, (1) forces exactly two such predecessors, consecutive on \(C\), and exactly one cycle out-neighbor. That neighbor is the cycle successor of the later predecessor. A point belongs to only two of the windows \(\{v_{a+1},v_{a+2}\}\), and two distinct windows intersect only when their indices are consecutive.

## An internal-owner bound

For use below, a loopless graph of this family with girth at least four has at most two owners in \(V_i\) assigned rows of block \(i\).

If three such owners existed, their induced graph would be acyclic. Choose a sink \(w\) among the three. Its excluded line contains all three points, using looplessness at \(w\). Each of the other two owners has a distinct excluded line containing its own point. Its intersection with the sink's line is exactly that point, so it points to the other owner. This gives a digon, a contradiction.

This proof uses full row injectivity and the unique intersection of distinct excluded lines. It is independent of how the other owners are wired.

## Forced rows avoiding the cycle

Call a row *cycle-avoiding* if its outgoing neighborhood is disjoint from \(V(C)\). This is a property used for counting; no such row is discarded.

If \(c_i=3\), every \(u\in V_i\setminus C_i\) has at least two cycle predecessors. An outside point belongs to at most one side of the noncollinear triangle, so it is outside at least two of the three excluded lines.

Suppose this \(u\) had a cycle out-neighbor. The return-window restriction forces its entire cycle neighborhood to be a singleton \(\{p\}\subseteq C_i\). Its row must therefore belong to block \(i\), and its excluded line must contain the other two triangle points. That line is unique and is already assigned to the cycle predecessor of \(p\). Distinct ownership forbids assigning it to \(u\). Thus every one of the \(d_i-3\) outside owners in a tripled block receives a cycle-avoiding row.

If \(c_i=2\), write \(C_i=\{p,r\}\). The two excluded predecessor lines are distinct. Their union has \(2q_i+1\) points, so exactly

\[
d_i-(2q_i+1)=q_i^2-q_i
\]

points of \(V_i\) are outside both lines. Neither of the two cycle points lies in this set. These outside vertices have both cycle predecessors as incoming neighbors.

If the two cycle predecessors are not consecutive, all these vertices receive cycle-avoiding rows by (1). If they are consecutive, then \(p,r\) themselves are consecutive, and any exception must have a unique cycle out-neighbor in \(C_i\). It must therefore own a row of block \(i\). There is already one internal owner on \(C\), namely the earlier of \(p,r\); the internal-owner bound permits at most one additional exception. In either case, at least

\[
q_i^2-q_i-1
\]

outside vertices in a doubled block receive cycle-avoiding rows.

The resulting lower bounds, requiring no cycle order to be specified, are

\[
B_q(c)=
\begin{cases}
0,&c=0,1,\\
q^2-q-1,&c=2,\\
q^2+q-2,&c=3.
\end{cases}
\tag{2}
\]

## The capacity inequality and the bound fourteen

The number of available cycle-avoiding rows in one block is exact:

\[
Z_q(c)=
\begin{cases}
q^2+q+1,&c=0,\\
q+1,&c=1,\\
1,&c=2,\\
0,&c=3.
\end{cases}
\tag{3}
\]

Indeed, a row avoids the cycle precisely when its excluded line contains all cycle points in its target block. The cases use, respectively, every line, the lines through a point, the unique line through a pair, and the absence of a line through a noncollinear triple.

The owners counted in (2) belong to disjoint output blocks and must receive distinct rows. Consequently

\[
\sum_i B_{q_i}(c_i)\le\sum_i Z_{q_i}(c_i).
\tag{4}
\]

Writing \(K_q(c)=d-Z_q(c)+B_q(c)\), and using \(\sum_i d_i=144\), gives

\[
\sum_iK_{q_i}(c_i)\le144.
\tag{5}
\]

The costs are:

| Cycle points \(c\) | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| \(K_3(c)\) | 0 | 9 | 17 | 23 |
| \(K_4(c)\) | 0 | 16 | 31 | 39 |

In particular \(K_3(c)\ge(23/3)c\) and \(K_4(c)\ge13c\). Let \(a\) be the number of cycle points in the three \(q=3\) blocks. Then \(a\le9\), and (5) yields

\[
144\ge\frac{23}{3}a+13(g-a)
=13g-\frac{16}{3}a
\ge13g-48.
\]

Thus \(g\le192/13<15\), proving the universal bound \(g\le14\). This argument does not rely on the finite profile enumeration below.

## A further restriction from a singly visited block

There is a small additional capacity constraint useful for recording the remaining profiles. Suppose \(c_j=1\), with unique cycle point \(p\), and the next cycle point \(r\) belongs to a block \(k\) with \(c_k\ge2\).

Exactly \(q_j^2-1\) outside points of \(V_j\) are reached by the cycle predecessor of \(p\). By (1), any of them that has a cycle out-neighbor must hit \(p\) or \(r\). A row targets one block, and \(j\ne k\), so these are separate possibilities.

At most two can hit \(p\), by the internal-owner bound for block \(j\). If \(c_k=2\), exactly \(q_k\) rows in block \(k\) have cycle neighborhood \(\{r\}\): their excluded lines contain the other cycle point but not \(r\). One is already assigned to the cycle predecessor \(p\), leaving at most \(q_k-1\) available. If \(c_k=3\), the unique singleton-head row is already assigned to \(p\), leaving none.

Therefore this singly visited block forces at least

\[
D(j,k)=
\begin{cases}
q_j^2-q_k-2,&c_k=2,\\
q_j^2-3,&c_k=3
\end{cases}
\tag{6}
\]

additional cycle-avoiding owners. They are disjoint from those counted in (2).

If a cycle visits both a singly visited block and a multiply visited block, some cycle edge goes from the former class to the latter. Even without specifying the cycle order, (4) can therefore be strengthened by adding the minimum of (6) over the possible ordered block choices to its left-hand side. Only one boundary is counted; multiple boundaries may impose stronger constraints not used here.

## Exact finite control and the remaining gap

[port_geometry.py](port_geometry.py) and [port_geometry.json](port_geometry.json) bind the frozen incidence data and retain the following exact checks:

* All 702 pair configurations at \(q=3\), all 3,360 at \(q=4\), and all 234 and 1,120 noncollinear triples, respectively, satisfy the local incidence counts used above.
* Every one of the \(4^8\) labeled visit vectors \(c_i\in\{0,1,2,3\}\) is evaluated against the capacity inequality. The minimum cost at length fifteen is 147, exceeding the available 144.
* The strengthened single-boundary condition is evaluated as a necessary condition only. No cycle order, owner assignment, or graph is inferred from a surviving profile.

| Shortest-cycle length | Labeled visit vectors | Pass (4) | Also pass the single-boundary condition |
|---|---:|---:|---:|
| 12 | 8,092 | 4,186 | 2,143 |
| 13 | 7,728 | 1,178 | 360 |
| 14 | 6,728 | 80 | 50 |
| 15–24 | 14,266 | 0 | 0 |

At length fourteen, the fifty surviving labeled profiles have just two forms, up to permutation among blocks of the same order:

\[
\begin{array}{c|c}
q=3\text{ blocks}&q=4\text{ blocks}\\ \hline
(2,3,3)&(0,0,0,3,3)\\
(3,3,3)&(0,0,0,2,3).
\end{array}
\]

The unresolved local mechanism is now explicit. The many outside owners in tripled blocks must be routed to rows whose excluded lines contain every cycle point of their target block. In an unvisited block every row qualifies; in a singly visited block only a pencil of \(q+1\) lines qualifies; in a doubled block only one line qualifies. At length fourteen, three unvisited order-21 blocks provide almost all of this capacity.

More precisely, let \(A\) be the five visited blocks and \(U\) the three unvisited blocks in either displayed length-fourteen form. These contain 81 and 63 owners, respectively. In the first form, (2) forces 61 owners in \(A\) to receive cycle-avoiding rows; in the second it forces 59. Only one such row belongs to \(A\), namely the line through the doubled block's two cycle points. Thus at least 60 or 58 owners, respectively, must be routed from \(A\) to row types in \(U\). Bijective ownership and equal row/column block margins force exactly the same number of owners from \(U\) to receive row types in \(A\). At most three or five owners in \(U\), respectively, can receive row types in \(U\).

Whether these nearly complete opposing flows can avoid the additional short excursions back to the cycle is not answered by a capacity count. Coupling this forced reverse flow with the independently developed type-cycle return constraints is a concrete unresolved compatibility gate. Neither necessary relaxation is identified with a realizable wiring, and no solver experiment is inferred from their compatibility.

The finite diagnostic took approximately 0.155 seconds and used no solver, ownership trial, or full graph search. Reproduce it from the research unit with:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/port_geometry.py
~~~

All mathematical claims here follow from the displayed finite projective geometry and shortest-cycle arguments. The result excludes girth fifteen and above for this specific complete mixed-wiring family; the mother conjecture and the family's girth-twelve target remain unresolved.
