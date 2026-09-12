# Four-order majority construction

Status: frozen proposal for one candidate/control diagnostic, 2026-09-12. No graph enumeration, LP, SAT, MILP, parameter sweep, or random trial has been run for this proposal. The construction is a restricted route to a full CH counterexample with girth four; it is not a CH77 candidate.

## Mechanism

An arc must point forward in at least three of four total orders. Every directed triangle would then need at least nine forward-order incidences, while four total orders supply at most eight. This certifies the absence of short returns globally, even when order interleaving changes many arcs.

The four winning triples may share the same destination vertices. The intended gain is therefore additional outgoing covering mass from interleaving previously separate blocks, without paying for extra vertices or weakening the triangle certificate. Whether that gain exceeds the accompanying loss of old arcs is the single question for the diagnostic.

This majority mechanism is established in the literature, rather than a claimed new graph class: Thomassé and Charbit's restricted CH conjecture is Conjecture 6.33 on printed page 11 of the [AIM workshop problem record](https://aimath.org/WWN/caccetta/caccetta.pdf). That record defines a 3/4-digraph using at least three of four orders. The [REGS 2009 record, Question 2](https://dwest.web.illinois.edu/regs/k-majority.html), independently states Charbit's corresponding outdegree question and describes iterated four-cycle substitution. These are historical statements, not evidence that the restricted problem remains unresolved in 2026.

## Exact construction

Both graphs have vertex set

\[
V=\{(a,b,c):a,b,c\in\{0,1,2,3\}\},\qquad \operatorname{id}(a,b,c)=16a+4b+c.
\]

For \(j\in\{0,1,2,3\}\), put \(r_j(t)=(t-j)\bmod4\), with values in \(\{0,1,2,3\}\). Define the total order \(\sigma_j^\lambda\) by ascending lexicographic order of the following integer tuple:

\[
K_j^\lambda(a,b,c)=\bigl(\lambda r_j(a)+4r_j(b)+r_j(c),\ r_j(a),\ r_j(b),\ r_j(c)\bigr).
\]

The last three coordinates are the complete tie-breaking rule. They make every order strict and deterministic. For distinct \(u,v\), include exactly one arc \(u\to v\) if and only if \(K_j^\lambda(u)<_{\rm lex}K_j^\lambda(v)\) for at least three values of \(j\). Include no other arc.

The frozen pair is:

| Role | Parameter | Vertex count | Girth | Ordinary cover benchmark |
| --- | ---: | ---: | ---: | ---: |
| Control \(H\) | \(\lambda=16\) | 64 | 4 | \(\tau(H)=64/21\) |
| Candidate \(D\) | \(\lambda=7\) | 64 | 4 | Unknown; test against \(64/21\) and 3 |

No further value of \(\lambda\), alternative coefficient, tie-breaker, vertex subset, or order count is authorized by this proposal.

## Certificate

There are no opposite arcs, since a pair has four strict comparisons and opposite arcs would require six. A directed triangle would require at least nine forward comparisons, but each strict total order can respect at most two of its three arcs. Thus both graphs have directed girth at least four. For every fixed \((a,b)\), varying \(c\) gives the directed four-cycle \((a,b,c)\to(a,b,c+1\bmod4)\), so both girths are exactly four.

For the control, the first score is ordinary base-four encoding of the rotated digits. The majority relation is consequently determined by the first differing coordinate, which must increase by one modulo four. This is the threefold lexicographic substitution of a directed four-cycle. Every vertex has outdegree and indegree

\[
16+4+1=21.
\]

It has 1344 arcs. The uniform primal cover \(x_v=1/21\) and uniform dual cover \(y_v=1/21\) prove

\[
\tau(H)=\frac{64}{21}=3+\frac1{21}.
\]

This matches the known competitive \((64,21,4)\) hierarchical benchmark and the circulant \(C_{64}(1,\ldots,21)\) in order, degree, girth, and ordinary cover value. The proposed diagnostic uses only \(H\) as its control.

For the candidate, each fixed-\(a\) induced subgraph is still the twofold lexicographic substitution of a directed four-cycle, supplying five outneighbors per vertex. In addition, every vertex \((a,b,c)\) points to all four vertices \((a+1\bmod4,b,c')\). In the three orders that place \(a\) before \(a+1\), the first-coordinate score difference is \(+7\), which dominates the possible third-coordinate difference of magnitude at most three; in the other order it is \(-21\).

It also points to all four vertices \((a+1\bmod4,b-1\bmod4,c')\). In those same three orders the score difference is at least \(7-4-3=0\); at equality, the next coordinate of the tie-breaking tuple is the a-rank difference \(+1\), so the arc still wins that order. In the remaining order the score difference is at most \(-21+12+3<0\). These eight destinations lie outside the fixed-\(a\) block. Therefore

\[
\delta^+(D)\ge13.
\]

The candidate is already beyond the proved low-outdegree cases; no extrapolation from an outdegree-at-most-five toy is required. This bound does not imply competitive covering mass.

A hand count gives the additional falsifiable prediction \(d_D^+(0,0,0)=18\). For every other vertex, order zero is a win from \((0,0,0)\) and order one is a loss. Winning order two implies winning order three, so count the vertices after \((0,0,0)\) in order two. Writing their rotated digits as \((A,B,C)\), the threshold is \(7A+4B+C>24\), with equality decided against \((2,2,2)\) lexicographically. There are no wins for \(A\le1\), five for \(A=2\), and thirteen for \(A=3\), including the favorable tie \((3,0,3)\). Thus \(13\le\delta^+(D)\le18\). Uniform vertex weights would have mass at least \(64/18=32/9\), worse than the control; success at girth four must come from nonuniform mass. This is the central risk the ordinary-cover diagnostic tests.

The candidate adds arcs across the original hierarchical blocks. For

\[
u=(0,1,1),\qquad v=(2,0,0),
\]

the four first-score differences \(K_{j,1}^{7}(v)-K_{j,1}^{7}(u)\), in order \(j=0,1,2,3\), are

\[
(9,1,-19,9).
\]

Hence \(u\to v\) is present in the candidate, with no tie involved. In the control the first-coordinate difference is two modulo four, so neither direction is present. Moreover, \(u'=(0,0,0)\) has differences \((14,-14,-14,14)\) against the same \(v\), so there is no arc in either direction between \(u'\) and \(v\). Thus the old fixed-first-coordinate partition is not a substitution partition of the candidate. This does not prove that every possible alternative substitution structure is absent.

## Connection to a counterexample

For either adjacency matrix \(A\), use the ordinary cover problem, including all rows:

\[
\tau=\min\left\{\sum_vx_v:Ax\ge\mathbf1,\ x\ge0\right\}.
\]

No boundary-row or selected-row surrogate is used. A rational feasible cover of mass at most three suffices: if \(m_v=rx_v\) are integers, retain its positive support, replace vertex \(v\) by \(m_v\) independent clones, and replace each support arc by the complete directed bipartite graph between its clone classes. Every clone has at least \(r\) distinct outneighbors, the order is \(N=r\sum_vx_v\le3r\), and directed girth is at least four. This would be an actual finite counterexample to full CH.

If an optimal cover has zero entries, retain exactly its positive support and measure that induced graph's girth \(g_S\) as part of certificate interpretation. The same feasible weighted rows imply a counterexample whenever \(\sum_vx_v\le g_S-1\). If that support is not strongly connected, select only the sink strongly connected component containing the smallest vertex label among all sink components. Its restricted weights remain feasible because a sink has no outgoing arc to other support vertices. Compute its own mass and girth, without reoptimizing. No search over alternate supports or sink components is included. Extra outgoing arcs may be deleted if an exactly \(r\)-outregular presentation is desired.

Induced support graphs retain the same four-order representation. So do the independent integer clone fibers: replace each original label by a contiguous block in each order, and order clones increasingly in two orders and decreasingly in the other two. Different blocks retain the original comparisons, while any pair inside a block receives two votes each way. Thus the weighted blowup implication remains within the majority class.

More generally, with \(m\) total orders and a requirement of at least \(m-1\) forward votes per arc, an \(\ell\)-cycle would require \(\ell(m-1)\le m(\ell-1)\), hence \(\ell\ge m\). This supplies a representation-level bridge to higher girth, including twelve orders for girth at least twelve. It is not a claim of coverage of all digraphs, a concrete high-girth competitive construction, or an additional authorized test.

## Fixed diagnostic

The diagnostic awaits the root's pretest review and implementation assignment. It has one CPU worker, at most 60 seconds of total computation, and exactly the two graphs above.

1. Construct both adjacency matrices directly from the four orders. Check the control's exact adjacency rule, all 21 in/outdegrees, 1344 arcs, and the two candidate witness pairs above. Check the candidate's degree-at-least-thirteen bound and degree-eighteen prediction at label zero; record its degree range and total arc count. Check girth by directed BFS; verify absence of two- and three-cycles independently by exact Boolean products. Construction and graph checks receive at most 10 seconds total.
2. Check the control's stated uniform primal and dual certificates directly. Solve one ordinary cover LP for the candidate, with 64 variables and all 64 outgoing-neighborhood constraints; give the solve and rational certificate recovery at most 40 seconds. Validate recovered primal and dual vectors using exact rational arithmetic: \(Ax\ge\mathbf1\), \(A^Ty\le\mathbf1\), \(x,y\ge0\), and equal objective values. No restart or alternate objective is included. Failure to recover an exact certificate is reported as inconclusive, not as an exact optimum.
3. For each rational primal certificate, inspect exactly its positive support, induced girth, and outgoing weighted masses. If necessary, perform the single deterministic sink restriction specified above. Use the remaining at most 10 seconds for this interpretation and writing the evidence. A support with strictly positive minimum outmass must contain a directed cycle, so its girth is finite. Do not run additional LPs on these interpreted supports.

The control must reproduce \(64/21\) exactly before candidate conclusions are accepted. The prespecified test of the proposed gain is \(\tau(D)<64/21\); for support of girth four, the counterexample threshold is \(\tau(D)\le3\). Also report \(\tau(D)-(g_S-1)\) if the returned support has larger girth, because that directly governs the blowup implication.

Stop after this pair. If the candidate fails to improve the matched cover value and does not yield a stronger positive-support implication, pause this particular interleaving recipe. A negative result would identify failure of this fixed mass-reallocation mechanism, not exclude four-order majority digraphs. Do not automatically retune the coefficient, alter the orders, choose another LP optimum, sweep parameters, or launch a solver search. An improvement above the counterexample threshold is only a direction-selection signal; it is not permission for an automatic next trial.

## Source

* [AIM, A Summary of Results and Problems Related to the Caccetta–Häggkvist Conjecture](https://aimath.org/WWN/caccetta/caccetta.pdf), workshop record, Conjecture 6.33 and its note, printed page 11. Access attempt and indexed passage checked 2026-09-12. The browser returned the exact indexed definition and conjecture passage, but direct PDF retrieval timed out; root inspection of the primary PDF remains pending. The retrieval date is not a publication date.
* [REGS, k-majority Digraphs (2003–9)](https://dwest.web.illinois.edu/regs/k-majority.html), presented by Kevin Milans, REGS 2009, Question 2 and its following recursive-construction paragraph; directly opened 2026-09-12. This record uses strict majority of four orders, which is exactly at least three. Its mathematical question and construction are the relevant claims; no current-status conclusion is inferred.

All finite construction claims and bounds above have self-contained proofs. Literature status is not a premise of the proposed graph certificate.
