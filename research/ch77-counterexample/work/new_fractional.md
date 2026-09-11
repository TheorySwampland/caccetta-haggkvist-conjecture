# New fractional seed

## Result

Four initial families independent of the earlier deleted-circulant and heuristic snapshots produced no improvement in fractional covering. The completed batch made 76 proposals, evaluated 14 distinct labeled graphs with exact primal and dual LP certificates, and took 0.75 seconds of measured computation. Its best value was \(\tau=12\), above the girth-12 counterexample threshold 11.

| Initial family | Order | Initial \(\tau\) | First saturated \(\tau\) | Second saturated \(\tau\) |
| --- | ---: | ---: | ---: | ---: |
| Two disjoint directed 12-cycles | 24 | 24 | 12 | 13 |
| Three disjoint directed 12-cycles | 36 | 36 | 16 | 13 |
| Disjoint directed 12-cycle and 13-cycle | 25 | 25 | 12 | 14 |
| Directed 12-cycle with 12 acyclic outsiders | 24 | 15 | 12 | 12 |

Every stored graph has directed girth 12. Every returned optimal primal has only zero and one entries, so its least denominator is 1 and it has one distinct positive value. Every returned dual is also zero-one and exhibits as many pairwise-disjoint outgoing neighborhoods as its objective value. In particular, each graph has a packing of at least 12 such neighborhoods. These exact certificates explain the failure of each stored fixed base as a positive weighted template.

The [result](new_fractional_result.json) embeds all 14 adjacency lists, hashes, exact LP vectors, initial definitions and complete modification records. The [run log](new_fractional_run.jsonl) records each new evaluation. The tied best representative has 24 vertices and 222 arcs; the tie uses arc count after the fractional and novelty criteria. No improvement over the earlier \(67/6\) benchmark is claimed.

## Mechanism

[new_fractional.py](new_fractional.py) constructs the three disjoint-cycle seeds explicitly. For the fourth seed, each new vertex points to one, two or three uniformly sampled earlier vertices, using the recorded seed; those added vertices induce no cycle. All initial rows are nonempty. No strong connectivity, equal indegree or maximum-outdegree restriction is imposed.

Each family receives two deterministic random saturation orders. The existing reviewed saturation helper rechecks the directed return path before every insertion. The observed outcomes were not all \(\tau=12\), so the code's literal all-eight-equal-12 packing gate did not trigger.

The search nevertheless changed mechanism immediately after saturation. Its coordinated operation forces up to two proposed arcs, removing edges from short return paths before each insertion. Unlike the preceding search, removal may temporarily leave an outgoing row empty. The operation then tries to repair empty rows by adding safe arcs or by further path ejection. It permits at most 16 deletions and 24 repair iterations. A completed proposal must restore every row to positive outdegree before its LP is evaluated. An unsuccessful proposal discards all attempted edits and restores its source graph.

Only two of the 64 coordinated attempts completed; both produced new labeled graphs with \(\tau=12\). The other 62 stopped at the repair limit. All 64 were accepted into their chains under the score rule, but 62 of those acceptances merely retained an unchanged source graph. They are not 64 successful repairs.

The independent replay found up to three simultaneously empty rows, with 739 removal events creating empty rows across accepted and discarded trajectories. Thus the temporary-empty-row mechanism was exercised. Every added arc was safe at the moment of insertion, and every completed graph had nonempty rows and was maximal under further girth-preserving arc insertion.

After this small batch, the method was stopped rather than extended to use its full 90-second allowance. It had produced no fractional denominator novelty and had changed only two graphs successfully. This is an observed method barrier, not a proof that another coordinated move or another graph cannot work.

## Fractional target and novelty

The exact LP and rational blow-up implication are stated in [weighted.md](weighted.md). The denominator is the least common multiple of the reduced denominators of all positive primal coordinates. The primary score minimizes \(\tau\). Ties prefer that denominator to be at least seven, then prefer more distinct positive values, then larger denominator and arc count. The score never discards a genuinely lower-\(\tau\) candidate in favor of denominator novelty.

The denominator condition has a rigorous motivation at girth 12. If a rational vector met \(\tau\le11\) and cleared to demand \(q\le6\), its positive-support blow-up would have \(N\le11q\) and girth at least 12. The Shen bound recorded in [structure.md](structure.md) would instead give

\[
g\le\max\{\lceil N/q\rceil,2q-2\}\le11.
\]

Therefore a qualifying rational vector must have denominator at least seven. This necessary condition does not make a vector with a larger denominator a counterexample, nor does it require its positive weights to be nonuniform.

The script checks both the base girth and the girth of the actual positive primal support. One stored support has girth 13, but its vector has total 16, so it does not qualify either. All other supports have girth 12. A qualifying vector would trigger denominator clearing, exact expansion, and the independent complete graph verifier. No such vector occurred.

## Verification

[new_fractional_verify.py](new_fractional_verify.py) independently checks the initial graph definitions, full adjacency hashes and degree metadata, both BFS and Boolean-matrix girths, exact demand-1/lower-0 primal and dual constraints, equality of objectives, least denominators, positive-value sets, support girths, and every reported integral packing.

It replays both completed edit sequences and all discarded sequences, including each safe insertion and each temporary empty row. Failed attempts are restored before saturation is replayed. It also checks duplicate flags, the best score and final maximality. The [verification report](new_fractional_verification.json) records all 14 graph checks, all 76 proposal checks, and empty-row counts. Independent agent review additionally replayed the abandoned attempts and confirmed the exact LP results.

The computation used SageMath 10.9 with PPL, one CPU process and deterministic seed 771201. Existing helpers were read without modification and are bound by hashes. From the unit directory:

~~~sh
DOT_SAGE=/private/tmp/ch77-weighted-sage UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run /usr/local/bin/sage -python work/new_fractional.py --output work/new_fractional_result.json --seconds 90 --mutation-limit 64 > work/new_fractional_run.jsonl
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/new_fractional_verify.py work/new_fractional_result.json --output work/new_fractional_verification.json
~~~

## Scope and next mechanism

The certificates exclude positive blow-ups of the 14 stored bases. They do not exclude all saturations of these seeds, all bases of these orders, other primal supports after new optimization, CH77, or the mother conjecture.

The concrete obstruction is the presence of 12 disjoint outgoing neighborhoods. A useful next mechanism must break every such packing rather than merely add arcs elsewhere. The full 78-vertex degree-seven circulant also supplies a better fixed-order fractional benchmark, \(78/7\), and already has denominator seven; a separate mutation experiment can start there. The circulant itself is already excluded, and its known uniform optimum is not new mathematical progress. Meaningful improvement would require going below that same-order benchmark or crossing the actual counterexample threshold.
