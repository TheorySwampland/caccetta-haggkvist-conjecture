# Full integer-budget covering projection

The complete nonnegative integer-budget projection family from [the preceding note](direction_integer_cover_projection.md#complete-nonnegative-budget-projection) can be assessed without building an adjacency model. Its conjunction with the old continuous model has exactly a thirteen-variable weight projection. Adding all the original adjacency deficit disjunctions still leaves a formal McCormick control below four. Write \(\mathcal F\) for the weight projections and \(\mathcal D\) for the raw adjacency disjunctions. Paper bounds give

\[
\boxed{\qquad
\frac{83}{27}\le\min_{Q\cap\mathcal F}W
\le\min_{Q\cap\mathcal F\cap\mathcal D}W
\le\frac{19}{6}<4.
\qquad}
\tag{1}
\]

The lower bound strictly improves the positive-budget family's value three. The upper bound satisfies every nonnegative-budget projection and, with a separate formal extension, every raw disjunction. Thus completing these two families inside the McCormick model cannot raise it to the target four. This is enough to select no computation of the exact minimum. A separate binary row-consistency argument does exclude that entire upper-bound weight profile once the original adjacency deficit disjunctions are required. Its conclusion is conditional on weights at most \(1/3\), and does not exclude the unrestricted target domain.

No code, model, solver, arithmetic program, cost-pattern enumeration or graph scan is selected or executed. The full mother-conjecture counterexample task in [ENTRY.md](../ENTRY.md) remains open. Historical notes and frozen computational evidence are unchanged.

## Input and domain

The external input remains the published degree-four CH theorem of Hoàng and Reed, exactly as documented in [the degree-projection note](direction_degree_projection.md#published-input-and-projection). Its source review inspected indexed original-paper text containing the theorem statement and the beginning of its proof. Direct publisher and mirror retrieval failed, and the proof continuation was not fully inspected. This note relies on the published theorem within that recorded source-inspection limit; it does not supply a new proof verification or invoke an additional small-degree theorem.

The previous [integer expansion argument](direction_integer_cover_projection.md#input-and-exact-clone-domain), which uses the existing weighted blow-up construction, gives the following necessary condition for every loopless thirteen-vertex binary graph of girth at least five:

\[
\forall a\in\mathbb Z_{\ge0}^{13},\quad
0<\sum_va_v\le16
\quad\Longrightarrow\quad
\exists u\in\operatorname{supp}(a):
\sum_vA_{uv}a_v\le3.
\tag{2}
\]

Every full nonnegative outgoing cover on that graph consequently satisfies

\[
K_a(x):=\max_{T\subseteq\{0,\ldots,12\},\ \sum_{v\in T}a_v\le3}
\sum_{v\in T}x_v\ge1.
\tag{3}
\]

Let \(\mathcal F\) denote all conditions (3) for the nonzero vectors in (2), and let \(\mathcal D\) denote all disjunctions (2) evaluated on the adjacency coordinates \(E\). Evaluating that predicate on a fractional matrix does not apply the degree theorem to the matrix; it retains a condition already valid for the binary graph domain. The all-zero vector can be included in \(\mathcal F\) without change, because its function is \(K_0(x)=W\), a redundant condition here. It still has no positive-support owner in (2) and is excluded from \(\mathcal D\). The multiplicities are universally quantified test costs, not denominators or restrictions on the real covering weights. Zero-cost labels retain their full covering mass in (3).

The canonicalization already proved in the preceding note applies to the functions \(K_a\), not to the labeled adjacency disjunctions (2). This distinction is retained throughout the present assessment.

## The old continuous model

Use exactly \(Q\) from [the degree-projection note](direction_degree_projection.md#exact-strengthened-relaxation). For clarity, its 325 continuous variables are the thirteen weights and the off-diagonal adjacency and product coordinates. Write \(V=\{0,\ldots,12\}\), \(W=\sum_vx_v\), and \(t=x_{10}+x_{11}+x_{12}\). The constraints are

\[
1\ge x_0\ge\cdots\ge x_{12}\ge0,
\qquad 0\le E_{uv},z_{uv}\le1\quad(u\ne v),
\]

\[
z_{uv}\le E_{uv},\qquad z_{uv}\le x_v,
\qquad z_{uv}\ge E_{uv}+x_v-1,
\qquad\sum_{v\ne u}z_{uv}=1,
\tag{4}
\]

\[
W\le\frac{22}{5},\qquad 2W+7t\ge9,
\qquad\sum_{v=4}^{12}x_v\ge1,
\qquad x_0+x_1+x_2\ge1.
\tag{5}
\]

For every directed simple cycle \(C\) of each length \(k=2,3,4\), retain both

\[
\sum_{(u,v)\in C}E_{uv}\le k-1,
\qquad
\sum_{(u,v)\in C}z_{uv}
\le\sum_{v\in V(C)}x_v-\min_{v\in V(C)}x_v.
\tag{6}
\]

The weighted inequality is linear under the fixed weight ordering, since the cycle's largest label supplies its minimum weight. Diagonal entries are fixed to zero and are not variables. In particular, \(Q\) does not require even one complete binary outgoing row and does not include (2).

Define the weight system

\[
R=\left\{x:\quad
1\ge x_0\ge\cdots\ge x_{12}\ge0,
\quad W\le\frac{22}{5},
\quad2W+7t\ge9,
\quad x\text{ satisfies }\mathcal F
\right\}.
\tag{7}
\]

The maxima in \(\mathcal F\) are exact disjunctions. Neither \(R\) nor \(Q\cap\mathcal F\) is being identified with the LP relaxation of an unspecified selector encoding.

## A strict lower bound

The complete family contains the three positive-budget projections

\[
C_1:\ x_1+x_2+x_3\ge1,
\]

\[
C_2:\ \max(x_0,x_1+x_2,x_2+x_3+x_4)\ge1,
\]

\[
C_3:\ \max(x_0+x_3,x_3+x_4+x_5)\ge1.
\tag{8}
\]

It also contains the zero-cost pattern \(a=(2^6,1^4,0^3)\), whose condition is

\[
t+\max(x_0+x_6,x_6+x_7+x_8)\ge1.
\tag{9}
\]

These four conditions, sorting and the old lifted inequality alone imply \(W\ge83/27\).

First suppose \(x_3+x_4+x_5\ge1\), the second branch of \(C_3\). Sorting gives

\[
x_0+\cdots+x_5\ge2,
\qquad x_1+\cdots+x_5\ge\frac53.
\tag{10}
\]

For the second inequality, \(x_3\ge1/3\), so \(x_1+x_2\ge2/3\). If the first branch of (9) holds, then \(t+x_0+x_6\ge1\). The three coordinates \(x_7,x_8,x_9\) have sum at least \(t\), and therefore

\[
W=(t+x_0+x_6)+(x_1+\cdots+x_5)+(x_7+x_8+x_9)
\ge\frac83+t.
\]

Combining this with \(t\ge(9-2W)/7\) gives \(W\ge83/27\).

If the second branch of (9) holds instead, \(t+x_6+x_7+x_8\ge1\). Since \(x_9\ge t/3\), (10) gives

\[
W\ge2+(1-t)+\frac t3+t=3+\frac t3,
\qquad W\ge\frac{72}{23}>\frac{83}{27}.
\]

It remains to cover the first branch of \(C_3\), \(x_0+x_3\ge1\). If either of the first two branches of \(C_2\) holds, \(C_1\) or this branch of \(C_3\) makes the first four weights sum to at least two. Their complement has nine weights, of which the final three are smallest. Thus

\[
9\le2W+7t
\le\frac{13W-7(x_0+x_1+x_2+x_3)}3,
\qquad W\ge\frac{41}{13}>\frac{83}{27}.
\]

For the final branch of \(C_2\), sorting and \(x_0+x_3\ge1\) make the first five weights sum to at least two. The complement now has eight weights, and

\[
9\le2W+7t
\le\frac{37W-21(x_0+\cdots+x_4)}8,
\qquad W\ge\frac{114}{37}>\frac{83}{27}.
\]

The cases cover all possibilities, proving the lower bound for every point of \(R\). No optimization or cost-pattern enumeration is needed.

## Exact elimination of the adjacency variables

The exact projection identity is

\[
\boxed{\qquad
\operatorname{proj}_x(Q\cap\mathcal F)=R.
\qquad}
\tag{11}
\]

The forward inclusion follows directly from the definitions. For the reverse inclusion, take any \(x\in R\). Conditions omitted from (7) are already present in the complete family: \(a=(4^4,0^9)\) gives \(\sum_{v=4}^{12}x_v\ge1\), and \(C_1\) with sorting gives \(x_0+x_1+x_2\ge1\).

The preceding lower bound implies \(W\ge3\). Since \(x_u\le1\), every denominator \(W-x_u\) is at least two. Set, at every off-diagonal position,

\[
E_{uv}=\frac1{W-x_u},\qquad z_{uv}=E_{uv}x_v.
\tag{12}
\]

All adjacency entries lie in \((0,1/2]\), and all products are actual products of bounded variables, so the complete McCormick conditions hold. Every outgoing product sum equals one:

\[
\sum_{v\ne u}z_{uv}
=\frac{\sum_{v\ne u}x_v}{W-x_u}=1.
\]

For every tested cycle, the ordinary inequality follows from \(\sum_C E_{uv}\le k/2\le k-1\). The weighted inequality follows from

\[
\sum_{(u,v)\in C}z_{uv}
\le\frac12\sum_{v\in V(C)}x_v
\le\sum_{v\in V(C)}x_v-\min_{v\in V(C)}x_v,
\]

because a cycle has at least two vertices with nonnegative weights. This includes zero weights and ties. Equations (4)–(6) all hold, establishing (11).

This is an equality of projections for the specified continuous system. It also shows why adjacency optimization would contribute nothing to computing that system's scalar minimum. The formula does not produce binary adjacency or a graph of girth five: every off-diagonal entry is positive, including reciprocal pairs.

## An upper bound for the complete family

Take six heavy weights and seven light weights,

\[
x_0=\cdots=x_5=\frac13,
\qquad x_6=\cdots=x_{12}=\frac16,
\qquad W=\frac{19}{6}.
\tag{13}
\]

This vector satisfies every condition of \(\mathcal F\), not merely the previously displayed patterns. To prove this, suppose some nonnegative integer cost vector of total at most sixteen had \(K_a(x)<1\). Sort its six heavy costs increasingly as \(h_1,\ldots,h_6\), and its seven light costs increasingly as \(l_1,\ldots,l_7\). This sorting is within equal-weight classes and changes none of the available masses. Write \(H=\sum_ih_i\) and \(L=\sum_jl_j\).

Each of three heavy vertices, two heavy and two light vertices, one heavy and four light vertices, and six light vertices has weight exactly one. Every such set must therefore have integer cost at least four. In particular,

\[
h_1+h_2+h_3\ge4,
\qquad h_1+h_2+l_1+l_2\ge4,
\]

\[
h_1+l_1+l_2+l_3+l_4\ge4,
\qquad l_1+\cdots+l_6\ge4.
\tag{14}
\]

The final inequality implies \(L\ge5\): the total of seven sorted nonnegative integers is at least \(7/6\) times the first six, hence at least \(14/3\), and is integral. Two further consequences used below are that \(l_1+l_2\ge2\) implies \(L\ge7\), and that \(l_1+\cdots+l_4\ge3\) implies \(L\ge6\).

All cases for the first two heavy costs now give the following lower bounds:

| Heavy-cost case | Bound on \(H\) | Bound on \(L\) | Reason for the light bound |
| --- | ---: | ---: | --- |
| \(h_1=0,\ h_2\le1\) | \(13\) | \(5\) | The final inequality in (14) |
| \(h_1=0,\ h_2=2\) | \(10\) | \(7\) | \(l_1+l_2\ge2\) |
| \(h_1=0,\ h_2\ge3\) | \(15\) | \(5\) | The final inequality in (14) |
| \(h_1=1,\ h_2=1\) | \(10\) | \(7\) | \(l_1+l_2\ge2\) |
| \(h_1=1,\ h_2\ge2\) | \(11\) | \(6\) | \(l_1+\cdots+l_4\ge3\) |
| \(h_1\ge2\) | \(12\) | \(5\) | The final inequality in (14) |

The heavy bounds follow from sorting and the first inequality in (14). For example, the first case has \(h_3\ge4-h_2\), giving \(H\ge h_2+4(4-h_2)\ge13\); the other cases follow immediately from the displayed lower bounds on \(h_1,h_2,h_3\). Every case has \(H+L\ge17\), contradicting the cost budget. This proves the complete-family assertion. It does not require listing cost patterns or assuming their costs were positive.

For completeness, the weight vector (13) is sorted and bounded, satisfies the ceiling, and has

\[
x_0+x_1+x_2=1,
\qquad\sum_{v=4}^{12}x_v=\frac{11}{6},
\qquad2W+7t=\frac{59}{6}\ge9.
\]

It lies in \(R\), so (12) supplies its full extension to \(Q\cap\mathcal F\). This proves the upper bound for that system. The earlier zero-cost pattern \((2^6,1^4,0^3)\) has \(K_a(x)=1\) at this vector, but that single calculation is not used as a substitute for the all-vector proof.

## A formal extension satisfying every raw disjunction

The same constant adjacency and product assignment as in the old \(111/41\) control also works at the weights (13): set

\[
E_{uv}=z_{uv}=\frac1{12}\qquad(u\ne v).
\tag{15}
\]

Every outgoing product row sums to one. The McCormick upper bounds hold because \(x_v\ge1/6\), and its lower bound reduces to \(x_v\le1\). Ordinary cycle sums are \(k/12\le k-1\). For a weighted cycle of length \(k=2,3,4\), its right side is at least \((k-1)/6\), and

\[
\frac{k}{12}\le\frac{k-1}{6}.
\]

All weight conditions were already checked at (13). Thus this is another full extension to \(Q\cap\mathcal F\).

For every nonzero nonnegative integer cost vector of total \(N\le16\), each owner in its positive support satisfies

\[
\sum_vE_{uv}a_v=\frac{N-a_u}{12}
\le\frac{15}{12}<3.
\]

The extension (15) therefore satisfies every disjunction in \(\mathcal D\), including those with zero-cost labels. This proves the upper bound in (1) for the stronger formal system as well. Its lower bound follows from inclusion in \(Q\cap\mathcal F\).

This extension does not have actual products: \(z_{uv}=1/12\), whereas \(E_{uv}x_v\) is \(1/36\) at a heavy head and \(1/72\) at a light head. It reuses the previously identified formal McCormick mechanism, without establishing a graph or genuine outgoing cover for its fractional coefficient matrix.

## Scope of the limitation

The extension (12) is deliberately assessed only against \(Q\) and the covering projections. When \(W<4\), every adjacency row in that extension has

\[
\sum_{v\ne u}E_{uv}=\frac{12}{W-x_u}>3.
\]

It therefore fails (2) even for \(a=\mathbf1\). Thus the actual-product extension (12) and the formal extension (15) have different roles: the latter satisfies all raw disjunctions, while the former satisfies actual outgoing cover equality. The bounds (1) assess both stated formal systems, but the projection identity (11) is asserted only for \(Q\cap\mathcal F\). No claim determines whether a general fractional adjacency at the weights (13) can simultaneously have actual outgoing cover equality and satisfy all raw disjunctions. The projection identity does not eliminate the shared discrete row-consistency question.

Equation (1) establishes that exhausting these degree-four, budget-sixteen weight projections and raw disjunctions cannot make the McCormick model \(Q\) certify \(W\ge4\). It does not establish a graph, disprove the usefulness of raw disjunctions coupled to actual products or binary rows, assess stronger degree inputs, rule out the full thirteen-vertex binary target domain, or settle the mother conjecture. Neither exact minimum within the displayed interval is determined.

## A binary row-consistency consequence

The original disjunctions give a stronger conclusion when the outgoing rows are actually binary. Assume a loopless binary adjacency on thirteen labels, a full cover

\[
0\le x_v\le\frac13,\qquad
\sum_vA_{uv}x_v\ge1\quad\text{for every }u,
\]

and all the positive-multiplicity disjunctions (2) with budget at most sixteen. Define \(H=\{v:x_v=1/3\}\). Then

\[
\boxed{\qquad |H|\ge7.\qquad}
\tag{16}
\]

The upper bound on the individual weights is an explicit hypothesis for this conditional conclusion. It is not imposed without loss of generality on future free covering weights. No equality of the outgoing cover rows, adjacency symmetry or degree balance is assumed.

To prove (16), each binary outgoing row has at least three heads, because every head weighs at most \(1/3\). For any subset \(B\subseteq H\) with \(|B|\le3\), choose \(a=\mathbf1+\mathbf1_B\). This is a positive integer vector of total \(13+|B|\le16\). Its raw disjunction supplies an owner satisfying

\[
d^+(u)+|N^+(u)\cap B|\le3.
\]

That owner has exactly three heads and none in \(B\). Three weights bounded above by \(1/3\) can cover one only if all three equal \(1/3\). Therefore this owner's complete outgoing head set is a three-subset of \(H\setminus B\).

If \(|H|\le5\), choose at most three labels for \(B\) so that \(|H\setminus B|\le2\). The required three-head row is impossible. If \(|H|=6\), consider every three-subset \(B\) of \(H\). Its required head set is exactly \(H\setminus B\). There are \(\binom63=20\) distinct such complements. One fixed owner has only one complete outgoing head set, so supplying all twenty would require at least twenty owners. There are only thirteen. This contradiction proves (16).

In particular, the full-family upper-bound vector (13) has exactly six weights equal to \(1/3\), and hence admits no binary adjacency satisfying both its full cover and all positive-budget raw disjunctions. Since the raw conditions are valid for every girth-five binary graph, no such graph realizes this weight profile as a full cover. The result excludes every binary adjacency at these weights, not merely the fractional extension (12). It does not rule out a general fractional matrix, covers with larger coordinates, or the full threshold-four target.

The proof identifies a concrete distinction lost in the separate weight projections: witnesses for the different cost vectors must come from only thirteen fixed outgoing head sets. The maxima \(K_a\) are free to use more than thirteen different sets. The argument requires no cost-pattern enumeration and uses only the indicated positive vectors, without the zero-multiplicity part of the family.

## A restricted raw-adjacency obstruction

At the weights (13), a single raw disjunction excludes a larger restricted class than the particular extension (12). Assume that the off-diagonal adjacency is constant on each of the four heavy/light owner-head classes, with values \(p,q,r,s\) on heavy-to-heavy, heavy-to-light, light-to-heavy and light-to-light positions, respectively. Assume actual outgoing cover equality \(Ex=\mathbf1\), nonnegative bounded adjacency, and the ordinary digon inequalities. These are assumptions on the class being tested, not a restriction justified without loss of generality for the full problem.

The two outgoing equations give

\[
q=\frac{6-10p}{7},\qquad s=1-2r.
\]

Heavy and light internal digons give \(p\le1/2\) and \(s\le1/2\), hence \(r\ge1/4\). Choose a fixed multiplicity vector with heavy costs \((2,1,1,1,1,1)\) and light costs \((1,1,1,1,0,0,0)\). Its total is eleven, so it belongs to the valid raw family (2). Every positive-multiplicity heavy owner has cost load at least

\[
5p+4q=\frac{24-5p}{7}\ge\frac{43}{14}>3,
\]

and every positive-multiplicity light owner has cost load

\[
7r+3s=3+r\ge\frac{13}{4}>3.
\]

No eligible owner witnesses the raw deficit. Thus the single disjunction excludes this entire four-class constant adjacency family with true cover equality. Only the indicated row equations and internal digons were needed.

This conclusion does not exclude every fractional matrix with actual outgoing cover equality at the same weights. The raw conditions are disjunctions, so averaging a matrix over the heavy and light label permutations need not preserve them. Consequently a four-class constant form cannot be imposed without loss of generality. This restricted obstruction gives a concrete role for retaining the raw adjacency condition alongside its weight projection, while leaving general fractional adjacency with actual cover equality at these weights unresolved. The formal extension (15) does not meet that actual-cover hypothesis.

## Computational decision and review

There is no need to compute either exact minimum in (1) to decide whether completing these families inside the old McCormick model closes the gap to four: the complete-family upper bound already answers that question. The binary head-set argument instead isolates a concrete role for consistency among the actual outgoing rows. The current analytical assessment selects no new model or solver window.

If the minimum of \(Q\cap\mathcal F\) is needed for a later comparison, its thirteen-variable canonical family remains finite. The counts \(n_0,\ldots,n_4\) obey \(\sum_jn_j=13\) and \(\sum_jjn_j=16\). Choosing \(n_4\in\{0,\ldots,4\}\), \(n_3\in\{0,\ldots,5\}\), and \(n_2\in\{0,\ldots,8\}\) determines \(n_1,n_0\), with invalid choices discarded. Thus \(5\cdot6\cdot9=270\) is a coarse upper bound on the number of canonical patterns, not a count obtained by enumeration. Each exact maximum needs at most three undominated alternatives. A possible later exact calculation would retain every valid pattern and every branch, with a covering branch tree and rational Farkas certificates at its leaves, together with a rational attaining point checked against the complete family. A floating-point LP objective alone would not certify the result. No tractability or runtime claim follows from the coarse pattern bound, and this canonical reduction does not include \(\mathcal D\).

The author and the independent reviewer `/root/cover_coupling_review/loss_lift_check` checked the lower bound, the projection identity and every case of the complete-family upper bound by paper argument. The lower and upper bounds also received independent second checks. The formal extension satisfying both families was identified by `/root/full_budget_independent` and independently checked by the author. The raw-adjacency assessment came from `/root/raw_budget_assessment` and its reviewer `/root/raw_budget_assessment/raw_block_review`, with an additional independent check of the four-class cost vector by `/root/raw_budget_assessment/raw_block_review/mixed_cost_review`. The author independently checked both raw-adjacency arguments. The finished note receives full-text review by `/root/cover_coupling_review/loss_lift_check` and `/root/full_budget_independent` before its final hash is reported. The source theorem retains the inspection limit stated above; the new deductions and their limitation concern only the precisely defined models.
