# A competitive non-circulant extremal graph

The explicitly recorded digraph has

\[
n=64,\qquad d^+=d^-=21,\qquad g=4,\qquad
\tau=\frac{64}{21}=3+\frac1{21}.
\]

It is not vertex-transitive and therefore is not a circulant. It exactly matches the parameters and covering value of the critical circulant \(C_{64}(1,\ldots,21)\), with integer slack one. This is a competitive structural control from the literature, not a counterexample or a proposed escape from a known class.

## Primary construction and scope

Razborov describes equal-leaf-count trees with some branches flat and others split across two levels, observing:

> “These in particular lead to extremal examples that do not possess a vertex-transitive group of automorphisms.”

The location is Section 2, printed page 6 of [arXiv:1107.2247v2](https://arxiv.org/pdf/1107.2247v2). The instance below takes both inner branching factors to be four. The [downloaded primary PDF](direction_extremal_source.pdf) is hash-bound in the record.

The paper's Claim 2.2 and Theorem 3.1, printed page 7, place this construction inside a forbidden-induced-subgraph class for which the triangle case of CH is proved. Thus choosing another tree inside the same construction is not an escape mechanism. The finite parameters and nontransitivity certificate below are checked directly.

Generic heterogeneous substitution was already analyzed in [direction_composition.md](direction_composition.md). This record supplies a different concrete object: an exact finite extremal graph with competitive degree and cover, rather than another lift of the earlier five- or seven-vertex bases.

## Complete finite definition

Partition labels \(0,\ldots,63\) into four cells \(V_i=\{16i,\ldots,16i+15\}\). Put every arc from \(V_i\) to \(V_{i+1\bmod4}\), with no other inter-cell arcs.

Inside \(V_0\), use the graph \(F=C_{16}(1,2,3,4,5)\): local vertex \(u\) points to \(u+1,\ldots,u+5\) modulo 16.

Inside each of \(V_1,V_2,V_3\), use \(B=C_4[C_4]\). Write a local label as \(4a+b\), with \(a,b\in\{0,1,2,3\}\). It points to all four vertices \(4(a+1\bmod4)+t\), and to \(4a+(b+1\bmod4)\).

Both internal graphs are regular of incoming and outgoing degree five. The full graph therefore has both degrees \(16+5=21\), and 1,344 arcs. Its complete adjacency appears in [direction_extremal.json](direction_extremal.json).

Every internal graph has girth four. For \(F\), at most three positive steps of size at most five cannot sum to a positive multiple of sixteen. For \(B\), a cycle either stays inside a directed four-cycle or uses at least four transitions between its smaller cells. The same reasoning applies to the outer four cells. The explicit full-graph cycle

\[
0\longrightarrow16\longrightarrow32\longrightarrow48\longrightarrow0
\]

proves that the full girth is exactly four.

## Exact cover and nontransitivity

The uniform vectors \(x_v=y_v=1/21\) are feasible primal and dual covers, with every row and column sum exactly one. They certify \(\tau=64/21\).

Exact integer elimination gives

\[
\det A=-8\,610\,509\,061\ne0.
\]

Since the optimal dual is strictly positive, every optimal primal must make every outgoing row tight. Nonsingularity then forces the displayed primal to be the unique optimum. In particular, all 64 states remain in its positive support.

To distinguish the two vertex types, count arcs in the induced outgoing neighborhood of a vertex. Every such neighborhood contains a full next cell, contributing 80 arcs, and five vertices in the owner's current cell, each pointing to all sixteen vertices of that next cell, contributing another 80.

For a vertex in \(V_0\), its five internal targets induce a transitive tournament with ten arcs. In the other cells, the five internal targets consist of a directed four-cycle and one vertex pointing to all four, giving eight arcs. The invariant is consequently

\[
|E(G[N^+(v)])|=
\begin{cases}
170,&v\in V_0,\\
168,&v\in V_1\cup V_2\cup V_3.
\end{cases}
\]

An automorphism preserves this count, so it cannot act transitively on the vertices. Every circulant has transitive cyclic translations; this graph is therefore not isomorphic to any circulant, independently of its local cell descriptions.

## Benchmark and record

The rational gap is

\[
\tau-(g-1)=\frac1{21},
\]

and the all-one integer weights have demand 21, order 64, and slack

\[
64-21(4-1)=1.
\]

These are exactly the same values as the critical circulant at the same order and degree. CH requires a cycle of length at most \(\lceil64/21\rceil=4\), and the displayed four-cycle satisfies that requirement.

The lesson for the research direction is concrete: a graph can lose vertex transitivity while retaining the exact extremal ratio. This single known-class example supplies a competitive non-circulant control. It neither improves the boundary nor justifies a neighboring search.

[direction_extremal.py](direction_extremal.py) checks the complete graph, rational primal and dual, exact determinant, both neighborhood-invariant values, and girth by independent BFS and Boolean powers. It also compares every adjacency entry with Razborov's first-differing-coordinate definition using explicit rational coordinates. The diagnostic took approximately 0.028 seconds; no solver or candidate-family scan was used.

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_extremal.py --output /private/tmp/ch77-extremal-replay.json
~~~
