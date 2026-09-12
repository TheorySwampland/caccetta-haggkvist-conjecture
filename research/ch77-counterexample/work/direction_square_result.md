# Two-step closure diagnostic result

The [frozen proposal](direction_square.md) received one unplanted target call after both fixed controls passed. The target returned UNKNOWN at its 120-second wall limit. It produced no graph or covering certificate. This is an unresolved construction diagnostic, with no exclusion and no new benchmark.

## Construction and execution

All 462 off-diagonal arcs of a 22-vertex parent were free, with exact outgoing degree three. Its child was constrained to be the literal Boolean union of one- and two-step destinations, with minimum outgoing degree seven and no digon or triangle. No indegree, symmetry, connectivity, seed, prescribed cycle or rooted-cut restriction was added.

The operator has exact girth relation \(g(H)=\lceil g(D)/2\rceil\). An admissible parent in this domain has girth seven or eight, and its child has actual girth four. Parent degree three supplies twelve path incidences per row. The intended gain was to reduce endpoint collisions from the matched control's six to at most five at every vertex, giving seven distinct child destinations. The resulting uniform feasible cover would be at most \(22/7\), versus the matched closure control's exact \(11/3\). That would match an existing benchmark unless exact covering evaluation improved it.

The [generator](direction_square.py) was read in full by root and independently reviewed before execution. The frozen source SHA-256 is 2d5ce3b190ddfd97d2623f9cd69377291f78abf230beea7dc91e1ae771795f32. Each call used pinned CPython 3.13.2, ephemeral python-sat 1.9.dev15, CaDiCaL195 with the CaDiCaL 1.9.5 backend, one worker, and no proof logging. There was a separate twenty-second startup allowance; the solver deadline began at the worker's monotonic marker immediately before its only solve call.

| Call | Fixed parent | Child degree bound | Variables | Clauses | Solver wall cap | Observed worker wall time | Terminal outcome |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Control six | Steps 1, 2, 3 modulo 22 | 6 | 14,520 | 50,171 | 5 seconds | 0.011133084 seconds | SAT |
| Control seven | Same | 7 | 14,696 | 50,567 | 5 seconds | 0.007627084 seconds | UNSAT |
| Target | None | 7 | 14,696 | 50,105 | 120 seconds | 120.005140458 seconds | UNKNOWN |

The target DIMACS has 739,980 bytes and SHA-256 9aae1c3ade60a973d9a21087541641f5bb17e7a6f9c4445e42ff9c9c9a99befd. Its clauses equal the negative control's clauses after removing the final 462 parent-pinning units. The fixed control's closure is exactly the degree-six circulant with steps one through six. Uniform primal and dual weights \(1/6\) certify its optimum \(11/3\).

The target worker was killed and reaped at the deadline, with return code -9. It used 117.142924 user CPU seconds, 0.762917 system CPU seconds, and maximum resident set size 236,896,256 bytes on macOS. The saved [target record](direction_square.json), [positive control](direction_square.control6.json), and [negative control](direction_square.control7.json) preserve their original execution metadata. There were three solver calls total, one of them a target call, with no restart, target correction, parameter increase, or LP evaluation.

## Independent acceptance

Root read the separate [acceptor](direction_square_accept.py) in full before its single execution. The standard-library run returned [ACCEPTED](direction_square_accept.json) in 0.254671458 seconds under CPython 3.13.2, with a sixty-second SIGALRM limit. It imported neither the generator nor a solver.

* It reconstructed all 41,195 non-cardinality core clauses in each saved formula and checked variable labels, dimensions, clause categories, raw hashes and the exact target/control relation.
* It checked the positive control's full signed assignment against all 50,171 clauses, checked every one of the 9,240 two-path variables, and independently rebuilt both literal adjacency lists, girths and exact uniform primal/dual certificates.
* It derived 12,966 units from the negative control's original clauses, saved their reason indices and the conflicting clause, and independently replayed that trace from the empty assignment. This proves only the fixed negative control's inconsistency.
* It checked terminal UNKNOWN metadata and absence of a target model, without interpreting timeout as infeasibility.
* It verified the loop-preserving closure and girth identity on all 4,096 loopless four-vertex digraphs, including 3,367 closures with loops and 543 acyclic parents. Separate seven- and eight-cycle controls checked the odd/even boundary. Girth was checked by BFS and Boolean relation powers.

Generic sequential-counter cardinality clauses were not regenerated independently. Their saved bytes, reviewed generator and fixed controls are bound explicitly; the acceptance record states this limitation. There is no target UNSAT certificate, and the input-unit proof for the fixed control does not supply one.

## Direction consequence

This test made low-degree parental topology globally variable and sought a measurable outgoing-destination gain. Its matched circulant was a calibration input only. Timeout supplies no returned collision pattern from which to design a correction, and does not establish either an operator obstruction or solver effectiveness. The exact closure rule and CH77 bridge remain available; this outcome alone does not select a longer run, larger parent or nearby local repair.

The independent [block-reflection construction](direction_switch.md) concerns a different mechanism: it preserves all closed-walk counts while changing outgoing covering demands. Its conditional [strict-gain criterion](direction_switch_gain.md) remains an analytic construction tool with no qualifying parent found. Neither lane has improved the best retained benchmark or fulfilled the full counterexample objective.
