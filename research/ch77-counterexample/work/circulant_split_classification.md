# Covering classification after splitting a critical circulant vertex

Fix integers \(k\ge2\) and \(d\ge2\), and let \(n=kd+1\). Split vertex zero of \(C_n(1,\ldots,d)\) into two copies, both with outgoing neighbors \(1,\ldots,d\), and partition its \(d\) incoming arcs properly between the copies. Let \(G\) be any simple loopless supergraph of this seed, on the same \(n+1\) vertices, with directed girth at least \(k+1\).

Call a copy **full** if it receives arcs from all \(d\) original incoming tails \(I=\{n-d,\ldots,n-1\}\). An incoming arc from the other copy is not counted in this definition. The fractional covering optimum is exactly

\[
\tau(G)=
\begin{cases}
k+\dfrac1{d-1},&\text{if neither copy is full},\\[4pt]
k+\dfrac1d,&\text{if at least one copy is full}.
\end{cases}
\]

Both cases have explicit uniform optimal primal and dual vectors, on a positive support isomorphic to a critical circulant of degree \(d-1\) or \(d\). In particular, neither value reaches \(k\), the covering threshold for this base's girth. At \((k,d)=(11,7)\), these values are \(67/6\) and \(78/7\), extending the sampled [single-split experiment](vertex_split.md) to every admissible addition-only completion of every proper incoming partition.

## Arc location

Refer to all vertices except the two copies as ordinary vertices. Any path in the original circulant between two ordinary endpoints lifts to the split seed: each passage through zero enters whichever copy receives the preceding arc, and both copies retain the same outgoing list. The collapse map gives the reverse distance inequality. Thus distances between ordinary endpoints are unchanged.

If an absent arc between ordinary vertices has forward step \(s>d\), the original return distance is

\[
\left\lceil\frac{n-s}{d}\right\rceil\le k-1.
\]

Its return path lifts, so adding the arc would create a cycle of length at most \(k\). No ordinary-to-ordinary arc can be added to \(G\).

Likewise, either copy can reach an ordinary vertex \(u\) in \(\lceil u/d\rceil\) steps, using forward steps without another passage through a copy. If \(1\le u<n-d\), this distance is at most \(k-1\). An arc from such a vertex back to either copy would create a forbidden short cycle. Consequently every added arc either has a copy as its tail, or goes from an original tail in \(I\) to the other copy. The conclusion concerns location only; individual or simultaneous safety of these possible arcs is not asserted.

## Neither copy is full

Put

\[
R=\{0,d,2d,\ldots,(k-1)d\},
\qquad T=\mathbb Z_n\setminus R.
\]

The notation excludes both copies from \(T\). It has \(k(d-1)+1\) vertices. Give primal and dual weight \(1/(d-1)\) to the vertices of \(T\), and zero elsewhere.

Every interval of \(d\) cyclic positions contains at most one vertex of \(R\): successive gaps in \(R\) are \(d\), except for its last gap of \(d+1\). Every seed row therefore has at least \(d-1\) outgoing targets in \(T\). Redirecting an arc between the two zero-weight copies does not change this count, and each copy's outgoing row also contains \(d-1\) members of \(T\). Adding arcs preserves primal feasibility.

For a dual column at an ordinary vertex, its incoming interval of \(d\) original tails contains at least one vertex of \(R\). The only exception among all original columns would have been column zero, with incoming interval \(I\). No ordinary-to-ordinary arc can be added, and all added arcs with copy tails have dual weight zero. Thus each ordinary column receives at most \(d-1\) positive dual entries. At either copy, the only positive incoming tails belong to \(I\). Since neither copy is full, each receives at most \(d-1\) of them. The dual is feasible.

Their equal objective values prove \(\tau(G)=k+1/(d-1)\). In cyclic order the induced graph on \(T\) contains exactly the next \(d-1\) positive vertices at every row, so it is \(C_{k(d-1)+1}(1,\ldots,d-1)\).

## At least one copy is full

Choose a full copy \(a\), and let \(b\) denote the other copy. The induced seed arcs on the ordinary vertices together with \(a\) form \(C_n(1,\ldots,d)\). Any further arc within that support would create a cycle of length at most \(k\), by the same return calculation used above. Thus the induced graph is exactly that circulant.

Give primal weight \(1/d\) to its \(n\) vertices and zero to \(b\). All support rows meet demand one, and \(b\) retains its \(d\) original outgoing neighbors in the support. This is feasible with total \(n/d=k+1/d\).

Use the same vector as a dual. Every support column has incoming dual sum one. At the excluded copy \(b\), the incoming sum is

\[
\frac{|I\cap N_G^-(b)|+\mathbf1_{a\to b}}{d}.
\]

If \(b\) is not full, this is at most one. If \(b\) is full too, choose the full copy \(a\) so that \(a\to b\) is absent. Such a choice is always possible: both cross-copy directions would create a two-cycle, forbidden because \(k\ge2\). The dual is then feasible at \(b\) as well. Equal objectives give \(\tau(G)=k+1/d\), with induced support exactly \(C_n(1,\ldots,d)\).

This choice treats all both-full cases: no cross arc, either single cross direction, and the inadmissible pair of opposite arcs. It does not require the completed graph to be maximal for additions.

## Hypothesis and scope

The assumption \(k\ge2\) is necessary. For \(k=1,d=2\), a proper split of the bidirected three-vertex complete graph can be completed to the bidirected complete graph on four vertices. Its girth is two and its covering optimum is \(4/3\), below the claimed full-copy value \(3/2\). The two cross-copy directions are permitted in this case. This example is a control for the theorem's hypothesis, not a counterexample to Caccetta–Häggkvist.

The theorem covers all additions on the fixed vertex set that preserve the required girth. It does not cover removing original arcs, splitting more than one vertex, or discarding arbitrary vertex constraints before computing a new covering problem. The explicit optimal supports above have girth \(k+1\), as does every covered graph: the seed contains the smaller critical circulant, and additions cannot increase its girth. Thus positive weighted blowups of the complete covered base cannot violate the mother conjecture through the covering threshold. Other induced supports require their own analysis.

The proof uses explicit feasible primal and dual vectors, not an assumption that the optimum must have a small denominator. The [small-case checker](circulant_split_classification.py) independently enumerates all individually safe arc subsets for selected small parameters, checks girth by two algorithms, and verifies the actual row and column inequalities and full support maps on every admissible graph. Its [record](circulant_split_classification.json) states the exact completed scope and includes the failed-\(k=1\) control. The specialized order-78 analysis is recorded separately in [split_extension_dual.md](split_extension_dual.md).
