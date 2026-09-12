# Unique positive covers with a light cut at every root

2026-09-12. A strictly positive optimal outgoing cover need not have any root whose rooted cycle-packing capacity reaches one. This remains false when the adjacency is invertible and the primal and dual optima are both unique and strictly positive. The constructions below also combine those properties with actual girth four and cover below four. They do not reach the counterexample threshold, which is cover at most three at that girth.

The two operations are a complete cyclic connection of four copies and an independent-fiber expansion with one supported permutation removed. The first reduces a regular graph's cover below four while preserving its integer distance from the girth-four CH boundary. The second enforces invertibility and uniqueness, at a small increase in cover. For the actual-girth-four constructions considered here, neither operation supplies a first counterexample from a graph already satisfying that CH bound. The general expansion can increase girth; this boundary statement is not asserted for arbitrary inputs whose actual girth changes.

## Positive optimality and minimality

For the adjacency matrix \(A\) of a finite loopless digraph, the outgoing cover and its dual are

\[
\tau(A)=\min\{\mathbf1^Tx:Ax\ge\mathbf1,\ x\ge0\}
=\max\{\mathbf1^Ty:A^Ty\le\mathbf1,\ y\ge0\}.
\tag{1}
\]

The matrix is square. A strictly positive feasible vector \(x\) is an extreme point precisely when \(A\) is invertible and \(Ax=\mathbf1\). Indeed, no nonnegativity constraint is active at \(x>0\), so extremality requires all \(n\) row constraints to be active and independent. The converse follows from those \(n\) independent equalities.

For such an extreme point, optimality is equivalent to

\[
y=A^{-T}\mathbf1\ge0.
\]

Necessity follows from dual attainment and complementary slackness: every positive primal coordinate forces the corresponding dual column inequality to equality. Sufficiency is the matching primal–dual objective certificate.

Moreover, a strictly positive optimum is unique if and only if

\[
A\text{ is invertible},\qquad
x=A^{-1}\mathbf1>0,\qquad
y=A^{-T}\mathbf1>0.
\tag{2}
\]

For necessity, uniqueness first implies extremality. If the resulting nonnegative dual has \(y_i=0\), then, for sufficiently small \(\varepsilon>0\),

\[
x_\varepsilon=x+\varepsilon A^{-1}e_i>0,\qquad
Ax_\varepsilon=\mathbf1+\varepsilon e_i,\qquad
\mathbf1^Tx_\varepsilon=\mathbf1^Tx+\varepsilon y_i=\tau(A).
\]

This is a distinct optimum, a contradiction. Conversely, if (2) holds, any optimal feasible \(z\) satisfies

\[
0=\mathbf1^Tz-\tau(A)=y^T(Az-\mathbf1).
\]

All row slacks are nonnegative and \(y>0\), so \(Az=\mathbf1\), whence \(z=x\). Applying the same argument to dual slacks and \(x>0\) gives uniqueness of the dual as well.

For a strictly positive optimum, being support-minimal among optimal vectors of the **same full row system** is equivalent to this uniqueness. Its support is the whole vertex set, so support minimality says that no optimum has a zero coordinate. The optimal face is compact because its coordinates are nonnegative and sum to \(\tau(A)\). If that face were not a singleton, it would have at least two extreme points. They are extreme points of the feasible polyhedron; at most one can be strictly positive, by the preceding invertibility argument. Thus one would have a zero coordinate, a contradiction.

This does not establish minimum order among graphs or among proper induced subgraphs with a given girth and cover threshold. A cover on a proper induced subgraph need not cover the removed vertices' rows when extended by zero. The stronger order-minimality condition in the [minimum-core reduction](direction_core.md) remains distinct.

## Existing countercontrol

Mader's regular counterexample already disproves the unrestricted positive-optimum claim. The [previous source reconstruction](direction_mader_source.md#明确邻接规则) specializes his construction to a loopless graph with

\[
n=42,\qquad d^+=d^-=8,\qquad g=2,\qquad c_v\le7\quad\text{for every }v.
\]

The original regular-cycle-packing counterexample is also recorded in [Steiner's Theorem 4 and its \(k=2\) specialization](https://arxiv.org/html/2604.13700v2). With \(x=y=\mathbf1/8\), both programs in (1) have value \(21/4\). The [weighted rooted-cut identity](direction_balance_transfer.md#不要求平衡的局部-menger-接口) gives

\[
\lambda_v(x)=\frac{c_v}{8}\le\frac78<1
\quad\text{for every }v.
\]

The use of a regular graph here constructs a counterexample to the proposed universal statement; it does not impose an indegree assumption on CH candidates. The following operation removes the possible objection that this positive optimum need not be unique.

## Invertible expansion

Let \(D\) be a finite loopless \(r\)-in/outregular digraph on \(n\) vertices, where \(r\ge1\). Suppose every root \(v\) has a hitting set

\[
S_v\subseteq V(D)\setminus\{v\},\qquad |S_v|\le r-1,
\]

for all directed cycles through \(v\). Let \(A\) be its adjacency matrix.

There is a permutation matrix \(P\) supported in \(A\). To prove this, form the bipartite graph whose left and right copies of the vertices represent tails and heads. For any left set \(X\), its \(r|X|\) incident edges end in its right neighborhood, which receives at most \(r|N(X)|\) edges. Thus \(|N(X)|\ge|X|\), and Hall's theorem supplies a perfect matching.

For an integer \(t\ge2\), define

\[
B=A\otimes J_t-P\otimes I_t,
\tag{3}
\]

where \(J_t\) is the all-ones matrix. In graph terms, replace every vertex \(v\) by \(t\) independent copies \((v,i)\). Each old arc supplies every arc between the corresponding fibers. For the one matching arc \(v\to p(v)\), omit just the \(t\) arcs \((v,i)\to(p(v),i)\).

Because \(P\le A\), every entry of \(B\) is zero or one. Old loops are absent, so there are no arcs within a fiber and no new loops. Exactly one outgoing and one incoming arc are removed at each new vertex. Hence the new graph has

\[
N=tn,\qquad d^+=d^-=R=tr-1.
\tag{4}
\]

### Invertibility

Decompose the vector space into vectors constant on every fiber and vectors whose coordinates sum to zero within each fiber. Both spaces are invariant under \(B\). On the first, its action is \(tA-P\). On the second, the \(J_t\) term vanishes and its action is \(-P\otimes I\), which is invertible.

The remaining block is invertible over the rationals because

\[
\det(tA-P)\equiv\det(-P)=\pm1\pmod t.
\tag{5}
\]

Since \(t\ge2\), the integer determinant cannot be zero. This argument requires no invertibility assumption on \(A\).

By (4),

\[
\widetilde x=\widetilde y=\frac1{tr-1}\mathbf1
\tag{6}
\]

are strictly positive primal and dual certificates with equal objective

\[
\tau(B)=\frac{tn}{tr-1}.
\tag{7}
\]

Invertibility and (2) make both optima unique. In particular, every vertex belongs to the unique optimal support.

### Rooted cut

For a root \((v,i)\), use

\[
\widetilde S_{(v,i)}=S_v\times\{0,\ldots,t-1\}.
\tag{8}
\]

This excludes the root. A directed cycle through \((v,i)\) avoiding (8) would project to a positive-length closed walk through \(v\) in \(D-S_v\). Such a walk contains a directed simple cycle through \(v\): first stop at its first return to \(v\), then remove segments between repeated internal vertices. This contradicts the definition of \(S_v\). The argument allows other copies of \(v\) on the lifted cycle and does not identify their capacities.

Consequently, with the unique weights (6),

\[
\lambda_{(v,i)}(\widetilde x)
\le\widetilde x(\widetilde S_{(v,i)})
\le\frac{t(r-1)}{tr-1}<1.
\tag{9}
\]

Thus uniqueness, invertibility, positive primal and dual vectors, and support minimality within the full row system do not force a root with \(\lambda_v\ge1\). For the 42-vertex degree-eight countercontrol and \(t=2\), (3) gives 84 vertices, degree 15, unique cover \(28/5\), and every rooted cut weight at most \(14/15\).

### Girth and limitation

Every directed cycle of \(B\) projects to a positive-length closed walk of the same length in \(D\). That walk contains a directed cycle, so

\[
g(B)\ge g(D).
\tag{10}
\]

If \(D\) has a directed four-cycle, assigning alternating clone labels zero and one around that cycle gives a four-cycle of \(B\). Every selected arc has unequal clone labels, so none of the deletions in (3) removes it. In particular, \(g(D)=4\) implies \(g(B)=4\).

This operation increases covering mass:

\[
\frac{tn}{tr-1}-\frac nr
=\frac{n}{r(tr-1)}>0.
\tag{11}
\]

It establishes the stronger optimality property; it is not a covering improvement. No general strong-connectivity preservation claim is made: even a directed even cycle with \(P=A\) and \(t=2\) can split into components. No minimum graph-order conclusion follows from the unique positive optimum.

## Four-copy construction

Let \(F\) have order \(n\), in/outdegree \(r\), girth at least four, and a rooted hitting set of size at most \(r-1\) at every vertex. Form \(G=C_4[F]\): retain the internal arcs of four disjoint copies \(F_0,\ldots,F_3\), and add all arcs from \(F_i\) to \(F_{i+1}\), with subscripts modulo four. These are all the arcs.

Every vertex has \(r\) internal and \(n\) external neighbors in each direction. A cycle contained in a fiber has length at least four. Any other cycle must make a positive multiple of four transitions between fibers, so it also has length at least four. Selecting one vertex in each fiber gives a four-cycle. Hence

\[
|G|=4n,\qquad d_G^+=d_G^-=n+r,\qquad g(G)=4.
\tag{12}
\]

For a root \(v\in F_i\), take its old internal cut together with the entire next fiber \(F_{i+1}\). A cycle staying in \(F_i\) hits the internal cut. A cycle leaving that fiber must enter \(F_{i+1}\), so it hits the second part. These parts are disjoint and avoid the root, giving

\[
|S_v(G)|\le(r-1)+n,
\qquad
\lambda_v\!\left(\frac{\mathbf1}{n+r}\right)
\le\frac{n+r-1}{n+r}<1.
\tag{13}
\]

Uniform primal and dual vectors certify

\[
\tau(G)=\frac{4n}{n+r}<4.
\tag{14}
\]

This alone does not establish uniqueness. Its exact effect on the girth-four integer slack is

\[
|G|-3d_G^+=4n-3(n+r)=n-3r.
\tag{15}
\]

Thus (14) reaches cover at most three precisely when \(n\le3r\), in which case the original \(F\), already of girth at least four, was itself a CH counterexample. The operation cannot create a first such counterexample.

## Fixed combination

The [explicit regular parent and degree-supplement construction](direction_positive_cut_lex.md) supplies

\[
|F|=594,\qquad d_F^+=d_F^-=100,\qquad
g(F)=4,\qquad c_v(F)\le99\quad\text{for every }v.
\]

Applying (12)–(15) gives the explicit rule for \(G\) with

\[
|G|=2376,\qquad d_G^+=d_G^-=694,\qquad
\tau(G)=\frac{1188}{347},\qquad
g(G)=4,\qquad |S_v(G)|\le693.
\]

The positive uniform optima of these particular \(F\) and \(G\) are not unique. The regularization contains independent \(T\) sets with repeated columns and repeated rows. For two vertices \(a,b\) in the same such set, \(e_a-e_b\) is a zero-sum null direction. Small perturbations of the uniform cover along it stay positive, preserve every row sum and preserve the objective. The repeated-column relation survives the complete outer connections, as does the corresponding dual relation for repeated rows. This is the singularity that the next operation removes.

Apply (3) to this \(G\) with \(t=2\). Any supported permutation has the proved properties; the fixed realization uses the explicit outer permutation

\[
p(j,v)=(j+1\bmod4,v),
\]

which is supported by the complete arcs to the next outer fiber. The resulting graph \(H\) has

\[
\boxed{
|H|=4752,\quad d_H^+=d_H^-=1387,\quad g(H)=4,\quad
x_H=y_H=\frac1{1387}\mathbf1,
\quad\tau(H)=\frac{4752}{1387}<4.
}
\tag{16}
\]

Both displayed optimal vectors are unique. Every root has an explicitly defined hitting set of at most \(2\cdot693=1386\) vertices, of weight at most \(1386/1387<1\). The four-cycles established for \(G\) lift by alternating clone labels, proving the actual girth in (16), not merely a lower bound.

The numerical boundary comparison is exact:

| Graph | Order | In/outdegree | Exact cover | Integer slack \(N-3R\) |
| --- | ---: | ---: | ---: | ---: |
| \(F\) | 594 | 100 | \(297/50\) | 294 |
| \(G=C_4[F]\) | 2376 | 694 | \(1188/347\) | 294 |
| \(H\) | 4752 | 1387 | \(4752/1387\) | 591 |

In general the second operation changes that slack by

\[
(tn)-3(tr-1)=t(n-3r)+3.
\tag{17}
\]

For (16), \(\tau(H)=3+591/1387>3\), and \(\lceil4752/1387\rceil=4=g(H)\). It is not a CH counterexample. It is an exact construction satisfying the proposed intermediate conjunction, even with unique positive primal and dual optima, without a minimum-order or new extremal-benchmark claim.

## Analytic continuation

The same formulas give an analytic family; no further graph is generated for this corollary. Starting from the fixed \((594,100)\) parent, apply the four-copy operation \(k\ge1\) times before applying (3) once with \(t=2\). Before the final expansion, the order and degree are

\[
n_k=594\cdot4^k,\qquad
r_k=100+594\frac{4^k-1}{3}=198\cdot4^k-98.
\]

Every stage still has actual girth four and rooted cuts of size at most its degree minus one, by (12)–(13). After the expansion, write the order and degree as \(N_k,R_k\). Then

\[
N_k=1188\cdot4^k,\qquad
R_k=396\cdot4^k-197,\qquad
N_k-3R_k=591.
\tag{18}
\]

The adjacency is invertible, both uniform optima are uniquely positive, and

\[
g=4,\qquad
\lambda_v\le1-\frac1{R_k}\quad\text{for every root},\qquad
\tau=3+\frac{591}{R_k}\longrightarrow3^+.
\tag{19}
\]

Thus these positivity, uniqueness and strict rooted-cut properties cannot force a fixed positive lower bound on \(\tau-3\). They remain compatible with CH at every stage: the slack in (18) is positive. The corollary selects no iteration run, parameter scan or new extremal benchmark.

The guaranteed cut margin \(1/R_k\) tends to zero. This corollary does not settle the different question obtained by prescribing a positive cut margin independent of the degree.

## Induced comparison

The fixed realization contains a much smaller graph with a lower ordinary cover. In each outer phase \(j\), select the original four-cycle vertices labeled \(100,101,102,103\) in the regular parent \(F\), and keep only clone label \(j\bmod2\). Denote the resulting 16-vertex induced graph by \(K\), relabeling its vertices as \((j,a)\), where \(a\in\mathbb Z_4\) specifies the selected inner-cycle vertex.

The selected internal four-cycle arcs survive because the fixed permutation \(p\) uses only outer arcs. All arcs between consecutive selected outer phases survive because their clone labels are different, while (3) deletes only arcs with equal clone labels. There are no other arcs between the selected vertices. Thus the exact adjacency of \(K\) is

\[
(j,a)\to(j,a+1),\qquad
(j,a)\to(j+1,b)\quad\text{for every }b\in\mathbb Z_4,
\tag{20}
\]

with coordinates modulo four. It is \(C_4[C_4]\), the already used [nested four-cycle control architecture](direction_construction_proposal.md#certificate). It has in/outdegree five, girth four and exact ordinary cover \(16/5\), certified by uniform primal and dual weights \(1/5\). Its integer slack is \(16-3\cdot5=1\). This is a retained comparison, not a new benchmark.

It does not satisfy the strict rooted-cut condition under its own optimal weights. Through any root \((j,a)\), take its internal four-cycle and the four outer cycles

\[
(j,a)\to(j+1,b)\to(j+2,b)\to(j+3,b)\to(j,a),
\qquad b\in\mathbb Z_4.
\tag{21}
\]

Their interiors are disjoint and use all 15 other vertices. Assigning weight \(1/5\) to each of these five cycles gives rooted packing mass one. The root's five outneighbors are a hitting set of weight one, so

\[
\lambda_v(\mathbf1/5)=1\quad\text{for every }v\in K.
\tag{22}
\]

These optimal weights are unique. The positive uniform dual makes every optimal row tight, so the equations are \(x_{j,a+1}+\sum_bx_{j+1,b}=1\). Each phase therefore has constant weight \(q_j\), with \(q_j+4q_{j+1}=1\). For \(d_j=q_j-1/5\), four successive equations give \(d_j=256d_j\), whence \(d_j=0\). Changing optimal weights on this induced graph cannot restore the strict cut condition.

The better cover of this induced graph does not contradict uniqueness of the full graph's optimum \(4752/1387\). The induced graph has only 16 row constraints; extending its weight vector by zero need not cover the omitted rows. Conversely, merely selecting this lower-cover support would lose the strict return-cut property established for the full graph. Both complete objects and their different verified properties should remain recorded; neither supplies a counterexample or selects a local repair.

## Structural distinction

The fixed \(H\) is not vertex-transitive and therefore is not a circulant. This follows from exact rooted four-cycle counts, without an isomorphism search.

Every vertex of the original private-attachment graph \(H_3(4)\) lies on exactly one directed four-cycle. Initially this holds for the original \(C_4\). At each attachment stage, a mixed cycle that enters a private cycle and later returns to the old graph can have each such excursion replaced by one old arc. A mixed cycle of length four would therefore give a positive-length closed walk of length less than four in the old graph, which is impossible. The only new four-cycles are the private ones, each containing exactly its four new vertices. This proves the claim through both attachment stages, and reversal preserves it.

In the regular parent \(F\), a cycle leaving an internal copy of \(H_3(4)\) or its reverse must traverse the two regularization modules, using at least six arcs. Thus each internal vertex still lies on one four-cycle, while each \(T\) vertex lies on none.

In the final \(H\), any four-cycle is either internal to one outer phase or uses exactly four outer arcs. The latter type has the same count through every vertex. Index the \(1188\) vertices of each doubled outer phase by the common label \((v,b)\). Its adjacency to the next phase is

\[
M=J_{1188}-I_{1188},
\]

because the fixed permutation deletes precisely the arc to the same label in the next phase. A four-step outer walk closes at its starting vertex exactly when it is one of these outer four-cycles: its four vertices lie in different phases. The number through each fixed root is the corresponding diagonal entry of \(M^4\), namely

\[
K_4=\frac{1187^4+1187}{1188}.
\tag{23}
\]

Indeed, \(M\) has eigenvalue \(1187\) on constant vectors and eigenvalue \(-1\) on vectors whose coordinates sum to zero, giving the displayed diagonal directly.

The fixed permutation deletes only outer arcs, so one internal base four-cycle lifts in \(2^3=8\) ways through a fixed root clone, with the other three clone labels chosen independently. Using the recorded labeling, vertex \(200\) of \(H\) is clone zero of the regular-parent vertex \(100\), an internal vertex. Vertex \(400\) is clone zero of regular-parent vertex \(200\), a \(T\) vertex. Both lie in outer phase zero. Their rooted four-cycle counts are respectively

\[
K_4+8\qquad\text{and}\qquad K_4.
\tag{24}
\]

An automorphism preserves these counts, so it cannot take one of these vertices to the other. Every circulant is vertex-transitive under translations, proving the claimed structural distinction. This establishes a topology distinction, not an improved covering benchmark.

## Review and scope

The full-row LP minimality lemma and the construction (3)–(10) received independent algebraic review. The four-copy operation, its cuts, its girth and the slack identity were independently checked against the separate construction brief. The 16-vertex induced comparison and the exact rooted four-cycle distinction also received independent review. The analytic continuation follows the displayed recurrences and does not describe another run. The fixed parent and its degree supplement are supplied and reviewed in the linked construction note; no existence claim for arbitrary supplements is used here.

This note specifies finite adjacency and cut rules and proves their properties. It performs no adjacency scan, numerical optimization or solver run. The remaining counterexample problem concerns crossing the actual girth threshold, not merely making the optimum positive, unique or supported on every vertex.
