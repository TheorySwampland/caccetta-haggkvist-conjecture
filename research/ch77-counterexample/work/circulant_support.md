# Circulant support in the fractional search

Every one of the 177 uniform optimal positive supports in the first [fractional search](fractional_search.md) is isomorphic to a standard circulant. Explicit bijections verify the entire adjacency relation, strengthening the earlier observation about denominators and regular degrees. This concerns the returned primal-support graphs; the full searched graphs can still be different and nonisomorphic.

## Exact identity

For a returned primal vector whose positive value is \(1/d\), its positive support has \(n=11d+1\) vertices. The [stored map](circulant_support_result.json) lists those vertices in a cyclic order \(v_0,\ldots,v_{n-1}\). Every row satisfies the exact equality

\[
N_Q^+(v_i)\cap\{v_0,\ldots,v_{n-1}\}
=\{v_{i+1},\ldots,v_{i+d}\},
\]

where subscripts are read modulo \(n\). Thus the induced support is precisely \(C_{11d+1}(1,\ldots,d)\) under that bijection. There are no extra support arcs, missing arcs, or unidentified labels.

| Degree \(d\) | Support order | Matched record count |
| ---: | ---: | ---: |
| 1 | 12 | 56 |
| 2 | 23 | 15 |
| 3 | 34 | 43 |
| 4 | 45 | 42 |
| 5 | 56 | 17 |
| 6 | 67 | 4 |
| Total | — | 177 |

The sole remaining record is number 3, whose returned positive weights are nonuniform and whose objective is 12. The recognition program does not classify that support. Its absence from the matched list is not a negative isomorphism certificate.

Each matched induced support has both indegree and outdegree \(d\). Constant primal and dual coordinates \(1/d\) therefore give matching feasible certificates of value \(11+1/d\) for its own covering LP. Consequently deleting the zero-weight vertices and discarding their row constraints cannot improve the objective on any of these 177 particular supports. This inference uses their checked adjacency identities and explicit uniform duals; it requires no additional optimization. It does not apply to arbitrary vertex subsets or to the unclassified nonuniform support.

## Map construction and check

The [generator](circulant_support.py) follows the unique successor when \(d=1\). When \(d\ge2\), it joins support vertices whose outgoing neighborhoods intersect in exactly \(d-1\) vertices. For the recognized graphs this gives an undirected cycle; the generator tries both cyclic orientations. Recognition succeeds only after an explicit comparison of every directed adjacency row with the next \(d\) cyclic vertices. The overlap heuristic alone is never accepted as evidence of isomorphism.

The separate map-check path skips recognition. It verifies that every original record is represented, identifies the positive support from the exact saved rational vector, checks bijectivity, and compares every induced outgoing neighborhood with the claimed circulant targets. The result binds the original fractional-search result and generator source by SHA-256.

An independent reviewer reconstructed all 177 orders using incoming-neighborhood intersections instead. Working within each induced support, for each source \(u\) the reviewer selected the unique outgoing neighbor \(v\) for which \(|N^-(u)\cap N^-(v)|=d-1\), followed the resulting successor relation, and independently compared the full directed adjacency relation. This recovered the same six degree classes and counts. The explicit maps allow verification without relying on either reconstruction method.

From the research-unit directory, using the writable cache exports in [README.md](../README.md):

~~~sh
uv run work/circulant_support.py work/fractional_search_result.json --output work/circulant_support_result.json
uv run work/circulant_support.py work/fractional_search_result.json --verify work/circulant_support_result.json
~~~

## Consequence for further search

The recorded mutations changed whole graphs and arc counts, but their returned uniform optima exposed the same standard family on positive supports. Increasing full-graph asymmetry therefore did not demonstrate departure from that family in the part used by the fractional construction. This is evidence about the completed experiment, not an invariant of its algorithm or of all optima on those graphs.

The stronger starting benchmark \(C_{78}(1,\ldots,7)\) has \(\tau=78/7\): constant vectors \(1/7\) are matching primal and dual certificates because every incoming and outgoing degree is seven. Its girth is 12, so it still fails the threshold \(\tau\le11\). More generally, larger circulants \(C_{11d+1}(1,\ldots,d)\) trivially approach 11 from above. Merely increasing \(d\) is not evidence of a new counterexample mechanism. A useful mutation result would improve the benchmark at the same starting order, expose a different fractional support, or cross the exact threshold with a fully verified construction.
