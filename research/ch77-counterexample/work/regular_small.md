# Small exact-degree diagnostic

## Result

The three checked parameter sets have no loopless simple digraph with exact outdegree \(d\), exact directed girth \(g\), and unequal indegrees:

| Order \(n\) | Outdegree \(d\) | Exact girth \(g\) | Evidence |
| --- | --- | --- | --- |
| 7 | 2 | 4 | Direct UNSAT, DRAT proof checked |
| 9 | 2 | 5 | Direct UNSAT, DRAT proof checked |
| 10 | 3 | 4 | Two covering cases, both UNSAT with checked DRAT proofs |

Each order satisfies \(n=d(g-1)+1\). Total time inside the five solver subprocesses was 3.119752 seconds, within the ten-second allocation. No unequal-indegree witness was found, so there is no new witness LP to optimize. These small exclusions do not establish any regularity statement for 78 vertices or for other parameters.

The [verification record](regular_small_verification.json) contains complete regular positive controls at all three orders. Independent BFS and Boolean matrix powers give their stated girths. Explicit uniform primal and dual vectors \(1/d\), checked with exact rational arithmetic, certify their covering optima \(7/2\), \(9/2\), and \(10/3\), respectively.

## Family

[regular_small.py](regular_small.py) calls the existing [RegularRepairEncoding](regular_repair.py) through `repair_family`, freeing every outgoing row. The standard circulant supplies only an initial label map and a positive control; none of its outgoing rows is fixed in a search formula. The encoding requires exact outdegree \(d\), excludes all shorter cycles, fixes a chordless cycle on labels \(0,\ldots,g-1\), and requires some vertex to have indegree at least \(d+1\).

The last condition is equivalent to unequal indegrees: the total indegree is \(nd\), so any nonconstant indegree sequence must have an entry above \(d\). Every graph of exact girth \(g\) has a shortest, necessarily chordless, \(g\)-cycle that can receive the prescribed labels. Thus the anchor retains every isomorphism class of exact girth \(g\) for these all-row-free searches. No coverage of graphs with girth greater than \(g\) is asserted here.

## Split

The initial ten-vertex formula reached its three-second limit without a decision. That timeout remains recorded as unknown. [regular_small_split.py](regular_small_split.py) then made two separate calls, requiring indegree at least four at vertex 0 or vertex 4.

These two cases cover the anchored ten-vertex family. Any vertex of indegree at least four either lies on the prescribed four-cycle or outside it. A cyclic rotation of the four cycle labels sends a high-indegree cycle vertex to 0. A permutation of the six outside labels sends a high-indegree outside vertex to 4. Both relabelings preserve the prescribed cycle and the all-row-free graph requirements. No other row or label restriction is imposed. Therefore a graph in the original family would give a model in at least one split formula.

Both split formulas were proved UNSAT in about 0.012 and 0.043 seconds. This conclusion uses their checked proofs and the covering relabeling argument; the original timeout by itself supplies no exclusion.

## Verification

[regular_small_verify.py](regular_small_verify.py) binds the search records to their source hashes, reconstructs all five DIMACS files byte for byte, and reruns DRAT verification for the four completed UNSAT proofs. The encoding's graph semantics rely on the earlier independently reviewed anchor/excursion derivation and [regular-repair semantic tests](test_regular_repair.py). The proof checker establishes unsatisfiability of the persisted formulas; it does not replace that encoding argument.

For each order, the verifier also checks a complete circulant control. The edge assignment is consistent with the formula permitting regular indegrees and is rejected when unequal indegree is required. Its adjacency, indegrees, independent graph-verifier result and exact primal/dual certificate are all persisted. These controls check that the requested graph conditions themselves are attainable at the boundary.

The [initial record](regular_small_search.json) and [split record](regular_small_split_search.json) identify every formula, completed proof and terminal solver log. The incomplete proof fragment from the timed-out ten-vertex call is unused and was moved to ignored `.aux/regular_small_10_3_4.partial.drat`; it is not an UNSAT certificate.

## Reproduction

From the research-unit root, rerun the certificate audit without repeating any SAT search:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/regular_small_verify.py
~~~

To reproduce the bounded search calls:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/regular_small.py search
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/regular_small_split.py
~~~

Wall limits can change a slower replay's terminal status. The stored proof-backed exclusions are independently checkable without obtaining the same solver timings. This diagnostic found no small nonregular control; it neither supplies a counterexample nor justifies expecting rigidity at the original parameters.
