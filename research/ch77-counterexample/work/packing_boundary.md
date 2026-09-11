# Packing boundary test

The proposed statement remains unproved:

> Does every strongly connected loopless digraph of girth \(g\), and order at most \(2g-2\), contain \(g\) vertices with pairwise-disjoint outgoing neighborhoods?

Complete small-parameter tests found no counterexample for \(3\le g\le6\). The test also completed girth \(7\) through order \(11\), while the order-\(12\) case stopped at the explicit runtime limit. A sharp family immediately outside the proposed order bound fails the packing condition, with exact fractional optimum \(g-\tfrac12\). That family is not a CH counterexample.

## Complete small case

The [recorded enumeration](packing_boundary_result.json) gives:

| Girth | Completed order range | Maximal-exit model checked |
| ---: | --- | ---: |
| 3 | \(3\le n\le4\) | 2 |
| 4 | \(4\le n\le6\) | 43 |
| 5 | \(5\le n\le8\) | 1,392 |
| 6 | \(6\le n\le10\) | 99,707 |
| 7 | \(7\le n\le11\) | 100,242 |

At \(n=g\), chordlessness forces the directed cycle, whose outgoing neighborhoods are distinct singletons. Those trivial cases are included in the completed ranges but omitted from the model counts. Counts refer to the stated normalized attachment models, not graph-isomorphism classes.

Every completed model had a certificate consisting of at least \(g\) pairwise-disjoint outgoing neighborhoods. The generator directly checked every selected pair after finding the certificate.

At \((g,n)=(7,12)\), the outsider subgraph has 302 DAG isomorphism classes. The run completed one class and part of a second, visiting 1,120,297 maximal-exit models without finding a packing defect. It then stopped after approximately 23.00 seconds. This case is **incomplete** and is not excluded.

The completed class was the path on five outside vertices. The partially visited class has outside arcs \(0\to1\to2\to3\), with outside vertex \(4\) isolated from that path. All remaining classes, and the unvisited portion of this one, remain unchecked in this run.

## Why the completed enumeration covers its scope

Fix a shortest cycle \(C=(c_0,\ldots,c_{g-1})\), and let \(k=n-g\le g-2\). The cycle is chordless. The outside subgraph \(F\) is acyclic because it has fewer than \(g\) vertices.

The code generates representatives of every outside DAG by taking every subset of forward arcs in a topological order and identifying the resulting graphs under every outside-vertex permutation. Acyclicity guarantees a topological order, so this loses no graph.

For each outside vertex \(z\), let \(I_z\) be its cycle entry set and \(J_z\) its cycle exit set. Strong connectivity is equivalent to nonempty entries at every source of \(F\) and nonempty exits at every sink. For every reachable outside pair, the exact girth condition is

\[
1\le(j-i)\bmod g\le d_F(z,w)+2
\qquad (i\in I_z,\ j\in J_w),
\]

where \(d_F\) is outside shortest-path length, including \(d_F(z,z)=0\). Necessity follows by closing an outside excursion with a cycle segment. Sufficiency follows by decomposing any cycle into positive cyclic advances, each no greater than the corresponding path length. This also handles cycles with several excursions. Here an excursion has length at most \(k+1\le g-1\), so an excursion returning to its starting cycle vertex is forbidden.

To avoid assuming that the large-girth interval normalization still works at small \(g\), the code begins with **all \(2^g\) entry masks**. It rejects an entry mask only if it alone leaves no possible exit at a reachable outside sink. Every source entry is nonempty.

One outside source is selected as a rotation anchor. Its entry mask is required to be the numerically smallest of all its cyclic rotations. This is an exact orbit representative even when several rotations tie; no unique-gap assumption is made. All other entry sets remain unrestricted by this normalization.

During recursive assignment, compatible exit sets are intersected. A partial assignment is discarded only when a sink's exit set becomes empty; further intersections cannot restore it. At a complete assignment, every compatible exit is added. Every original graph is a subgraph of such a maximal-exit graph with the same entries and outside arcs. Pairwise disjointness in the supergraph persists after deleting any of the added exits.

The auxiliary competition graph joins two row indices precisely when their outgoing neighborhoods intersect. A vertex cover of size at most \(k\) leaves at least \(g\) disjoint rows. The cover search branches on the two endpoints of an uncovered edge and decreases its remaining budget, which exhausts all covers of that size. The resulting row sets are checked directly.

Consequently the completed parameter cases establish the packing statement there. The runtime-truncated case establishes only the recorded partial check.

The [independent checker](packing_boundary_verify.py) reconstructs the complete case \((g,n)=(6,10)\) without importing the generator. It enumerates all oriented four-vertex graphs and extracts the 31 acyclic isomorphism classes, uses Floyd–Warshall distances and direct modular inequalities to build entry domains, and assigns entries in a different order. For every compatible graph it searches six-row subsets directly, rather than using the competition-graph vertex-cover algorithm. All 98,142 models and every per-class count matched; the [verification report](packing_boundary_verification.json) binds the sources and result. It does not recompute the generator's cover-dependent certificate-stream digest, since its packing witnesses may differ. The research lead separately replayed the completed girth-three-through-six enumeration, matching those complete records including their certificate-stream hashes, and reproduced this independent verification report.

## Sharp failure one vertex beyond the bound

For any \(g\ge3\), let

\[
Q_g=C_{2g-1}(1,2).
\]

Thus vertex \(v\), modulo \(2g-1\), points to \(v+1\) and \(v+2\). The graph is strongly connected. A cycle shorter than \(g\) would have a positive increment sum at most \(2g-2\), which cannot be divisible by \(2g-1\). A \(g\)-cycle exists using \(g-1\) increments of \(2\) and one increment of \(1\). Hence its girth is exactly \(g\).

Two different outgoing neighborhoods intersect exactly when their row indices are adjacent on the \((2g-1)\)-cycle. A disjoint-row packing is therefore an independent set in that odd cycle. Each selected index requires its following index to be unselected, giving size at most \(\lfloor(2g-1)/2\rfloor=g-1\); alternating indices attain that size.

The fractional total-domination LP has the feasible primal \(x_v=1/2\) and feasible dual \(y_v=1/2\). Every row and column has two nonzero entries, so both certificates have value

\[
\tau(Q_g)=\frac{2g-1}{2}=g-\frac12.
\]

Thus packing can fail while the correct CH-equivalent fractional inequality \(g-1<\tau(Q_g)\) remains satisfied. These graphs have one vertex more than the proposed bound, so they do not refute the packing question above. They show that its vertex threshold, if valid, cannot be increased even by one.

The smallest example in this oriented family is

~~~json
[[1,2],[2,3],[3,4],[0,4],[0,1]]
~~~

It has \(n=5\), girth \(3\), maximum disjoint-row packing \(2\), and \(\tau=5/2\). Since its outdegree is \(2\) and \(\lceil5/2\rceil=3\), it satisfies CH.

The [exact example record](packing_boundary_example_result.json) contains the full adjacency lists, packing witnesses, and rational primal/dual vectors for \(g=3,\ldots,7\). The [example checker](packing_boundary_example.py) verifies directed girth by BFS, maximum packing by exhaustive subset enumeration, and the LP certificates with exact rational arithmetic.

## Reproduction and unresolved gap

From the research-unit directory, with the cache exports in [README.md](../README.md):

~~~sh
uv run work/packing_boundary.py --max-girth 7 --seconds 23 --output work/packing_boundary_result.json
uv run work/packing_boundary_example.py --output work/packing_boundary_example_result.json
uv run work/packing_boundary_verify.py work/packing_boundary_result.json --output work/packing_boundary_verification.json
~~~

The [enumerator](packing_boundary.py) and example checker use only the Python standard library and one process. The enumeration records its source SHA-256, completion flag for each case and DAG class, certificate-stream hashes, and actual runtime. A run on another machine may stop at a different point in the incomplete case; only its own recorded completed cases are certified.

The general packing statement remains open within this investigation. The boundary family identifies an odd-cycle packing obstruction immediately outside the proposed size range, but no instance of that obstruction was found inside it. No theorem for all girths and no CH counterexample is claimed.
