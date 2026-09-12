# Exact step analysis of the accepted kernel line

## Status

This is a paper-only follow-up to the single accepted [global kernel diagnostic](direction_kernel_global.md). The worker and independent acceptance completed normally. Two target oracle kernels, one grid evaluation and zero accepted moves were recorded; the exact oracle gap was 8100. This note derives the entire connecting-line polynomial from the literal saved matrices, rather than interpolating the seven reported costs.

No solver, source import, numerical experiment, graph-generation call or continuation was performed for this note. The frozen worker, protocol and results remain unchanged. A rational step formula is proved below, but its existence does not select another run or establish a useful extracted graph.

The source records are [oracle 0](direction_kernel_global_artifact/oracle-0000.json), [oracle 1](direction_kernel_global_artifact/oracle-0001.json), [step 1](direction_kernel_global_artifact/step-0001.json), and their [independent acceptance](direction_kernel_global_accept.json). The accepted file hashes are:

| Record | SHA-256 |
| --- | --- |
| `oracle-0000.json` | `f4ea9bf4b5d38a5e6ac9d89cf77c80d2cc22476f4d168e16e8c9ec24543809eb` |
| `oracle-0001.json` | `7aa795bb3fa89beccab86c25c28ded8e63c828e7bfd37d551468962bc18045cd` |
| `step-0001.json` | `efefd1e474eb7a3559f1fe5df5302102bfe3e09141edcc201f513b864cdc643d` |

## Literal endpoint

Both saved matrices are deterministic stochastic kernels. Their sole positive entry in each row is one, at the following destination:

| Owner | Initial kernel \(P\) | Oracle kernel \(Q\) |
| ---: | ---: | ---: |
| 0 | 3 | 8 |
| 1 | 3 | 8 |
| 2 | 9 | 8 |
| 3 | 6 | 2 |
| 4 | 6 | 8 |
| 5 | 6 | 8 |
| 6 | 3 | 8 |
| 7 | 6 | 8 |
| 8 | 6 | 7 |
| 9 | 6 | 8 |

Their saved caps are respectively

\[
x=\mathbf1_{\{3,6,9\}},\qquad
y=\mathbf1_{\{2,7,8\}}.
\]

Here \(\mathbf1_S\) denotes the indicator vector of the set \(S\). These two cap supports are disjoint, and every row's two endpoint destinations differ. For \(0\le\gamma\le1\), put

\[
P_\gamma=(1-\gamma)P+\gamma Q,\qquad
x_\gamma=(1-\gamma)x+\gamma y,
\qquad \alpha=1-\gamma.
\]

Convexity preserves every stochastic-row, diagonal and shared-cap constraint, with total cap mass exactly three. In every row, the old arc has transition weight \(\alpha\), and the new arc has transition weight \(\gamma\).

## Complete short-cycle count

Owners 0, 1, 4 and 5 have no incoming arc in the union, so they belong to no directed cycle. Among the other owners, the literal table gives exactly three digons:

| Digon | Arc type | Product of transition weights |
| --- | --- | --- |
| \(3\leftrightarrow6\) | \(P,P\) | \(\alpha^2\) |
| \(7\leftrightarrow8\) | \(Q,Q\) | \(\gamma^2\) |
| \(6\leftrightarrow8\) | \(Q,P\) | \(\alpha\gamma\) |

This list is complete by comparing the two destinations in each remaining row with their reverse positions in the table. Every digon contributes twice to the second trace, once for each starting vertex. Therefore

\[
\operatorname{tr}(P_\gamma^2)
=2(\alpha^2+\alpha\gamma+\gamma^2)
=2-2\gamma+2\gamma^2.
\tag{1}
\]

There is exactly one directed triangle, up to cyclic rotation:

\[
6\xrightarrow{Q}8\xrightarrow{Q}7\xrightarrow{P}6.
\]

For completeness, vertex 2 has only predecessor 3. Its destinations 9 and 8 do not point to 3, so no triangle contains 2. Vertex 9 has only predecessor 2, so it also lies on no triangle. A triangle through 3 must leave toward 6 or 2; the second case is already excluded, and neither destination of 6 points to 3 in one further step. Thus a triangle must lie in \(\{6,7,8\}\), where the table leaves exactly the displayed orientation. Because there are no loops, a three-step closed walk cannot repeat a vertex internally; it must be such a triangle. Each triangle contributes three cyclic starting positions. Hence

\[
\operatorname{tr}(P_\gamma^3)=3\alpha\gamma^2
=3\gamma^2(1-\gamma).
\tag{2}
\]

Equations (1) and (2) follow from a complete literal cycle count. The recorded grid values are consequences of these formulas, not their input.

## Exact cost and grid stall

Substitute (1) and (2) into the frozen objective:

\[
\begin{aligned}
F(P_\gamma)
&=4050\operatorname{tr}(P_\gamma^2)
  +243000\operatorname{tr}(P_\gamma^3)\\
&=8100-8100\gamma+737100\gamma^2-729000\gamma^3\\
&=8100+8100\gamma(1-\gamma)(90\gamma-1).
\end{aligned}
\tag{3}
\]

In particular, \(F(P)=F(Q)=8100\), and the derivative at zero is \(-8100\), agreeing with the independently certified positive oracle gap. On the feasible interval \([0,1]\), equation (3) gives the exact strict-descent condition

\[
F(P_\gamma)<F(P)
\quad\Longleftrightarrow\quad
0<\gamma<\frac1{90}.
\tag{4}
\]

The frozen grid consists of one and the six proper steps from \(1/2\) through \(1/64\). Every proper grid step exceeds \(1/90\), so its cost is strictly greater than 8100. The full step \(\gamma=1\) ties 8100. Thus the minimum over all seven grid points occurs at the full-step tie; \(1/64\) is the minimum only among the six proper mixtures. No grid point gives strict descent, exactly as the accepted stopping record states.

The result is therefore a finite-grid stall with an available infinitesimal descent direction. It is not a first-order stationary point, a local minimum over the full segment, or an exclusion of the kernel method.

## Extraction on the entire line

The fixed threshold is \(\eta=1/90\), with equality retained. Because the endpoint arc sets are disjoint row by row, threshold extraction gives

\[
\operatorname{supp}_{\ge\eta}(P_\gamma)=
\begin{cases}
\operatorname{supp}(P),&0\le\gamma<\eta,\\
\operatorname{supp}(P)\cup\operatorname{supp}(Q),&\eta\le\gamma\le1-\eta,\\
\operatorname{supp}(Q),&1-\eta<\gamma\le1.
\end{cases}
\tag{5}
\]

All three graphs have girth two: the old graph contains the digon \(3\leftrightarrow6\), the new graph contains \(7\leftrightarrow8\), and the union retains both. Consequently no point on this fixed line improves the actual threshold-graph girth.

In particular, the entire strict-descent interval from (4) lies below the threshold. Every new arc is discarded, every old arc is retained, and the minimum retained transition mass is

\[
h=1-\gamma.
\]

The frozen protocol retains the original cap vector and uses the feasible cover \(z_j=\min\{1,x_{\gamma,j}/h\}\). For \(0<\gamma<1/90\), it has weight one at 3, 6 and 9, weight \(\gamma/(1-\gamma)\) at 2, 7 and 8, and zero elsewhere. No positive coordinate exceeds one. Its total is

\[
\sum_jz_j=3+\frac{3\gamma}{1-\gamma}
=\frac3{1-\gamma}>3.
\tag{6}
\]

Equation (6) is the mass of the frozen protocol's retained-cap witness, not the covering optimum of the extracted graph. In that graph, columns 2, 7 and 8 are unused, so their weights can be set to zero. The singleton outgoing rows targeting 3, 6 and 9 force each of those three destination weights to be at least one; assigning exactly those weights attains ordinary cover three. This is a direct reading of the fixed adjacency, not another LP or support-optimization run. Its digon prevents counterexample acceptance regardless of the redundant cap mass.

A smaller step therefore repairs cost descent on this segment while leaving the extracted graph unchanged. It does not by itself improve the construction benchmark or provide evidence that subsequent oracle directions would do so.

## Rational cubic descent rule

The following formula applies to the same objective on any rational feasible oracle segment with positive first-order gap. Let \(D=Q-P\) and write

\[
F(P+\gamma D)=F(P)-\Delta\gamma+b\gamma^2+c\gamma^3,
\qquad \Delta>0.
\]

Cyclic invariance of trace, without any commutativity assumption, gives

\[
\begin{aligned}
\Delta&=-8100\operatorname{tr}(PD)-729000\operatorname{tr}(P^2D),\\
b&=4050\operatorname{tr}(D^2)+729000\operatorname{tr}(PD^2),\\
c&=243000\operatorname{tr}(D^3).
\end{aligned}
\tag{7}
\]

Indeed, the three placements of one \(D\) in the cubic trace have equal trace, as do the three placements of one \(P\) and two \(D\)'s. Expanding the square and cube yields (7), with the linear coefficient equal to the negative oracle gap.

For a real scalar \(t\), write \(t_+=\max(t,0)\). Define

\[
C=b_++c_+,\qquad
M=\max\{\Delta,C\},\qquad
\gamma_* = \frac{\Delta}{2M}.
\tag{8}
\]

All quantities are rational when the kernels are rational, \(M>0\), and \(0<\gamma_*\le1/2\). For any \(0\le\gamma\le1\),

\[
b\gamma^2+c\gamma^3
\le C\gamma^2.
\]

At the step in (8), \(C\le M\) therefore gives

\[
F(P+\gamma_*D)-F(P)
\le-\Delta\gamma_*+M\gamma_*^2
=-\frac{\Delta\gamma_*}{2}<0.
\tag{9}
\]

The accompanying cap vector is \((1-\gamma_*)x+\gamma_*y\), so feasibility follows from convex interpolation. This is one explicit rational strict-descent step, not an exact minimizer of the cubic and not a proof of eventual zero cost, favorable extraction or global convergence.

For the literal accepted line, equations (1) and (2) give

\[
\operatorname{tr}(D^2)=2,\qquad
\operatorname{tr}(PD^2)=1,\qquad
\operatorname{tr}(D^3)=-3.
\]

Thus \(\Delta=8100\), \(b=737100\), \(c=-729000\), and (8) selects \(\gamma_*=1/182\). This is symbolic substitution into the proved formula; that step was not executed or saved as a new candidate. It lies inside (4), and equations (5)–(6) show why its cost decrease would still leave the same digon-containing extracted graph.

## Review and scope

A bounded independent paper review confirmed the literal cycle count, both trace polynomials, the strict-descent interval, the entire threshold-line classification, and the rational cubic bound. It also required the distinction between the retained-cap witness in (6) and the extracted graph's ordinary optimum; that distinction is explicit above.

This analysis explains one measured stopping mechanism of the accepted global update. It proves neither failure nor success of later directions, and authorizes no changed grid, additional oracle, new seed, larger field or graph order, or extra target invocation. The mother-counterexample task remains open.
