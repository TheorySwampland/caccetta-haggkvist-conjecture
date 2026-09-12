# Facility location and fractional kernel input

## Status

This paper note gives a sourced linear-cost input for the ten-label shared-cap domain whose every optimum has genuinely fractional caps and nondeterministic rows. It supplies an explicit feasible kernel, a matching dual, and a proof that the integral-cap optimum is strictly worse. The literal displayed kernel has a digon, so it supplies no competitive CH graph or counterexample. The complete objective in [ENTRY](../ENTRY.md) remains open.

Root selected this note as an input-design result. No mathematical program, solver, graph generator, or optimization was executed for it, and no new run is selected. The existing adaptive correction retains its previously measured kernels unchanged; this note does not replace their input or authorize a new initialization.

## Source and relationship

The primary source is Shi Li and Ola Svensson, [*Approximating k-Median via Pseudo-Approximation*](https://tcs.nju.edu.cn/shili/papers/KM-SIMPCOMP2016.pdf), the author-hosted manuscript whose first page is dated September 11, 2014, accessed September 13, 2026. Section 1.2, equation (1), on manuscript page 4 states the standard opening-and-assignment LP. Figure 1 and its caption on page 5 give an explicit fractional star instance. This note cites that displayed manuscript version, rather than inferring its date from the PDF filename. The retrieved 19-page PDF has SHA-256 `ff97522f381b1db15b29f0fb01063e24e2a9eaa48d4c0390d1b48816a19018b1`.

In that LP, identify facility opening variable \(y_j\) with our cap \(x_j\), and assignment of client \(i\) to facility \(j\) with \(P_{ij}\). Our budget \(\sum_jx_j\le W\), row demands, and inequalities \(P_{ij}\le x_j\le1\) are the usual cardinality-budget constraints, with the additional forbidden assignments \(P_{ii}=0\). This is uncapacitated facility location terminology: a cap controls each client's use of an opening; it does not bound the aggregate incoming load \(\sum_iP_{ij}\). The connection between the facility-opening objective and the cardinality budget also appears in Archer, Rajagopalan and Shmoys, [*Lagrangian relaxation for the k-median problem: new insights and continuity properties*](https://people.orie.cornell.edu/shmoys/pdf/kmedian-esa.pdf), Section 2, manuscript pages 3 and 5.

Li–Svensson's star has \(k+1\) leaves and a hub, with a facility at every vertex and a client at every leaf. Every star edge has length one. For \(k=3\), the fractional opening is \(2/3\) at each of four leaves and \(1/3\) at the hub; each client uses its colocated leaf by \(2/3\) and the hub by \(1/3\). Its fractional cost is \(4/3\), while the integral cost is \(2\). The source allows colocated self-service and has different client and facility sets. The padding below is our separately justified adaptation to the loopless, same-label domain.

The repository already proves the kernel–cover equivalence in [Stochastic factorization](direction_stochastic_factor.md), and [the global protocol](direction_kernel_global.md) already uses the shared-cap LP and a fractional three-label control with budget \(3/2\). The present contribution is a documented integer-budget cost mechanism that forces fractional caps in the actual ten-label domain, not a new covering reformulation or a claim that the whole polytope is half-integral.

## Domain and cost

Use labels \(1,\ldots,10\), budget \(W=3\), and the full domain

\[
P_{ii}=0,\qquad P_{ij}\ge0,\qquad
\sum_{j\ne i}P_{ij}=1,\qquad
P_{ij}\le x_j\le1,\qquad
x_j\ge0,\qquad \sum_jx_j\le3.
\]

Let \(L=\{1,2,3,4\}\) be the four leaf facilities, let label \(5\) be the hub facility, and let rows \(5+\ell\), for \(\ell\in L\), represent the four star clients. The remaining rows \(D=\{1,2,3,4,5,10\}\) are dummy demands. All ten labels remain available both as source rows and as destination columns.

Set \(c_{ii}=0\). For every legal off-diagonal entry, specify the entire cost array by

\[
c_{ij}=
\begin{cases}
0,&i\in D,\\
0,&i=5+\ell,\ j=\ell,\quad \ell\in L,\\
1,&i=5+\ell,\ j=5,\quad \ell\in L,\\
2,&\text{otherwise}.
\end{cases}
\]

Minimize \(C(P)=\sum_{i\ne j}c_{ij}P_{ij}\). All ninety off-diagonal variables and all ten caps remain available; no support or cap is fixed by an additional constraint. The costs deliberately favor the sourced facility instance. They are a motivated LP input or control, not an unbiased CH initialization or the nonlinear return objective.

## Explicit primal

Choose

\[
x_1=x_2=x_3=x_4=\frac23,\qquad
x_5=\frac13,\qquad
x_6=\cdots=x_{10}=0.
\]

The following rules specify every positive entry of one feasible \(P\); all unlisted entries are zero:

* For each \(i\in L\), set \(P_{ij}=2/7\) for \(j\in L\setminus\{i\}\), and \(P_{i5}=1/7\).
* In row \(5\), set \(P_{5j}=1/4\) for each \(j\in L\).
* For each \(\ell\in L\), set \(P_{5+\ell,\ell}=2/3\) and \(P_{5+\ell,5}=1/3\).
* In row \(10\), set \(P_{10,j}=2/9\) for each \(j\in L\), and \(P_{10,5}=1/9\).

The four row types sum respectively to \(3(2/7)+1/7=1\), \(4(1/4)=1\), \(2/3+1/3=1\), and \(4(2/9)+1/9=1\). Every displayed entry respects its column cap and avoids the diagonal. The cap mass is \(4(2/3)+1/3=3\). Only the four star-client rows contribute to the cost, each contributing \(1/3\), so

\[
C(P)=\frac43.
\]

## Dual and forced fractionality

Use the same dual convention as the global protocol: nonnegative row prices \(\lambda_i\), assignment-cap prices \(a_{ij}\), budget price \(\mu\), and upper-cap prices \(\nu_j\), subject to

\[
\lambda_i-a_{ij}\le c_{ij},\qquad
\sum_{i\ne j}a_{ij}\le\mu+\nu_j.
\]

Its objective is \(\sum_i\lambda_i-3\mu-\sum_j\nu_j\). Nonnegative row prices are sufficient for these nonnegative costs, as justified in the existing protocol.

Set

\[
\lambda_i=
\begin{cases}
4/3,&i\in\{6,7,8,9\},\\
0,&i\in D,
\end{cases}
\qquad \mu=\frac43,\qquad \nu_j=0.
\]

For each \(\ell\in L\), set

\[
a_{5+\ell,\ell}=\frac43,\qquad
a_{5+\ell,5}=\frac13,
\]

and set every other \(a_{ij}=0\). The leaf and hub assignment inequalities are equalities. Every other legal assignment from a star client has \(\lambda_i-a_{ij}=4/3<2=c_{ij}\), and every dummy-row inequality is \(0\le0\). Each leaf column has total \(a\)-weight \(4/3\); the hub has total \(4(1/3)=4/3\); every other column has total zero. The dual is feasible and has value

\[
4\left(\frac43\right)-3\left(\frac43\right)=\frac43.
\]

The displayed primal and dual therefore certify the exact LP optimum. They also force the caps of every optimum, not just those of the displayed feasible point. For this particular dual, whose \(\nu\) is zero, the gap for any feasible primal is the following sum of nonnegative terms:

\[
\begin{aligned}
C(P)-\frac43
={}&\sum_{i\ne j}(c_{ij}-\lambda_i+a_{ij})P_{ij}
+\sum_{i\ne j}a_{ij}(x_j-P_{ij})\\
&+\sum_j\left(\mu-\sum_{i\ne j}a_{ij}\right)x_j
+\mu\left(3-\sum_jx_j\right).
\end{aligned}
\]

At an optimum each term with a positive coefficient must vanish. Because \(\mu>0\), the budget is tight. The column slack is \(4/3\) at each of labels \(6,\ldots,10\), so their caps vanish. The reduced cost is \(2/3\) on every star-client assignment other than its own leaf and the hub, so these other assignments vanish. The two positive \(a\)-prices in each star-client row force

\[
P_{5+\ell,\ell}=x_\ell,\qquad
P_{5+\ell,5}=x_5,\qquad
x_\ell+x_5=1\quad(\ell\in L).
\]

Combining these equations with the tight budget gives

\[
4(1-x_5)+x_5=3,
\]

so the five positive caps are uniquely \((2/3,2/3,2/3,2/3,1/3)\). The star-client assignments are also unique. Dummy-row assignments are not unique: for example, row \(10\) could instead assign \(2/3\) to leaf \(1\) and \(1/3\) to the hub while every other row remains as displayed. Thus the result identifies an optimal face with fixed fractional caps, not a unique whole primal or a vertex certificate for the literal displayed kernel.

In every optimum, every entry of every row is at most \(2/3\). A row of total mass one therefore has at least two positive destinations. Consequently every optimal kernel is nondeterministic in every row; this conclusion does not depend on solver tie-breaking or on choosing the displayed dummy assignments. In particular, any optimal vertex of the nonempty bounded polytope has the same genuinely fractional cap vector.

## Integral comparison

Now require \(x_j\in\{0,1\}\), retaining the same assignment constraints and budget. If the hub is closed, at most three of the four leaf facilities can be open. At least one star client then lacks its zero-cost leaf and must pay cost two for its unit demand. If the hub is open, at most two leaf facilities can be open. At least two star clients then lack their zero-cost leaf and each pays at least one. Opening an extra-label facility cannot evade either bound, because all its legal star-client assignments have cost two.

Opening leaves \(\{1,2,3\}\) attains cost two: the first three star clients use their own leaves, and the fourth uses an open leaf at cost two. Every dummy row can use an open leaf different from its own label. Thus

\[
\operatorname{OPT}_{\mathrm{LP}}=\frac43,\qquad
\operatorname{OPT}_{\mathrm{integral\ cap}}=2,
\qquad \frac{\operatorname{OPT}_{\mathrm{integral\ cap}}}{\operatorname{OPT}_{\mathrm{LP}}}=\frac32.
\]

The integral-cap comparison permits fractional assignments; the lower bound therefore also applies if deterministic assignments are required, and the attaining assignment may be chosen deterministic.

## Scope and obstruction

The padding satisfies the algebraic same-label, loopless requirements, but its costs effectively separate star-client and facility roles. The padded array is nonmetric. For example,

\[
c_{6,5}=1>c_{6,1}+c_{1,5}=0.
\]

Metric approximation guarantees from the source do not automatically apply to this padded array. Only its explicit cost construction and the separately proved primal-dual facts are used here.

The literal displayed kernel has \(P_{12}=P_{21}=2/7>0\), so its raw support has girth exactly two. Both arcs also exceed the global protocol's threshold \(1/90\), so its threshold graph has the same direct digon certificate.

A stronger obstruction applies to every optimum, independently of the dummy-row choice. The five positive-cap labels \(K=\{1,2,3,4,5\}\) form a closed stochastic core because all other destination caps vanish. Each core row has at most four legal destinations. If its two largest entries are \(p_1\ge p_2\), then

\[
1-p_1\le3p_2,\qquad p_1\le\frac23,
\qquad\text{so}\qquad p_2\ge\frac19>\frac1{90}.
\]

Thus the threshold graph on \(K\), and hence also its raw support, has minimum outdegree at least two. A loopless five-vertex digraph with this minimum outdegree has at least ten arcs. If it has no digon, the ten unordered vertex pairs permit at most ten arcs, forcing the graph to be a tournament. If that tournament also has no directed triangle, its orientation is transitive: \(a\to b\) and \(b\to c\) force \(a\to c\). A finite transitive tournament has a sink, contradicting minimum outdegree two. Therefore every optimal kernel has a digon or triangle in both its raw and \(1/90\)-threshold graph, and both girths are at most three.

Consequently tie-breaking among this LP's optima cannot directly supply the girth-four target. The inherited cap mass three is already larger than \(g-1\) for these girths. The protocol's threshold correction cannot reduce that mass: with retained row mass \(h\le1\), each corrected cap \(\min\{1,x_j/h\}\) is at least \(x_j\). This is an exclusion for the stated optimal kernels and these direct extractions, not for arbitrary induced-subgraph deletion, separately optimized covers, different costs, or subsequent kernel updates. Fractional optimal caps and a better linear cost than integral caps do not establish a mother-conjecture counterexample.

## Independent control

A separate manual control illustrates that a unique whole fractional primal is also possible with an integer budget. On six labels with \(W=2\), give row \(i\) cost zero on its designated pair \(S_i\) and cost one on every other legal destination, where

\[
(S_1,\ldots,S_6)=(\{2,3\},\{1,4\},\{2,4\},\{1,3\},\{1,2\},\{3,4\}).
\]

These are the six edges of \(K_4\) on labels \(1,2,3,4\), assigned to rows so that every pair avoids its row label. Zero cost requires every \(K_4\) pair inequality \(x_u+x_v\ge1\). Summing gives \(3\sum_{j=1}^4x_j\ge6\). The budget forces equality in all six inequalities, zero caps at labels \(5,6\), and \(x_1=\cdots=x_4=1/2\). Every row consequently assigns \(1/2\) to each of its two destinations, giving a unique full primal optimum of zero. Two integral leaf openings miss exactly one \(K_4\) edge, so the integral optimum is one; openings outside the four core labels cannot remove that lower bound.

This is an elementary fractional vertex-cover obstruction, consistent with the standard LP discussed by Mohit Singh, [*Integrality Gap of the Vertex Cover Linear Programming Relaxation*](https://arxiv.org/pdf/1907.11209v1), version 1 dated July 25, 2019, Section 1. Its uniqueness property complements the star control's optimal face. It is not an additional selected experiment or a CH construction.

## Review

An independent input-design reviewer checked the explicit star primal, dual, uniqueness argument, integral comparison, and loopless-padding limitation before this note was written. The same reviewer then read the whole initial note and returned `PASS` on September 13, 2026, covering its complete mathematical content, local protocol references, and source/version/page statements. The review found no defect. Root also read the full note and manually checked the star and six-label \(K_4\) proofs. Root and the independent return-mechanism team subsequently established the stronger obstruction for every optimum; that team's reviewer separately returned `PASS` for the closed-core, second-largest-entry, and five-vertex tournament proof before its inclusion here. The input-design reviewer then read the written addition and also returned `PASS`, including its threshold-cover mass argument and stated scope limits. All written mathematical content is therefore covered by the completed independent review.

During the written review, the cited Nanjing-hosted PDF timed out for the reviewer, who independently verified its stated date, pagination, and star example using the [author-hosted Buffalo copy](https://cse.buffalo.edu/~shil/papers/KM-SIMPCOMP2016.pdf). The note's author separately retrieved and inspected the cited Nanjing PDF, including its 19-page count, displayed date, LP, and figure. Root inspected that local extraction and confirmed the displayed date, LP, and figure. The Archer and Singh references were also read directly from their linked primary PDFs. These source checks involved document retrieval and text extraction only. No numerical result or solver status is used as evidence in any proof above.
