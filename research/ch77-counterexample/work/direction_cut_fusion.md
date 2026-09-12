# Fusion with a cut at every root

2026-09-12. This bounded construction diagnostic contracts vertices of one complete graph, checks the resulting topology, and retains every accepted graph. Seven accepted fusions reduce the fixed graph from 100 to 93 vertices while preserving girth four, minimum outdegree three, and a cycle-hitting set of size at most two at every root. Its exact ordinary cover remains four throughout. Thus the construction saves vertices and uniform covering mass, but supplies no improvement after optimal support selection and no counterexample.

## Construction interface

Let \(D\) be a finite simple loopless digraph and let \(B\subseteq V(D)\) be an independent set of at least two vertices. Identify all vertices of \(B\) to a new vertex \(b_*\), take the union of their outgoing rows, identify destinations in every other row, and remove parallel copies of the same arc. Call the resulting graph \(Q=D/B\). Independence ensures that no loop is created. Unlike an independent-fiber expansion, this operation removes vertices and can change many incoming and outgoing rows together.

Write \(d_D(u,v)=\infty\) when there is no directed path from \(u\) to \(v\), and put

\[
\ell_B=\min_{u,v\in B,\ u\ne v}d_D(u,v).
\]

Then the exact girth identity is

\[
g(Q)=\min\{g(D),\ell_B\}.
\tag{1}
\]

A cycle in \(Q\) avoiding \(b_*\) is an old cycle. A cycle through \(b_*\) lifts to either an old cycle or a directed path between two distinct members of \(B\), proving the lower bound. A shortest path attaining \(\ell_B\) has no internal member of \(B\) and becomes a cycle in \(Q\). Every old shortest cycle maps to a closed walk containing a cycle, proving the other upper bound. The same argument treats missing paths or cycles by the convention above. In particular, one whole block can be fused without reducing girth precisely when \(\ell_B\ge g(D)\). This identity concerns one block; separate blocks cannot be contracted simultaneously using only their individual distances in the original graph.

The outgoing degrees are explicit:

\[
\begin{aligned}
d_Q^+(u)&=d_D^+(u)-\max\{0,|N_D^+(u)\cap B|-1\}, &&u\notin B,\\
d_Q^+(b_*)&=\left|\bigcup_{b\in B}N_D^+(b)\right|.
\end{aligned}
\tag{2}
\]

Thus a pair with no common predecessor preserves the degree of every unmerged row. The merged row can have larger degree.

## Covering mass

Let \(x\ge0\) satisfy all outgoing covering inequalities of \(D\). Keep every coordinate outside \(B\) and assign

\[
t_B=\max_{u\notin B}\left(1-\sum_{z\in N_D^+(u)\setminus B}x_z\right)_+
\tag{3}
\]

to \(b_*\). Rows not meeting \(B\) have nonpositive residual. Every other unmerged row is covered by (3). The merged row contains the entire outgoing row of each member of \(B\), and these rows avoid \(B\), so it is covered too. The new total mass is

\[
\tau'=\tau-\sum_{b\in B}x_b+t_B\le\tau.
\tag{4}
\]

The last inequality follows from original feasibility. Equation (3) is the minimum possible merged weight when all other coordinates are held fixed. If all original row inequalities are equalities, it becomes

\[
t_B=\max_{u\notin B}\sum_{b\in N_D^+(u)\cap B}x_b.
\]

For a three-outdegree parent with the feasible uniform weight \(1/3\), a pair with no common predecessor has a new feasible uniform mass smaller by \(1/3\), provided the pair has an incoming arc. This statement remains applicable along the diagnostic: all unmerged degrees stay at least three and the union row has at least three neighbors. Positive gain for this particular feasible cover does not imply improvement of the optimum. If (3) gives zero, positive-support reduction remains a separate operation.

## Compatibility of the root cuts

For each root \(v\), suppose \(S_v\subseteq V(D)\setminus\{v\}\) hits every cycle through \(v\). In \(D-(S_v\cup\{v\})\), let \(L_v\) be the vertices reachable from an outneighbor of \(v\) avoiding \(S_v\), and let \(R_v\) be the remaining vertices. Then

\[
N_D^+(v)\subseteq L_v\cup S_v,\qquad
N_D^-(v)\subseteq R_v\cup S_v,
\]

and there is no arc from \(L_v\) to \(R_v\). These are simultaneous constraints from different roots; no common gate or nested cut family is assumed.

Let \(\pi:D\to Q\) be the quotient map. For an unmerged root \(v\notin B\), the following rules provide explicit certificates.

* If \(B\cap S_v\ne\varnothing\), then \(\pi(S_v)\) is a valid cut: deleting it deletes the entire merged block. Under the weights in (3), its mass is \(x(S_v)-x(S_v\cap B)+t_B\).
* If \(B\cap S_v=\varnothing\) and \(B\) is contained entirely in \(L_v\) or entirely in \(R_v\), then \(S_v\) remains a valid cut, of unchanged mass. Identification cannot create an arc across the forbidden direction.
* If \(B\) crosses both sides and avoids \(S_v\), adjoining \(b_*\) to \(S_v\) is always a valid repair. It has mass \(x(S_v)+t_B\), so the desired strict mass bound must be checked again.

For the merged root, it suffices to find a set \(S_B\subseteq V(D)\setminus B\) such that \(D-S_B\) has no positive-length directed walk with both endpoints in \(B\), allowing equal endpoints. Its image hits every cycle through \(b_*\). One available choice is \(N_D^-(B)\setminus B\); its size or mass can be too large. A smaller set can be obtained by a fresh root cut computation in \(Q\).

These rules describe exactly where sharing can fail: identification may join opposite sides of an old cut, or the merged root may acquire additional internally disjoint returns. They are sufficient certificates, not necessary restrictions on the contraction. The diagnostic below computes fresh cuts in each completed quotient and therefore permits new cuts that the inherited rules would miss.

## Fixed diagnostic

The sole parent is the literal \(H_3(4)\) from the [existing attachment construction](direction_thomassen_source.md). Start with \(C_4\). Twice, for every old vertex \(u\), attach a disjoint directed four-cycle, add an arc from \(u\) to its entry, and give each new vertex all the old outneighbors of \(u\). Preserve every old arc. Its parameters are \(n=100\), exact outdegree three, girth four, and maximum rooted cycle-packing number two. This already analyzed parent supplies a calibration; its complete attachment family was not reopened as a counterexample construction.

The code fixed the following choices before execution.

* Use only this parent, with at most 20 proposed contractions and a 60-second graph-computation budget.
* On the current accepted graph, consider unordered vertex pairs in lexicographic order. Require both directed distances to be at least four and require no common predecessor. These conditions guarantee girth preservation and a uniform feasible-mass saving of \(1/3\).
* Skip an original-cluster pair already proposed. After an acceptance, continue on its quotient; after a rejection, retain the current graph. This is one deterministic chain, not a search over alternate parent branches.
* Accept only after direct girth computation, degree checks, and a fresh integral split-vertex flow check at every root. Stop and reject a proposal as soon as one root admits three internally disjoint return paths. Retain explicit cuts for every accepted root.
* For the parent and every accepted quotient, solve the ordinary outgoing-cover LP, rationalize the primal and dual vectors, and accept the certificate only after exact rational feasibility and equality of their objectives. Retain the returned positive support and its actual girth; do not enumerate alternative optima.

Execution used SciPy 1.18.1; exact checks use Python Fraction arithmetic. The observed command was:

~~~sh
uv run --with scipy python research/ch77-counterexample/work/direction_cut_fusion.py
~~~

It ran from the repository root, not the unit. The generating Python version and pre-run source hash were not recorded. The later generic-girth robustness fix below changed the source without rerunning generation; the current source hash must therefore not be represented as the generating source hash. Root's separate stored-object acceptance used the unit's pinned Python 3.13.2 and does not need SciPy.

The diagnostic stopped at the proposal cap after **0.661819 seconds** of timed graph and LP work. Environment setup and subsequent independent verification are outside this time. The timer is checked between proposals, so it is not a hard external timeout; this completed run remained well inside the prescribed budget. The run proposed 20 safe positive-saving pairs, accepted seven, and rejected thirteen. The distance and common-predecessor screens encountered 5,792 and one failures respectively, with repeated encounters across accepted graphs; these counts are not distinct graph or pair totals.

| Accepted proposal | Order | Arc count | Exact cover | Uniform feasible mass | Integer slack \(n-3(g-1)\) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Parent | 100 | 300 | 4 | \(100/3\) | 91 |
| 1 | 99 | 298 | 4 | 33 | 90 |
| 4 | 98 | 296 | 4 | \(98/3\) | 89 |
| 7 | 97 | 294 | 4 | \(97/3\) | 88 |
| 10 | 96 | 292 | 4 | 32 | 87 |
| 13 | 95 | 291 | 4 | \(95/3\) | 86 |
| 16 | 94 | 291 | 4 | \(94/3\) | 85 |
| 19 | 93 | 290 | 4 | 31 | 84 |

Every accepted graph is strongly connected, has actual girth four, and has a stored cycle-hitting set of at most two other vertices at every root. The final outdegree histogram is 86 vertices of degree three, four of degree four, two of degree five, and one of degree six. Exact outgoing-degree thinning is available but was unnecessary to assess these completed graphs.

All thirteen rejected proposals create three openly disjoint cycles at the newly merged root. They pass the girth and uniform-mass filters; their rejection therefore identifies a separate cost of return sharing. The seven accepted contractions are not merely a denominator change: their complete adjacency and heterogeneous rows differ and their order falls by seven.

For rejected proposal 2, write \(q=\{0,7,23\}\) for its merged original labels. The obstruction is explicit:

\[
q\to1\to2\to3\to q,\qquad
q\to4\to5\to6\to q,\qquad
q\to20\to21\to22\to q.
\]

Their internal vertex sets are disjoint. The first accepted fusion shares two closing ports; the next proposed fusion would share a third, exceeding the permitted rooted packing number while keeping the same cycle length.

Nevertheless, **the exact ordinary cover is four in all eight retained graphs**, and every returned optimum is supported on the same original four-cycle with weight one on each vertex. Its actual girth is four, its covering gap is one, and its primitive expansion has order four and degree one, giving integer slack one. The fixed degree-three girth-four critical reference has order ten and cover \(10/3\). The final 93-vertex graph is far larger, and the selected support has no improved covering tradeoff. The observed compression therefore does not survive the required comparison with exact support selection.

## Record and scope

[The executable diagnostic](direction_cut_fusion.py) and [the lossless record](direction_cut_fusion.json) retain the full parent and every accepted adjacency, original-vertex clusters, all 20 proposal outcomes, every accepted root cut, and exact primal/dual certificates. The command below checks the eight retained graphs, their girth, degree, root cuts, and rational cover certificates without an optimizer. It does not reproduce the independent review of all 20 proposal outcomes:

~~~sh
uv run python research/ch77-counterexample/work/direction_cut_fusion.py --check
~~~

The graph-generation pass is complete. A separate contributor independently reconstructed all eight accepted states directly from their original-vertex clusters and checked their girth, degree, every retained cut, and every rational primal/dual certificate without optimization. It checked the filters of all 20 proposals and independently decomposed three root cycles for all thirteen rejections. It also verified (1)–(4). Review identified the soft timer above and a zero-indegree robustness issue in the generic girth helper; the latter was corrected without another construction run, and did not occur in these strongly connected graphs.

Root subsequently wrote an independent [acceptance script](direction_root_cut_accept.py) with a [saved result](direction_root_cut_accept.json). It reconstructs the initial parent from original arcs and every quotient from its original-vertex partition; verifies all eight graphs by BFS and Boolean matrix powers, strong connectivity, every cut and each rational primal/dual pair; and replays the lexicographic choice and outcome of every proposal. For every rejection it independently extracts and checks three internally disjoint cycles, retained in the result using that proposal's quotient labels. It reproduces the two filter-encounter counts. An independent reviewer executed both acceptance functions read-only and found no bug or scope error. This is certificate verification, with no numerical LP, new parent or construction run.

No additional parent, higher degree, alternative pair order, multi-block contraction, or solver continuation is selected by this result. The interface remains available for a later construction with a specified parent and a reason its useful mass is distributed beyond a preexisting cycle.
