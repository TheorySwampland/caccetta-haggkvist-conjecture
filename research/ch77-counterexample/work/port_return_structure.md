# Coupled return capacity around a shortest cycle

Every complete wiring of the projective family in [direction_alternative.md](direction_alternative.md) has directed girth at most twelve. If its girth is twelve, the necessary conditions here leave 195 labeled block-visit profiles, in five classes under permutations of equal-order blocks. These remaining profiles are count relaxations, not wirings or existence certificates. In particular the family's counterexample target at girth twelve remains open at this layer of the investigation.

The argument retains all 144 owners and all 144 original rows under bijective ownership. It strengthens [port_geometry.md](port_geometry.md), which proves girth at most fourteen and leaves 2,143, 360 and 50 labeled profiles at lengths twelve, thirteen and fourteen. The new capacity couples owners of rows with several cycle heads to owners reached from several cycle vertices. It does not choose separately minimizing reachable sets along a path.

## Cycle notation and local geometry

Let \(C=(v_0,\ldots,v_{g-1},v_0)\) be a shortest directed cycle, with \(g\in\{12,13,14\}\). Put \(C_i=C\cap V_i\), \(c_i=|C_i|\), \(q_i\in\{3,4\}\), \(d_i=q_i^2+q_i+1\), and \(t_i=q_i+1\). There are three order-three and five order-four blocks. A row of block \(i\) has neighborhood \(V_i\setminus L\) for its excluded projective line \(L\).

The preceding geometry proof gives \(0\le c_i\le3\). The graph induced by \(C\) is exactly the directed cycle. For each \(p\in C_i\), its predecessor owns a distinct row with excluded line \(L_p\), containing \(C_i\setminus\{p\}\) but not \(p\). If \(c_i=3\), these three points are noncollinear and the lines are the three opposite sides.

For an outside vertex \(u\), call the cycle vertices pointing to \(u\) its *cycle entries*, and its out-neighbors on \(C\) its *cycle heads*. Let \(D_i\) be the points of \(V_i\setminus C\) with no cycle entries. Their exact numbers are

\[
z_i=|D_i|=Z_{q_i}(c_i),\qquad
Z_q(c)=(d,t,1,0)\quad\text{for }c=0,1,2,3.
\tag{1}
\]

These are also the numbers of rows whose neighborhoods avoid \(C\), for a different geometric reason. At \(c=1\), the zero-entry set is the predecessor line, which misses the cycle point. At \(c=2\), it is the intersection of the two predecessor lines. This intersection is off the line through the cycle pair: otherwise one predecessor line would contain both cycle points, which it cannot. At \(c=3\), the three triangle sides have no common point.

## Owners of rows with several heads

Let \(H\) consist of the owners of every row having at least two heads on \(C\). None belongs to \(C\), whose owned rows have exactly one cycle head. Distinct row ownership fixes its cardinality:

\[
M=|H|=\sum_{c_i=2}(q_i^2-q_i)+\sum_{c_i=3}(d_i-3).
\tag{2}
\]

For a cycle pair, the \(q^2-q\) relevant excluded lines avoid both points. For a noncollinear triple, every row except the three already assigned predecessor rows has at least two cycle heads.

If \(v_a\to u\to v_b\), shortestness forces the forward cyclic advance from \(a\) to \(b\) to lie in \(\{1,2\}\). Thus an outside vertex with at least two entries has at most one head. If \(u\in H\) has any entry, it has exactly one entry, say \(v_a\), and its heads are exactly \(v_{a+1},v_{a+2}\). These two points lie in the same block \(i\), because one row targets one block. Since \(v_a\)'s row targets that block too, \(u\in V_i\).

This block cannot be tripled: every outside point in a tripled block has at least two entries. It must be doubled, with consecutive cycle points \(p=v_{a+1}\) and \(r=v_{a+2}\). Moreover \(u\) is an internal owner of a row of its own block. The cycle vertex \(p\) is already another internal owner. The independently proved bound of at most two internal owners per block therefore permits at most one positive-entry member of \(H\) in this block.

This exception lies on \(L_r\), since it has no entry from \(p\), and lies off \(L_p\). Since \(L_r\) meets the line through \(p,r\) only at \(p\), the exceptional outside point lies off the cycle-pair line. Consequently, with \(h_i=|H\cap V_i|\), every actual wiring satisfies

\[
0\le h_i\le A_{q_i}(c_i),\qquad
A_q(c)=(d,t,2,0),\qquad
\sum_i h_i=M.
\tag{3}
\]

The cap two at a doubled block allows its unique zero-entry point and its possible positive-entry exception. It is an upper bound even when the cycle points are nonconsecutive and no exception is possible. Both points lie off the cycle-pair line.

## Rows required to avoid both sets

If \(v_a\to u\to w\to v_b\), with the internal vertices outside \(C\), shortestness forces forward advance in \(\{1,2,3\}\). The common allowed heads for three distinct entries have size at most one. Likewise, for two nonconsecutive entries, the common allowed heads have size at most one. The latter statement holds for \(g\ge5\); the present lengths satisfy that hypothesis.

It follows that an outside vertex with either three entries or two nonconsecutive entries cannot point to any member of \(H\), because that member has at least two cycle heads.

In a tripled block, exactly \((q-1)^2\) outside points have all three entries. For each of the three pairs of entries, exactly \(q-1\) outside points have precisely that pair: they are the nonvertex points on the remaining triangle side. Among three positions on a cycle of length at least five, at least one pair is nonconsecutive. Thus at least

\[
E'=\sum_{c_i=3}\big((q_i-1)^2+(q_i-1)\big)
=\sum_{c_i=3}q_i(q_i-1)
\tag{4}
\]

distinct owners cannot point into \(H\). Every outside owner in a tripled block already receives a row avoiding \(C\), by the prior geometry lemma. All owners counted in (4) must therefore receive distinct rows avoiding \(C\cup H\).

The weaker demand \(E=\sum_{c_i=3}(q_i-1)^2\), using only three-entry owners, is retained separately in the finite report. The nonconsecutive-entry argument and the next symmetric inequality are also documented independently in [port_symmetric_capacity.md](port_symmetric_capacity.md).

## Eligible row capacity

Let \(U_q(c,h)\) be the following upper bound on the number of rows in a block that avoid both its cycle points and its \(h\) members of \(H\):

| Cycle points | Head-owner count | Eligible-row bound |
|---|---|---:|
| \(c=0\) | \(h=0\) | \(d\) |
| \(c=0\) | \(h=1\) | \(t\) |
| \(c=0\) | \(2\le h\le t\) | 1 |
| \(c=0\) | \(h>t\) | 0 |
| \(c=1\) | \(h=0\) | \(t\) |
| \(c=1\) | \(h=1\) | 1 |
| \(c=1\) | \(h\ge2\) | 0 |
| \(c=2\) | \(h=0\) | 1 |
| \(c=2\) | \(h\ge1\) | 0 |
| \(c=3\) | \(h=0\) | 0 |

A qualifying row has an excluded line containing all these points. The first four entries use line size and the uniqueness of a line through two points. For \(c=1\), the \(H\) points lie on a line missing the cycle point, so two of them prevent any qualifying line. For \(c=2\), each possible \(H\) point is off the cycle-pair line. For \(c=3\), the triangle alone already prevents a qualifying line.

These bounds maximize within one block. Attaining several bounds simultaneously, with the required ownership and cycle geometry, is not asserted. Their sum is nevertheless an upper bound for any one actual wiring. Equations (3) and (4) give the necessary inequality

\[
E'\le F(c):=
\max_{\substack{0\le h_i\le A_{q_i}(c_i)\\\sum_i h_i=M}}
\sum_i U_{q_i}(c_i,h_i).
\tag{5}
\]

If the allocation set is empty, the profile is impossible. The maximum is computed exactly using integer states

\[
F_0(0)=0,\qquad
F_{j+1}(s)=\max_{\substack{0\le h\le A_{q_j}(c_j)\\h\le s}}
\big(F_j(s-h)+U_{q_j}(c_j,h)\big),
\tag{6}
\]

with impossible states omitted. The final value is \(F_8(M)\). This ranges over every allowable distribution of the actual set \(H\); it does not fix one favorable distribution or infer its realizability.

## The symmetric exception condition

The number of outside owners with at least two entries is also \(M\). Let \(Z=\sum_i z_i\), and let \(K\) be the number of doubled blocks. At least \(\max(0,M-Z)\) of these owners must receive a row with a cycle head, because only \(Z\) rows avoid \(C\). Independently, at least \(\max(0,M-Z)\) members of \(H\) must have a cycle entry, because only \(Z\) outside points have zero entries.

The first exceptions have two entries and one head; the second have one entry and two heads. They are disjoint. The return-window and row-identity arguments place each in a doubled block with consecutive cycle points, as an additional internal owner. Each such block has at most one additional internal-owner slot. Thus

\[
2\max(0,M-Z)\le K.
\tag{7}
\]

The sharper right-hand side is the number of doubled blocks with adjacent cycle points. Using \(K\) makes (7) independent of cycle order. The finite report treats (7) separately from the capacity (5).

## Exact finite conclusion

[port_return_structure.py](port_return_structure.py) and [port_return_structure.json](port_return_structure.json) retain all 37 symmetry classes surviving the earlier single-boundary condition, their labeled multiplicities, complete integer DP layers, and a maximizing count allocation whenever one exists. The checker also retains the precise incidence projection it uses, its hash, and source and note hashes. It performs no graph search, row-ownership trial, or solver call.

| Shortest-cycle length | Prior single-boundary pass | Only tripled-row \(H\), demand \(E\) | All multihead \(H\), demand \(E\) | Also (7) | Demand \(E'\) and (7) |
|---|---:|---:|---:|---:|---:|
| 12 | 2,143 | 1,513 | 363 | 353 | 195 |
| 13 | 360 | 100 | 0 | 0 | 0 |
| 14 | 50 | 0 | 0 | 0 | 0 |

For the first DP comparison only, \(H\) consists of owners of unused tripled rows, so its size is \(\sum_{c_i=3}(d_i-3)\) and all its members have zero entries. That comparison uses capacities \(Z_q(c)\) in place of (3). It is not the \(H\) used by the final theorem.

The five remaining length-twelve classes are:

| Visits in the three \(q=3\) blocks | Visits in the five \(q=4\) blocks | Labeled multiplicity | \(E'\) | \(F(c)\) |
|---|---|---:|---:|---:|
| \((2,3,3)\) | \((0,0,0,1,3)\) | 60 | 24 | 26 |
| \((2,3,3)\) | \((0,0,1,1,2)\) | 90 | 12 | 12 |
| \((2,3,3)\) | \((0,1,1,1,1)\) | 15 | 12 | 16 |
| \((3,3,3)\) | \((0,0,0,1,2)\) | 20 | 18 | 27 |
| \((3,3,3)\) | \((0,0,1,1,1)\) | 10 | 18 | 26 |

Since the preceding analytic result gives girth at most fourteen, excluding all its length-thirteen and length-fourteen profiles proves girth at most twelve for every complete wiring of this fixed family. A possible counterexample within this family must attain girth exactly twelve and one of the five displayed profiles. No assertion about other positive supports, other block families, or the general conjecture follows.

Reproduce the bounded integer and incidence diagnostic from the research unit with:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/port_return_structure.py
~~~
