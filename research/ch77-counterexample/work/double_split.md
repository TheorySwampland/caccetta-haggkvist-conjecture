# Two-vertex split with dual-guided saturation

## Result

The bounded search produced eight distinct saturated graphs on 80 vertices, all strongly connected with directed girth 12. Four have exact fractional covering optimum \(78/7\), three have optimum \(67/6\), and one has optimum \(56/5\). None improves on \(78/7\) or meets the counterexample threshold eleven.

The run evaluated 17 distinct LP graphs, including the original circulant and eight unsaturated controls, in 4.991408 seconds after Sage setup. It stopped after eight distinct completions because every returned optimal positive support was explicitly isomorphic to a standard critical circulant of degree five, six or seven.

The added arcs invalidated the source optimal dual in 13 of 15 saturation traces. This establishes that the proposed certificate-breaking mechanism was exercised. Nevertheless, three distinct completions acquired different exact certificates at the same optimum as their seeds. Invalidating one optimal dual was insufficient to lower those optima.

The [result file](double_split_result.json) stores every full graph, routing assignment, exact primal/dual certificate, induced-support map, initial candidate order and subsequent priority decision. The [independent verification](double_split_verification.json) passed all 17 LPs and all 24 trace entries, including 421 candidate decisions and 245 accepted arc insertions across repeated saturation orders.

## Routing

Start with \(C_{78}(1,\ldots,7)\) and split vertices \(0\) and \(a\), where \(a\in\{7,13,39,1\}\). Clone labels 78 and 79 project to 0 and \(a\), respectively. Every original or cloned tail first receives the seven projected outgoing targets of its base vertex. For each target that was split, route its incoming arcs to exactly one of the two copies. The routing is performed separately for every actual tail, so a cloned tail may choose a different head copy from its original. Every unsaturated row still has exactly seven distinct outgoing targets.

The incoming tails for each split head are ordered by label. The lowest tail goes to the original head; the remaining tails are shuffled using the recorded routing seed. The balanced variant assigns half the tails, rounded down, to the original and the rest to the clone. The asymmetric variant assigns one incoming tail to original vertex 0, and all but one incoming tail to the other original split vertex. Both copies of each split head have incoming arcs.

This handles adjacent splits consistently. For \(a=1\) or \(a=7\), both copies of tail 0 have arcs projecting to \(a\), and those actual arcs are routed individually. The complete projection and incoming-tail partitions are retained in each seed trace.

All eight seeds have 80 vertices and 560 arcs. Their collapse maps are surjective digraph homomorphisms to the original circulant, so the [covering obstruction](homomorphism_cover.md) ensures that their optima cannot be below \(78/7\). The independent checker verifies every projected edge, both nonempty incoming parts, strong connectivity and directed girth. The collapse argument also prevents short cycles by projecting any such cycle to a short closed walk in the base.

## Saturation priority

Each seed receives an exact optimal primal \(x\) and dual \(y\). The dual remains fixed during a completed saturation. Its current load in column \(v\) is

\[
L_v=\sum_{u:\,u\to v} y_u,
\qquad s_v=1-L_v.
\]

Adding \(u\to v\) increases that load by \(y_u\). A positive-dual tail with \(y_u>s_v\) would make the target column violate this particular dual certificate. The program prioritizes such candidates and updates column loads after every accepted insertion. It obtains a fresh optimal dual only when the completed graph receives its next LP evaluation; the source dual need not remain feasible during construction.

The initial list contains all safe missing arcs, shuffled with a recorded seed. At each step, select the remaining arc with the greatest exact priority tuple, retaining its shuffled position to break ties. Both modes prioritize a positive-dual tail exceeding the target slack. One then ranks the excess \(y_u-s_v\) before the product \(y_ux_v\); the other reverses these two secondary quantities. Every selected arc is rechecked for absence of a return path of length at most ten. Unsafe candidates are discarded, and safe ones are added.

Earlier additions may invalidate initially safe candidates. The checker replays this changing graph and every exact rational priority value. The completed graphs have 576 or 577 arcs, and none admits another safe missing arc. All completions contain arcs that break the original collapse homomorphism.

## Outcome by seed

| Split pair | Routing | Seed \(\tau\) | Completed \(\tau\) | Source dual |
| --- | --- | --- | --- | --- |
| \(\{0,7\}\) | Balanced | \(67/6\) | \(67/6\) | Invalidated |
| \(\{0,13\}\) | Balanced | \(56/5\) | \(78/7\) | Invalidated |
| \(\{0,39\}\) | Balanced | \(56/5\) | \(56/5\) | Still feasible |
| \(\{0,1\}\) | Balanced | \(56/5\) | \(78/7\) | Invalidated |
| \(\{0,7\}\) | Asymmetric | \(67/6\) | \(67/6\) | Invalidated |
| \(\{0,13\}\) | Asymmetric | \(56/5\) | \(78/7\) | Invalidated |
| \(\{0,39\}\) | Asymmetric | \(56/5\) | \(78/7\) | Invalidated |
| \(\{0,1\}\) | Asymmetric | \(67/6\) | \(67/6\) | Invalidated |

For the first seven seeds, both priority modes produced the same completed graph, although their arc order could differ. The run stopped after the first mode for the final seed, when the eighth distinct completion triggered the plateau rule. These are eight specific routing assignments; the table is not a classification of all routings for any pair.

Every persisted optimal vector has one positive weight value. Its support is explicitly mapped to \(C_{56}(1,\ldots,5)\), \(C_{67}(1,\ldots,6)\), or \(C_{78}(1,\ldots,7)\), with weights \(1/5\), \(1/6\), or \(1/7\), respectively. The induced-support maps are checked by complete adjacency comparison. Uniform primal and dual vectors certify the induced graphs' own optima, so removing the zero-weight vertices of these stored solutions cannot improve their objectives.

## Verification and scope

[double_split_verify.py](double_split_verify.py) independently reconstructs the seeded routing and all completed graphs. It verifies exact row constraints, strong connectivity, BFS/Boolean girth agreement, every original LP row and dual column, equality of primal and dual objectives, and complementary slackness. The LP is explicitly bound to demand one and lower weight zero. It also verifies the complete support isomorphisms and their uniform rational certificates.

The replay recreates each shuffled candidate list and subsequent selection with the current column loads, validates all safe/unsafe decisions, checks the first arc invalidating each source dual, and recomputes maximality at completion. Its 245 accepted insertions include repeated saturation traces, and its 17 LP checks concern distinct complete graphs. Seven of the 24 trace entries refer to repeated completions rather than additional LPs.

The caps were 20 distinct LP graphs and 30 seconds after Sage setup. No additional search or LP batch was run. The failure to improve is restricted to these routed seeds and priority rules; it does not exclude other two-vertex splits, further graph modifications or a counterexample to the mother conjecture.

From the research-unit root:

~~~sh
DOT_SAGE=/private/tmp/ch77-weighted-sage UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run /usr/local/bin/sage -python work/double_split.py > work/double_split_run.jsonl
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/double_split_verify.py
~~~

The second command audits the persisted files without running the search or optimizing new LPs. The [terminal log](double_split_run.jsonl) records each distinct evaluation and the plateau stop.
