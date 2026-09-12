# State elimination calibration protocol

This protocol fixes one finite verification before execution. The purpose is to distinguish two genuine operator capabilities from the unresolved task of generating an unknown competitive graph. Neither input is a discovery parent: the eight-state amalgamation parent is an inverse expansion of the known seven-state critical circulant; the fifteen-state transit parent is an inverse expansion of the known five-state noncirculant control in [the core-contraction record](direction_core_contraction.json). No target search, parent selection, parameter scan or optimizer is selected.

The analytical claims and their overlap with earlier work are in [amalgamation](direction_amalgamation.md) and [DAG suppression](direction_dag_suppression.md). The earlier [rectangle theorem](direction_rectangle_theory.md#inverse-of-the-line-graph) already proves both line-graph universality and the all-induced covering obstruction of a line parent. Those claims are not new results of this batch.

## Fixed object

* The seven-state child has arcs \(i\to i+1,i+2\pmod7\). The eight-state parent replaces vertex zero by two vertices with outgoing rows \(\{1\}\) and \(\{2\}\), and duplicates every old incoming arc to zero. Parent labels are \(u,v,1,2,3,4,5,6\), indexed zero through seven in that order.
* The five-state child \(Q\) has rows \(\{1,4\},\{2,4\},\{0,4\},\{0,1,2\},\{3\}\). Its fixed primal and dual are \((1,1,1,3,2)/3\) and \((1,1,1,2,3)/3\).
* The fifteen-state parent replaces each \(v\) of \(Q\) by \(v_0\to v_1\to v_2\), with \(v_2\to w_0\) for every \(v\to w\) in \(Q\). Delete all ten vertices \(v_1,v_2\) for the DAG control.
* A three-cycle with two adjacent deleted vertices is the loop-retention control. Its first-return graph must be a single loop of girth one.

## Complete check

The single standard-library checker reconstructs these literal graphs without importing historical generators. All arithmetic used for covering certificates is rational or integer.

* Check exact rectangular products for the eight-to-seven amalgamation, and closed-walk trace equality through power eight. The rectangular identity proves equality at every positive power; finite trace checks alone do not.
* Examine all 256 parent masks and all 128 child masks. For every nonempty sinkless induced graph, check girth independently by breadth-first search and Boolean powers. Except for the full seven-state child, find a binary covering set and a family of disjoint outgoing rows of equal size by complete finite subset enumeration. Store both witnesses. The full child uses its uniform half-weight primal and dual. Record the exact best induced gap \(\tau-g+1\) on both sides.
* Check literal adjacency, girth, and explicit primal/dual certificates of the five-state child and fifteen-state parent. Check first-return closure both by traversal through deleted vertices and by Boolean elimination. Preserve every loop.
* Examine all 32,768 masks of the fifteen-state parent. For every independent deletion set, check its shortcut against the serial expansion on the surviving vertices, using their natural order within each original chain. Group all masks by their five chain lengths. Verify the exact lifted cover and dual for each resulting graph, its BFS/Boolean girth, and the restriction \(\ell_3+\ell_4\ge3\).
* Independently enumerate the nonempty strongly connected cyclic induced subsets of \(Q\). Check exact base primal/dual certificates and the claimed proper-subset classification. For every length vector in \(\{1,2,3\}^5\) satisfying \(\ell_3+\ell_4\ge3\), check each such base component's serial expansion, exact lifted certificates, and actual girth. This is a deliberate superset of the realized independent-deletion patterns. The analytical terminal-component argument extends this finite component check to arbitrary viable induced supports; those supports are not themselves all enumerated.

## Execution and decision

Use the unit's pinned CPython 3.13.2 through `uv`, one process, no third-party dependency, and a sixty-second in-process wall alarm. One invocation writes one new JSON result. It refuses to overwrite an existing result. Record source and protocol hashes, runtime, Python version, complete domain counts, witnesses and status. A failed assertion or deadline is a failed or incomplete verification, never an exclusion. Any necessary correction must be identified before another invocation; no correction or repeat is preselected.

The expected comparison is gap \(1\to1/2\) for amalgamation and gap \(1\to2/3\) for adjacent DAG suppression versus every single independent suppression followed by induced selection. Both resulting children are already known. Successful verification ends this calibration branch. A new construction proposal still needs an input-generation reason independent of reverse-engineering its intended child, and a concrete complete-graph question with a measured degree, girth or covering comparison. This criterion governs renewal of these operators; it is not an extra hypothesis imposed on unrestricted counterexample searches.
