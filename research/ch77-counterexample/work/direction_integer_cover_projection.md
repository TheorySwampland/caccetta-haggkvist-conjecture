# Integer expansion deficits and covering projections

A fixed integer multiplicity vector gives a necessary disjunction across outgoing rows of every high-girth binary graph. In the thirteen-vertex, girth-five domain, the confirmed degree-four CH theorem makes this valid for every nonzero nonnegative integer vector of total at most sixteen. A maximal single-heavy vector gives a structural condition on all small-degree rows together. Projecting the complete positive-multiplicity family onto sorted covering weights gives exactly three canonical conditions, whose conjunction with the previous continuous model has minimum objective three. Allowing zero multiplicities gives a stronger projection family with an exact finite reduction to five cost classes; its optimum is not determined here.

The distinction between the adjacency disjunction and its joint covering projection matters. The former rejects the preceding \(7/2\) true-product control but admits the entire old \(111/41\) formal control, even when every multiplicity vector in the budget is supplied. The three weight projections reject both old weight assignments. Zero multiplicities give additional constraints beyond those three, as a concrete example below demonstrates.

These are analytical consequences and controls. No code, model, solver, arithmetic program, subset enumeration or graph scan is selected or executed. The full mother-conjecture task in [ENTRY.md](../ENTRY.md) remains unresolved.

## Input and exact clone domain

The external input is only the degree-four case of CH already documented in [the degree-projection note](direction_degree_projection.md#published-input-and-projection): every finite loopless simple digraph with minimum outdegree at least four contains a directed cycle of length at most the ceiling of its order divided by four. The published theorem and its source-inspection limitation are retained as stated there; this note does not claim a new proof of that published result.

The clone construction itself is existing work in the [weighted blow-up note](weighted.md#exact-construction), the [joint graph formulation](direction_joint.md#exact-joint-formulation), and the [weighted exact search](sat_weighted.md#exact-scope). Its use here is a necessary-condition consequence of a confirmed small-degree theorem, rather than a new graph family or a new weighted-to-unweighted equivalence.

The domain statement can be given for any degree \(r\) at which ordinary CH is available. Let \(D\) be a finite loopless simple binary digraph of girth at least \(g\), and fix

\[
a\in\mathbb Z_{\ge0}^{V(D)}\setminus\{0\},
\qquad N=\sum_va_v\le(g-1)r,
\qquad S=\{v:a_v>0\}.
\]

Then

\[
\boxed{\quad\exists u\in S:\quad
\sum_v A_{uv}a_v\le r-1.\quad}
\tag{1}
\]

Only the confirmed \(r=4\) case is applied below. To prove (1), suppose instead that every owner in \(S\) has integer outgoing multiplicity sum at least \(r\). Replace each \(v\in S\) by \(a_v\) independent copies, and replace each arc of \(D[S]\) by the full directed bipartite set between its endpoint classes. Zero-multiplicity labels have no copies and no owner row in this expanded graph. Every copy of \(u\in S\) has exactly \(\sum_vA_{uv}a_v\) distinct outneighbors. The resulting graph is simple and loopless, with order \(N\) and minimum outdegree at least \(r\). These properties already force \(N\ge r+1\), so the degree theorem's parameter range is satisfied; no separate assumption is needed when the initial budget is smaller.

A directed cycle of expanded vertices projects to a nonempty closed walk in \(D[S]\). That walk contains a directed cycle no longer than itself, so the expansion has girth at least \(g\). The degree-\(r\) theorem instead gives a cycle of length at most \(\lceil N/r\rceil\le g-1\), a contradiction. The deficient original owner lies in \(S\), and integrality turns failure of a lower bound \(r\) into the upper bound \(r-1\).

The positive-support owner restriction is stronger than a disjunction over all original labels and avoids letting an unrelated zero-multiplicity source witness the condition. It concerns the support of the test vector \(a\), not the support of a covering vector \(x\). The zero vector is excluded because it has no positive owner; it would supply only a trivial zero-load statement if owners from the full nonempty label set were allowed.

## A graph-valid disjunction with free covering weights

For thirteen labels and girth at least five, (1) becomes

\[
\boxed{\quad
\bigvee_{u\in\operatorname{supp}(a)}
\left[\sum_{v\ne u}a_v A_{uv}\le3\right],
\qquad 0<\sum_va_v\le16.
\quad}
\tag{2}
\]

Each fixed \(a\) supplies a valid consequence of the graph condition, independent of any selected real covering weights. Adding such consequences preserves every binary graph in the stated domain and every feasible full cover on it. No future covering denominator is fixed to four, and no future covering vector is required to be proportional to \(a\). If the test vector is chosen from a particular returned assignment, its resulting fixed inequality still applies to every subsequent eligible graph.

The quantifier over test vectors is universal: every vector in the stated domain gives a valid cut. Making \(a\) a freely chosen existential variable would not impose this family; a trivial test vector could make the disjunction uninformative. Likewise, (2) is a disjunction, not the conjunction that every row must have a small multiplicity sum. It can be represented by exact Boolean weighted row predicates and an OR. No claim about a particular relaxed selector encoding is made here.

This row-deficit consequence differs from the [existing dual-certificate separator](direction_cover_dual.md#dual-cut-theorem). The latter requires an incoming column to overload a previously supplied excessive dual vector. Here a published degree theorem forbids all positive-multiplicity owners from simultaneously covering a small integer budget. Both retain globally free adjacency. The new notation does not turn a fixed denominator search into a complete unrestricted weight search.

## Two old controls separate the effects

For \(a=(2,1,\ldots,1)\), the total is fourteen. In the preceding [true-product optimality control](direction_cover_optimality.md#a-control-with-exact-products-and-a-discrete-small-row), \(x=a/4\) and \(Ex=\mathbf1\). Hence every row has \(Ea=4\), and (2) rejects that fractional assignment. Its existing complete binary row of unweighted degree three points to the heavy vertex and two light vertices, so its multiplicity load is also four. The old unweighted small-row condition cannot supply the required new deficient row.

This is a test of the displayed disjunction on a fractional assignment, not an application of the degree theorem to a fractional matrix. The predicate is valid on binary graphs; retaining its exact disjunction removes this particular old point. Membership in a separately convexified version is not asserted or denied here.

By contrast, the formal \(111/41\) control has \(E_{uv}=1/12\) at every off-diagonal position. For any nonzero nonnegative integer \(a\) of total \(N\le16\), every \(u\in\operatorname{supp}(a)\) has

\[
\sum_vE_{uv}a_v=\frac{N-a_u}{12}\le\frac{15}{12}<3.
\]

Thus it satisfies every raw disjunction (2), including those with zero multiplicities. For \((2,1,\ldots,1)\) its loads are one at owner zero and \(13/12\) elsewhere. The entire family of raw adjacency disjunctions therefore leaves this old \(Q\) optimum in place. Their joint weight projections below use the binary meaning of a complete covering row, which the formal McCormick control does not have.

## A condition linking all small-degree rows

Fix any head \(h\), and take the maximal positive vector with \(a_h=4\) and every other multiplicity one. Its total is sixteen. In a binary graph, its load at owner \(u\) is

\[
\sum_vA_{uv}a_v=d^+(u)+3A_{uh},
\]

where \(A_{hh}=0\). A load at most three is equivalent to \(d^+(u)\le3\) and \(A_{uh}=0\): if \(A_{uh}=1\), the degree is at least one and the load is at least four. Thus all thirteen single-heavy cuts give

\[
\boxed{\quad
\forall h\in V\quad\exists u\in V:\quad
d^+(u)\le3\ \text{ and }\ A_{uh}=0.
\quad}
\tag{3}
\]

Let \(L=\{u:d^+(u)\le3\}\). Equation (3) says exactly that \(L\) is nonempty and its outgoing neighborhoods have empty common intersection. If the graph is sinkless, it follows that \(|L|\ge2\): a sole such row would have an outneighbor \(h\), contrary to (3). If there are exactly two such rows, their outgoing neighborhoods are disjoint. For more than two rows, only emptiness of their total intersection is claimed; pairwise disjointness does not follow from this argument.

No identity of the small-degree owners or their heads is prescribed. The condition links all such rows and is stronger than merely requiring one small row. The use of binary adjacency in this degree reformulation is essential.

## Covering projection as a finite knapsack maximum

For any fixed multiplicity vector define

\[
K_a(x)=\max\left\{\sum_{v\in T}x_v:\quad
T\subseteq V,\ \sum_{v\in T}a_v\le3\right\}.
\]

If \(x\ge0\) covers every outgoing row of a binary graph satisfying (2), the deficient owner's actual outgoing neighborhood has multiplicity cost at most three and covering mass at least one. Consequently

\[
\boxed{\quad K_a(x)\ge1.\quad}
\tag{4}
\]

The definition of \(K_a\) drops both the identity of that owner and the requirement that a head set avoid its owner. It is a necessary projection. No claim makes (4) sufficient for a graph, for a tight subset sum at a fixed weight vector, or for compatible choices across all rows. All original outgoing demands remain present in its derivation, including demands whose covering coordinate is zero.

Zero multiplicities, when used, have zero cost in this maximum. Their covering coordinates need not be zero and must not be discarded from \(K_a(x)\). The equivalence in the next section concerns positive multiplicities; the later cost-class reduction covers all nonnegative vectors. The all-zero vector has no owner disjunction (2), but its knapsack function is well-defined: \(K_0(x)=\sum_vx_v\). Its inequality is trivial for a nonempty graph admitting a full outgoing cover and is redundant in the complete projection families considered below.

## Complete positive-budget projection

For sorted nonnegative weights \(x_0\ge\cdots\ge x_{12}\), the conditions (4) for every positive integer vector \(a\) of total at most sixteen are exactly equivalent to the following three conditions:

\[
\boxed{\quad C_1:\quad x_1+x_2+x_3\ge1,\quad}
\]

\[
\boxed{\quad C_2:\quad
\max\{x_0,\ x_1+x_2,\ x_2+x_3+x_4\}\ge1,\quad}
\]

\[
\boxed{\quad C_3:\quad
\max\{x_0+x_3,\ x_3+x_4+x_5\}\ge1.\quad}
\tag{5}
\]

The corresponding canonical vectors are \((4,1^{12})\), \((3,2,1^{11})\), and \((2,2,2,1^{10})\), in label order. For the first, a cost-at-most-three head set cannot use label zero and uses at most three other labels. For the second, its best possibilities are the cost-three label alone, the cost-two label with the best cost-one label, or three cost-one labels. For the third, it uses at most one cost-two label together with a cost-one label, or three cost-one labels. Nonnegativity makes shorter options weakly dominated by these choices. These observations give exactly the three displayed maxima.

To prove completeness, first write \(a=\mathbf1+b\). Then \(b\) is a nonnegative integer vector of total at most three. Increase coordinates, if necessary, until its total is three. Increasing costs can only shrink the family of cost-at-most-three subsets, so the resulting \(K\) is no larger. At total three the only integer partitions of the extra mass are \((3)\), \((2,1)\), and \((1,1,1)\). Thus only permutations of the three displayed full-budget cost patterns need be considered.

Their strongest placements are the canonical ones, with larger costs on larger covering weights. Here is the precise exchange argument. Suppose \(x_i\ge x_j\) but \(a_i<a_j\), and swap those two costs to obtain \(a'\). Consider any \(a'\)-feasible subset. If it contains both labels or neither, its old cost is unchanged. If it contains only \(i\), its old cost is smaller. If it contains only \(j\), replace \(j\) by \(i\): the old cost of the replacement equals its new cost, and its covering mass does not decrease. Every new feasible mass is therefore at most \(K_a(x)\), proving \(K_{a'}(x)\le K_a(x)\). Repeated exchanges place the costs in nonincreasing order alongside \(x\).

It follows that the canonical maximum is no greater than the maximum for any permutation of that pattern. If all three canonical conditions hold, every positive-budget condition holds after budget extension and these exchanges. Conversely, the three canonical vectors themselves belong to the quantified family, so the full family implies (5). This proves the equivalence.

The completeness assertion is only for this system of positive-cost knapsack projections. It is not completeness for zero-containing vectors, for the differently labeled raw adjacency disjunctions, or for the original graph problem. In particular, the sorting exchange compares \(K_a(x)\); it does not license deleting all but three labeled adjacency cuts.

## Effect on the old covering assignments

For the old formal weight vector \((1/3,1/3,1/3,7/41,\ldots,7/41)\), the three left sides in (5) are respectively

\[
\frac{103}{123},\qquad\frac{83}{123},\qquad\frac{21}{41},
\]

all strictly below one. For the old true-product vector \((1/2,1/4,\ldots,1/4)\), all three left sides are \(3/4\). Thus the projections reject both entire weight profiles, independently of how a fractional adjacency is assigned. This does not contradict the formal control's satisfaction of every raw deficit disjunction: projecting used the exact binary head set and its true covered mass, not merely the relaxed product envelopes.

The known uniform-third \(13/3\) calibration satisfies all three conditions, with each displayed maximum or sum equal to one. More generally, validity of the clone argument preserves every represented binary target, not only that calibration. Future covering weights remain arbitrary real coordinates with rational certificates available at a fixed graph; (5) imposes no fixed denominator on them.

## Exact scalar consequence over the old continuous model

Retain precisely the previous continuous model \(Q\) from [degree_projection](direction_degree_projection.md#exact-strengthened-relaxation), including all adjacency and weighted cycle rows, and add (5). The last two conditions are exact disjunctions. This is a continuous-variable disjunctive system, not an assertion about the LP relaxation of an unspecified selector encoding. Its minimum objective is

\[
\boxed{\quad\min W=3.\quad}
\tag{6}
\]

For the lower bound, if \(x_3+x_4+x_5\ge1\), sorting gives \(x_0+\cdots+x_5\ge2\). The last three coordinates are the smallest three among the remaining seven, so the old lifted row gives

\[
9\le2W+7(x_{10}+x_{11}+x_{12})
\le5W-3(x_0+\cdots+x_5)\le5W-6.
\]

Hence \(W\ge3\). Otherwise \(C_3\) requires \(x_0+x_3\ge1\). If the first branch of \(C_2\) holds, \(x_0\ge1\), then \(C_1\) makes the first four weights sum to at least two. If the second branch holds, \(x_1+x_2\ge1\), it combines with \(x_0+x_3\ge1\) to give the same conclusion. In either case the last three are the smallest three of the remaining nine, so

\[
9\le\frac{13W-7(x_0+x_1+x_2+x_3)}3,
\qquad W\ge\frac{41}{13}>3.
\]

In the final branch of \(C_2\), \(x_2+x_3+x_4\ge1\). Together with \(x_0+x_3\ge1\) and \(x_1\ge x_3\), this makes the first five weights sum to at least two. The analogous tail estimate gives

\[
9\le\frac{37W-21(x_0+\cdots+x_4)}8,
\qquad W\ge\frac{114}{37}>3.
\]

These cases cover all branches of (5).

For attainment, set the complete rational assignment

\[
x_0=\cdots=x_5=\frac13,
\qquad x_6=\cdots=x_{12}=\frac17,
\qquad E_{uv}=\frac1{3-x_u},\quad z_{uv}=E_{uv}x_v\quad(u\ne v).
\]

Its objective is three and every product row equals one, since \(\sum_{v\ne u}x_v=3-x_u\). All variables are in their bounds, actual products satisfy McCormick, and sorting holds. The first three weights sum to one, the old lifted row is an equality, the acyclic-four tail is \(5/3\), and the cover ceiling holds. Conditions \(C_1,C_2,C_3\) each have an attaining expression equal to one. Every adjacency is at most \(3/8\), so a length-\(k\) adjacency sum is at most \(3k/8\le k-1\). For a weighted cycle,

\[
\sum_{(u,v)\in C}z_{uv}
\le\frac38\sum_{v\in V(C)}x_v
\le\sum_{v\in V(C)}x_v-\min_{v\in V(C)}x_v,
\]

because the minimum is at most half the total for every \(k\ge2\). This checks all short-cycle rows and proves attainment in the specified system. Its ideal convex hull has the same minimum linear objective; a weaker numerical encoding is not covered by this statement.

For clarity about the role of this scalar control, it can even be given exact matching positive certificates: put \(y_u=(3-x_u)/12\), so \(E_{uv}y_u=1/12\), every dual column has load one, and \(\sum_uy_u=3\). Its fractional matrix is \(\operatorname{diag}((3-x_u)^{-1})(J-I)\), which is nonsingular, since both factors are nonsingular. The same positive-certificate argument already used in the [optimality note](direction_cover_optimality.md#nonsingularity-and-unique-positive-optima) gives uniqueness. This is only an attaining fractional control for (6), not a discovered graph or a new main construction. It has positive reciprocal entries and no short-cycle-free support claim.

This control does not satisfy even the simplest raw deficit disjunction, for \(a=\mathbf1\). Its adjacency row sums are \(12(3/8)=9/2\) on the first six owners and \(12(7/20)=21/5\) on the remaining seven, all greater than three. It has no complete binary owner row. Thus (6) concerns \(Q\) plus the three weight projections, with the optional exact optimality certificates just displayed; it does not concern a system also retaining the raw disjunctions (2). Conversely, the old formal control satisfies all raw disjunctions but fails these projections. These two examples show why the two forms of necessary condition cannot replace one another in a continuous model.

## Zero multiplicities give a strictly additional test

The positive-family completeness result deliberately leaves out test vectors with zeros. The preceding attaining weight vector demonstrates why that restriction matters. Choose

\[
a=(2,2,2,2,2,2,1,1,1,1,0,0,0),\qquad \sum_va_v=16.
\]

The three zero-cost labels contribute \(3/7\) freely to \(K_a(x)\). Among positive-cost labels, the best capacity-three choice is one cost-two weight \(1/3\) plus one cost-one weight \(1/7\), or three cost-one weights. Thus

\[
K_a(x)=\frac37+\max\left\{\frac13+\frac17,\frac37\right\}
=\frac{19}{21}<1.
\]

The resulting graph-valid projection excludes this weight profile although all positive-budget projections hold. This is a strict strengthening of the weight-only family; exclusion of its supplied adjacency by a raw disjunction was already established with \(a=\mathbf1\). The example motivates the complete nonnegative projection family below, whose optimum is left open.

## Complete nonnegative-budget projection

Fix any sorted vector \(x\in\mathbb R_{\ge0}^{13}\). The following two statements are equivalent:

* \(K_a(x)\ge1\) for every \(a\in\mathbb Z_{\ge0}^{13}\) with \(\sum_i a_i\le16\).
* \(K_a(x)\ge1\) for every nonincreasing cost vector \(a\in\{0,1,2,3,4\}^{13}\) with \(\sum_i a_i=16\).

The first statement includes \(a=0\) only as a well-defined knapsack condition, not as a raw owner disjunction. Omitting it gives the same projection system: any one nonzero budget vector has \(K_a(x)\le K_0(x)\), so its inequality implies the omitted condition.

To prove the forward implication, every vector in the second family belongs to the first. For the reverse implication, start with an arbitrary vector in the first family. First replace every cost greater than four by four. A head set of cost at most three can use no label of cost at least four, before or after this replacement, so the function \(K_a\) is unchanged for every nonnegative \(x\). Next increase some coordinates within \(\{0,1,2,3,4\}\) until their sum is sixteen. The total coordinate capacity is \(13\cdot4=52\), so this is always possible. Raising costs shrinks the feasible head sets and cannot increase \(K_a(x)\). Finally apply the exchange proof above to put the costs in nonincreasing order alongside the already sorted weights. That operation also cannot increase \(K_a(x)\). The resulting canonical vector belongs to the second family and has knapsack maximum no greater than the initial vector. Its assumed inequality therefore implies the initial one.

The family can equivalently be indexed by nonnegative integer counts \(n_0,n_1,n_2,n_3,n_4\) satisfying

\[
\boxed{\quad
\sum_{j=0}^4 n_j=13,
\qquad \sum_{j=0}^4 jn_j=16.
\quad}
\tag{7}
\]

For each such tuple, assign consecutive cost blocks \(4^{n_4},3^{n_3},2^{n_2},1^{n_1},0^{n_0}\) in label order. Let \(I_j\) be its block of cost \(j\), let \(Z=\sum_{i\in I_0}x_i\), and, for each nonempty block \(I_j\), let \(m_j\) be its largest weight. Let \(s_1\) be the sum of the largest \(\min(3,n_1)\) weights in \(I_1\), with \(s_1=0\) when that block is empty. Then its exact knapsack maximum is

\[
\boxed{\quad K_a(x)=Z+\max\mathcal M,\quad}
\tag{8}
\]

where the finite set of candidates is defined as follows:

* Always include \(0\) and \(s_1\).
* If \(n_3>0\), include \(m_3\).
* If \(n_2>0\) and \(n_1>0\), include \(m_2+m_1\).
* If \(n_2>0\) and \(n_1=0\), include \(m_2\).

To see (8), nonnegativity permits every zero-cost label to be included without reducing the objective, giving the common term \(Z\). A feasible positive-cost choice can contain one cost-three label, one cost-two label together with at most one cost-one label, at most three cost-one labels, or nothing. These are all possibilities under capacity three. The displayed candidates choose the largest available weights in each possibility, including the cost-two singleton when no cost-one label exists. A cost-four label can never enter a feasible head set.

Equations (7)–(8) give the complete finite family of nonnegative-budget knapsack projections without listing its count tuples or evaluating its common feasible region. The zero-containing example above belongs to it with \((n_0,n_1,n_2,n_3,n_4)=(3,4,6,0,0)\). No minimum objective for \(Q\) plus this complete family is claimed.

This completeness concerns the functions \(K_a\) and their inequalities only. It is not a reduction of all labeled adjacency disjunctions to these cost patterns, a description of any owner-aware adjacency hull, or a graph-feasibility characterization. In particular, increasing a zero cost to a positive cost is justified here by monotonicity of the head-set maximum. For the original disjunction it changes the set of eligible owners, so the same monotonicity argument cannot replace the positive-support owner quantifier in (1)–(2).

## Interpretation

The useful increment is a verified way to turn the established integer expansion obstruction into conditions that couple the same covering vector to possible binary outgoing rows. The full positive-budget family reduces to three explicitly checkable projections, maximal single-heavy vectors give a structural constraint across all low-degree rows, and the complete nonnegative-budget projection family reduces to the finite cost-class conditions (7)–(8). The scalar bound three applies to the positive projection system, and the zero-multiplicity example proves that the full nonnegative projection family is strictly stronger.

The expanded-degree theorem, support treatment, rational expansion route and fixed-weight encodings are credited to their existing sources and notes. No novelty claim accompanies the three projections or the structural inference. No result here rules out the thirteen-vertex covering threshold four, arbitrary base orders, other girths or the mother-conjecture objective. The finite nonnegative projection family now has an explicit analytical form for further assessment, while complete graph discovery still requires binary adjacency and independent acceptance. This analytical batch selects no new computational window.
