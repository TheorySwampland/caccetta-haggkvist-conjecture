# Degree information in the cover projection

A known minimum-outdegree theorem supplies a simple valid inequality missing from the frozen thirteen-vertex relaxation: the three largest cover weights must sum to at least one. Adding that inequality raises the exact relaxation value from \(117/47\) to \(111/41\), a larger scalar improvement than the single-row hull's \(63/25\). Nevertheless, even separately convexifying every complete row over this strengthened polytope leaves an explicit common point of objective \(7/2<4\). These are analytical statements about specified relaxations, with no solver, model generation, graph scan or verification program executed.

## Published input and projection

The external input is the degree-four case of C. T. Hoàng and B. Reed, [*A note on short cycles in diagraphs*](https://www.sciencedirect.com/science/article/pii/0012365X87901221), *Discrete Mathematics* **66** (1987), 103–107, DOI `10.1016/0012-365X(87)90122-1`, Theorem 2 on printed page 105. It establishes the ordinary minimum-outdegree CH statement at degree four. Its hypotheses do not require incoming balance, connectivity, symmetry or an initially regular graph. The published title uses “diagraphs”; the page heading uses “digraphs.”

Source inspection on 13 September 2026 used indexed text of the [original-paper mirror](https://citeseerx.ist.psu.edu/document?doi=4b8fd64acca4f21c092f100bd4f148a6a8f7b726&repid=rep1&type=pdf). The source reviewer inspected the opening problem definition, theorem statement and beginning of the degree-four proof; root separately inspected the indexed theorem and proof beginning. Direct publisher and mirror retrieval failed, and the proof continuation was not fully inspected. This is explicit reliance on the published theorem, not a new full proof verification. Only its degree-four case is used. The separate Shen bound recorded in [structure.md](structure.md) does not by itself give this consequence.

If a loopless thirteen-vertex digraph of girth at least five had minimum outdegree at least four, the published theorem would give a cycle of length at most \(\lceil13/4\rceil=4\). Hence some vertex has at most three outneighbors. Any full nonnegative outgoing cover assigns total weight at least one to that row. After simultaneous weight-order relabeling, its heads have total weight at most the three largest coordinates. Therefore every such cover satisfies

\[
\boxed{\quad h:=x_0+x_1+x_2\ge1.\quad}
\tag{1}
\]

The row of small degree need not be owner zero and need not have exactly three heads. Inequality (1) is only a necessary projection of the existence of such a row; it is not equivalent to that discrete condition. It also applies to the source-padded tight-row representatives used in the free joint search. No denominator, positive-support or incoming-degree constraint is introduced.

## Exact strengthened relaxation

Let \(P\) be precisely the continuous polytope defined in [the complete-row hull note](direction_row_hull.md#base-polytope), including all 325 variables, all outgoing demands, sorted weights, the cover ceiling \(22/5\), weighted and ordinary short-cycle inequalities, and the two old tail inequalities. Define

\[
Q=P\cap\{x_0+x_1+x_2\ge1\}.
\]

The last three coordinates are the smallest three among the ten coordinates outside the first three. Thus their sum \(t\) is at most \(3(W-h)/10\). The old lifted inequality gives

\[
9\le2W+7t
\le\frac{41W-21h}{10},
\qquad W\ge\frac{90+21h}{41}\ge\frac{111}{41}.
\tag{2}
\]

The bound is attained by the complete rational assignment

\[
x_0=x_1=x_2=\frac13,
\qquad x_3=\cdots=x_{12}=\frac7{41},
\qquad E_{uv}=z_{uv}=\frac1{12}\quad(u\ne v).
\tag{3}
\]

Every outgoing product row sums to one. McCormick upper bounds hold because \(1/12\le7/41\); its lower bound, with \(E=z\), reduces to \(x_v\le1\). Sorting holds, \(h=1\), \(W=111/41\), and \(2W+7t=9\). The acyclic-four tail has mass \(63/41\ge1\), and the cover ceiling holds. For a cycle of length \(k=2,3,4\), its adjacency sum is \(k/12\le k-1\), while its weighted right side is at least \((k-1)7/41\). The tightest required ratio is at \(k=2\), where \(1/6<7/41\). This verifies every cycle inequality. Therefore

\[
\boxed{\quad\min_Q W=\frac{111}{41}.\quad}
\tag{4}
\]

The inequality \(h\ge1\) itself rejects the old all-row-hull common point \(x_v=1/4\). Replacing it by only the weaker scalar conclusion \(W\ge111/41\) would not reject that point, whose mass is \(13/4\). The old \(63/25\) and \(13/4\) results retain their exact scope over \(P\); they are not optimum claims for \(Q\).

Equality in (2) forces \(h=1\) and all ten tail weights to equal \(7/41\). It does not force the first three coordinates individually to equal \(1/3\). Consequently the absence of a tight subset in one chosen assignment is not a proof that a row hull further improves (4). No exact optimum for a row hull over \(Q\) is claimed here.

## A surviving common point

Define the complete-row branch and hull over \(Q\) by

\[
B^Q_{u,S}=Q\cap\{E_{uv}=\mathbf1_{v\in S}\ (v\ne u)\},
\qquad H^Q_u=\operatorname{conv}\!\left(\bigcup_{\varnothing\ne S\subseteq V\setminus\{u\}}B^Q_{u,S}\right).
\]

All nonempty row subsets remain eligible in the definition. Let \(L=\{1,\ldots,12\}\). The following point belongs to every \(H^Q_u\):

\[
x_0=\frac12,\qquad x_i=\frac14\ (i\in L),\qquad W=\frac72,
\]

\[
E_{0j}=\frac13,\quad z_{0j}=\frac1{12}\quad(j\in L),
\qquad E_{ij}=\frac4{11},\quad z_{ij}=\frac1{11}
\quad(i,j\in L,\ i\ne j),
\]

\[
E_{i0}=z_{i0}=0\quad(i\in L).
\tag{5}
\]

Here \(h=1\), the lifted left side is \(49/4\ge9\), the acyclic-four tail is \(9/4\ge1\), and the cover ceiling holds. The next two explicit finite decompositions establish membership in each hull, retaining all constraints of \(Q\) in every branch.

### Heavy owner

For \(H^Q_0\), average uniformly over the \(\binom{12}{4}=495\) four-subsets \(S\) of \(L\). Fix row zero to exactly \(S\), with adjacency one and product \(1/4\) on its selected heads and zero elsewhere. Keep every other coordinate as in (5). The row-zero product sum is one. Its average adjacency and product are \(1/3\) and \(1/12\), respectively, because every light label has inclusion probability \(1/3\).

The light rows still have product sum one. Every cycle avoiding zero has adjacency at most \(4k/11\le k-1\) and uniform light weights, so its weighted inequality is one quarter of the adjacency inequality. Every cycle containing zero has a zero incoming arc; its ordinary inequality follows immediately from the bounds on the other arcs. Its nonzero products have light heads and total at most \((k-1)/4\), while its weighted right side is \(1/2+(k-2)/4=k/4\). McCormick holds because all products are their actual \(E_{ij}x_j\), with \(E_{ij}\in[0,1]\). Thus each branch lies in \(B^Q_{0,S}\).

### Light owner

Fix \(u\in L\), and average uniformly over the \(\binom{11}{4}=330\) four-subsets \(S\subseteq L\setminus\{u\}\). Write \(T=L\setminus(S\cup\{u\})\), so \(|T|=7\). Keep all weights fixed as in (5), keep row zero fixed as in (5), and set every light-to-zero arc to zero. Define every remaining adjacency by

| Owner and head | Branch adjacency |
| --- | ---: |
| \(u\) to \(S\) | \(1\) |
| \(u\) to \(T\) | \(0\) |
| A member of \(S\) to \(u\) | \(0\) |
| A member of \(S\) to another distinct light head other than \(u\) | \(2/5\) |
| A member of \(T\) to \(u\) | \(4/7\) |
| A member of \(T\) to another distinct light head other than \(u\) | \(12/35\) |

Set every product to its actual \(E_{ij}x_j\). The adjacency sums in the three light-owner classes are

\[
4,\qquad 10\cdot\frac25=4,
\qquad\frac47+10\cdot\frac{12}{35}=4.
\]

All light product rows therefore sum to one. Row zero retains product sum one. The bounds, sorting, weight inequalities and McCormick conditions all hold.

A cycle avoiding both zero and \(u\) has all arcs at most \(2/5\), giving \(2k/5\le k-1\) for the three tested lengths. A cycle containing \(u\) with a selected outgoing arc has reverse arc zero in the digon case; its longer adjacency bounds are

\[
1+\frac25+\frac47=\frac{69}{35}<2,
\qquad
1+\frac45+\frac47=\frac{83}{35}<3.
\]

If the outgoing arc from \(u\) is zero, the sum is at most \(4/7+(k-2)2/5\le k-1\). For cycles avoiding zero, weighted inequalities are again exactly one quarter of the ordinary inequalities. For cycles containing zero, the zero incoming arc gives both inequalities by the same argument as for the heavy-owner decomposition. Thus every supplied branch belongs to \(B^Q_{u,S}\).

The selected row averages to adjacency \(4/11\) at each other light head. For another light owner, its incoming-to-\(u\) value averages to

\[
\frac4{11}\,0+\frac7{11}\,\frac47=\frac4{11}.
\]

Its adjacency to any other distinct light head averages to

\[
\frac4{11}\,\frac25+\frac7{11}\,\frac{12}{35}=\frac4{11}.
\]

All other coordinates stay fixed, and products average proportionally. This is precisely (5), for every selected light owner. Together with the heavy-owner decomposition it proves

\[
\boxed{\quad\min_{\bigcap_u H^Q_u}W\le\frac72<4.\quad}
\tag{6}
\]

No enumeration of the subsets or numerical optimization is required for these symbolic averages. Equation (6) is an upper witness, not an assertion that the minimum equals \(7/2\).

## Interpretation and review

The published degree theorem gives a stronger and simpler scalar improvement than the single complete-row hull over the old polytope. This changes the method comparison: the measured gap should guide the choice of additional constraints, rather than the complexity of an encoding. Yet (5) and its complete decompositions show that this projected degree condition plus every separate ideal row hull still leave a gap below the threshold four.

The common point has positive weight at vertex zero despite its zero incoming column. It is therefore not asserted to survive further conditions on optimal covers, zero columns, actual low-degree owners, or induced-support losses. In particular, (1) does not implement the full discrete low-degree condition from which it was derived. These limitations identify specific remaining distinctions; no additional strengthened model or solve is selected in this analytical batch.

The unused weight has an exact certificate. For the common fractional matrix \(E\) in (5), considered purely as the coefficient matrix of a covering LP, the matching primal and dual vectors are both \((0,1/4,\ldots,1/4)\). Every primal row and every nonzero dual column has load one; the zero column has dual load zero. Thus that matrix's covering optimum is exactly three. The assigned mass \(7/2\) is not optimal for this fractional matrix and would be excluded by an additional exact primal/dual optimality requirement. This observation is obtained directly from the displayed vectors, without solving an LP, and makes no graph or joint-hull claim.

Root developed the projection, exact control and the two decompositions. Independent reviewers checked the published theorem's precise scope, the projection arithmetic and every constraint and average in (5). The external theorem retains the source-inspection limitation above. The full mother-conjecture counterexample goal remains open, and the frozen pilot and historical evidence remain unchanged.
