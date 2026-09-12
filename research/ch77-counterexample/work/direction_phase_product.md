# Phase cost in a synchronized product

The exact reversal diagnostic below realizes nonuniform phase costs and genuine savings on a prescribed component. Once the matched control also selects its cheapest component, the saving disappears. Every component has girth four. The result is a failed construction diagnostic and a structural accounting rule, not a Caccetta–Häggkvist counterexample or an exclusion of arbitrary induced product supports.

## Cover convention

For a nonnegative matrix \(M\) with no zero row, write

\[
c(M)=\min\{\mathbf1^Tx:Mx\ge\mathbf1,\ x\ge0\}.
\]

Its dual maximizes \(\mathbf1^Ty\) subject to \(M^Ty\le\mathbf1\) and \(y\ge0\). For a graph adjacency matrix \(A\), write \(\tau(A)=c(A)\). All matrices here are finite, all graph adjacency entries are zero or one, and every graph to which a finite cover cost is assigned has no sink. For a loopless graph with finite girth \(g\), the fractional counterexample target is \(\tau\le g-1\); a rational cover meeting that target gives the usual independent-fiber integer blowup.

Rectangular matrices satisfy

\[
c(M\otimes N)=c(M)c(N).
\]

Tensor optimal primal vectors give feasibility and the upper bound, since \((M\otimes N)(x\otimes z)=(Mx)\otimes(Nz)\ge\mathbf1\). Tensor optimal dual vectors give the matching lower bound: their images lie coordinatewise between zero and one, so their tensor image is at most one. Finite linear-programming duality supplies matching primal and dual optima for each factor.

## Phase formula

Let \(A\) and \(B\) be strongly connected digraphs with periods \(d\) and \(e\), respectively. The period is the greatest common divisor of positive closed-walk lengths. Choose cyclic phase classes \(U_i\), \(i\in\mathbb Z/d\mathbb Z\), and \(V_j\), \(j\in\mathbb Z/e\mathbb Z\), so every arc advances its phase by one. Let \(A_i\) be the rectangular transition matrix from \(U_i\) to \(U_{i+1}\), and define \(B_j\) similarly. Put

\[
a_i=c(A_i),\qquad b_j=c(B_j),\qquad h=\gcd(d,e).
\]

The cover programs separate by target phase, so

\[
\tau(A)=\sum_i a_i,\qquad \tau(B)=\sum_j b_j.
\]

The direct product has exactly \(h\) strongly connected components

\[
C_s=\bigcup_{i-j\equiv s\pmod h} U_i\times V_j,
\qquad s\in\mathbb Z/h\mathbb Z.
\]

Their exact costs and the whole-product cost are

\[
\boxed{\tau(C_s)=\sum_{i-j\equiv s\pmod h}a_i b_j},
\qquad
\tau(A\otimes B)=\tau(A)\tau(B).
\]

Indeed, the transition out of a phase pair is \(A_i\otimes B_j\). Distinct phase pairs have distinct target phase pairs, so the component cover program is the sum of these independent rectangular programs. This also shows why dividing the whole-product cost by the number of components is unjustified when the phase costs are not constant.

For completeness, the component assertion has an elementary path-length proof. At any vertex \(v\) of a strongly connected graph, the greatest common divisor of its closed-walk lengths equals the graph period: paths from \(v\) to a cycle and back show that this greatest common divisor divides every cycle length, while every closed walk decomposes into cycles. Finitely many return lengths already attain that greatest common divisor. The additive semigroup they generate contains every sufficiently large multiple of the period. To see the last assertion, choose one generator \(q\); the attainable residues modulo \(q\) form a subgroup, and one representative of each attainable residue followed by enough copies of \(q\) fills every sufficiently large compatible integer. Consequently, between two fixed vertices, every sufficiently large path length in the required phase residue occurs. The Chinese remainder theorem now gives simultaneous paths in both factors precisely when the phase differences agree modulo \(h\). This proves both strong connectivity within each displayed set and the absence of paths between different sets.

## Common return length

Let \(L(A)\) be the set of positive lengths of closed walks anywhere in \(A\), and define

\[
m=\min\bigl(L(A)\cap L(B)\bigr).
\]

The intersection is nonempty because common multiples of any two cycle lengths belong to it. Every component \(C_s\) has girth exactly \(m\), even when its cover cost differs from the other components.

Any product cycle projects to closed walks of the same length in both factors, so its length is at least \(m\). Conversely, choose length-\(m\) closed walks in both factors. Each visits every cyclic phase, because its length is a positive multiple of that factor's period. Rotate the two walks independently to start at any prescribed compatible pair of phases. Their synchronous product is a length-\(m\) closed walk in the chosen component and therefore contains a directed cycle of length at most \(m\). The two inequalities establish the claim.

Thus a phase imbalance can change cost without changing girth. Its value must be measured against the minimum component cost of a matched control, with the actual common return length used in both graphs.

## Frozen reversal diagnostic

Let \(U=\{0,1,2,3,4\}\), let \(V=\binom U2\), and define \(A=D(5,2)\) on \(U\sqcup V\) by

\[
u\longrightarrow S\iff u\in S,
\qquad
S\longrightarrow u\iff u\notin S.
\]

Every cross-part pair has exactly one arc. There is no loop or digon. This graph has 15 vertices and 50 arcs. Its point vertices have outgoing degree four and incoming degree six; its pair vertices have outgoing degree three and incoming degree two.

For distinct points \(u,v\), a pair containing \(u\) and excluding \(v\) gives a two-step path \(u\to S\to v\). Every pair vertex has both incoming and outgoing point neighbors, so the graph is strongly connected. The walks

\[
0\to\{0,1\}\to2\to\{2,3\}\to0,
\]

\[
0\to\{0,1\}\to2\to\{2,3\}\to4\to\{3,4\}\to0
\]

have lengths four and six. Bipartiteness and the absence of digons exclude shorter positive returns. Concatenating these two walks realizes every even length at least four, because every integer at least two is a nonnegative combination of two and three. Therefore \(A\) has period two and

\[
L(A)=L(A^{\mathrm{op}})=\{4,6,8,10,\ldots\}.
\]

The candidate and control are

\[
P=A\otimes A^{\mathrm{op}},\qquad Q=A\otimes A.
\]

Both have the same 225 labeled vertices and 2,500 arcs. Their two components are the aligned set \(U\times U\sqcup V\times V\), of order 125, and the opposite set \(U\times V\sqcup V\times U\), of order 100. The common-return result gives girth four in every component.

### Exact certificate

The following table gives coordinate weights for full-positive optimal primal and dual vectors of each factor. A row labeled \(U\) or \(V\) means the same value on every vertex in that part.

| Factor | Part | Primal coordinate | Dual coordinate |
| --- | --- | ---: | ---: |
| \(A\) | \(U\) | \(1/3\) | \(1/2\) |
| \(A\) | \(V\) | \(1/4\) | \(1/6\) |
| \(A^{\mathrm{op}}\) | \(U\) | \(1/2\) | \(1/3\) |
| \(A^{\mathrm{op}}\) | \(V\) | \(1/6\) | \(1/4\) |

Every primal row and dual column is exactly one. Both factors have whole cost \(25/6\). Their ordered transition-cost profiles are \((5/2,5/3)\) and \((5/3,5/2)\), respectively.

Tensoring these vectors and restricting them to a component gives the following positive coordinate certificates. The two entries in each weight column follow the order of the two phase pairs shown.

| Graph | Component | Phase pair sizes | Primal coordinates | Dual coordinates | Exact \(\tau\) |
| --- | --- | --- | --- | --- | ---: |
| \(P\) | \(UU\sqcup VV\) | \(25,100\) | \(1/6,1/24\) | \(1/6,1/24\) | \(25/3\) |
| \(P\) | \(UV\sqcup VU\) | \(50,50\) | \(1/18,1/8\) | \(1/8,1/18\) | \(325/36\) |
| \(Q\) | \(UU\sqcup VV\) | \(25,100\) | \(1/9,1/16\) | \(1/4,1/36\) | \(325/36\) |
| \(Q\) | \(UV\sqcup VU\) | \(50,50\) | \(1/12,1/12\) | \(1/12,1/12\) | \(25/3\) |

For example, candidate aligned vertices in \(UU\) have 24 outgoing neighbors in \(VV\), while vertices in \(VV\) have six outgoing neighbors in \(UU\). The displayed weights therefore meet every primal row exactly. Their incoming degrees give the same equalities for the dual. The other rows of the table follow either from the factor certificates or direct degree counting.

### Matched result

| Graph and component | Order | Arc count | Exact \(\tau\) | Girth | \(\tau-(g-1)\) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Candidate aligned | 125 | 1,200 | \(25/3\) | 4 | \(16/3\) |
| Candidate opposite | 100 | 1,300 | \(325/36\) | 4 | \(217/36\) |
| Control aligned | 125 | 1,300 | \(325/36\) | 4 | \(217/36\) |
| Control opposite | 100 | 1,200 | \(25/3\) | 4 | \(16/3\) |

The prescribed aligned component improves by \(25/36\), or a fraction \(1/13\) of its control cost. Its actual girth remains four. Moreover, the cheapest control component already costs \(25/3\), so the saving after component selection is exactly zero. Both whole-product costs are \(625/36\).

Multiplying the candidate aligned primal by 24 gives four copies of each \(UU\) vertex and one copy of each \(VV\) vertex. The independent-fiber blowup has 200 vertices, exact outdegree 24, and girth four. Its CH ceiling is nine. This is an explicit failed integer benchmark, not a candidate near the counterexample threshold.

## Phase restriction

Suppose a strongly connected graph has period \(d\ge2\), transition costs \(a_i\), and no directed cycle of length \(d\). Then

\[
\sum_{i=0}^{d-1}\frac1{a_i}\le d-1.
\]

To prove this, choose an optimal cover vector \(x^{(i)}\) on the target phase \(U_{i+1}\), of mass \(a_i\). Independently sample a vertex \(X_i\) in each phase using distribution \(x^{(i-1)}/a_{i-1}\). For the event \(E_i=\{X_i\to X_{i+1}\}\), every possible value of \(X_i\) satisfies the cover constraint, so \(\Pr(E_i)\ge1/a_i\). If all events held, the sampled vertices, being in distinct phases, would form a directed \(d\)-cycle. Their intersection is therefore empty. The union bound applied to the complementary events gives \(1\le\sum_i(1-\Pr(E_i))\), proving the inequality. Zero cover coordinates cause no difficulty; they simply receive sampling probability zero.

Now take \(k\ge1\) factors of the same actual period \(d\), each without a directed \(d\)-cycle. For a compatible component, its phase cost has the form

\[
C=\sum_{i=0}^{d-1}\prod_{t=1}^k a_{t,i+s_t}.
\]

Write \(p_{t,i}=1/a_{t,i+s_t}\) and \(q_i=(\prod_t p_{t,i})^{1/k}\). The preceding inequality and Hölder give

\[
\sum_i q_i\le\prod_t\left(\sum_i p_{t,i}\right)^{1/k}\le d-1.
\]

Since \(z\mapsto z^{-k}\) is convex and decreasing on positive numbers, Jensen gives

\[
\boxed{C=\sum_i q_i^{-k}\ge\frac{d^{k+1}}{(d-1)^k}}.
\]

This is a necessary phase-profile restriction. It is not a general girth bound or a general exclusion of such products. For two oriented factors of actual period two, it gives component cost at least eight.

## Bipartite tournament exclusion

Every full strongly connected component of a product of strongly connected bipartite tournaments satisfies \(\tau\ge g\). The distinction between actual period two and actual period four is essential.

First consider any strongly connected bipartite tournament with adjacency block \(M\) from its first part to its second. The reverse block is \((J-M)^T\). Define

\[
\alpha=\max_{p\ge0,\ \mathbf1^Tp=1}\min_u(Mp)_u.
\]

Normalizing a cover vector shows that \(c(M)=1/\alpha\). The finite linear program maximizing \(\alpha\), with constraints \(Mp\ge\alpha\mathbf1\) and \(\mathbf1^Tp=1\), has dual minimizing \(\beta\), with constraints \(M^Tq\le\beta\mathbf1\), \(\mathbf1^Tq=1\), and \(q\ge0\). Thus

\[
\alpha=\min_{q\ge0,\ \mathbf1^Tq=1}\max_v(M^Tq)_v.
\]

The normalized reverse cover value is

\[
\max_q\min_v\bigl((J-M)^Tq\bigr)_v
=1-\min_q\max_v(M^Tq)_v
=1-\alpha.
\]

Both cover programs are finite, so \(0<\alpha<1\). Consequently the two bipartition transition costs satisfy

\[
\frac1{a_0}+\frac1{a_1}=1,
\qquad a_0+a_1\ge4.
\]

A shortest directed cycle in a bipartite tournament has length four. Indeed, it has even length at least four. If its length were at least six, the vertices at positions zero and three lie in opposite parts, so they have an arc between them. One direction closes a 4-cycle, and the other shortens the chosen cycle by two; both contradict minimality. Since the graph is strongly connected, a cycle exists. Its period therefore divides four and is even, hence is either two or four.

If the actual period is four, let its cyclic classes be \(W_0,W_1,W_2,W_3\). The two bipartition parts are \(W_0\sqcup W_2\) and \(W_1\sqcup W_3\), up to interchange. Every pair of consecutive classes lies in opposite parts, and the cyclic phase rule forces all those arcs forward. Hence this graph is exactly a complete cyclic four-part blowup; its four actual phase costs are all one.

For two factors, the exact component formula now gives all cases:

| Actual factor periods | Component cost lower bound | Component girth |
| --- | ---: | ---: |
| \(2,2\) | \(8\) | \(4\) |
| \(2,4\) or \(4,2\) | \(2(a_0+a_1)\ge8\) | \(4\) |
| \(4,4\) | \(4\) exactly | \(4\) |

The common-return proof gives girth four in each case. Therefore no full component meets \(\tau\le g-1\). The same conclusion holds for any finite number of factors: if all actual periods are two, the equal-period bound gives \(2^{k+1}\); if at least one period is four, each component has four compatible phase tuples. If \(s\) factors have period two, their contribution is \(2(P+Q)\ge2^{s+2}\) when \(s\ge1\); if \(s=0\), every component costs exactly four. The period-four factors contribute unit costs in each tuple. All these components retain girth four.

## Support boundary

Every displayed certificate in the frozen diagnostic is strictly positive on its entire stated component. This establishes a positive optimal witness; it does not establish that the optimum is unique, or that every optimum has full support.

More generally, the support of any feasible factor cover induces a graph with no sink. An induced subgraph of a bipartite tournament remains a bipartite tournament, and the shortest-cycle argument above therefore gives a 4-cycle in every such factor support. Tensoring factor supports consequently retains a 4-cycle. This observation applies to product-shaped supports produced from factor vectors. It does not classify all optimal vectors of the tensor cover program, all their supports, or arbitrary correlated induced supports. Those supports of the fixed diagnostic were neither enumerated nor excluded.

### Correlated support

There is a concrete reason not to extend the full-component exclusion to arbitrary supports uniformly over the incidence family. Every oriented bipartite graph \(H\), with each part of size at most \(h\ge1\), is an induced subgraph of the opposite component of

\[
D(3h,h+1)\otimes D(3h,h+1).
\]

Here \(D(v,k)\) has point vertices \([v]\), subset vertices \(\binom{[v]}k\), and the same membership/nonmembership orientation as the frozen factor. The following encoding proves the assertion and introduces no additional computed model.

Partition the \(3h\) ground points into \(h\) core points, \(h\) private markers, and \(h\) padding points. Give the two parts \(L,R\) of \(H\) injective core labels; the labels may overlap because their uses lie in different tensor coordinates. For each \(r\in R\), choose a subset \(S_r\) whose core points are exactly the labels of \(l\in L\) with \(l\to r\), whose sole marker is a distinct marker for \(r\), and whose remaining points are padding. If its core count is \(s\le h\), it needs exactly \(h-s\) padding points, so its total size is \(h+1\). Similarly choose \(T_l\) with core points exactly the labels of \(r\in R\) with \(r\to l\), a private marker for \(l\), and enough padding. Private markers make the \(S_r\) distinct and the \(T_l\) distinct.

Retain vertices \((l,T_l)\) for \(l\in L\) and \((S_r,r)\) for \(r\in R\). A forward product arc occurs precisely when \(l\in S_r\) and \(r\notin T_l\), that is, when \(l\to r\) belongs to \(H\) and \(r\to l\) does not. A reverse product arc occurs precisely when \(l\notin S_r\) and \(r\in T_l\). Since \(H\) is oriented, these are exactly its forward and reverse arcs. A nonedge produces neither product arc, and vertices corresponding to the same part of \(H\) have no arc between them. This proves the induced embedding.

The ambient factor is strongly connected: for distinct points \(p,q\), there exists an \((h+1)\)-subset containing \(p\) and excluding \(q\), giving \(p\to S\to q\), and every subset has both point predecessors and point successors. Choosing two or three distinct points and successive subsets containing the current point and excluding the next gives directed cycles of lengths four and six. Such subsets exist because \(1\le h+1\le3h-1\); consecutive subsets differ because one contains the next point while the preceding subset excludes it. Thus the factor has period two, including when \(h=1\). All retained product vertices lie in its single opposite-phase component. The complete encoding and its boundary case were independently checked during preparation of this note. This expressiveness statement does not resolve any correlated support of the fixed \(D(5,2)\) diagnostic.

## Reproduction

The finite domain was frozen before computation: exactly the two 225-vertex products above and their four full components, with no parameter scan or induced-support enumeration. The checker uses only the Python standard library and exact rational arithmetic. Run from the repository root:

~~~sh
uv run --no-project python research/ch77-counterexample/work/direction_phase_product_check.py
~~~

The [checker](direction_phase_product_check.py) writes [its deterministic result](direction_phase_product_check.json). It verifies the exact factor and component primal/dual certificates, positive support, all component orders and arc counts, and the partition into strongly connected components by forward and reverse reachability. Breadth-first searches from every vertex independently compute girth and produce directly checked directed-cycle witnesses. It also records adjacency and checker-source SHA-256 digests. The checker validates this finite diagnostic; the general phase and tournament results above rest on the supplied proofs.

The mechanism lost in this example is delayed common return: both factors already admit every even return length from four onward. Phase anticorrelation alone changes cover accounting, while the return spectrum fixes the girth at four.
