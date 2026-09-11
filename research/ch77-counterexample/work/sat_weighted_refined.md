# Refined weighted order-17 search

The refined weighted order-17 run returned **UNKNOWN after 60.008 solver seconds**. This batch adds proved necessary degree conditions and cycle-weight normalization consequences to the exact search, preserving the target of weights one through seven, total at most 77, weighted outdegree at least seven, and girth at least 12. No counterexample or new exclusion was obtained. The new implementation is [sat_weighted_refined.py](sat_weighted_refined.py); the previously hash-bound encoders remain unchanged.

## Degree consequence

Every sink strongly connected component of a viable positive weighted CH77 base has at least 17 vertices, by the structural and SAT exclusions summarized in [sat_weighted.md](sat_weighted.md). Restricting to a sink component retains its weighted outgoing demands, positive weights, total at most 77, and girth at least 12. Consequently a viable base with exactly 17 vertices must itself be strongly connected.

Every vertex therefore has positive indegree. To bound the outdegree of an arbitrary vertex \(v\), choose a shortest directed cycle **through that vertex**, of length \(\ell\ge12\). If \(v\) pointed to another vertex on this cycle besides its successor, that arc and the remaining cycle segment would give a shorter cycle through \(v\). Thus \(v\) has at most one outgoing neighbor on that cycle and at most \(17-\ell\) outside it. Hence

\[
1\le d^+(v)\le17-\ell+1\le6.
\]

This argument does not assume that every vertex belongs to the particular 12-cycle used as the encoding anchor. Positive indegree is encoded by one disjunction per vertex. The upper outdegree bound uses the existing exact threshold counter on absent outgoing arcs: at least ten of the sixteen possible outgoing arcs must be absent. Weighted outdegree remains an inequality, and no unweighted exact-degree condition is added.

The implementation adds these consequences automatically for order 17, demand seven, total at most 77, and prescribed girth 12. For other parameters it adds them only when the anchor covers the entire base, or when a complete fixed control has been directly checked to be strongly connected. For such a justified base of order \(m\) and prescribed girth \(k\), the bound is \(m-k+1\). No generic strong-connectivity assumption is made for other orders, and the program does not claim that the two degree conditions by themselves enforce strong connectivity.

## Cycle-weight consequence

First cap weights at the demand, as justified in [sat_weighted.md](sat_weighted.md). Among all shortest 12-cycles in the resulting positive weighted base, choose one maximizing the sum of its vertex weights. Rotate this chosen cycle so that vertex zero has maximum weight **among its cycle vertices**. Finally, topologically label the exterior graph, which is acyclic because it has only five vertices and girth is at least 12. These choices can be made simultaneously and preserve every candidate up to relabeling.

For unary weight bits \(U_{v,t}=[w_v\ge t]\), the rotation consequences are

\[
\neg U_{j,t}\lor U_{0,t},
\qquad j=1,\ldots,11,\quad t=2,\ldots,7.
\]

If \(c_a\to x\to c_{a+2}\), with \(x\) outside the anchor, replacing \(c_{a+1}\) by \(x\) creates another simple 12-cycle. Maximality of the chosen cycle's weight sum gives \(w_x\le w_{c_{a+1}}\). The corresponding clauses are

\[
\neg E(c_a,x)\lor\neg E(x,c_{a+2})\lor
\neg U_{x,t}\lor U_{c_{a+1},t},
\qquad t=2,\ldots,7.
\]

Each replacement is compared separately. Several alternatives can overlap, so no inequality summing weights of overlapping replacements is imposed. The local clauses are consequences of a globally maximum-weight cycle; they do not independently certify that the decoded anchor is globally maximum. This is sufficient for existence coverage: every candidate permits the global choice and therefore satisfies all local consequences.

These normalizations can change fixed labels. The constructor therefore rejects their combination with fixed rows or weights unless the caller explicitly marks an already normalized fixed control. The control helper exhaustively chooses a maximum-sum cycle, rotates it, and relabels exterior vertices; it is used only on bounded controls and tests. The actual order-17 search has no fixed rows or weights.

## Coverage and size

The base encoding still searches all positive integer weighted order-17 CH77 constructions, up to the proved normalizations. Anchor existence depends on Shen's theorem after expansion and thinning, as detailed in [sat_weighted.md](sat_weighted.md). The new degree constraints additionally depend on the certified smaller-base exclusions. Neither dependency is a new assumption that a counterexample exists.

| Added condition | Auxiliary variable | Clause |
| --- | ---: | ---: |
| Outdegree at most six | 1,955 | 7,395 |
| Positive indegree | 0 | 17 |
| Cycle-weight rotation | 0 | 66 |
| Single-vertex bypass comparison | 0 | 360 |
| Total addition | 1,955 | 7,838 |

The refined target has **20,972 variables and 80,758 clauses**, compared with 19,017 variables and 72,920 clauses in the earlier order-17 run. It has more clauses because it exposes additional necessary information to the solver; formula size alone does not predict the effect on search.

## Validation

[test_sat_weighted_refined.py](test_sat_weighted_refined.py) passes six tests. The normalization test enumerates all 729 oriented graphs on four vertices. An independent review counted 66 strongly connected graphs and 198 feasible graph/weight assignments under weights one or two and weighted demand two. For each feasible assignment, the test enumerates all shortest cycles, selects a maximum-weight one, rotates and relabels, and verifies that the full refined formula accepts the resulting exact graph and weights.

Further tests check that a generic 17-vertex demand-one graph with five indegree-zero exterior sources and base outdegree twelve remains allowed; that order 18 does not inherit the order-17 strong-connectivity premise; that two overlapping equal-weight bypasses are compared separately; that normalization of fixed controls requires an explicit declaration; and that model decoding rejects an incorrect cycle-weight rotation. A nonuniform four-vertex positive control also passes CaDiCaL and the independent weighted construction verifier.

The full demand-seven positive control [sat_weighted_refined_cycle84.json](sat_weighted_refined_cycle84.json) uses the directed 12-cycle with weights seven, producing an 84-vertex graph of exact outdegree seven and girth 12. Its 8,004-variable, 29,484-clause refined instance is SAT. Independent expansion, thinning, BFS, and Boolean-matrix checks pass, while the counterexample flag is correctly false because its CH threshold is 12.

An independent reviewer checked the strong-connectivity premises, shortest-cycle-through-a-vertex argument, compatibility of the normalization steps, exact clauses, appended counter integration, fixed-control restrictions, and model decoding. No remaining semantic defect was identified. The runner also retains independent expansion, thinning, optional padding, and final graph verification from the weighted route.

## Bounded target run

The target run is [sat_weighted_refined_order17.json](sat_weighted_refined_order17.json). It uses one CaDiCaL 3.0.1 process, a 60-second solver wall-time limit, no conflict cap, and a separate 120-second proof-check limit if UNSAT is reported. Solver and checker durations are recorded separately. No larger-order run is part of this batch.

The solver returned UNKNOWN after 60.008 seconds, with 60.079 seconds total elapsed time. No completed model or UNSAT certificate was produced. The generated CNF has SHA-256 `01ef7f6198612ff9cabc2d0cccc61ff418956c70fd0882d43a2fb454e977e563`. Both this run and the earlier unrefined order-17 run exhausted their solver limits, so the experiment demonstrates neither a runtime improvement nor feasibility or infeasibility at this order.

## Reproduction

Run from the research-unit root:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python -m unittest discover -s work -p test_sat_weighted_refined.py -v
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/sat_weighted_refined.py --order 12 --total 84 --seconds 10 --output /private/tmp/ch77-refined-control.json
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/sat_weighted_refined.py --order 17 --seconds 60 --proof-seconds 120 --output /private/tmp/ch77-refined17.json
```

The executable source hash is `4d36d990ae52b1fa0f8236540300b1fd54bf6c1d6e2e25a5d5a21b9795dfc792`. Each result also records the imported source hashes, exact CNF hash, solver version, limits, and graph-verifier hash when a model is accepted. Archived CNF and proof hashes, if produced, refer to uncompressed contents. UNKNOWN and an unverified solver UNSAT report do not establish exclusion.

Regenerate the target CNF without solver search using `write_dimacs(path, RefinedWeightedEncoding(17, 7, 77, 12), [])`, imported respectively from `sat_search` and `sat_weighted_refined`, with `work` on the Python import path. It must contain 80,758 clauses and match the target hash above.

The counterexample objective remains unresolved. These refinements preserve the target construction and strengthen the existing search; they are not a proof that the target graph exists or cannot exist.
