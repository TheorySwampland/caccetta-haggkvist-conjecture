# Excluding the two girth-fourteen port configurations

Every complete mixed wiring of the three order-13 and five order-21 projective-complement blocks has directed girth at most thirteen. Both possible shortest-cycle configurations at length fourteen are impossible: they require 26 or 21 distinct owners to use at most one or four eligible row identities, respectively.

This sharpens the opposing cut-flow bounds from [port_geometry.md](port_geometry.md) by retaining which rows meet the shortest cycle in multiple points. No type-flow matrix, cycle order, or owner assignment is fixed. The proof does not exclude girth twelve or thirteen and does not provide a counterexample.

## The two configurations

The preceding capacity theorem proves that every full wiring has girth at most fourteen. If its shortest cycle \(C\) had length fourteen, the same theorem leaves exactly these visit forms, up to permutations of equal-order blocks:

\[
\begin{array}{c|c|c}
&q=3\text{ blocks}&q=4\text{ blocks}\\ \hline
\mathrm{I}&(2,3,3)&(0,0,0,3,3)\\
\mathrm{II}&(3,3,3)&(0,0,0,2,3).
\end{array}
\tag{1}
\]

Both have four tripled blocks, one doubled block, and three unvisited order-21 blocks. Let \(U\) be the union of the three unvisited blocks, containing 63 owners, and \(A\) the union of the five visited blocks, containing 81.

Throughout, a vertex's assigned row is the complement of one projective line in its target output block. The assignment is a bijection onto every original row identity. Every row demand and all 144 owners are retained.

Write \(C=(v_0,\ldots,v_{g-1},v_0)\), with \(g\ge4\) in the local lemmas below. A shortest cycle is induced. In a block containing cycle points \(p_1,p_2,p_3\), they are noncollinear, and their cycle predecessors own the complements of the three triangle sides. These facts follow from distinct lines meeting at most once, as proved in the preceding note.

## Two return-window lemmas

For an outside vertex \(u\), let \(I(u)\) be its cycle predecessors and \(J(u)\) its cycle out-neighbors, indexed by positions on \(C\). A two-edge excursion \(v_a\to u\to v_b\) implies

\[
(b-a)\bmod g\in\{1,2\}.
\tag{2}
\]

Advance zero closes immediately, and an advance greater than two closes along \(C\) to a walk shorter than \(g\). Every such closed walk contains a shorter directed cycle.

Consequently an outside vertex with at least two distinct cycle predecessors has at most one cycle head: two distinct cyclic windows \(\{a+1,a+2\}\) intersect in at most one position. A vertex with three cycle predecessors has no cycle head.

There is a corresponding incompatibility across one outside arc. Suppose \(u,v\notin C\), \(u\to v\), \(|I(u)|\ge3\), and \(|J(v)|\ge2\). Every choice \(a\in I(u)\), \(b\in J(v)\) gives a three-edge excursion, so

\[
(b-a)\bmod g\in\{1,2,3\}.
\tag{3}
\]

For each head \(b\), all entries must lie in the three-position predecessor window

\[
I(u)\subseteq\{b-1,b-2,b-3\}.
\]

Two distinct heads give two distinct cyclic intervals of length three. For \(g\ge4\) these are proper intervals with intersection at most two, contradicting the three distinct entries. Thus

\[
|I(u)|\ge3,\quad |J(v)|\ge2
\quad\Longrightarrow\quad
u\not\to v.
\tag{4}
\]

This includes \(g=4\). Looplessness makes \(u\ne v\) whenever the arc exists; all interior vertices lie outside \(C\). The argument requires neither a chosen cycle order among block types nor a type-flow hypothesis.

## Unused tripled rows have owners with no cycle predecessor

In each tripled block, exactly three rows have a singleton cycle neighborhood. Their excluded lines are the three triangle sides, and these rows are already assigned to the corresponding cycle predecessors. Every other row in that block has at least two cycle heads.

Let \(H\) be the set of owners of all these unused tripled-block rows. They are outside \(C\), because a cycle vertex has exactly one cycle out-neighbor. Their number is

\[
|H|=\sum_{\text{tripled }i}(d_i-3).
\tag{5}
\]

Every \(h\in H\) has no cycle predecessor. To prove this, suppose \(v_a\to h\). Since \(h\) has at least two cycle heads, (2) forces its cycle neighborhood to be exactly \(\{v_{a+1},v_{a+2}\}\). Both points lie in the tripled block targeted by \(h\). The row of \(v_a\) also targets this block, because its cycle successor \(v_{a+1}\) lies there. Hence \(h\) itself belongs to that output block.

An outside point of a tripled block belongs to at most one of its triangle sides, so at least two cycle predecessors point to it. The first return-window lemma then permits at most one cycle head, contradicting \(h\in H\).

In either form (1), every visited tripled block has no outside point with zero cycle indegree. The doubled block has exactly one: the intersection of its two distinct excluded predecessor lines. Thus at most one member of \(H\) lies outside \(U\).

The counts are therefore:

| Quantity | Form I | Form II |
|---|---:|---:|
| Unused tripled rows, hence \(|H|\) | \(2(13-3)+2(21-3)=56\) | \(3(13-3)+(21-3)=48\) |
| Minimum \(|H\cap U|\) | 55 | 47 |
| Minimum \(H\)-owners in each order-21 block of \(U\) | \(55-42=13\) | \(47-42=5\) |

The last line uses only the total and the capacity 42 of the other two unvisited blocks. It applies to every assignment of these owners within \(U\).

## Too few rows for the owners with three cycle predecessors

In a tripled block of order \(q^2+q+1\), the union of the three triangle sides has \(3q\) points. Every point outside that union has three distinct cycle predecessors. There are

\[
q^2+q+1-3q=(q-1)^2
\tag{6}
\]

such points, all outside \(C\).

Let \(E\) be their union across the four tripled blocks. Then

\[
|E|=
\begin{cases}
2(3-1)^2+2(4-1)^2=26,&\mathrm{I},\\
3(3-1)^2+(4-1)^2=21,&\mathrm{II}.
\end{cases}
\tag{7}
\]

Every row assigned to an owner in \(E\) must avoid both \(C\) and \(H\). It avoids \(C\) by the two-edge return restriction, because the owner has three cycle predecessors. It avoids \(H\) by (4), because each member of \(H\) has at least two cycle heads.

There is no row avoiding \(C\) in a tripled block. In the doubled block there is only one, namely the complement of the line through its two cycle points. It contributes at most one eligible row, whether or not that row also avoids \(H\).

For a row targeting an unvisited block, avoiding \(H\) requires its excluded line to contain every \(H\)-owner in that output block. In Form I every such block contains at least thirteen \(H\)-owners, while its lines have only five points, so it supplies no eligible row. In Form II it contains at least five \(H\)-owners. Distinct lines meet in only one point, so at most one line can contain that set; it supplies at most one eligible row.

The total number of possible distinct row identities for \(E\) is therefore at most

\[
1\quad\text{in Form I},\qquad
1+3=4\quad\text{in Form II}.
\]

These bounds contradict (7) and bijective row ownership. Both forms in (1) are excluded. Together with the earlier universal bound fourteen, this proves the universal bound thirteen.

## Scope and exact control

The decisive information is the zero-cycle-indegree location of \(H\), coupled to the forbidden arc from three cycle entries to two cycle heads. Coarse opposing cut totals alone do not express either restriction. The argument remains valid under every permutation of equal-order blocks and every cycle order consistent with (1).

[port_cut_structure.py](port_cut_structure.py) and [port_cut_structure.json](port_cut_structure.json) bind both frozen incidence data and the preceding exhaustive list of length-fourteen forms. They check the cyclic-window intersection for all \(4\le g\le24\), all 234 and 1,120 noncollinear projective triples, and all 702 and 3,360 doubled-block predecessor-line configurations. They retain the exact counts and the contradictions \(26>1\), \(21>4\).

For the doubled-block controls, the unique point with zero cycle indegree is also checked to lie off the line through the two cycle points. This additional fact supports the separate generalization to mixed visit profiles; it is not needed to strengthen the direct counts above.

The finite diagnostic took approximately 0.018 seconds. It made no ownership trial, type-count search, or solver call. Reproduce to a temporary output without changing the frozen artifact:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/port_cut_structure.py --output /private/tmp/ch77-port-cut-replay.json
~~~

The reusable entry/head lemmas apply to other shortest-cycle visit profiles. Their complete mixed-profile capacity calculation is a separate task. This note establishes girth at most thirteen for the full family and leaves girths twelve and thirteen unexcluded.
