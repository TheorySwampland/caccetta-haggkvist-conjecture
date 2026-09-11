# Order-79 fractional diagnostic

## Result

Changing only row 0 of \(C_{79}(1,\ldots,7)\), replacing \(0\to7\) by \(0\to8\), produces a strongly connected graph with exact outdegree seven, unequal indegrees and directed girth 12. Its exact fractional covering optimum is

\[
\tau=\frac{45}{4}=\frac{79}{7}-\frac1{28}.
\]

This improves the uniform bound at order 79, but remains above the established order-78 benchmark \(78/7\). The bounded toggle search found a best optimum \(56/5\), also above that benchmark:

\[
\frac{56}{5}-\frac{78}{7}=\frac2{35}>0.
\]

The search stopped after eight changed patterns, because every returned optimal positive support was explicitly identified with a known critical circulant of degree four or five. The nine exact LPs, including the baseline, took 2.645648 seconds after Sage initialization. No vector met the counterexample threshold eleven.

| Record | Changed-row set \(F\) | Exact \(\tau\) | Positive support |
| --- | --- | --- | --- |
| 0 | Empty | \(79/7\) | All 79 vertices |
| 1 | \(\{0\}\) | \(45/4\) | \(C_{45}(1,\ldots,4)\) |
| 2 | \(\{0,17\}\) | \(45/4\) | \(C_{45}(1,\ldots,4)\) |
| 3 | \(\{0,4,21,30,65\}\) | \(45/4\) | \(C_{45}(1,\ldots,4)\) |
| 4 | \(\{0,17,52\}\) | \(45/4\) | \(C_{45}(1,\ldots,4)\) |
| 5 | \(\{0,11,38,55\}\) | \(56/5\) | \(C_{56}(1,\ldots,5)\) |
| 6 | \(\{0,1,63,75\}\) | \(45/4\) | \(C_{45}(1,\ldots,4)\) |
| 7 | \(\{0,11,27,38,55\}\) | \(56/5\) | \(C_{56}(1,\ldots,5)\) |
| 8 | \(\{0,3,16,44,49,58,68\}\) | \(45/4\) | \(C_{45}(1,\ldots,4)\) |

The [result file](regular_79_result.json) stores every complete adjacency list, exact primal and dual certificate, positive support, full cyclic-order isomorphism and proposal trace. The baseline has least primal denominator seven. The six degree-four supports have uniform positive weight \(1/4\), and the two degree-five supports have uniform positive weight \(1/5\); no changed optimum supplied denominator seven or nonuniform positive weights.

## Family

For \(F\subseteq\mathbb Z/79\mathbb Z\), every row \(u\) contains the six targets \(u+1,\ldots,u+6\) and one additional target: \(u+8\) if \(u\in F\), or \(u+7\) otherwise. Arithmetic is modulo 79. Thus all final graphs have exactly seven distinct outgoing targets, and the fixed step-one cycle makes them strongly connected. No equal-indegree condition is imposed. In fact,

\[
\deg^-(v)=7-\mathbf1_F(v-7)+\mathbf1_F(v-8).
\]

Every stored nonempty proper pattern has indegrees among six, seven and eight and is therefore nonisomorphic to a regular circulant.

For a singleton \(F\), a simple directed cycle of length at most eleven can use at most one step-eight arc. Its total positive forward displacement is consequently at most \(8+10\cdot7=78\), which cannot be a positive multiple of 79. This proves girth at least twelve for the single switch. Independent BFS and Boolean matrix powers establish equality and verify every other retained graph.

## Strict-improvement mechanism

The [incoming-balance criterion](regular_duality.md) gives \(\tau=79/7\) exactly when a nonnegative vector \(y\) satisfies \(A^Ty=\mathbf1\). For the singleton switch at row 0, columns 7 and 8 give respectively

\[
\sum_{u=1}^{6}y_u=1,
\qquad
\sum_{u=0}^{7}y_u=1.
\]

Subtracting yields \(y_0+y_7=0\). Nonnegativity implies \(y_0=0\), so the changed row contributes nothing and the balancing equations become those of the unchanged circulant. Taking differences of consecutive column equations forces \(y_v=y_{v-7}\) for every \(v\). Since \(\gcd(79,7)=1\), all entries equal \(y_0=0\), contradicting a column sum of one. The graph therefore has a strict fractional improvement over \(79/7\), independently of the LP computation. The rational certificates determine its exact value \(45/4\).

This is a concrete control demonstrating strict improvement through unequal indegrees and failure of incoming balance. It does not cross the stronger benchmark \(78/7\), much less the mother-conjecture threshold eleven.

## Search

[regular_79.py](regular_79.py) uses deterministic seed 791107. After the baseline and singleton controls, it toggles one, two, three or four rows simultaneously. It checks the whole completed proposal for short cycles, so simultaneous changes may remove short cycles that would be present in an intermediate graph. Cyclic translations of \(F\) are canonicalized; complete label shifts are retained in the trace.

The global best record is selected by exact \(\tau\), retaining the first record on ties. The proposal chain accepts nonworsening exact objectives and accepts a worse objective with probability 0.15; every fifth proposal draws its source from a previously evaluated record. These choices allow exploration while preserving the best exact objective separately. No graph is selected by denominator novelty in preference to a lower \(\tau\).

The fixed caps were 20 distinct patterns, 2,000 toggle proposals and 30 seconds after Sage setup. An early-stop rule checks the changed patterns after eight distinct evaluations: all must have verified recognizable supports of degree at most six, with no improvement below \(78/7\). That condition triggered after 16 toggle proposals: seven new valid graphs and nine short-cycle rejections. Together with the two initial controls, the trace has 18 entries. There were no duplicate valid proposals in this run.

## Verification

[regular_79_verify.py](regular_79_verify.py) uses standard-library rational arithmetic and the existing independent graph verifier. It reconstructs every graph directly from \(F\), checks exact degrees and the indegree identity, verifies BFS/Boolean girth agreement, and checks all 79 row demands and all 79 dual column inequalities. The LP is explicitly bound to demand one and lower weight zero. Equal primal and dual objectives establish exact optimality; complementary slackness is also checked.

Every stored support map is verified by comparing its complete induced adjacency with the claimed circulant, rather than accepting recognition heuristics. Uniform primal and dual vectors on that induced graph independently establish its own optimum. Thus merely discarding the zero-weight vertices of these particular stored optima cannot lower \(\tau\). This observation does not cover other supports or unevaluated patterns.

The verifier also replays every seed choice, simultaneous toggle, cyclic translation, valid/invalid decision and chain acceptance from the deterministic seed. For rejected proposals it checks the explicit shortest-cycle witness and independently recomputes the girth. All nine LPs, eight support maps and all 18 trace entries passed; see the [verification record](regular_79_verification.json).

## Reproduction

From the research-unit root:

~~~sh
DOT_SAGE=/private/tmp/ch77-weighted-sage UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run /usr/local/bin/sage -python work/regular_79.py > work/regular_79_run.jsonl
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/regular_79_verify.py
~~~

The second command audits the persisted artifacts without rerunning any LP or search. The [run log](regular_79_run.jsonl) records each exact evaluation and the terminal early-stop reason. No claim is made about the remaining patterns in this family, broader order-79 graphs, or the mother conjecture.
