# Shared exception capacity and stronger cycle-entry demand

Two necessary conditions strengthen the shortest-cycle capacity calculation for the complete projective-complement port family. Multi-entry owners and multihead rows compete for the same exceptional internal owners, giving \(2(M-Z)\le K\). At girth at least five, a tripled block forces \(q(q-1)\) distinct owners to use rows avoiding both the cycle and every multihead-row owner. These are structural bounds for every full wiring; their profile enumeration is a separate calculation, and no surviving profile is a wiring certificate.

The setting is [the complete port family](direction_alternative.md), with every owner and every row retained under a bijective assignment. Let \(C=(v_0,\ldots,v_{g-1},v_0)\) be a shortest directed cycle. The first inequality assumes \(g\ge4\); the stronger entry demand assumes \(g\ge5\). For output block \(i\), put \(d_i=q_i^2+q_i+1\), \(t_i=q_i+1\), and \(c_i=|V_i\cap C|\).

As established in [the cycle geometry proof](port_geometry.md), \(c_i\le3\). Three cycle points in one block are noncollinear. For each cycle point \(p\), the row of its cycle predecessor has an excluded line \(L_p\) containing the other cycle points of that block and excluding \(p\). These predecessor rows are distinct. The induced graph on \(C\) has only its cycle arcs.

## Symmetric entry and head counts

For an owner \(u\notin C\), let \(I(u)\) be the positions of its incoming cycle neighbors and \(J(u)\) the positions of its outgoing cycle neighbors. Let \(F\) be the set of outside owners with \(|I(u)|\ge2\), and let \(H\) be the owners of rows having at least two heads in \(C\). Every member of \(H\) is outside \(C\), since a cycle owner has exactly one cycle head.

Both sets have the same cardinality

\[
|F|=|H|=M
=\sum_{i:c_i=2}(q_i^2-q_i)
+\sum_{i:c_i=3}(d_i-3).
\tag{1}
\]

In a doubled block, the points outside both distinct predecessor lines number \(d_i-(2t_i-1)=q_i^2-q_i\). The number of row lines avoiding both cycle points is the same, because exactly \(2t_i-1\) lines meet at least one of the two points. These are respectively the multi-entry points and the multihead rows. In a tripled block, all \(d_i-3\) outside points have at least two cycle predecessors, and every row other than the three triangle-side rows has at least two cycle heads. Blocks with zero or one cycle point contribute neither kind.

Likewise, the number of owners with no cycle predecessor equals the number of rows avoiding the whole cycle:

\[
Z=\sum_i Z_{q_i}(c_i),\qquad
\bigl(Z_q(0),Z_q(1),Z_q(2),Z_q(3)\bigr)
=(q^2+q+1,q+1,1,0).
\tag{2}
\]

For zero-entry owners these counts are the intersection sizes of the excluded predecessor lines: the whole block, one line, the unique intersection of two lines, or the empty intersection of a noncollinear triangle's sides. For cycle-avoiding rows they count lines containing all the block's cycle points. These are separate sets with equal cardinalities, not an identification of points and row identities.

## The two exception types share one resource

The two-edge return window says

\[
a\in I(u),\quad b\in J(u)
\quad\Longrightarrow\quad
(b-a)\bmod g\in\{1,2\}.
\tag{3}
\]

Indeed, advance zero closes a two-cycle, and advance greater than two closes along \(C\) to a walk shorter than \(g\). Distinct two-position windows intersect in at most one position when \(g\ge4\).

Consider an owner in \(H\) that has a positive cycle-entry count. Equation (3) forces exactly one entry \(a\) and exactly two heads \(a+1,a+2\). Since the row of \(v_a\) targets the block containing both \(u\) and its cycle successor \(v_{a+1}\), while the row of \(u\) targets the block containing both heads, these must be the same block. Thus \(u\) is an internal owner. Its block cannot be tripled, because every outside point in a tripled block has at least two cycle entries. It is therefore a doubled block whose two cycle points are consecutive. This exception has entry/head counts \((1,2)\).

Conversely, an owner in \(F\) receiving a row with a positive cycle-head count must have exactly two consecutive entries and a single head, the successor of the later entry. That head lies in the owner's own output block, so this owner too is internal. A tripled block is impossible: its unique row with that singleton head is already assigned to the corresponding cycle predecessor. The block is doubled, with consecutive cycle points. This exception has counts \((2,1)\).

The two exception types are disjoint. In a doubled block with consecutive cycle points \(p\to r\), owner \(p\) already receives an internal row, since it points to \(r\). The internal-owner bound permits at most two internal owners per block at girth at least four. Thus there is at most one additional internal owner of either exceptional type combined. The bound follows from the three-owner sink argument in [port_geometry.md](port_geometry.md): a sink's excluded line contains the three points, and the two other distinct lines then force a digon.

Let \(K_{\mathrm{adj}}\) be the number of doubled blocks whose two cycle points are consecutive on \(C\), and let \(K\) count all doubled blocks. At least \(\max(0,M-Z)\) members of \(H\) have positive entry, because only \(Z\) zero-entry owner positions exist. At least the same number of members of \(F\) have positive head, because at most \(Z\) of their distinct assigned rows can avoid the cycle. Therefore

\[
2\max(0,M-Z)\le K_{\mathrm{adj}}\le K.
\tag{4}
\]

In particular \(2(M-Z)\le K\) is necessary without specifying the cycle order. The two deficits cannot use independent exception budgets.

For example, the length-twelve profile with three doubled order-13 blocks, three doubled order-21 blocks and two unvisited order-21 blocks has \(M=54\), \(Z=48\), and \(K=6\). It would require at least twelve exceptional owners but permits at most six, so this profile is impossible under every cycle order and wiring.

## The stronger tripled-block demand

Suppose \(u,w\notin C\) and \(u\to w\), with \(w\in H\). For every \(a\in I(u)\), \(b\in J(w)\), the three-edge excursion gives

\[
(b-a)\bmod g\in\{1,2,3\}.
\tag{5}
\]

The [three-entry lemma](port_cut_structure.md) already proves that an owner with at least three cycle entries cannot point into \(H\). There is a second forbidden case for \(g\ge5\): two nonconsecutive cycle entries. Their forward windows of length three intersect in at most one position, so they cannot contain the two distinct heads of \(w\).

For completeness, rotate the two entry positions to \(0\) and \(d\), where nonconsecutiveness means \(2\le d\le g-2\). Their windows are \(\{1,2,3\}\) and \(\{d+1,d+2,d+3\}\) modulo \(g\). A nonwrapped intersection can occur only for \(d=2\), and a wrapped intersection only for \(d=g-2\); each has at most one element. These two cases coincide only at \(g=4\), excluded here. Indeed, the opposite positions on \(C_4\) have two common window positions, so the stronger lemma must not be stated for girth four.

Now consider a tripled block. There are \((q-1)^2\) outside points with three cycle entries, namely the points outside the triangle-side union. For each unordered pair of its three cycle predecessors, exactly \(q-1\) outside points have precisely that pair of entries: they are the nonvertex points on the third triangle side.

Among three positions on a cycle of length at least five, at most two unordered pairs are consecutive. Hence at least one of these three pairs is nonconsecutive. Its \(q-1\) points also cannot point into \(H\), by (5). They are disjoint from the three-entry points. Every outside point of a tripled block already has a row avoiding \(C\), by the singleton-row uniqueness argument in the cycle geometry proof.

Consequently each tripled block supplies at least

\[
(q-1)^2+(q-1)=q(q-1)
\tag{6}
\]

distinct owners whose assigned rows must avoid \(C\cup H\). Summing over tripled blocks gives the order-independent demand

\[
E_{\min}=\sum_{i:c_i=3}q_i(q_i-1).
\tag{7}
\]

This is six per tripled order-13 block and twelve per tripled order-21 block, improving the previous demands four and nine. The chosen nonconsecutive pair may depend on the actual cycle order, but every order supplies at least one such pair, so the lower bound is uniform. The owners counted in different blocks are disjoint and must receive distinct row identities.

If cycle order is known, the exact contribution from a tripled block can be increased to \((q-1)^2+(3-a_i)(q-1)\), where \(a_i\) is the number of consecutive pairs among its three cycle predecessor positions. A doubled block whose two predecessor positions are nonconsecutive likewise supplies \(q^2-q\) owners requiring rows that avoid \(C\cup H\). Neither optional improvement should be charged to an unspecified order without its additional premise.

## Scope

Equations (4) and (7) can be combined with the separate profile calculation's upper bound on the number of rows avoiding \(C\cup H\). They use the same multihead-owner set \(H\), not merely the owners of unused tripled-block rows. Full row bijection is essential to the cardinality identities and the shared exception resource.

This note proves necessary inequalities and excludes the explicit all-six-doubled profile. It does not by itself enumerate the remaining profiles, establish a universal new girth bound, or exhibit a graph. It adds no owner restriction, symmetry constraint, solver call or wiring search. Root independently reviewed the shared-exception and nonconsecutive-window arguments before their use in the separate exact capacity calculation.
