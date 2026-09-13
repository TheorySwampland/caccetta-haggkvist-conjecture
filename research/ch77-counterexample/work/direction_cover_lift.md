# Lifting a small-order cover theorem into joint graph optimization

The checked bound for graphs of order at most ten gives valid inequalities for a globally free thirteen-vertex adjacency and continuous-cover model. Together with weight sorting and weighted short-cycle inequalities, the resulting continuous relaxation has exact optimum \(117/47\), compared with \(13/12\) for the old bare formulation at this order. This is a proved improvement of a relaxation, with a substantial gap remaining to the counterexample threshold four and the known calibration \(13/3\). It is not a new graph, a new covering benchmark or an exclusion at order thirteen.

The input theorem is the [independently checked small-order result](direction_sms_proof_result.md): every nonempty loopless sinkless digraph of order at most ten and girth at least five has outgoing covering optimum at least \(9/2\). The new inference below uses that theorem, including its graph-preservation argument and checked finite proof. It does not infer a theorem from the repeated appearance of particular supports in the [previous thirteen-vertex window](direction_sms_thirteen_result.md).

## General lifting lemma

Fix integers \(n>s\ge1\), a girth condition inherited by induced subgraphs, and a real \(t\ge1\). Assume every nonempty sinkless graph of order at most \(s\) satisfying that girth condition has outgoing covering optimum at least \(t\). Let \(D\) have \(n\) vertices and satisfy the same condition, and let \(x\ge0\) be any full outgoing cover. Write

\[
W=\sum_{v\in V(D)}x_v,\qquad b_S=\sum_{v\notin S}x_v.
\]

Then every nonempty \(S\subseteq V(D)\) of size at most \(s\) satisfies

\[
\boxed{\quad W+(t-1)b_S\ge t.\quad}
\]

If \(b_S<1\), every row indexed by \(S\) retains outgoing weight at least \(1-b_S>0\) within \(S\). Consequently the induced graph is sinkless and \(x|_S/(1-b_S)\) is a feasible cover. Its mass is at least \(t\), giving \(W-b_S\ge t(1-b_S)\). If \(b_S\ge1\), the same displayed inequality follows from \(W\ge b_S\) and \(W+(t-1)b_S\ge tb_S\ge t\). This case split also handles induced graphs with an empty row; no covering theorem is incorrectly applied to them.

Average the inequality over all subsets of size \(s\). Every vertex lies outside a fraction \((n-s)/n\) of these subsets, so

\[
\boxed{\quad W\ge\frac{tn}{s+t(n-s)}.\quad}
\]

For the checked \((s,t)=(10,9/2)\) theorem, this gives \(9n/(9n-70)\) at every \(n>10\). In particular, the bounds at orders eleven, twelve and thirteen are \(99/29\), \(54/19\) and \(117/47\). These weak larger-order lower bounds do not exclude the cover-at-most-four gate at any of those orders.

## Sorted continuous formulation

Use thirteen labels \(0,\ldots,12\). Every off-diagonal adjacency variable \(E_{uv}\) remains binary and free. Continuous variables satisfy \(0\le x_v,z_{uv}\le1\) and the same exact binary-product inequalities as the [old joint formulation](direction_separation.md):

\[
z_{uv}\le E_{uv},\qquad z_{uv}\le x_v,\qquad z_{uv}\ge E_{uv}+x_v-1.
\]

Require \(\sum_{v\ne u}z_{uv}=1\) for every row. The [tight-row normalization](direction_joint_tight.md) proves preservation of every attainable covering threshold when all adjacencies and smaller supports are allowed. Its proof changes the graph through optimal-support reduction; it does not claim that every fixed graph admits tight rows. Zero weights remain allowed, all thirteen row demands remain present, and smaller supported graphs can be represented by added zero-weight sources copying a tight old row.

Relabel simultaneously so that

\[
x_0\ge x_1\ge\cdots\ge x_{12}.
\]

Any feasible graph and cover can be relabeled this way. Equal weights impose no further order on adjacency. No degree, balance, connectivity, graph template, positive-support-size or denominator restriction is introduced.

The strongest lifted weight inequality is the one whose ten-set contains the ten largest weights. Thus all the ten-set inequalities are represented by the single row

\[
\boxed{\quad 2W+7(x_{10}+x_{11}+x_{12})\ge9.\quad}
\]

The inequalities for smaller nonempty subsets follow because their outside mass is at least this three-coordinate tail. For a thirteen-vertex target with the explicit wider ceiling \(W\le22/5<9/2\), the tail is positive. This ceiling retains every cover-at-most-four counterexample at this order and the known \(13/3\) calibration. It forces any returned feasible cover below the previous \(9/2\) plateau, but does not itself imply improvement over \(13/3\).

There is a second elementary weight inequality. Every induced subgraph on four vertices is acyclic. A sink of that induced subgraph has its entire covered outgoing row outside those four vertices, so their outside weight is at least one. With sorted weights, all these inequalities are represented by

\[
\boxed{\quad x_4+x_5+\cdots+x_{12}\ge1.\quad}
\]

The same statement for sets of fewer than four vertices is weaker. The argument does not assume that the original graph is acyclic.

## Weighted short-cycle inequality

For every simple directed cycle \(C\) of length two, three or four, retain the usual adjacency inequality

\[
\sum_{(u,v)\in C}E_{uv}\le |C|-1.
\]

In addition impose

\[
\boxed{\quad
\sum_{(u,v)\in C}z_{uv}
\le \sum_{v\in V(C)\setminus\{\max V(C)\}}x_v.
\quad}
\]

At a binary adjacency assignment at least one cycle arc is missing. The product sum therefore omits the weight of at least one head, and that weight is at least the minimum weight on the cycle. Sorting identifies this minimum with \(x_{\max V(C)}\), making the inequality linear. Other missing arcs can only decrease its left side. The proof permits zero weights and ties. For a digon this specializes to \(z_{uv}+z_{vu}\le\max(x_u,x_v)\), where the larger weight is determined by the fixed label order.

These inequalities couple adjacency products and vertex weights. They supplement the graph constraints and do not require a common topological order on all vertices.

## Exact continuous relaxation value

Relax all adjacency variables to \([0,1]\) in the formulation above. Include every short-cycle adjacency inequality, every weighted short-cycle inequality, weight sorting, the lifted weight inequality, the acyclic-four-set inequality and \(W\le22/5\).

Sorting gives \(x_{10}+x_{11}+x_{12}\le3W/13\). Hence

\[
9\le2W+7(x_{10}+x_{11}+x_{12})\le\frac{47}{13}W,
\]

so the relaxation has lower bound \(117/47\). Equivalently, this follows by averaging the complete unsorted ten-set inequalities.

The bound is attained by the explicit rational assignment

\[
x_v=\frac9{47}\quad\text{for every vertex},\qquad
E_{uv}=z_{uv}=\frac1{12}\quad\text{for every }u\ne v.
\]

Every outgoing product row sums to one. The product upper bounds hold, and the lower bound reduces to \(x_v\le1\). Sorting holds with ties, and the lifted weight inequality is an equality. The acyclic-four-set left side is \(81/47>1\). For a cycle of length \(k\in\{2,3,4\}\), the adjacency row is \(k/12\le k-1\), while the weighted row is

\[
\frac{k}{12}\le\frac{9(k-1)}{47},
\]

which holds at all three lengths. Its objective \(117/47\) is below \(22/5\). Thus the asserted value is the exact optimum of this specified continuous relaxation, proved without a numerical optimizer.

The old bare formulation at order thirteen has exact relaxation optimum \(13/12\): summing its row bounds gives \(13\le12W\), and setting every \(E,x,z\) coordinate to \(1/12\) attains it. The new lifted row rejects this assignment because its left side is \(47/12<9\). The change therefore has a falsifiable relaxation improvement over the old pilot's formulation. The new optimum \(117/47\) still lies far below four. No claim is made that the remaining relaxation gap, branch-and-bound behavior or graph discovery problem has been resolved.

## Actual external-row loss and its limit

For a fixed ten-set \(S\), put \(\ell_u=\sum_{v\notin S}z_{uv}\) for \(u\in S\). At a true binary-product assignment, every retained row has inside load \(1-\ell_u\). Applying the checked theorem after scaling by \(1-\max_u\ell_u\), when this number is positive, gives

\[
x(S)+\frac92\max_{u\in S}\ell_u\ge\frac92.
\]

If the maximum is at least one, the inequality follows from nonnegativity. This is exactly the disjunction that at least one \(u\in S\) satisfies \(x(S)+(9/2)\ell_u\ge9/2\). Since \(\ell_u\le b_S\), it implies the lifted weight inequality. It asks an actual retained row to incur the required loss rather than substituting all outside weight for that loss. A free epigraph variable for the maximum does not impose this disjunction: with a positive coefficient in a lower-bound row, such a variable can simply be inflated.

Even separately taking the ideal convex hull of each such disjunction over the continuous base model does not improve the \(117/47\) root bound. The following explicit decomposition establishes this limitation; it is not a claim about the hull of true integer graphs or the joint hull of all the disjunctions imposed before convexification.

Fix \(S\), and let \(c=1/12\), \(a=9/47\), \(\lambda=1/10\), and \(A=a/10=9/470\). Make ten branches, one for each chosen \(u\in S\), with selector \(\lambda\), every copied weight equal to \(A\), and copied \(E=z\). Define

\[
t=\frac{1-3a}{90}=\frac2{423},\qquad
l=\frac{c-t}{9},\qquad d=\frac{c-A}{9}.
\]

The off-diagonal copied arcs in the branch selected by \(u\) are:

| Owner and head | Copied arc and product |
| --- | ---: |
| \(u\) to outside \(S\) | \(A\) |
| \(u\) to \(S\setminus\{u\}\) | \(t\) |
| Another owner in \(S\) to outside \(S\) | \(d\) |
| Another owner in \(S\) to a different head in \(S\) | \(l\) |
| An outside owner to \(u\) | \(0\) |
| An outside owner to \(S\setminus\{u\}\) | \(c/9\) |
| An outside owner to another outside head | \(c/10\) |

The three kinds of copied row sum are \(3A+9t=\lambda\), \(3d+9l=\lambda\), and \(c+2c/10=\lambda\). Summing the ten branches recovers every original weight \(a\) and every off-diagonal arc and product \(c\). Every copied arc lies between zero and \(A\), so the scaled McCormick bounds hold. Every arc other than the three selected \(u\)-to-outside arcs is at most \(B=c/9=1/108<A/2\); the reverse of each selected arc is zero. This proves the scaled digon weight inequality. A simple longer cycle contains at most one selected arc, giving a total at most \(A+(k-1)B\le(k-1)A\) for \(k=3,4\); if none is selected, its total is at most \(kB\le(k-1)A\). The weighted cycle inequalities and hence the weaker scaled adjacency inequalities hold. Sorting holds because all copied weights agree.

Every copied ten-set weight inequality is an equality, and the copied four-set outside-weight inequality is \(9A\ge\lambda\). The copied objective is \(13A\le(22/5)\lambda\). The selected loss inequality is also an equality:

\[
10A+\frac92(3A)=\frac92\lambda.
\]

Dividing each branch by its positive selector gives a point in its designated continuous branch polytope. This is a valid convex decomposition for every chosen ten-set separately, and their independent extended formulations share the same aggregate uniform point. Formally it establishes membership in \(\bigcap_S\operatorname{conv}(P\cap\bigcup_{u\in S}H_{S,u})\), with \(P\) the stated continuous base polytope and \(H_{S,u}\) its selected loss inequality. It does not establish membership in \(\operatorname{conv}(P\cap\bigcap_S\bigcup_{u\in S}H_{S,u})\). A new execution need not carry this additional disjunction merely to claim a stronger root relaxation.

## Scope of the next diagnostic

The lifted theorem and weighted cycle inequalities provide a concrete modification of the joint continuous-cover approach. Any bounded pilot using them must retain complete adjacency freedom and independently certify an actual returned graph and its rational cover. Reaching a cover at most \(22/5\) would move below the previous \(9/2\) trajectory plateau; beating the known calibration requires a strict value below \(13/3\); a girth-at-least-five counterexample follows at the inclusive covering threshold four. These are different outcomes.

The checked small-order theorem also implies that every sink strongly connected component of the positive support of a returned cover below \(9/2\) has at least eleven vertices. Restricting to such a component retains its full outgoing positive mass, so a smaller component would contradict the theorem. This certifies meaningful support growth if the target returns a feasible graph; the inequality alone does not produce that graph. A timeout, an absent incumbent or a numerical bound must retain its actual scope. The complete mother-conjecture objective from [ENTRY.md](../ENTRY.md) remains open.
