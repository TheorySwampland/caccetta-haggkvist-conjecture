# Shared cycle attachment

The fixed diagnostic preserves girth four and reduces the outgoing-cover optimum from four to \(7/2\), using one shared auxiliary cycle. The displayed optimal cover has positive support exactly \(C_7(1,2)\), so this is a gain against the specified attachment control, not a new extremal graph or a CH counterexample. The [existing girth-four reference](direction_uniform.md) has value \(10/3<7/2\) within the same budget of at most twelve states.

## Construction

Let \(H\) be a finite loopless simple digraph of girth at least \(g\ge2\), with \(N\) vertices and constant outdegree \(r\). Add distinct vertices \(e_0,\ldots,e_{g-1}\). Choose a parent map \(f:\mathbb Z_g\to V(H)\) and an entry map \(a:V(H)\to\mathbb Z_g\). Retain every old edge and add exactly

\[
x\to e_{a(x)},\qquad e_i\to e_{i+1},\qquad e_i\to y\quad(y\in N_H^+(f(i))).
\]

Indices on \(e_i\) are modulo \(g\). The resulting graph \(G\) has exactly \(N+g\) vertices and constant outdegree \(r+1\). All row destinations are distinct. Repeated parents and repeated entry indices are allowed, giving actual shared destinations at a cost of only \(g\) additional states. The auxiliary cycle gives girth at most \(g\); the issue is whether a mixed return is shorter.

For a critical-order base \(N=(g-1)r+1\), the new order is

\[
N+g=(g-1)(r+1)+2.
\]

Thus its integer order excess over \((g-1)(r+1)\) is two. The construction alone does not cross the CH threshold.

## Exact return criterion

Write \(\delta(i,j)=(j-i)\bmod g\in\{0,\ldots,g-1\}\). Let \(d_H^+(u,v)\) denote the shortest **nonempty** directed walk from \(u\) to \(v\), or infinity if none exists. In particular, \(d_H^+(u,u)\) is a positive return length, not zero.

The construction has girth exactly \(g\) if and only if

\[
1+d_H^+(f(i),x)+\delta(a(x),i)\ \ge\ g
\qquad(i\in\mathbb Z_g,\ x\in V(H)).
\tag{1}
\]

Necessity follows by taking a shortest nonempty \(H\)-walk from \(f(i)\) to \(x\), replacing its first edge by the corresponding edge from \(e_i\), taking \(x\to e_{a(x)}\), and following the auxiliary cycle back to \(e_i\). This is a closed walk of the length in (1). A closed walk shorter than \(g\) contains a directed cycle shorter than \(g\).

For sufficiency, compress every maximal old-vertex portion of a mixed closed walk to a chord \(e_i\to e_{a(x)}\). Its length is at least \(w=1+d_H^+(f(i),x)\). If \(i\ne a(x)\), condition (1) is exactly

\[
w\ge\delta(i,a(x)).
\]

If \(i=a(x)\), it instead requires \(w\ge g\). An auxiliary cycle edge has length and forward displacement one. If the compressed closed walk has a self chord, its length is already at least \(g\). Otherwise, the sum of its positive forward displacements is a positive multiple of \(g\), so its length is at least \(g\). Old-only closed walks also have length at least \(g\). This proves the criterion for all mixed returns, including arbitrarily many old portions.

For one shared auxiliary cycle, the one-old-portion inequalities are therefore sufficient. This simplification is special to the common cyclic displacement; it has not been established for several shared auxiliary cycles.

An alternative exact model is a weighted digraph on \(V(H)\). Give every old edge weight one and every possible excursion \(x\to e_{a(x)}\leadsto e_i\to y\), where \(y\in N_H^+(f(i))\), weight

\[
2+\delta(a(x),i).
\]

The augmented graph has no cycle shorter than \(g\) exactly when this weighted graph has no closed walk of weight less than \(g\). This model also extends to several auxiliary cycles: use the distance inside the particular cycle entered by \(x\), and its corresponding parent. One should then retain the complete weighted closed-walk test.

## Cover-preserving control

For any finite digraph \(D\), define its outgoing-cover optimum by

\[
\tau(D)=\min\left\{\sum_v w_v:\ w_v\ge0,\quad\sum_{v\in N_D^+(u)}w_v\ge1\text{ for every }u\right\}.
\]

Every \(H\)-cover extends to a \(G\)-cover by placing zero weight on all auxiliary vertices: an auxiliary row sees exactly the old neighborhood of its parent plus one zero-weight vertex. Consequently,

\[
\tau(G)\le\tau(H)
\tag{2}
\]

for every attachment, independently of its girth.

A simple girth-preserving control takes \(f(0),\ldots,f(g-1)\) to be a directed \(g\)-cycle in \(H\), and requires every \(x\) either to equal \(f(a(x))\) or to point to it. Replace each entry edge by the corresponding old edge, or contract it in the equality case; replace each other auxiliary edge by its old parent edge. Every mixed closed walk becomes a nonempty old closed walk of no greater length, so girth is preserved.

For this control, equality holds in (2), **including self entries**. Given a \(G\)-cover with old weights \(h_x\) and auxiliary weights \(t_i\), aggregate \(t_i\) onto \(f(i)\). If \(x\to f(a(x))\) is an old edge, the old \(x\)-row constraint supplies its required coverage. If \(x=f(i)\) and \(a(x)=i\), use the auxiliary \(e_i\)-row constraint instead:

\[
h(N_H^+(f(i)))+t_{i+1}\ge1.
\]

The aggregated weight \(t_{i+1}\) lies at \(f(i+1)\in N_H^+(f(i))\). Thus aggregation gives an \(H\)-cover of the same total weight. Together with (2), this proves

\[
\tau(G)=\tau(H).
\tag{3}
\]

Therefore self entries do not evade this control's cover obstruction. A gain requires a parent schedule outside the stated directed-cycle condition.

## Fixed diagnostic

The base graph \(H\) has these complete rows:

| Vertex | Out-neighbor |
| --- | --- |
| 0 | 1, 2 |
| 1 | 2, 3 |
| 2 | 4, 5 |
| 3 | 4, 5 |
| 4 | 6, 7 |
| 5 | 6, 7 |
| 6 | 0, 1 |
| 7 | 0, 1 |

It has \(N=8,r=2,g=4\), with indegrees \((2,3,2,1,2,2,2,2)\), so it is not circulant. Unit primal weights on \(\{1,2,4,6\}\) cover every row. Unit dual weights on the same row set are feasible because their four outgoing neighborhoods partition the eight vertices. Thus \(\tau(H)=4\).

The matched control uses

\[
f_{\rm control}=(1,2,4,6),\qquad
a_{\rm control}=(0,0,1,2,2,3,3,0).
\]

Its parents form a directed cycle and its entries satisfy the condition above. Hence it has \(n=12,r=3,g=4,\tau=4\).

The candidate instead uses the repeated, noncycle parent schedule and complete entry assignment

\[
f=(0,0,2,4),\qquad a=(0,2,2,2,3,3,0,0).
\]

Label \(e_i=8+i\). Its complete adjacency is:

| Vertex | Out-neighbor |
| --- | --- |
| 0 | 1, 2, 8 |
| 1 | 2, 3, 10 |
| 2 | 4, 5, 10 |
| 3 | 4, 5, 10 |
| 4 | 6, 7, 11 |
| 5 | 6, 7, 11 |
| 6 | 0, 1, 8 |
| 7 | 0, 1, 8 |
| 8 | 9, 1, 2 |
| 9 | 10, 1, 2 |
| 10 | 11, 4, 5 |
| 11 | 8, 6, 7 |

For each fixed \(i=0,1,2,3\), the eight left sides of (1) are respectively

```text
5 4 4 5 4 4 4 4
6 5 5 6 5 5 5 5
6 4 5 5 5 5 5 5
6 4 5 5 5 5 5 5
```

All are at least four. The auxiliary four-cycle remains, so the girth is exactly four. A separate breadth-first calculation of all shortest positive return lengths also gives four.

Let \(S=\{1,2,4,6,8,10,11\}\). The vector placing \(1/2\) on \(S\) and zero elsewhere is both a feasible primal cover and a feasible dual row weighting. Its twelve primal row sums, in vertex order, are

\[
(3/2,1,1,1,1,1,1,1,1,3/2,1,1),
\]

and its twelve dual column sums are

\[
(1/2,1,1,1/2,1,1,1,1,1,1/2,1,1).
\]

Both objectives equal \(7/2\), proving \(\tau(G)=7/2\) exactly. This improves the matched control by \(1/2\); the unweighted order-to-degree ratio remains \(12/3=4\).

The induced positive support has cyclic order

\[
(8,1,2,10,4,11,6),
\]

and every support vertex points exactly to the next one and the next two in that order. It is literally \(C_7(1,2)\), with seven vertices, degree two and girth four. The cover gain therefore recovers this known support from the noncirculant base. It is not a support-novel construction, does not improve the \(10/3\) reference, and does not approach the girth-four counterexample threshold \(\tau\le3\).

## Run provenance

The diagnostic was run on 2026-09-12 with temporary standard-input scripts, using `uv run --no-project python` for exact checks and `uv run --no-project --with scipy python` for LP discovery. The resolved versions were Python 3.13.2, SciPy 1.18.1 and NumPy 2.5.3. No solver output is used as an optimality proof; the rational primal and dual certificates above were checked separately with `fractions.Fraction`.

Before execution, the fixed base, directed-cycle control and a cap of 200 twelve-variable LPs were stated. The exact admissibility screen inspected all \(8^4=4096\) parent tuples on this one base, using (1) to compute each vertex's allowed entry indices. It found 960 feasible parent tuples and counted 40,064 complete admissible entry assignments. It did **not** generate or optimize those 40,064 graphs.

Only the fixed tuple \(f=(0,0,2,4)\) was optimized. Its allowed entry sets, in old vertex order, were

```text
{0,1,2}, {2}, {2}, {2,3}, {3}, {3}, {0,1}, {0,1}.
```

All 24 assignments in this Cartesian product were checked: six had LP value \(7/2\), and eighteen had value four. The displayed candidate was one of the six. A separate exact script checked its degree, absence of loops, all-mixed return inequalities, breadth-first girth, rational certificates and literal support isomorphism. The matched control's optimum follows analytically from (3); no control LP was necessary.

The child reviewer mechanism_idea independently derived the same fixed candidate's rational primal and dual certificates, checked every listed adjacency row and the support cyclic order, and reviewed both the exact mixed-return proof and the cover equality proof including self entries. That review found no gap. The lead subsequently wrote an [independent exact checker](direction_shared_attachment_check.py), which reproduced the 4096-tuple admissibility screen and both counts, and verified the base, control, candidate and support with rational certificates and BFS. Its [record](direction_shared_attachment_check.json) binds the literal data and checker. It did not rerun the 24 discovery LPs or certify their entire objective distribution; only the displayed candidate's optimum is independently certified.

An initial abandoned polynomial triage preceded the shared-attachment task. It used all maps \(x\mapsto x^k+a\pmod p\), retaining only constants \(a\) whose individual map has no fixed point, then enumerating every two- and three-constant set in the following fixed domains:

| \(p,k\) | Two-constant set count | Best girth | Three-constant set count | Best girth |
| --- | ---: | ---: | ---: | ---: |
| 13, 3 | 6 | 2 | 4 | 2 |
| 19, 3 | 15 | 2 | 20 | 2 |
| 23, 2 | 55 | 3 | 165 | 2 |
| 29, 2 | 91 | 3 | 364 | 2 |
| 31, 3 | 45 | 2 | 120 | 2 |

These 885 small graphs produced no useful return delay and were not expanded after the task was redirected. They establish only these finite triage outcomes, not a general polynomial-family exclusion. No SAT, MILP, random graph trial, or subsequent parent/base scan was run in this contribution.

## Followup boundary

The exact return criterion and the counterexample to cover equality for arbitrary parent schedules are the reusable conclusions. Equation (3) rules out gaining cover from directed-cycle parent controls, even with self entries. The fixed noncycle schedule gains cover, but only on a familiar support.

The verified gain permits considering a bounded correction to a named remaining loss; beating the benchmark is not a prerequisite for that first follow-up. A useful proposal would specify its base and parent schedule, certify (1), and explain how its tight row system addresses the measured residual gap. Identifying the present support as \(C_7(1,2)\) supplies no reason to resume local repairs of that support. No new instance is selected here. Several auxiliary cycles would additionally require the full weighted return model; the single-cycle pairwise criterion cannot simply be assumed to transfer.
