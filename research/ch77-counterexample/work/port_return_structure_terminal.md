# Exclusion of the complete projective port family

Every complete bijective wiring of the three order-13 and five order-21 projective-complement blocks has directed girth at most eleven. Thus this fixed 144-state family cannot realize its girth-twelve counterexample target. The exclusion retains every original row and owner and permits arbitrary mixed ownership; it is not a solver status or a bound from a restricted wiring experiment.

The final step excludes all five length-twelve profile classes left by [port_return_structure.md](port_return_structure.md). Its new requirement concerns whole outgoing neighborhoods: every owner with three cycle entries must send all its arcs to owners whose own rows avoid the cycle. The previously available capacity only required those neighborhoods to avoid certain head owners. The whole-row condition is much stronger.

## A whole-neighborhood restriction

Let \(C=(v_0,\ldots,v_{g-1},v_0)\) be a shortest cycle of length \(g\ge12\). For block \(i\), write \(C_i=C\cap V_i\), \(c_i=|C_i|\), \(q_i\in\{3,4\}\), and \(d_i=q_i^2+q_i+1\). The [shortest-cycle geometry](port_geometry.md) gives \(c_i\le3\), with a noncollinear triangle when \(c_i=3\). Every outside owner in such a tripled block has no cycle head.

Define

\[
R_0=\{w:N^+(w)\cap C=\varnothing\}.
\]

This is a set of owners, not a set of deleted rows. It has exactly

\[
Z=|R_0|=\sum_i Z_{q_i}(c_i),\qquad
Z_q(c)=(d,q+1,1,0),
\tag{1}
\]

members, because all rows are used once and these are the exact counts of cycle-avoiding rows. No cycle vertex belongs to \(R_0\).

Suppose \(u\in V_i\setminus C\) has three cycle entries. Then \(c_i=3\), and its entries are precisely the predecessors of the three points in \(C_i\). We claim

\[
N^+(u)\subseteq R_0.
\tag{2}
\]

For a contradiction, take an arc \(u\to w\) where \(w\) has a cycle head. The fact that \(u\) has no cycle head ensures \(w\notin C\). For each of the three entries \(v_a\) of \(u\), a path \(v_a\to u\to w\to v_b\) forces its head \(v_b\) to lie among \(v_{a+1},v_{a+2},v_{a+3}\); any other advance closes a directed cycle shorter than \(g\).

Three distinct length-three windows have at most one common head. If that common head is \(h\), the three entries must be exactly the three cycle vertices immediately preceding \(h\). In particular one of the entries is the predecessor of \(h\). Since the successors of these entries are exactly \(C_i\), we have \(h\in C_i\).

Thus \(w\)'s entire cycle neighborhood is the singleton \(\{h\}\), and its row targets block \(i\). In a tripled block the unique row with that singleton cycle neighborhood is the complement of the line through the other two triangle points. It is already assigned to the cycle predecessor of \(h\). As \(w\) is outside the cycle, bijective ownership forbids assigning it that row. This contradiction proves (2).

There are exactly \((q_i-1)^2\) three-entry owners in each tripled block, namely the points off all three triangle sides. Therefore

\[
E_3=\sum_{c_i=3}(q_i-1)^2
\tag{3}
\]

distinct assigned rows must have their entire neighborhoods contained in \(R_0\). This uses only actual three-entry owners. The stronger nonconsecutive-pair demand used in the preceding profile filter is not substituted into (3).

## Capacity for full rows

Write \(r_i=|R_0\cap V_i|\). Every actual wiring satisfies

\[
\sum_i r_i=Z,\qquad
B_{q_i}(c_i)\le r_i\le d_i-c_i,
\tag{4}
\]

where the preceding geometry gives

\[
B_q(c)=
\begin{cases}
0,&c=0,1,\\
q^2-q-1,&c=2,\\
d-3,&c=3.
\end{cases}
\]

Each projective-complement row has \(q^2\) points. Two distinct rows have union size \(d-1\), since their excluded lines intersect in one point. If \(r=d-1\), at most \(q+1\) rows fit inside the selected points: their excluded lines must pass through the one omitted point. Thus a set of \(r\) points can contain at most

\[
L_q(r)=
\begin{cases}
0,&r<q^2,\\
1,&q^2\le r\le d-2,\\
q+1,&r=d-1,\\
d,&r=d
\end{cases}
\]

full row neighborhoods. Since \(R_0\) is disjoint from \(C\), every row contained in it must also avoid \(C\). The applicable block bound is therefore

\[
G_q(c,r)=\min\{Z_q(c),L_q(r)\}.
\tag{5}
\]

In particular a tripled block contributes zero such rows, even though (4) forces all its outside owners into \(R_0\). Its required owner population consumes capacity without supplying any row that the three-entry owners may use.

## The necessary singleton boundary

All five remaining profiles contain both a singly visited block and a multiply visited block. Going around the cycle must therefore encounter an edge from the first class to the second. Let this edge be \(p\to s\), with \(p\) the sole cycle point in block \(j\) and \(s\) in a block \(k\) with \(c_k\ge2\).

The predecessor of \(p\) reaches exactly \(q_j^2-1\) outside points in block \(j\). If one of these owners has a cycle head, the length-two return window permits only \(p\) or \(s\). At most two such owners can hit \(p\), by the internal-owner bound for block \(j\). If \(c_k=2\), at most \(q_k-1\) may hit \(s\): there are exactly \(q_k\) singleton-head rows for \(s\), one already assigned to \(p\). If \(c_k=3\), the unique singleton-head row for \(s\) is already assigned to \(p\), so none remain. Hence

\[
r_j\ge D(j,k)=
\begin{cases}
q_j^2-q_k-2,&c_k=2,\\
q_j^2-3,&c_k=3.
\end{cases}
\tag{6}
\]

The location of this boundary is not fixed in advance. For each profile, the finite check considers every ordered pair of blocks \((j,k)\) with \(c_j=1\) and \(c_k\ge2\). Any actual cycle has at least one of these boundaries. Therefore it is enough to reject every such branch; it would not be sound to select an arbitrary boundary and reject only that branch.

## Exact final gate

For each profile and each candidate boundary \((j,k)\), maximize

\[
\sum_i G_{q_i}(c_i,r_i)
\tag{7}
\]

over the integer counts in (4), with (6) added to the lower bound for \(r_j\). A layer-by-layer integer dynamic program computes this maximum over every allowable count vector. The largest maximum over all boundary choices remains an upper bound for every actual wiring with that profile.

The maxima are strictly below the required number (3) in every case:

| Visits in the three \(q=3\) blocks | Visits in the five \(q=4\) blocks | \(Z\) | Required \(E_3\) | Maximum in (7), over every boundary |
|---|---|---:|---:|---:|
| \((2,3,3)\) | \((0,0,0,1,3)\) | 69 | 17 | 6 |
| \((2,3,3)\) | \((0,0,1,1,2)\) | 54 | 8 | 1 |
| \((2,3,3)\) | \((0,1,1,1,1)\) | 42 | 8 | 1 |
| \((3,3,3)\) | \((0,0,0,1,2)\) | 69 | 12 | 6 |
| \((3,3,3)\) | \((0,0,1,1,1)\) | 57 | 12 | 5 |

All 37 boundary choices across the five representative profiles are covered. Permuting equal-order blocks covers their 195 labeled profiles. Full row ownership requires \(E_3\) distinct rows of the kind counted in (7), so every profile is impossible. Combined with the preceding girth-at-most-twelve theorem, this proves the universal bound eleven for the complete projective family.

## Certificate and scope

[port_return_structure_terminal.py](port_return_structure_terminal.py) and [port_return_structure_terminal.json](port_return_structure_terminal.json) retain each boundary's exact lower and upper bounds, every integer DP layer, a maximizing count allocation, and the final strict inequalities. The diagnostic binds the preceding proof/source/result and incidence projection by hashes. It also checks the finite row-union identities and the three-entry common-head windows directly. It makes no ownership search or solver call.

The exact covering optimum of each complete wiring remains \(523/48\), as recorded in the base construction. Since every such wiring has girth at most eleven, it cannot supply the proposed counterexample with all original owners and row demands retained. This result does not address different block families, arbitrary support deletion, or the general Caccetta–Häggkvist conjecture.

Reproduce the bounded exact diagnostic from the research unit with:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/port_return_structure_terminal.py
~~~
