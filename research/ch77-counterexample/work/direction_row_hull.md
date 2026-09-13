# Complete row choices and the remaining consistency gap

Convexifying the complete outgoing-neighbor choice of the largest-weight vertex raises the exact relaxation value of the thirteen-vertex joint model from \(117/47\) to \(63/25\). A complete rational assignment attains the latter bound. However, even the intersection of the separate ideal hulls for all thirteen rows admits a common fractional-adjacency point of covering objective \(13/4<4\). Both statements are proved below by explicit finite constructions and inequalities; neither supplies an integer feasible graph.

This analysis follows the [frozen cover-lift pilot](direction_cover_lift_result.md), which returned no incumbent and whose exact relaxation value remained \(117/47\). Its purpose is to distinguish complete discrete row choices from the already understood separate external-loss disjunctions, and to identify the remaining need for compatible choices across rows. No code, model generation, solver, scan, rounding or new pilot is selected or executed for this note. The complete mother-conjecture objective in [ENTRY.md](../ENTRY.md) remains open.

## Base polytope

Let \(V=\{0,\ldots,12\}\). Define \(P\) to be exactly the continuous relaxation of the [cover-lift formulation](direction_cover_lift.md). Its variables are \(E_{uv},z_{uv}\in[0,1]\) for every distinct ordered pair, and \(x_v\in[0,1]\). Write \(W=\sum_vx_v\). Every off-diagonal adjacency position remains represented. The constraints are

\[
z_{uv}\le E_{uv},\qquad z_{uv}\le x_v,\qquad
z_{uv}\ge E_{uv}+x_v-1,
\]

\[
\sum_{v\ne u}z_{uv}=1\quad(u\in V),\qquad
x_0\ge x_1\ge\cdots\ge x_{12},\qquad W\le\frac{22}{5},
\]

\[
2W+7(x_{10}+x_{11}+x_{12})\ge9,
\qquad x_4+x_5+\cdots+x_{12}\ge1,
\]

and, for every simple directed cycle \(C\) of length two, three or four,

\[
\sum_{(u,v)\in C}E_{uv}\le |C|-1,
\qquad
\sum_{(u,v)\in C}z_{uv}
\le\sum_{v\in V(C)\setminus\{\max V(C)\}}x_v.
\]

The first lifted weight inequality uses the [checked small-order theorem](direction_sms_proof_result.md): nonempty sinkless graphs of order at most ten and girth at least five have covering optimum at least \(9/2\). The second uses an induced sink on any four-set, and sorting makes the largest four weights the strongest case. The weighted cycle inequality follows from a missing cycle arc and the minimum weight on its cycle. Their proofs and the exact value \(\min_P W=117/47\) are credited to the cover-lift note.

When an entire adjacency row is binary, its McCormick constraints force \(z_{uv}=E_{uv}x_v\) throughout that row. Fractional adjacency is permitted in \(P\), so this equality is not imposed in general. Tight rows preserve bounded-order attainable covering thresholds through the [joint tight-row normalization](direction_joint_tight.md). That normalization uses optimal-support reduction and source padding; it is not an assertion that an arbitrary fixed graph has a tight cover. Sorting relabels graph and weights together and introduces no graph template, degree condition or denominator bound.

## Complete row hull

For an owner \(u\) and a nonempty subset \(S\subseteq V\setminus\{u\}\), define

\[
B_{u,S}=P\cap\{E_{uv}=\mathbf1_{v\in S}\text{ for every }v\ne u\}.
\]

Each branch retains every constraint of \(P\), including global sorting and weight inequalities. It fixes only the selected owner's complete adjacency row. The row demand and McCormick inequalities then give \(x(S)=1\). All other rows remain continuous. There are \(2^{12}-1\) possible nonempty subsets, with no cardinality restriction. Empty branches cause no problem, and an empty neighbor set cannot satisfy the row demand.

Define

\[
H_u=\operatorname{conv}\!\left(\bigcup_{\varnothing\ne S\subseteq V\setminus\{u\}}B_{u,S}\right),
\qquad
H_{\mathrm{sep}}=\bigcap_{u\in V}H_u.
\]

These are ideal hulls of specified continuous branch polytopes, not a particular big-\(M\) encoding. Every fully binary feasible point of \(P\) belongs to every \(H_u\). Thus these hulls preserve all represented graphs, including the known \(13/3\) calibration. They do not establish that a fractional point has a compatible complete graph behind it.

## Exact bound for the largest-weight owner

The complete row hull for owner zero has exact optimum

\[
\boxed{\quad\min_{H_0}W=\frac{63}{25}.\quad}
\]

First consider any point of a branch \(B_{0,S}\), and put \(k=|S|\). Since the chosen row is binary, \(\sum_{v\in S}x_v=1\).

If \(k\le5\), the five largest weights available to row zero have sum

\[
h=x_1+\cdots+x_5\ge1.
\]

Sorting gives \(x_0\ge h/5\). The last three coordinates are the smallest three among \(x_6,\ldots,x_{12}\), so

\[
x_{10}+x_{11}+x_{12}\le\frac37(W-x_0-h).
\]

It follows that

\[
9\le2W+7(x_{10}+x_{11}+x_{12})
\le5W-3(x_0+h)
\le5W-\frac{18}{5}.
\]

Thus \(W\ge63/25\).

If \(k\ge6\), the sum of the six smallest eligible weights is no greater than the selected row sum. Hence

\[
x_7+\cdots+x_{12}\le1,
\qquad x_{10}+x_{11}+x_{12}\le\frac12.
\]

The lifted inequality gives \(W\ge11/4>63/25\). These two cases cover every nonempty neighbor set. Their linear objective bound also holds on the convex hull.

This argument concerns the owner whose weight is largest after sorting. No unweighted degree is prescribed in the target: the cases \(k\le5\) and \(k\ge6\) exhaust its possible degree, and are used only to prove a bound.

## Complete attaining assignment

Put

\[
x_0=\cdots=x_5=\frac15,
\qquad x_6=\cdots=x_{12}=b:=\frac{33}{175}.
\]

Assign every off-diagonal adjacency and product as follows; no unlisted position remains free in this control.

| Owner and head | \(E_{uv}\) | \(z_{uv}\) |
| --- | ---: | ---: |
| Owner \(0\), head in \(\{1,\ldots,5\}\) | \(1\) | \(1/5\) |
| Owner \(0\), head in \(\{6,\ldots,12\}\) | \(0\) | \(0\) |
| Owner in \(\{1,\ldots,5\}\), head \(0\) | \(0\) | \(0\) |
| Owner in \(\{1,\ldots,5\}\), any other distinct head | \(1/11\) | \(1/11\) |
| Owner in \(\{6,\ldots,12\}\), any distinct head | \(1/12\) | \(1/12\) |

The selected row is binary and belongs to the branch \(S=\{1,\ldots,5\}\). Every product row sums to one: its number of positive entries is respectively five, eleven or twelve. McCormick is exact on the binary row. On any remaining positive entry, \(E=z\le b\le x_v\), and its lower inequality reduces to \(x_v\le1\). Zero entries also satisfy their bounds.

The weights are sorted, and direct arithmetic gives

\[
W=\frac{63}{25},\qquad
2W+7(x_{10}+x_{11}+x_{12})=9,
\qquad x_4+\cdots+x_{12}=\frac{43}{25}\ge1.
\]

The objective satisfies the ceiling \(22/5\). The following classification verifies every adjacency and weighted cycle inequality without an enumeration.

* A cycle avoiding zero has every \(E=z\le1/11\). Its ordinary inequality follows from \(k/11\le k-1\). Its weighted right side is at least \((k-1)b\), and \(b>2/11\) implies \(k/11\le(k-1)b\) for \(k=2,3,4\).
* A cycle whose outgoing arc from zero has value zero has at most \(k-1\) remaining arcs, all at most \(1/11\). This satisfies both cycle inequalities because each weight is at least \(b>1/11\).
* A digon using a selected outgoing arc from zero has reverse adjacency and product zero. Its adjacency sum is one and its product sum is \(1/5\), equal to the larger endpoint weight.
* A cycle of length \(k=3,4\) using a selected outgoing arc from zero has adjacency sum at most \(1+(k-1)/11\le k-1\). Its product sum is at most \(1/5+(k-1)/11\), while its weighted right side is at least \(1/5+(k-2)b\). The needed inequalities are \(2/11\le b\) and \(3/11\le2b\), both true.

The assignment therefore belongs to \(B_{0,\{1,\ldots,5\}}\). A linear objective has the same infimum on a union and its convex hull, so the branchwise lower bound and this attaining point prove the exact value \(63/25\). Its improvement over the old relaxation is

\[
\frac{63}{25}-\frac{117}{47}=\frac{36}{1175}>0.
\]

The adjacency outside row zero is fractional. The assignment is not a graph, and its product variables are not generally actual adjacency-weight products outside the selected row. The proof establishes a larger optimal value than the separate external-loss hulls studied in the cover-lift note. It makes no containment claim between those two strengthened regions, and does not assert that this attaining assignment survives their combination.

## A common point for all separate row hulls

Taking all thirteen complete row hulls separately still admits the point

\[
\boxed{\quad x_v=\frac14,\qquad
E_{uv}=\frac13,\qquad z_{uv}=\frac1{12}\quad(u\ne v),
\qquad W=\frac{13}{4}<4.\quad}
\]

To prove membership in \(H_u\), fix an arbitrary owner \(u\). Average with equal probability over every four-element set \(S\subseteq V\setminus\{u\}\). The restriction to four-element sets occurs only in this explicit witness; the definition of \(H_u\) still includes all nonempty sets. In each branch set every weight to \(1/4\), set every product to \(z_{ij}=E_{ij}/4\), and assign adjacency by

| Owner and head | Branch adjacency |
| --- | ---: |
| \(u\) to a head in \(S\) | \(1\) |
| \(u\) to a head outside \(S\cup\{u\}\) | \(0\) |
| \(i\in S\) to \(u\) | \(0\) |
| \(i\in S\) to any other distinct head | \(4/11\) |
| \(i\notin S\cup\{u\}\) to \(u\) | \(1/2\) |
| \(i\notin S\cup\{u\}\) to any other distinct head | \(7/22\) |

Each adjacency row sums to four. For the three kinds of owner these sums are \(4\), \(11(4/11)=4\), and \(1/2+11(7/22)=4\). Every product row consequently sums to one. The assignment satisfies McCormick because \(0\le E\le1\), \(x=1/4\), and \(z=E/4\); the lower inequality is equivalent to \(E\le1\).

The selected row is binary. Every adjacency cycle avoiding \(u\) has all its arcs at most \(4/11\), so its sum is at most \(4k/11\le k-1\) for \(k=2,3,4\). For cycles containing \(u\), a zero outgoing arc leaves at most one incoming arc of size \(1/2\) and all other arcs at most \(4/11\), which also satisfies the required bound. A nonzero outgoing arc goes from \(u\) to a member of \(S\). Its reverse is zero, giving the digon inequality. The longer-cycle bounds are

\[
1+\frac4{11}+\frac12=\frac{41}{22}<2,
\qquad
1+\frac8{11}+\frac12=\frac{49}{22}<3.
\]

All weights are \(1/4\), so every weighted cycle inequality is exactly one quarter of its adjacency inequality. Sorting holds with ties. The lifted left side is \(47/4\ge9\), the acyclic-four tail is \(9/4\ge1\), and the objective is \(13/4\le22/5\). Thus every supplied branch belongs to \(B_{u,S}\), with all constraints of \(P\) retained.

It remains to check the average, not merely the branch feasibility. Every eligible vertex belongs to a uniformly chosen four-set with probability \(1/3\). Thus the selected row averages to \(E_{uj}=1/3\). For any other owner \(i\), its arc into \(u\) averages to

\[
\frac13\,0+\frac23\,\frac12=\frac13,
\]

while an arc to any other distinct head averages to

\[
\frac13\,\frac4{11}+\frac23\,\frac7{22}=\frac13.
\]

All weights remain \(1/4\), and every product averages to \(1/12\). This gives exactly the same aggregate point for every choice of \(u\), proving membership in \(H_{\mathrm{sep}}\). It is an upper witness \(\min_{H_{\mathrm{sep}}}W\le13/4\), not a proof that this latter minimum is exactly \(13/4\).

In this construction, both the common point and every supplied branch happen to satisfy \(z_{ij}=E_{ij}x_j\) even where adjacency is fractional. Thus restoring these product equalities alone, while keeping adjacency continuous, would not remove this particular obstruction.

## Joint consistency and research scope

The fully joint hull would instead be

\[
H_{\mathrm{joint}}=
\operatorname{conv}\!\left(
P\cap\bigcap_{u\in V}
\bigcup_{\varnothing\ne S\subseteq V\setminus\{u\}}
\{E_{uv}=\mathbf1_{v\in S}\text{ for every }v\ne u\}
\right).
\]

The set inside this convex hull has every adjacency row binary. The elementary inclusion \(H_{\mathrm{joint}}\subseteq H_{\mathrm{sep}}\) follows because a jointly feasible point belongs to every row union. No equality or strictness conclusion is proved here, and membership of the \(13/4\) common point in the joint hull remains unproved. In particular, a convex decomposition valid for each row separately does not supply a single distribution on compatible complete graphs. The exhibited common point itself has fractional adjacency and is not a graph.

The [kernel extraction note](direction_kernel_rounding.md) already gives complete row-subset distributions in the fixed-cap hypersimplex and shows how independent row rounding yields a full graph with exact row degrees. Its short-cycle guarantee needs a separate return bound; valid row marginals alone do not give the desired girth. The present hull uses different branch conditions: each complete row choice retains the entire sorted graph-and-cover relaxation. It strengthens one relaxation bound, then demonstrates a remaining gap even when every row receives its own ideal convexification. It is not a new rounding theorem or a new graph source, and no novelty claim is made.

The exact \(63/25\) bound provides a measurable distinction from separate external-loss convexification, but the common \(13/4\) point prevents interpreting independent complete-row hulls of this specified \(P\) as a solution to the root gap at four. Neither value is claimed to be the best bound available from other valid inequalities. Additional necessary conditions can exclude a control that survives the particular hulls studied here. The remaining question includes both stronger projected inequalities and compatible choices across different owners and their short cycles, judged by a concrete complete-graph consequence or a stronger verified obstruction. This analytical batch selects no further solver allocation on the strength of the small scalar improvement alone. All bounded-order results retain their stated scope; no claim excludes the mother-conjecture counterexample objective.
