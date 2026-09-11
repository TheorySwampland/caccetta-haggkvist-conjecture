# Port routing through projective incidence complements

A concrete new incidence geometry gives a uniquely positive covering optimum \(523/48<11\) on 144 port states, before any wiring is chosen. A loopless wiring of girth at least twelve would expand to 1,569 vertices of exact outdegree 144 and would be a mother-conjecture counterexample. No such wiring has been constructed or searched. The exact transversal, neighborhood-union profiles, small routing control, and short-type-cycle obstructions below delimit this proposal; the favorable LP alone establishes no high-girth graph.

The ownership representation is the same row-permutation representation used earlier. The new construction chooses a block diagonal collection of explicit local transition matrices. Its neighborhood growth has small plateaus, and its unequal block types force two different vertex degrees for every wiring. It uses neither the frozen 50- or 48-row matrices nor a circulant, split, step modification, or neighboring permutation-lift base.

## Routing model and exact covering identity

Block \(i\) has \(d_i\) input-row identities and \(d_i\) output states \(V_i\). A binary local matrix \(B_i\) specifies which output states each input row may reach. A wiring is an arbitrary bijection \(\pi\) from all output-state owners to all input-row identities. If owner \(u\) receives row \(a\) of block \(i\), its outgoing neighborhood is the support of that local row inside \(V_i\).

Writing \(B=\operatorname{diag}(B_1,\ldots,B_m)\), the global adjacency matrix is \(A=PB\), where \(P\) is the row-permutation matrix of the wiring. Thus

\[
\tau(A)=\tau(B)=\sum_{i=1}^m\tau(B_i).
\]

The first equality follows because row permutation preserves all covering constraints; the second follows because the local programs have disjoint variables and rows. Local primal vectors concatenate without change, and a concatenated local dual is permuted with its assigned row. Every row demand is retained. Cycle geometry, in contrast, depends on the entire wiring: successive transitions can revisit a local block through different ports.

A wiring must independently avoid self-loops and all forbidden cycles. Neither matrix nonsingularity, balanced port counts, nor a favorable covering value implies this. No type-flow matrix or local labeling is proposed as a fixed restriction on a future full-family search.

## An explicit control beyond the block-cycle length

Take local matrices \(J_2-I_2\) and \(J_3-I_3\), so the five indexed rows are

\[
\{1\},\ \{0\},\ \{3,4\},\ \{2,4\},\ \{2,3\}.
\]

The hand-written ownership \((3,4,2,1,0)\) gives

\[
N^+(0)=\{2,4\},\quad
N^+(1)=\{2,3\},\quad
N^+(2)=\{3,4\},\quad
N^+(3)=\{0\},\quad
N^+(4)=\{1\}.
\]

This graph is strongly connected and has girth three, exceeding its two incidence blocks. Explicit cycles are \(0\to2\to3\to0\) and \(0\to4\to1\to3\to0\). Their lengths three and four show that the graph has no homomorphism to a directed cycle of length at least two. Its two outgoing degrees also rule out vertex transitivity.

The exact primal is \((1,1,1/2,1/2,1/2)\), and the exact dual is \((1/2,1/2,1/2,1,1)\). Both have total \(7/2\); all primal row sums and dual column sums equal one. The local matrices are nonsingular, so the positive primal is the unique optimum. Integer weights \((2,2,1,1,1)\) give demand two and total seven. Independent BFS, Boolean matrix, and weighted-expansion checks pass.

This is a routing control, not fractional progress. Its gap to the counterexample threshold is \(\tau-(g-1)=3/2\), and the previously verified girth-three value \(8/3\) is already smaller. The control establishes only that selective input/output routing can avoid being limited to the number of local blocks. It supplies no evidence of target girth twelve for the projective blocks below.

## Concrete local blocks

For \(q=3\) and four, define points as one-dimensional subspaces of \(\mathbb F_q^3\), represented by vectors whose first nonzero coordinate is one. Lines are the kernels of nonzero linear forms, with the same normalization. The checker implements \(\mathbb F_4=\mathbb F_2[a]/(a^2+a+1)\) directly; no external library or geometric data set is used.

There are \(d=q^2+q+1\) points and lines. Each line contains \(q+1\) points, each point belongs to \(q+1\) lines, and two distinct lines meet in one point. These statements follow from the dimensions of the corresponding linear subspaces and are also checked for the complete two finite instances.

Let \(B_q\) be the complement of line-point incidence: input line \(L\) may reach exactly the points outside \(L\). Each row and column then has \(q^2\) ones, and

\[
B_qB_q^{\mathsf T}=qI+(q^2-q)J.
\]

The Gram matrix has eigenvalue \(q^4\) on the constant vector and eigenvalue \(q\) on its orthogonal complement. In particular \(B_q\) is nonsingular. Uniform primal and dual vectors of value \(1/q^2\) give

\[
\tau(B_q)=\frac{q^2+q+1}{q^2}.
\]

These blocks have an exact geometric relation between their high local coverage, their excluded turns, and the intersections of those excluded turns. That relation supports the union profiles and short-cycle obstructions below; arbitrary dense matrices would not automatically have these properties.

## Parameter gate

Use three copies of \(B_3\), of order 13 and degree nine, and five copies of \(B_4\), of order 21 and degree sixteen. The total base order is

\[
3\cdot13+5\cdot21=144,
\qquad
\tau=3\frac{13}{9}+5\frac{21}{16}
=\frac{523}{48}
=11-\frac5{48}.
\]

The primal has value \(1/9\) on the 39 output states in the first three blocks and \(1/16\) on the other 105 states. The dual has those same values before wiring, then moves with the input rows. All coordinates remain positive. If another optimal primal existed, equality in

\[
\sum_v z_v-\tau=\sum_u y_u\big((Az)_u-1\big)
\]

would force every row constraint to be tight because every \(y_u>0\). Nonsingularity of \(PB\) then forces \(z\) to equal the stored primal. Thus the whole program has a unique full-support optimum under every wiring, with least coordinate denominator 144. No optimal primal can delete any vertex through zero-weight support reduction; deleting row demands would change the program.

Clearing denominators gives weight sixteen on the first 39 states and weight nine on the remaining 105 states. Every row has weighted outgoing sum exactly 144, and

\[
N=39\cdot16+105\cdot9=1569,
\qquad r=144,
\qquad\left\lceil\frac Nr\right\rceil=11.
\]

The exact acceptance gate is therefore a complete bijective ownership with no self-loop and no directed cycle of length at most eleven. A successful object would still require independent graph verification, exact primal/dual checks, and verification of the complete positive-weight expansion. The parameter arithmetic is not an achieved graph benchmark.

Every wiring has 39 outgoing rows of size nine and 105 of size sixteen, so the proposed mixed family is never vertex-transitive. Identical local blocks in a different family would not imply global vertex transitivity: that would depend on the wiring. No homomorphism to a directed cycle is imposed in the proposed family.

## Transversal and union profile

A point set meets every complement row of one block exactly when it is contained in no line. One or two points lie in a line, while three noncollinear points do not. Thus the minimum transversal of each block is exactly three, and the disjoint union of eight blocks has exact minimum transversal 24. The checker stores a full 24-point transversal and checks every row. In particular the size-eleven transversal obstruction is absent; this does not establish a valid ownership.

For either incoming or outgoing incidence unions, the exact local minimum over \(k\) selected columns or rows is

\[
f_q(k)=
\begin{cases}
0,&k=0,\\
q^2,&k=1,\\
q^2+q,&2\le k\le q+1,\\
q^2+q+1,&q+2\le k\le q^2+q+1.
\end{cases}
\]

For two or more selected lines, their common point set has size at most one. A concurrent set of at most \(q+1\) lines attains that one-point intersection; more lines cannot be concurrent. Taking complements gives the formula, and point-line duality gives the incoming version. The checker stores an attaining set for every local cardinality.

The exact global profile is the min-plus sum

\[
F(k)=\min_{k_1+\cdots+k_8=k}\sum_i f_{q_i}(k_i).
\]

Both directed neighborhood-union profiles retain these minima after any row wiring. The complete dynamic program is stored, including an attaining block allocation for every \(k\). In particular,

\[
F(9)=13,\qquad F(13)=13,\qquad F(21)=21.
\]

These plateaus do not make positive-radius balls stall: the root must also be counted before applying the neighborhood bound. Under target girth twelve, a universal lower bound for either incoming or outgoing positive balls is

\[
b_0=0,\qquad b_t=F(b_{t-1}+1),\qquad
(b_0,\ldots,b_{11})=(0,9,13,21,26,34,39,42,47,55,60,63).
\]

For radii \(a+b\le11\), the incoming and outgoing positive balls are disjoint and omit the root; an intersection would give a closed walk of length at most eleven. The largest lower-bound sum is \(b_a+b_b=73\), attained at \((a,b)=(5,6)\) and \((6,5)\), whereas 143 nonroot vertices are available. Thus this exact unweighted ball-collision screen fails to reject the family. It establishes no compatible sequence of minimizing neighborhoods and no high-girth wiring.

## Short-type-cycle obstruction

Let \(U_j\) be the owners of input rows from block \(j\), and let

\[
n_{ij}=|V_i\cap U_j|.
\]

Every type-count matrix has row and column margins \(d_i\). These counts lose the point-line compatibility information inside each block, so they can supply necessary conditions but not a high-girth witness.

For target girth at least four, every diagonal count satisfies \(n_{ii}\le2\). To see this, choose three internal owners if they exist. Their induced graph must be acyclic and has a sink \(w\). Looplessness and sinkhood put all three owner points on the excluded line of \(w\). Each other owner's distinct excluded line contains its own point and meets that line only there, so the two other owners point to each other, a digon. The checker verifies the corresponding finite three-point linear-incidence patterns independently.

A weaker bound using only absence of digons is \(n_{ii}\le3\). Four internal owners would require four diagonal incidences and at least one incidence for each of their six unordered pairs, hence at least ten ones in a \(4\times4\) line-point submatrix. Distinct lines intersect at most once, so its column counts satisfy \(\sum_j\binom{c_j}{2}\le6\), whereas ten ones require this sum to be at least eight. This closes every two-block choice from these \(q=3\) and \(q=4\) blocks already at girth three. For equal blocks of size \(d\) and degree \(r\), balanced margins give equal diagonal counts \(a\), and the cross-rectangle digon bound forces \(a\ge2r-d\): five for the 13-block and eleven for the 21-block. Mixed sizes would require the two diagonal counts to differ by eight. All contradict the upper bound three.

More generally, put \(t_i=q_i+1\), the number of excluded output states per local row. For opposite flows \(a=n_{ij}\) and \(b=n_{ji}\), absence of digons requires

\[
a\max(0,b-t_j)+b\max(0,a-t_i)\le ab.
\]

If a directed type cycle has at least \(t_i+1\) usable states at each of its types, selecting that many states at each type gives a positive-outdegree subgraph and therefore a cycle of length at most their total. For two types this rules out opposite flows \(a\ge t_i+1\), \(b\ge t_j+1\) whenever \(t_i+t_j+2<12\). This is an elementary sufficient condition for a short lifted type cycle, not a converse.

The stored balanced eight-type count control has zero diagonal and entries at most four. Between the three 13-types all counts are two. From 13-type \(i\) to 21-type \(j\), and conversely, the count is one for \(i=j\in\{0,1,2\}\) and two otherwise. Between the five 21-types all counts are four except the last pair, whose count is three. These margins are exactly 13 or 21, and this count matrix passes the diagonal and opposite-flow tests above. It supplies no particular point-line-compatible wiring of girth twelve. The balanced counts can be realized by some port bijection, and zero diagonal avoids loops, but digons and longer short cycles remain unchecked.

## Excluded simple realization

Sending every output state of a block to input rows of one whole destination block cannot work. The dimensions 13 and 21 satisfy \(21<2\cdot13\), so the positive column margins allow each destination only one whole predecessor. The resulting type map is a permutation preserving block sizes.

Along any such block cycle, two consecutive transitions reach every state of the destination block: the first step reaches \(q^2\) distinct owners, hence \(q^2\) distinct input lines in the next block, whose common intersection is empty because only \(q+1\) lines pass through any point. A type cycle of length at least two therefore gives a directed cycle of exactly that length; a loopless fixed block has a digon. The three 13-blocks force a cycle of length at most three, and the five 21-blocks have type cycles of length at most five. Whole-block cyclic wiring is thus excluded, rather than offered as a promising seed. Mixed dimensions prevent a single deterministic cycle through all eight types.

Another excluded special case is the ordinary nonbacktracking arc-state graph of an undirected graph of minimum degree at least two. Its local block at a vertex of degree \(d\) is \(J_d-I_d\), so its optimum is \(\sum_v d(v)/(d(v)-1)\), exceeding the number of underlying vertices. Its girth equals the underlying undirected girth, which is at most that vertex count. High undirected girth alone therefore cannot meet the fractional counterexample gate. The proposed projective matrices specify different turn restrictions and require genuine mixing of ports between block types.

## Normalized matrix and component gate

Let \(S=B\operatorname{diag}(x)\) and \(T=A\operatorname{diag}(x)=PS\). Every row and column of \(T\) sums to one, so it is doubly stochastic and has exactly the support of the wired graph. Row permutation preserves its singular values, which are

\[
1\quad(8\text{ times}),\qquad
\frac{\sqrt3}{9}\quad(36\text{ times}),\qquad
\frac18\quad(100\text{ times}),\qquad
\lVert T\rVert_F^2=8+\frac{36}{27}+\frac{100}{64}=\frac{523}{48}.
\]

Target girth twelve requires \(\operatorname{tr}(T^k)=0\) for \(1\le k\le11\), since all entries are nonnegative and a positive diagonal term records a closed walk. The fixed singular values and these vanishing moments give a precise unresolved analytic gate; they have not yielded a contradiction. Singular values do not determine the eigenvalues of an arbitrary wiring.

There is one exact classification. Both \(SS^{\mathsf T}\) and \(S^{\mathsf T}S\) equal a block matrix \(G\) with local blocks

\[
G_q=\frac{qI+(q^2-q)J}{q^4}.
\]

Consequently \(T\) is normal exactly when \(PGP^{\mathsf T}=G\). The positive off-diagonal entries of \(G\) recover its whole blocks, and its diagonal entries \(1/q^2\) distinguish their types. Thus normality is equivalent to whole-block wiring between equal types, already excluded above. Every target wiring must be nonnormal.

Doubly stochastic cut balance also implies that no arc runs between different strongly connected components: a source component in the condensation has no incoming flow and hence no outgoing flow, and the argument repeats after removing it. Each component is a union of whole output blocks. Indeed, if it contains a point of block \(j\), it contains all \(q_j^2\) predecessors of that point. Their distinct excluded lines have empty common intersection because \(q_j^2>q_j+1\), so the union of their outgoing neighborhoods is the whole block \(j\).

A component containing \(s\) blocks has girth at most \(3s-1\). To prove this, choose an owner \(u\) and a noncollinear triple in every block so that the resulting \(3s\)-point transversal contains \(u\) and at least two of its outgoing neighbors. If the row of \(u\) targets another block, that block admits a noncollinear triple outside its excluded line. If it targets its own block, looplessness puts \(u\) on the excluded line, and two points outside that line can be chosen noncollinear with \(u\). Every selected owner has an outgoing neighbor in the transversal, while \(u\) has at least two. A digraph on \(3s\) vertices with these properties has a cycle shorter than \(3s\): if its shortest cycle were spanning, the additional outgoing arc from \(u\) would shorten it.

Target girth twelve therefore requires at least five blocks per component. Since there are eight blocks, every target must be strongly connected. The balanced type-count control already has connected positive type flows, so all its realizations have one component; this is a connectivity consequence, not a short-cycle test or a target witness.

## Decision and record

The unresolved constructive question is whether port-level mixing can suppress all cycles through length eleven while retaining these local projective complements. A target must be strongly connected and nonnormal. The exact low-order type tests pass for one balanced count matrix, but their loss of internal point-line information is substantial. No large wiring search is justified merely by the expansion profile, the denominator, or the control's aperiodicity. The normalized moment condition or a stronger return-path compatibility obstruction provides a concrete next analytic gate. This batch ends without a target solver proposal or an automatic extension to a target search.

[direction_alternative.py](direction_alternative.py) and [direction_alternative.json](direction_alternative.json) retain both complete local geometries, all 144 indexed target rows and rational weights, exact union profiles and witnesses, the balanced type-count control, and the full small control graph and verification. The finite diagnostic took approximately 0.010 seconds. It made no solver call, target wiring trial, random outer scan, or permutation enumeration. The earlier two-block \(J_3-I_3\), \(J_4-I_4\) toy idea was rejected analytically before any computation; it is not a positive control or a retained target.

Reproduce only the exact diagnostic from the research unit with:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_alternative.py
```

All claims here are derived from the displayed constructions and finite field arithmetic; no unverified external theorem is used to assert feasibility or exclusion of the eight-block family.
