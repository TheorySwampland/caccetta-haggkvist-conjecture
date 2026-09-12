# Majority degree bound

Status: exact hand proof, independently reviewed, 2026-09-12. The full-graph covering-gain hypothesis is refuted before LP execution; the original support interpretation remains a separate diagnostic.

The [construction proposal](direction_construction_proposal.md) was frozen with SHA-256 `df30b6c6c155d9c1ce1b03982b4b497230e220bdf1d70f8bc08a63a8dcc44c4e`. Before graph construction or cover optimization, a hand degree audit proved

\[
\Delta^+(D)=\Delta^-(D)=20,\qquad \tau(D)\ge\frac{64}{20}=\frac{16}{5}>\frac{64}{21}>3.
\]

The construction branch and the root's independent verification agent checked the increment cases and tie signs separately. This falsifies the proposed full-graph covering gain without an optimizer. The lead initially recommended canceling the entire diagnostic, but independent scope review identified the original proposal's separate higher-girth support test. That test is not settled by this bound. The corrected decision is to complete the original single LP and deterministic inherited-support/sink interpretation, without reoptimization or parameter changes. At the hand-proof stage, no candidate graph comparison, LP, or parameter trial had been executed. The root subsequently selected one fixed finite audit of the proof counts, specified below; that audit is distinct from cover optimization or a family search.

Here is the full finite proof. For a source \((a,b,c)\), write the destination as \((a+\alpha,b+\beta,c+\gamma)\), with increments modulo four. Count outgoing neighbors separately for each \(\alpha\).

* \(\alpha=0\): the fixed-first-coordinate subgraph gives exactly five neighbors.
* \(\alpha=1\): the a-coordinate contributes \(+7\) in three orders and \(-21\) only at \(j=a+1\). That last order always loses because the other two coordinates contribute at most fifteen. The other three must all win. For \(\beta=0\) or \(3\), every \(\gamma\) works; the possible zero score with \(\beta=3\) wins by the positive a-rank tie-break. This gives eight neighbors. For \(\beta=1\), the exceptional b-contribution \(-12\) is tolerable only when its order \(j=b+1\) equals \(a+1\), hence only when \(b=a\); then all four values of \(\gamma\) work. For \(\beta=2\), the b-contribution is \(-8\) at \(j=b+1,b+2\). In each of these orders except \(a+1\), one needs \(\Delta r_j(c)\ge1\), including the favorable a-rank tie at equality. When \(b=a\) or \(a-1\), only one such order remains, allowing at most three values of \(\gamma\). Otherwise two remain; only \(\gamma=1,2\) can be positive in both, allowing at most two values.
* \(\alpha=2\): the a-contribution is \(-14\) in orders \(a+1,a+2\), and at least one of these must win to obtain three votes. The only possibility is simultaneous b- and c-rank changes of \(+3\), giving \(-14+12+3=1\). A c-change of \(+2\) would tie in score and lose on the negative a-rank. Thus \(\beta=\gamma=3\) and \(b=c\in\{a+1,a+2\}\). There is at most one neighbor, and none outside this condition.
* \(\alpha=3\): the a-contribution is \(+21\) only at \(j=a\), where the comparison always wins. Two of the other three orders must win despite a-contribution \(-7\). Only \(\beta=2\) permits this: \(\beta=0\) cannot win; \(\beta=1\) has score at most zero with a negative a-rank tie-break; \(\beta=3\) has a sufficiently positive b-contribution in only one order. For \(\beta=2\), the two b-contributions \(+8\) occur at \(j=b,b-1\), both of which must differ from \(a\). Consequently \(b\in\{a-1,a-2\}\). At both orders one needs \(\Delta r_j(c)\ge0\), since \(-7+8-1=0\) loses on the a-rank tie-break. Only \(\gamma=0,1,2\) can qualify, giving at most three neighbors.

Combining the four cases gives the following bounds, with all differences modulo four:

| \(b-a\) | \(\alpha=0\) | \(\alpha=1\) | \(\alpha=2\) | \(\alpha=3\) | Total upper bound |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 5 | 15 | 0 | 0 | 20 |
| 3 | 5 | 11 | 0 | 3 | 19 |
| 2 | 5 | 10 | 1 | 3 | 19 |
| 1 | 5 | 10 | 1 | 0 | 16 |

The bound twenty is attained at source \((0,0,2)\): the \(\alpha=0\) contribution is five; the \(\alpha=1\) contributions for \(\beta=0,3,1,2\) are respectively four, four, four, and three. Thus \(\Delta^+(D)=20\).

Define \(F(a,b,c)=(3-a,3-b,3-c)\). The exact identity

\[
r_j(3-t)=3-r_{-j}(t)
\]

shows that

\[
K_j^7(Fv)=\bigl(36-K_{-j,1}^7(v),\ 3-r_{-j}(a),\ 3-r_{-j}(b),\ 3-r_{-j}(c)\bigr).
\]

Every component of the tuple is reversed, including score ties. Thus \(F\) is an anti-automorphism, and \(\Delta^-(D)=20\). The exact dual certificate \(y_u=1/20\) is now feasible because \((A^Ty)_v=d^-(v)/20\le1\), and its objective value is \(64/20\). Equivalently, summing every ordinary-cover row gives

\[
64\le\sum_v d^-(v)x_v\le20\sum_vx_v.
\]

The obstruction concerns the ordinary cover on all sixty-four vertices. It does not exclude every induced-support optimization, higher-girth positive support, or four-order majority graph. The bound alone does not test those possibilities. The original prescribed support interpretation is recorded separately in [the fixed majority diagnostic](direction_majority.md); it does not enumerate induced subsets or alternate optima. No replacement parameter or automatic sweep follows. For any later sixty-four-vertex construction aiming at \(\tau<64/21\), the elementary necessary condition \(\Delta^-\ge22\) should be established before such a full-graph cover test; it is not sufficient for success.

## Finite proof control

The [checker](direction_majority_bound.py) and [record](direction_majority_bound.json) implement one finite audit of the fixed proof counts. The checker examines the sixteen simultaneous-rotation representatives with first coordinate zero, comparing each against the sixty-four possible destinations: 1024 fixed candidate destination comparisons, plus the matched control counts. No candidate adjacency export, LP, support search, coefficient change, or family scan is included. The historical statement that no candidate comparisons had run applies only to the pretest hand-proof stage. The checker binds this mathematical note and the unchanged original proposal. The latter remains the unchanged frozen plan. The present proof settles its primary full-graph comparison, while its prescribed support interpretation requires the separate fixed diagnostic.

The full candidate has girth four, the direct lower bound on minimum outdegree remains thirteen, and the independent hand count at `(0,0,0)` gives eighteen, hence

\[
13\le\delta^+(D)\le18.
\]

These hand minimum-degree bounds and the exact maximum degree twenty refer to different extrema. The independent sixteen-row count table sharpens the minimum to exactly thirteen, attained at `(0,1,2)`, and gives 1032 candidate arcs versus 1344 control arcs. The root checker compares the complete table using sorted order ranks, independently of the reviewer's direct tuple comparisons. The maximum-degree proof supplies a full-graph ordinary-cover lower bound. The original frozen proposal, rather than this lower bound, supplies the scope for its one returned-support interpretation; no induced-subset search is selected.
