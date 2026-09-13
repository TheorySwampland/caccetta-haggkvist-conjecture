# Thirteen-vertex support structure

This is a bounded interpretation of the saved [thirteen-vertex run](direction_sms_thirteen.md) and its [accepted receipt](direction_sms_thirteen_accept.json). It does not modify the frozen records or repeat their graph, LP, or symmetry checks. All vertex numbers below are **indices in the saved positive-support adjacency**, not original thirteen-vertex labels; each round's `support.labels` gives that translation.

The run completed 64 SAT/LP pairs and 64 cuts in 28.765236292034388 seconds, with minimum full cover \(9/2\), and did not query the last cut. All saved full graphs and supports have girth 5. The six eleven-vertex supports occur in rounds 003, 012, 032, 035, 042 and 055. Their sizes alone do not establish new irreducible or better covering cores.

## Cover reduction

Write \(\tau(D)=\min\{\sum_v x_v:x\ge0,\ \sum_{v\in N^+(u)}x_v\ge1\text{ for every }u\}\). The following elementary reduction concerns the ordinary full-row cover LP, without an induced-support optimality assumption.

Suppose a deleted vertex \(e\) has \(N^-(e)\subseteq N^-(v)\) for a retained vertex \(v\). Transferring \(x_e\) to \(x_v\) cannot decrease any retained row load. If every cover on the retained graph also satisfies the deleted row when \(x_e=0\), the deletion preserves the optimum: transfer and restriction give one inequality, while extension by zero gives the other. Equal outgoing rows are sufficient for the second condition, but are not necessary.

The repeated nine-vertex core below is \(C_5[C_5,K_1,K_1,K_1,K_1]\). Let \(B=(b_0,\ldots,b_4)\) be its internal directed cycle and let the outer cycle be

\[
B\longrightarrow s_1\longrightarrow s_2\longrightarrow s_3\longrightarrow s_4\longrightarrow B.
\]

Every \(b_i\) has outgoing row \(\{b_{i+1},s_1\}\), with indices modulo 5; \(s_4\) enters all of \(B\). The primal weights \(x_B=1/5\), \(x_{s_1}=4/5\), \(x_{s_2}=x_{s_3}=x_{s_4}=1\), and dual weights \(y_B=1/5\), \(y_{s_1}=y_{s_2}=y_{s_3}=1\), \(y_{s_4}=4/5\) have every row or column load exactly 1. Thus its exact cover is \(24/5\).

## Ten-vertex support

Each of the seven ten-vertex supports is this exact induced core plus the single vertex \(e\) listed below. The two neighborhood columns list **every** arc incident with \(e\); there are no additional or missing arcs inside the displayed core.

| Round | Internal cycle \(B\) | \((s_1,s_2,s_3,s_4)\) | \(e\) | \(N^-(e)\) | \(N^+(e)\) |
|---|---|---|---:|---|---|
| 001 | (4,8,7,5,6) | (0,9,3,1) | 2 | {3} | {1,7} |
| 007 | (4,6,7,8,5) | (0,9,2,3) | 1 | {6} | {7,8,9} |
| 014 | (4,5,8,7,6) | (0,9,2,1) | 3 | {2} | {1,4,5,7,8} |
| 020 | (4,8,5,7,6) | (0,9,2,1) | 3 | {2} | {1,5,6} |
| 034 | (2,6,4,3,5) | (1,8,0,9) | 7 | {1} | {0,8} |
| 047 | (4,8,5,7,6) | (0,9,3,1) | 2 | {3} | {1,8} |
| 060 | (4,6,7,5,8) | (0,9,3,1) | 2 | {3} | {1,7,8} |

For rounds 001/047/060 transfer \(x_2\) to \(x_1\); for 014/020 transfer \(x_3\) to \(x_1\). The relevant retained row, respectively 3 or 2, becomes the singleton \(\{1\}\), so it implies the extra row. For 007 transfer \(x_1\) to \(x_0\): column 0 contains the sole incoming owner 6 of column 1, and retained row \(0=\{9\}\) implies extra row \(1=\{7,8,9\}\). For 034 transfer \(x_7\) to \(x_8\): retained row \(8=\{0\}\) implies extra row \(7=\{0,8\}\). Each transfer satisfies the column-containment condition above.

Consequently **all seven supports have exact cover \(24/5\)**. These are covering reductions, not independent-twin contractions. In round 034, the pair \(7\to8\) also gives the literal substitution description \(C_5[C_5,K_1,T_2,K_1,K_1]\). In particular, round 007's saved support mass \(44/9\) is a feasible upper bound strictly above its optimum. Its frozen `optimality_claimed=false` remains correct.

## Eleven-vertex support

### Round 035

The exact induced old core has \(B=(5,6,8,7,9)\) and \((s_1,s_2,s_3,s_4)=(0,10,2,1)\). The two extra vertices have

\[
N^+(3)=\{1,5,6,7,8,9\},\quad N^-(3)=\{4\},\qquad
N^+(4)=\{1,3,7,8,9\},\quad N^-(4)=\{2\}.
\]

Both extra columns are contained in column 1. Transfer \(x_3+x_4\) to \(x_1\) and delete 3,4. In the retained graph, row \(2=\{1\}\) implies both deleted rows. Conversely the core cover extends by zero to the two extra vertices. Therefore this support has exact optimum \(24/5\), although the saved feasible support mass and full thirteen-vertex optimum are 5.

### Round 012

Rows 4 and 10 are both \(\{1,3\}\), while \(N^-(10)=\{9\}\subset N^-(4)=\{2,9\}\). Thus deleting 10 and transferring its weight to 4 preserves the support optimum. This leaves a ten-vertex graph, not the nine-vertex substitution core.

For a precise description, let \(C_m(1,2;c)\) denote the graph with row \(\{c_{i+1},c_{i+2}\}\) at \(c_i\), indices modulo \(m\). The retained graph is

\[
C_{10}(1,2;(2,9,4,3,1,6,5,0,7,8))
-\{5\to7\}+\{5\to8,\ 6\to7\}.
\]

Its Hamilton cycle is retained and it still contains \(0\to8\to9\to3\to6\to0\). The [checked order-at-most-ten cover bound](direction_sms_proof_result.md), together with the saved feasible cover and the transfer, gives only \(9/2\le\tau\le19/4\) here. No exact value is claimed for this support.

### Round 003

Deleting 4,9 leaves the exact induced \(C_9(1,2)\) with cycle map

\[
(0,8,7,2,3,10,1,5,6).
\]

The complete additional arcs are \(3\to4, 10\to4, 7\to9, 4\to1, 4\to6, 9\to2, 9\to4\). This describes two attached rows and their incoming changes; it is not an independent-twin expansion. The uniform half-cover on the core, extended by zero, fails row 9. The map therefore does **not** establish equality between the support optimum and \(9/2\). The saved mass \(29/6\) remains a feasible support upper bound only.

### Round 032

The whole eleven-vertex support has the exact row-update description

\[
\begin{aligned}
&C_{11}(1,2;(0,9,10,4,3,2,6,5,1,8,7))\\
&\quad-\{2\to5\}
+\{2\to8,\ 10\to6,\ 4\to5,\ 3\to5\}.
\end{aligned}
\]

This is a literal comparison of outgoing rows. It supplies neither a covering contraction to an old core nor a claim that the saved support mass \(24/5\) is optimal.

### Round 042

This support consists of two directed path blocks \(P=(3,2,5,1)\), \(Q=(9,7,6,8)\), and three return vertices \(0,10,4\). Its complete arc description is:

* \(0\to10\to4\), and 4 enters every vertex of \(P\).
* Each path has its three consecutive arcs.
* The first three vertices of \(P\) enter the first vertex of \(Q\); the last vertex of \(P\) enters all of \(Q\).
* Every vertex of \(Q\) enters 0; the last vertex of \(Q\) also enters the first vertex of \(P\).

The saved full dual is zero on the two omitted original vertices. Restricting it therefore gives a feasible support dual with the same mass as the saved support primal. Hence the support optimum is exactly \(49/10\), separately from the frozen acceptor's feasible-support claim. In support-index order, a primal/dual certificate is

\[
10x=(9,3,3,1,10,3,1,1,1,7,10),\qquad
10y=(10,7,1,1,9,1,3,3,1,3,10).
\]

### Round 055

Put \(A=(5,3,4)\), \(B=(1,6,2)\), \(C=(9,7,8)\), with subscripts 0,1,2. The complete outgoing rows are

\[
\begin{array}{c|c@{\qquad}c|c}
0&\{10\}&10&A\\
A_0&\{A_1,B_0\}&A_1&\{A_2,B_0,B_1\}\\
A_2&B&B_0&\{B_1,C_0\}\\
B_1&\{B_2,C_0\}&B_2&C\\
C_0&\{C_1,0\}&C_1&\{C_2,0\}\\
C_2&\{A_0,0\}&&
\end{array}
\]

Again the saved full dual is zero outside the support, so restriction certifies the exact support optimum \(34/7\). The saved certificate in support-index order is

\[
7x=(6,3,2,4,2,1,2,1,1,5,7),\qquad
7y=(7,1,4,1,5,1,2,3,1,3,6).
\]

The remaining eleven-vertex descriptions do not establish general modular primeness or an isomorphism classification. Round 012 is the explicit outgoing-row twin found here; no equal outgoing rows or incoming columns occur in the other five displayed eleven-vertex supports. General substitution reductions beyond the ones proved above remain unclaimed.

## Interpretation

Eight of the thirteen supports of order 10 or 11 have a proved covering reduction to the old nine-vertex substitution core. Another has a dominated row twin. The two newly described path-block supports with exact certificates have covers \(49/10\) and \(34/7\), both worse than \(9/2\). None provides an improved construction benchmark. These statements concern the named supports; they do not classify all full thirteen-vertex graphs or all fifty-one nine-vertex supports.

The literal \(C_{13}(1,2,3)\) control has exact cover \(13/3\), so it survives every saved cut. More explicitly, each saved dual \(y\) has mass at least \(9/2\), while the sum of its thirteen incoming-column loads on this 3-outregular control is \(3\sum_i y_i\ge27/2>13\). At least one column is overloaded. This holds in every labeling and supplies a true selector for every learned cut, including unqueried cut 063; the q/R values are already determined by the control's arcs. The separate [direct literal-model check](direction_sms_thirteen_endpoint.json) passed for the exact base-plus-64-cut formula, with 1,924 variables and 23,086 clauses. It concerns that supplied formula, not a conjunction of historical native symmetry clauses and not the closed cover gate itself.

The failure to reach \(13/3\), despite this surviving model, diagnoses the observed generation trajectory rather than an unattainable initial domain. It does not justify automatically extending the same trajectory or adding the next denominator class of dual cuts. The next research question is whether a globally free adjacency generator can use a primal cover bound to prioritize competitive models, with success measured by an exact full cover below \(9/2\) at girth at least 5 within a preregistered budget. A joint primal/adjacency formulation has been considered earlier in [the separation direction](direction_separation.md); this would revisit model selection at the present calibration point, not introduce a new construction mechanism. No such new run is selected by this note, and any restriction must be distinguished from a reduction preserving every \(\tau\le4\) candidate.

## Review scope

All seven ten-vertex maps and the covering arguments were inspected directly from saved rows. One further read-only Python invocation compared exactly six fixed, hand-supplied descriptions against the saved supports: the cycle maps for rounds 003/012/032, the core and extra rows for 035, and the path-block rows for 042/055. All six comparisons passed. It performed no permutation search, graph generation, LP, SAT, or mathematical scan. Its inline source remains in the tool-call record; no script or new graph artifact was written. No separate script timer was instrumented; the tool wrapper reported 0.1 seconds for the invocation, which is not an added claim about the original run's resource accounting.

The support-optimality upgrades here are paper consequences of explicit transfer or primal/dual certificates. They are separate from the frozen receipt, whose support claims were deliberately limited to feasible inherited covers.
