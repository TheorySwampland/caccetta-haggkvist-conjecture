# Vertex-split saturation

## Result

Splitting a vertex of \(C_{78}(1,\ldots,7)\), then adding arcs that break the natural collapse homomorphism, produced eight distinct saturated graphs of directed girth 12. Three attained exact fractional covering optimum \(78/7\); five had optimum \(67/6\). None improved on the benchmark \(78/7\), and none met the counterexample threshold eleven.

The bounded run evaluated 15 distinct graphs: the original circulant, six unsaturated split seeds and eight saturated graphs. It stopped at the requested support plateau after 4.115480 seconds following Sage setup. Every optimum had an explicit positive-support isomorphism to \(C_{67}(1,\ldots,6)\) or \(C_{78}(1,\ldots,7)\).

The [result file](vertex_split_result.json) stores all complete graphs, exact primal and dual certificates, support maps and arc-addition traces. The [independent audit](vertex_split_verification.json) passed all 15 LPs and all 18 trace entries, including three repeated saturation outcomes.

## Construction

Keep original vertex 0 and introduce clone 78. Both initially have outgoing neighbors \(1,\ldots,7\). Partition the seven incoming tails \(71,\ldots,77\) between the two copies, with both parts nonempty. Swapping the two copies identifies complementary partitions, so require tail 71 to enter original vertex 0. The remaining six assignments are encoded by a mask from 0 through 62: bit \(b\) assigns tail \(72+b\) to the original vertex; an unset bit assigns it to the clone. Mask 63 would leave the clone with no incoming arc and is excluded from this construction.

Each unsaturated seed has 79 vertices, 553 arcs and exact outdegree seven. Collapsing the clone to vertex 0 is a digraph homomorphism to the original circulant. A short directed cycle in the split seed would therefore project to a short closed walk in the original graph and contain a forbidden short cycle. Each seed has girth at least twelve; the independent checks establish equality. The two nonempty incoming parts and identical outgoing rows allow paths through the base to lift to either copy. The checker also verifies strong connectivity directly in both graph directions.

Every completion first adds \(78\to8\). The unique length-ten return from 8 to 0 in the original circulant uses ten step-seven arcs and ends through tail 71. That tail enters the original copy, so the return does not reach the clone in the split seed. The code checks this claim directly before insertion: in all eleven tested saturation traces, the shortest return from 8 to clone 78 had length eleven. It also independently verifies the girth of the completed graph immediately after this first insertion.

The remaining safe missing arcs are shuffled deterministically. One ordering gives priority to outgoing arcs from either split vertex; the other uses the shuffled order directly. Each insertion is rechecked against the current graph and requires no return path of length at most ten. Earlier insertions can invalidate a later candidate, so the initial candidate list alone is not used as a safety certificate.

Every completed saturation added eight arcs and reached 561 arcs. The final outgoing degrees vary, with minimum seven and maximum between nine and fourteen across the eight distinct graphs. In particular, these full graphs extend beyond the earlier exact-outdegree-seven families. Every completion contains arcs that break the collapse homomorphism, including the forced arc \(78\to8\). Independent replay confirms that no further missing arc can be added while retaining girth at least twelve.

## Objective

The [homomorphism covering argument](homomorphism_cover.md) explains the unsaturated obstruction. If a graph maps onto a base by a digraph homomorphism, aggregate any feasible covering weights over the vertex fibers. The aggregated weights remain feasible on the base, so the covering optimum cannot decrease. The split seeds consequently cannot beat \(78/7\) while all their arcs respect the collapse map.

There is a stronger exact certificate for every proper incoming partition. Let

\[
T=(\mathbb Z/78\mathbb Z)\setminus\{0,7,14,\ldots,70\},
\qquad |T|=67,
\]

excluding the clone as well. Assign both primal and dual weight \(1/6\) on \(T\), and zero elsewhere. Every outgoing row meets \(T\) in at least six vertices. The only unsplit incoming block with seven tails in \(T\) was \(\{71,\ldots,77\}\), entering vertex 0; the proper partition divides it into two blocks of at most six. Thus every dual column has total at most one. Both objective values equal \(67/6\), proving this optimum for all 63 unsaturated seeds. The six computed seed controls agree with that certificate.

Saturation weakens the primal row demands by adding neighbors and can improve on \(67/6\). The sampled completions recovered \(78/7\) in three cases, but made no further improvement. Their optimal positive supports have uniform weights \(1/7\) on 78 vertices or \(1/6\) on 67 vertices. Complete adjacency maps identify the induced supports as the corresponding standard circulants. Uniform primal and dual certificates on those induced supports establish their own optima, so deleting the zero-weight vertices of these particular stored optima cannot lower the value.

The first safe arc \(78\to8\) alone preserves the universal \(67/6\) certificate for all 63 partitions. Adding an arc preserves primal feasibility, and the added arc's tail has dual weight zero, so every dual column sum is unchanged. Thus all singly augmented seeds still have exact optimum \(67/6\), even though their collapse homomorphism is broken. A later arc from a positive-dual tail can invalidate this particular dual certificate if its target column has insufficient slack; full saturation can therefore lower the optimum, as the sampled completions demonstrate.

## Scope

The canonical partition order starts with masks \(0,21,42,62\), then lists the remaining masks increasingly. Two saturation orders are available per partition. The run tested masks \(0,21,42,62,1,2\) and stopped after the first saturation order for mask 2.

| Mask | Unsaturated optimum | Split-vertex priority | Shuffled priority |
| --- | --- | --- | --- |
| 0 | \(67/6\) | \(78/7\) | \(67/6\) |
| 21 | \(67/6\) | \(67/6\) | Same completed graph |
| 42 | \(67/6\) | \(78/7\) | Same completed graph |
| 62 | \(67/6\) | \(78/7\) | Same completed graph |
| 1 | \(67/6\) | \(67/6\) | \(67/6\), distinct graph |
| 2 | \(67/6\) | \(67/6\) | Not run |

The limits were 20 distinct LP graphs and 30 seconds after Sage setup. The early-stop rule required eight distinct saturated optima, all with recognized standard-circulant supports and none below \(78/7\); that rule triggered. The universal unsaturated certificate is a theorem about all proper partitions. The saturation observations cover only the recorded partitions and orders and do not exclude further completions or modifications.

## Verification

[vertex_split_verify.py](vertex_split_verify.py) reconstructs every seed from its incoming partition and replays the deterministic saturation order. It checks all 88 arc insertions across the eleven saturation traces, including duplicate outcomes, and verifies that the final graphs are maximal for safe arc additions. It recomputes strong connectivity, the collapse-violating arcs, and BFS/Boolean girth agreement for every stored graph.

The checker binds every LP to demand one and lower weight zero, preserves every original graph row, and checks feasibility, equal primal/dual objectives and complementary slackness using exact rational arithmetic. It verifies every support map by comparing complete induced adjacency and checks independent uniform certificates on each mapped support. Source and graph hashes bind the persisted records. The audit introduces no additional LP evaluations or search proposals.

From the research-unit root:

~~~sh
DOT_SAGE=/private/tmp/ch77-weighted-sage UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run /usr/local/bin/sage -python work/vertex_split.py > work/vertex_split_run.jsonl
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/vertex_split_verify.py
~~~

The second command audits the stored artifacts without rerunning the search. The [terminal log](vertex_split_run.jsonl) records each distinct evaluation and the final stop reason. No counterexample was found.
