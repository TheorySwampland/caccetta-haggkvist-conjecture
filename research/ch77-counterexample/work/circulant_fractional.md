# Full-circulant fractional search

## Result

This batch did not improve on the known full 78-vertex circulant benchmark \(\tau=78/7\), and found no mother-conjecture counterexample. It stopped after 128 mutations because every returned optimal positive support had an explicitly verified isomorphism to a known circulant.

The run took 14.14 seconds, below its 60-second allowance. There were 48 distinct labeled graphs and 136 trace entries: the initial graph, 128 mutation proposals and seven separately evaluated support restrictions. Only the initial graph attained \(78/7\); all 47 new graphs had larger optima. The distinct-graph counts were:

| Support degree \(d\) | Exact \(\tau=(11d+1)/d\) | Graph count |
| ---: | ---: | ---: |
| 7 | \(78/7\) | 1 |
| 6 | \(67/6\) | 7 |
| 5 | \(56/5\) | 18 |
| 4 | \(45/4\) | 15 |
| 3 | \(34/3\) | 4 |
| 2 | \(23/2\) | 2 |
| 1 | \(12\) | 1 |

The complete graphs, exact rational primal and dual certificates, hashes and support isomorphism maps are in [circulant_fractional_result.json](circulant_fractional_result.json). These are distinct labeled graphs, not a count of nonisomorphic full graphs. Forty-six have order 78; the two distinct smaller support graphs have orders 67 and 56.

## Benchmark and target

The initial graph is \(C_{78}(1,\ldots,7)\), with arcs \(u\to u+s\bmod78\) for \(s=1,\ldots,7\). Its girth is 12. Uniform primal and dual values \(1/7\) give the exact covering optimum \(78/7\), as already established in [weighted.md](weighted.md).

The broader mother-counterexample route permits 78 or more vertices in a weighted base. The positive-integer CH77 condition that the expanded graph have order at most 77 is a separate sufficient specialization. For a girth-12 base, the fractional target remains \(\tau\le11\): clearing a feasible rational vector to demand \(q\) would give an expanded order at most \(11q\).

The starting value \(78/7\) is already better than the deleted graph's \(67/6\), but this is a known benchmark, not a discovery of this experiment. Likewise, taking larger circulants only gives the known values \(11+1/d\). The meaningful test here was improvement below \(78/7\) after changing the 78-vertex graph, or passage through the actual threshold 11. Neither occurred.

## Mutation

[circulant_fractional.py](circulant_fractional.py) starts from the full circulant, without deleting a vertex. It alternates four operations:

* Boundary ejection proposes an absent arc whose shortest current return path has exactly 10 edges. It removes up to eight edges from short return paths and inserts the proposed arc only when none of length at most 10 remains.
* General weighted ejection uses the earlier reviewed dual-primal proposal rule, also preserving positive outdegree during deletions.
* Coordinated ejection uses the reviewed two-arc operation that permits temporary empty rows and repairs them before accepting the proposed graph.
* Random deletion removes 1, 3, 7 or 14 arcs while keeping every outgoing row nonempty.

Every proposed graph is then greedily saturated with safe arcs in a deterministic random order. There is no maximum-outdegree cap. Arc deletion preserves girth, and insertion requires a current return distance at least 11. Sixteen boundary ejections, seven general ejections and two coordinated ejections completed; the 32 random-deletion proposals also performed their deletions. These operation counts do not imply that every saturated result was distinct or improved the objective.

The chain accepts a lower or equal exact \(\tau\), with occasional increases under the stored temperature schedule. The separately retained best score uses \(\tau\) first, then denominator-at-least-seven status, positive-value diversity, denominator and arc count. Thus denominator novelty is a tie-break for the best record; the chain acceptance itself is based on annealed \(\tau\).

Periodically, the process restricts to the current optimal primal's positive support and recomputes the LP with the reduced row set. Seven such evaluations occurred. A smaller support replaces the main chain only if its newly solved objective is strictly lower; equal objectives leave the larger graph available for further mutation.

## Support isomorphism

All 48 returned primals are uniform on their positive supports: value \(1/d\) on \(11d+1\) vertices, for \(d=1,\ldots,7\). The result stores an original-label cyclic ordering of every such support, and the verifier checks

\[
N^+(v_i)\cap S=\{v_{i+1},\ldots,v_{i+d}\}
\]

at every position, with subscripts modulo \(11d+1\). This is a complete adjacency-map certificate, so the support is literally isomorphic to \(C_{11d+1}(1,\ldots,d)\); it is stronger than matching degree statistics or LP values.

The map finder follows the cycle directly when \(d=1\). For \(d\ge2\), it attempts to reconstruct the cyclic order from pairs of rows with outgoing-neighborhood intersection size \(d-1\), then checks both orientations against every directed adjacency. A failed reconstruction would be recorded as unrecognized. No exclusion is inferred merely from reconstruction failure.

Every stored map passed. The recognized support has both indegree and outdegree \(d\), so uniform primal and dual weights \(1/d\) also certify its own exact optimum. Thus restricting to these particular returned supports cannot improve the fractional objective even after their omitted row constraints are discarded. This conclusion concerns these explicit supports; it does not cover every possible vertex subset or every optimal vector of the full graph.

The only denominator-seven result was the initial graph. All new returned supports had denominator at most six. The necessary denominator condition discussed in [new_fractional.md](new_fractional.md) therefore provides a second explanation for why none of these returned vectors could cross the girth-12 threshold.

## Verification

[circulant_fractional_verify.py](circulant_fractional_verify.py) binds every covering certificate to demand 1 and lower weight 0. Using exact standard-library rational arithmetic, it checks primal and dual feasibility and objective equality. Separate BFS and Boolean matrix powers check every base and support girth. It also verifies all adjacency hashes, degrees, support masks, least common denominators, positive-value sets and explicit support maps.

The verifier replays every recorded completed edit and every coordinated operation's recorded discarded edits, checking return distance at each insertion. It verifies restoration after discarded coordinated proposals, positive final rows, saturation maximality, support restriction, chronological source references, duplicate flags, best score and the stated early-stop condition.

Failed boundary and ordinary weighted ejections restore their source graph but do not store their internal discarded cut lists. Their omitted attempted cuts are therefore outside the stored-edit replay claim. Their final unchanged graphs are still independently verified. The [verification report](circulant_fractional_verification.json) records all 48 exact graph certificates and the 136-entry replay.

The generator used SageMath 10.9 with exact PPL LPs, deterministic seed 771801 and one CPU process. Existing helpers were read without modification and are hash-bound in the result. Reproduce from the unit directory:

~~~sh
DOT_SAGE=/private/tmp/ch77-weighted-sage UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run /usr/local/bin/sage -python work/circulant_fractional.py --output work/circulant_fractional_result.json --seconds 60 --iterations 512 > work/circulant_fractional_run.jsonl
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/circulant_fractional_verify.py work/circulant_fractional_result.json --output work/circulant_fractional_verification.json
~~~

The configured iteration limit was 512, but the explicit lack-of-novelty check stopped the run after 128 mutations. No process remained running after the batch.

## Scope

Exact \(\tau>11\) certificates exclude positive weighted blow-ups of the 48 stored bases as mother counterexamples. The explicit support maps identify a repeated structure in this finite run. They do not prove that these mutations always preserve a circulant support, that every saturation of the initial graph does so, or that all bases with 78 vertices are excluded.

The original goal remains a complete independently verified counterexample. This experiment points to a concrete methodological gap: the mutations changed full graphs but kept returning to known circulant supports. A future construction must escape that certified support pattern, while preserving the exact fractional threshold and the complete graph verification.
