# Fractional search

## Result

This bounded constructive search evaluated 178 distinct labeled graphs of directed girth 12 and found no fractional covering optimum at or below 11. The best value remained \(67/6\), already attained by the deleted-circulant baseline and its maximal extension. Thus this batch produced no mother-conjecture counterexample.

The final run completed all 620 proposals in 40.82 seconds of measured computation: four initial graphs, four saturation calls per initial family, and 600 mutations. Random saturation calls start from the initial graph; priority calls start from the incumbent, which may already be maximal. Repeated adjacency hashes reused their exact certificate, giving 178 unique LP evaluations rather than 620. This counts labeled graphs, not isomorphism classes. The exact optima were:

| Exact \(\tau\) | Number of distinct labeled graphs |
| ---: | ---: |
| \(67/6\) | 4 |
| \(56/5\) | 17 |
| \(45/4\) | 42 |
| \(34/3\) | 43 |
| \(23/2\) | 15 |
| \(12\) | 57 |

The graphs have orders 15–21, 67, and 77. Their full adjacency lists, hashes, rational optimal primal and dual vectors, and mutation trace are embedded in [fractional_search_result.json](fractional_search_result.json). The best representative is record 1, with 77 vertices, 541 arcs, outdegrees between 6 and 8, and adjacency hash

~~~text
2a9958058bd7a0750af4a8647ed4d51918cac6b234bc13eb7731cb7289591731
~~~

It is the already known maximal extension of the deleted circulant. Record 43 is a different labeled graph attaining the same objective; no new better value is claimed.

## Objective and construction

The exact objective is the covering LP from [weighted.md](weighted.md):

\[
\tau(Q)=\min\{\boldsymbol1^{\mathsf T}x:Ax\ge\boldsymbol1,\ x\ge0\}.
\]

For a base of girth 12, the target is \(\tau(Q)\le11\). A rational feasible vector meeting that bound can be restricted to its positive support, cleared to positive integer weights with denominator \(q\), and expanded to a graph of order at most \(11q\) and minimum outdegree at least \(q\). Its girth is at least 12, which gives a mother-conjecture counterexample. The code detects the more general condition \(\tau(Q)\le g(Q)-1\), expands a qualifying vector, and invokes the independent complete graph verifier. No stored graph qualified, so no such expansion occurred.

Every reported optimum has matching exact primal and dual certificates. In particular, each of the 178 fixed bases has \(\tau(Q)>11\), excluding positive weighted blow-ups of that particular base as mother counterexamples. Removing vertices and discarding their row constraints creates a different LP; it is not excluded unless separately checked.

## Search

[fractional_search.py](fractional_search.py) uses the deleted 78-vertex circulant and the previously saved nonsymmetric ejection graph as initial graphs. It also forms the induced subgraphs on their stored LP primal supports, of orders 67 and 21, and recomputes their optima with the new row sets. This support operation is not inferred from the earlier fixed-template lower bound.

Saturation has no maximum-outdegree cap. It starts from the individually safe missing arcs, shuffles them with a deterministic seed, and rechecks the current directed return path immediately before each insertion. An arc \(u\to v\) is added only when the current graph has no path from \(v\) back to \(u\) of length at most 10. Adding arcs can only shorten return distances, so the initially safe list contains every possible later safe insertion. At the end no additional missing arc is safe. Some orders prioritize the product \(y_u x_v\), using an optimal dual row weight and an optimal primal target weight.

The mutation phase maintains a separate chain for each initial family. It alternates random deletion followed by saturation with a weighted ejection operation. The latter proposes a missing arc favored by \(y_u x_v\), removes up to eight edges from short return paths, and then inserts the proposed arc if all short return paths have disappeared. Edges whose removal would leave an empty outgoing row are not removed. The repair favors edges with small dual-primal products; this is a heuristic choice, not a proved descent method.

The exact LP is solved after saturation. A lower or equal objective is accepted into its chain; occasional increases are accepted using the recorded cooling schedule, so the chains can leave a strict greedy plateau. The best graph is separately retained. There were 35 successful weighted ejections and 509 accepted mutations, including duplicate graphs. The mutation log records removed arcs, the proposed arc, the saturation insertions, and acceptance.

All maintained graphs remain loopless and simple and have girth at least 12. Deletion cannot create a cycle, and every new cycle after an insertion must use the inserted arc and a return path. The independent audit also reconstructs each recorded mutation and checks every insertion against its then-current graph.

## Observed obstruction

Saturating the nonsymmetric 77-vertex heuristic graph increased its arc count from 532 to 703, with maximum outdegree 13, but its exact optimum stayed at 12. Its record-4 dual assigns weight one to rows

\[
1,8,13,20,26,32,39,49,51,58,68,71
\]

and zero elsewhere. The outgoing neighborhoods of these 12 rows are pairwise disjoint, as directly checked in the [verification report](fractional_search_verification.json). Summing their weighted demands proves total normalized weight at least 12. This gives an explicit reason why the many additional arcs do not improve this particular fractional bound.

Later mutations reached 712 arcs, still with optimum 12. Conversely, several modest arc-count changes worsened the fractional optimum from \(67/6\) to \(56/5\), \(45/4\), or higher values. Arc count alone therefore gives inadequate guidance for this weighted route. The search did use the fractional objective directly in acceptance; it did not discover a mechanism that crosses the threshold.

The stored optimal primals reveal a further pattern. Except for the original heuristic graph's nonuniform 21-vertex support, all 177 other primals have positive value \(1/d\) on exactly \(11d+1\) vertices, for \(d\in\{1,\ldots,6\}\). Thus their objectives have the form \(11+1/d\). Every induced primal-support graph still has girth 12, independently checked by both cycle algorithms, so none of these vectors produces a counterexample through an increase in support girth. This is an observation about the returned LP optima; it does not prove those supports are circulants, that other optimal vectors have the same form, or that the search must preserve the pattern. No new LP optimum on those supports is inferred without reoptimization.

## Exact LP edge case

A preliminary run terminated with a real LP exception when a generated graph had an indegree-zero vertex. The existing helper in [weighted_probe.py](weighted_probe.py) forms its empty dual column as the Python truth value for \(0\le1\), which Sage rejects as a linear constraint. The final search uses that helper when every column is nonempty and a local exact-PPL implementation otherwise. The local implementation skips only the vacuous empty-column dual inequality and retains every original primal row demand. The existing helper and its old hash-bound records were left unchanged.

Ten of the final distinct search graphs have an indegree-zero vertex. An additional explicit regression uses a directed 12-cycle and a thirteenth vertex pointing to cycle vertex 0. Its exact optimum is 12; the thirteenth primal weight is zero, and all 13 primal row constraints remain present. The independent certificate audit checks this regression as well as the ten search cases.

## Verification and reproduction

[fractional_search_verify.py](fractional_search_verify.py) uses only the Python standard library and the earlier independent verification helpers. It explicitly binds every covering certificate to demand 1 and lower weight 0, and checks exact rational primal feasibility, dual feasibility and objective equality; every graph hash, degree and arc count; directed girth by separate BFS and Boolean matrix powers; the initial support reductions and later support-girth observations; every recorded removal and insertion; and maximality after each saturation. All 178 graph certificates and all 620 proposal records passed.

The computation used SageMath 10.9 with exact PPL LPs, one CPU process, deterministic base seed 770901, a 100-second final-run limit and a 600-mutation limit. The final run completed the mutation limit before the time limit. Earlier development and verification computations also kept this batch within the initially allocated 120 seconds of computation. Reproduce from the research-unit root:

~~~sh
DOT_SAGE=/private/tmp/ch77-weighted-sage UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run /usr/local/bin/sage -python work/fractional_search.py --output work/fractional_search_result.json --seconds 100 --mutations 600 > work/fractional_search_run.jsonl
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/fractional_search_verify.py work/fractional_search_result.json --output work/fractional_search_verification.json
~~~

The stored result binds the generating script, existing LP helper and source snapshot by SHA-256. Runtime and potentially solver-selected optimal vectors may vary between environments, so byte-for-byte reproduction of the entire result is not asserted.

## Scope

The exact certificates exclude only the stored fixed bases as positive weighted templates. The bounded mutation search does not prove an optimum over all bases, rule out a different support reduction, or exclude the mother conjecture or all CH77 graphs. The original goal remains a complete independently verified counterexample. A further useful change would need to defeat the observed fractional dual obstruction, rather than merely increase the number of safe arcs.
