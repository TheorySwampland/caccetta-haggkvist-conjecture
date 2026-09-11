# Denominator boundary

A rational covering vector that produces a girth-12 counterexample must have common denominator at least seven. Every optimal vector returned by the first [fractional search](fractional_search.md) had common denominator at most six. This identifies a necessary change in the observed fractional structure; it does not exclude other vectors on an unsearched base.

## Necessary condition

Let a nonempty finite simple loopless digraph \(Q\) have directed girth \(g\), and let \(x\ge0\) be a rational vector satisfying \(Ax\ge\boldsymbol1\). Set \(t=\sum_vx_v\), and let \(q\) be a positive integer clearing all denominators of \(x\). Delete zero-weight vertices, retain the positive support, and expand its vertices with positive integer multiplicities \(qx_v\). Every retained outgoing demand survives because deleted coordinates contributed zero. The expanded graph has

\[
N=qt,\qquad \delta^+\ge q,\qquad g(\text{expansion})\ge g.
\]

The girth inequality allows support deletion to increase girth. Positive outgoing demand guarantees a cycle, and simplicity gives \(q\le N-1\). Thin the expanded graph to exact outdegree \(q\). Thinning cannot shorten girth. The [recorded Shen bound](structure.md), applied to this graph, gives

\[
g\le g(\text{thinning})\le
\max\left\{\left\lceil\frac{N}{q}\right\rceil,2q-2\right\}.
\]

If \(t\le g-1\), then \(\lceil N/q\rceil=\lceil t\rceil\le g-1\). The other term must therefore be at least \(g\), so

\[
q\ge\left\lceil\frac{g+2}{2}\right\rceil.
\]

In particular, at girth \(12\), every qualifying rational vector has least common denominator at least \(7\). Choosing an unnecessarily larger denominator cannot avoid the obstruction: applying the argument at the least common denominator already rules out a vector whose least denominator is too small. The proof uses the published Shen theorem with the source-inspection limitation stated in the structural note; it does not reprove that theorem.

This condition applies to any rational feasible vector meeting the threshold, whether or not it is an LP optimum. It is necessary, not sufficient. A vector of denominator seven or larger may still have total weight above eleven, or fail any of the other construction conditions.

## Observed vector

The stored exact primals in [fractional_search_result.json](fractional_search_result.json) have the following denominator and support statistics, retained per vector in [denominator_result.json](denominator_result.json) with the source-result hash. Here \(q\) is the least common denominator, \(N=q\sum_vx_v\) is the expanded order, and the value count refers only to distinct positive coordinates. The calculation parses each coordinate with exact rational arithmetic and takes the least common multiple of its reduced denominators. A separate reviewer independently reproduced all 178 records and the seven histogram entries and checked the proof above.

| Least denominator \(q\) | Expanded order \(N\) | Positive support order | Positive value count | Stored vector count |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 12 | 12 | 1 | 56 |
| 2 | 23 | 23 | 1 | 15 |
| 3 | 34 | 34 | 1 | 43 |
| 4 | 45 | 45 | 1 | 42 |
| 5 | 56 | 56 | 1 | 17 |
| 6 | 67 | 67 | 1 | 4 |
| 6 | 72 | 21 | 4 | 1 |

The final row is record 3, the original nonsymmetric heuristic graph. Its positive values are \(1/3,1/2,2/3,1\). All other records have uniform positive coordinates \(1/q\) on \(11q+1\) vertices, giving \(t=11+1/q\). All 178 support graphs have girth 12, as checked in the earlier independent audit.

These facts concern the particular returned optimum in each record. They do not assert that every optimal vector has the same denominator or support. The exact dual certificates already prove that those fixed bases have optimum above eleven; the denominator observation instead helps diagnose why the constructive search repeatedly approached the threshold in the same way.

## Search consequence

Further searches can record least denominator and positive-value diversity alongside the exact objective. Reaching denominator at least seven is a useful necessary milestone at girth 12. Favoring novelty only among otherwise comparable unsuccessful proposals may help explore different structures, but a denominator score is not a replacement for the threshold \(t\le g-1\), and no qualifying vector should be discarded because its shape differs from an expected pattern.

The new initial families and coordinated arc changes are being tested separately. Any claimed counterexample still requires exact positive-support expansion and both independent directed-cycle checks on the delivered graph bytes.
