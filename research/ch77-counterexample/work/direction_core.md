# Hamiltonian structure of a minimum positive core

Below twice the required girth, a minimum-order covering core must contain a Hamiltonian cycle, and the absolute determinant of its adjacency matrix equals its number of directed Hamiltonian cycles. This gives a complete Hamiltonian-anchor representation and an integer denominator constraint. It does not eliminate the competitive circulants already seen, and a larger determinant is not evidence of a better covering ratio.

The [current direction](direction.md) and [entry mandate](../ENTRY.md) remain the complete counterexample objective. The reductions below authorize no renewed order-seventeen search or other neighboring target. Their useful change is a completeness justification for a representation, rather than another retained graph backbone.

## Which minimum is being taken

Fix a required girth \(g\ge3\) and a feasible threshold \(T\). Choose a graph of minimum order among all graphs with girth at least \(g\) and covering optimum \(\tau\le T\). The same statements hold with a strict threshold \(\tau<T\). This is different from choosing a minimum-order graph attaining the globally best covering value, although the earlier [tight-row proof](direction_joint_tight.md) applies in both cases.

Every optimal cover of this minimum-order threshold graph is positive. Otherwise restriction to its positive support preserves every remaining row demand and the same threshold, while girth cannot fall. An optimal basic cover therefore has every row tight and independent. Its adjacency matrix \(A\) is invertible, and the same zero-dual-coordinate perturbation used in the tight-row proof gives

\[
x=A^{-1}\mathbf1>0,\qquad
y=A^{-T}\mathbf1>0,\qquad
Ax=A^Ty=\mathbf1,\qquad
\tau=\mathbf1^Tx=\mathbf1^Ty.
\tag{1}
\]

These are unique optimal primal and dual vectors. The graph is strongly connected: a proper sink component would retain its covering demands with strictly smaller total positive weight, giving a smaller graph still meeting the threshold. No claim of minimum order is made merely because an arbitrary graph satisfies (1).

## Cycle covers and the determinant

Let the core have order \(k\). A nonzero term in the determinant expansion of its zero-one adjacency matrix selects one outgoing arc and one incoming arc at each vertex. It is exactly a directed spanning cycle cover. If this cover has \(c\) cycles, its permutation sign is \((-1)^{k-c}\). Since every cycle has length at least \(g\), the number of its cycles is at most \(\lfloor k/g\rfloor\).

Invertibility guarantees at least one nonzero term. Therefore, whenever

\[
g\le k<2g,
\tag{2}
\]

every spanning cycle cover is a single Hamiltonian cycle. All terms have the same sign. If \(H\) counts directed Hamiltonian cycles modulo rotation, retaining both orientations when present, then

\[
\det A=(-1)^{k-1}H,\qquad H\ge1.
\tag{3}
\]

This also shows that any girth-at-least-\(g\) graph in the range (2) containing a Hamiltonian cycle is automatically nonsingular. Invertibility supplies no additional rejection after such an anchor is imposed.

The upper-order hypothesis is essential. In the verified comparison graph \(C_{10}(1,2,3)\), of girth four, there are 64 Hamiltonian cycle covers and 61 covers with two cycles. Its determinant is \(-64+61=-3\), not minus 64. Outside (2), cancellation between cycle-cover signs must be retained.

## A complete anchor and integer weight data

Relabel one guaranteed Hamiltonian cycle as \(0\to1\to\cdots\to k-1\to0\). An additional arc of forward cyclic distance \(d\) closes along the anchor to a cycle of length \(k-d+1\). Thus its distance must lie in

\[
2\le d\le k-g+1.
\tag{4}
\]

The anchor arcs are mandatory, and all arcs in (4) remain free subject to the full short-cycle constraints. This represents every minimum threshold core satisfying (2), up to a relabeling. It does not justify retaining further steps from a circulant. Its naive size is still \(2^{k(k-g)}\), for example \(2^{85}\) at \((k,g)=(17,12)\); a completeness improvement is not a computational feasibility claim.

The adjugate formula in the range (2) gives positive integer vectors

\[
p=(-1)^{k-1}\operatorname{adj}(A)\mathbf1,
\qquad
s=(-1)^{k-1}\operatorname{adj}(A)^T\mathbf1,
\]

with

\[
x=\frac pH,\quad y=\frac sH,\quad
Ap=A^Ts=H\mathbf1,\quad
1\le p_i,s_i\le H,\quad
\tau=\frac{\sum_i p_i}{H}.
\tag{5}
\]

The upper bounds hold because every column and row is nonempty and the positive primal and dual sums in (1) equal one. Individual entries of the adjugate need not have one sign; it is the displayed row and column sums that are positive.

In particular, the least common denominator of the optimal primal is

\[
q=\frac{H}{\gcd(H,p_1,\ldots,p_k)},
\qquad q\mid H.
\tag{6}
\]

A target \(\tau\le g-1\) is the exact integer inequality \(\sum_i p_i\le(g-1)H\). This couples the proposed weight data to cycle-cover counts rather than introducing an arbitrary denominator cutoff. It remains necessary data, not a sufficient construction: all adjacency, positivity and girth requirements must hold together.

Using the previously [recorded denominator boundary](denominator.md), a qualifying vector also needs \(q\ge\lceil(g+2)/2\rceil\). That consequence uses the recorded Shen theorem and inherits its stated source qualification. Thus a minimum threshold core at girth at least twelve and order 16–23 would need at least seven Hamiltonian cycles. The lower order sixteen here comes from the separate [small-base exclusion](weighted_three.md). Neither statement asserts that any such core exists.

## What small determinants do and do not imply

If \(H=1\), (5) forces \(x=\mathbf1\), so every row is a singleton. The Hamiltonian core is then exactly the directed \(k\)-cycle and has \(\tau=k\).

The independently documented [private-edge contraction](direction_core_contraction.md) distinguishes fixed-girth and across-parameter minimization. In a core satisfying (1), a coordinate \(x_v=1\) or \(y_u=1\) identifies an edge \(u\to v\) whose tail has unique out-neighbor \(v\) and whose head has unique in-neighbor \(u\). Contracting it lowers \(\tau\) by one but can lower girth by one. This is available for a globally minimum-order counterexample across parameters, not as an automatic restriction at one fixed required girth.

If a core in (2) has \(H=2\) and no private edge, (5) and the strict inequalities \(x,y<\mathbf1\) force \(p=s=\mathbf1\). It is then exactly two-in/two-out regular, with uniform cover \(\tau=k/2\). This is not a classification of all such regular graphs or of larger determinants.

The observed competitive graph \(C_7(1,2)\) has positive primal and dual \(\mathbf1/2\), determinant two, two Hamiltonian cycles and girth four. More generally \(C_{2g-1}(1,2)\) has exactly two Hamiltonian cycles: a Hamiltonian walk takes \(2g-1\) steps of sizes one or two; closure forces all steps to be one or all to be two. Both choices are Hamiltonian because \(2g-1\) is odd. The graph has girth \(g\) and optimum \((2g-1)/2\). Thus invertibility and positivity do not remove this known competitive family.

## A larger-determinant countercontrol

For each \(g\ge3\), take an outer directed path on \(g-1\) vertices, an inner directed \(g\)-cycle, arcs from the last outer vertex to every inner vertex, and arcs from every inner vertex to the first outer vertex. There are \(2g-1\) vertices.

Every cycle either stays on the inner cycle or uses the complete outer path and at least one inner vertex, so the girth is \(g\). A Hamiltonian cycle must use the complete outer path and a spanning directed path through the inner cycle. Its first inner vertex can be chosen in exactly \(g\) ways; hence \(H=\det A=g\).

The primal weights are \((g-1)/g\) at the first outer vertex, one at the other outer vertices, and \(1/g\) at each inner vertex. The dual has \((g-1)/g\) at the last outer vertex, one at the other outer vertices, and \(1/g\) at each inner vertex. They are positive, satisfy (1), and give

\[
\tau=g-\frac1g.
\]

At \(g=12\), this is an explicit order-23 graph with determinant twelve and optimum \(143/12\), worse than the same-order \(C_{23}(1,2)\) value \(23/2\). It has private outer-path edges. It therefore refutes a determinant-at-most-two assertion under positivity and (2), but does not refute such an assertion with additional irreducibility hypotheses. This is a calibration of the proposed constraint, not a renewed composition target.

[direction_core.py](direction_core.py) and [direction_core.json](direction_core.json) retain exact inverses, positive primal/dual vectors, every spanning cycle cover and the determinant signs for four fixed controls: \(C_7(1,2)\), \(C_{10}(1,2,3)\), and the displayed path-cycle graph at girths four and twelve. No graph-family scan or solver is used. Reproduce from the research unit with:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_core.py
~~~
