# Vuza tiling on 144 ambient points

The fixed tiling below gives a graph construction on 24 supported vertices with an exact fractional outneighborhood cover certificate. Every choice of eight pairwise disjoint translated tiles produces a loop, a digon, or a directed triangle. This is a structural exclusion of this construction, not an exclusion of arbitrary 24-vertex graphs.

The factorization, projection formula, short-cycle obstruction, and residual degree-seven count restriction were all derived before graph generation, LP, SAT, or other graph search for this construction. No computational exhaustion is used in the proof.

The construction was selected from the specialization \(n_1=2,n_2=3,n_3=4,p_1=2,p_2=3\) of Theorem 12 in [Jedrzejewski, *On the enumeration of Vuza canons*, arXiv:1304.6609v2](https://arxiv.org/html/1304.6609v2). The verification here is elementary and self-contained.

## Factorization

All sums in the ambient group are taken modulo 144. Put

\[
G=\mathbb Z_{144},\qquad
Q=\{0,4,8,9,13,17\}\subseteq\mathbb Z_{36},\qquad
K=4Q=\{0,16,32,36,52,68\}.
\]

Within \(\mathbb Z_{36}\), define

\[
C_0=\{0,2,12,14,24,26\},\qquad
C_1=\{0,3,6,18,21,24\}.
\]

The supported vertex set is

\[
P=4C_0\;\dot\cup\;(1+4C_1)\;\dot\cup\;(2+4C_1)\;\dot\cup\;(3+4C_1).
\]

Thus \(|P|=24\) and \(|K|=6\). The symbol \(\oplus\) below means that every group element has a unique representation as a sum of one element from each indicated factor.

**Proposition 1.** One has \(P\oplus K=G\), and both factors have trivial translation stabilizer.

**Proof.** First write

\[
Q=\{0,4,8\}\oplus\{0,9\},\qquad
C_0=\{0,2\}\oplus\{0,12,24\}.
\]

The sum \(\{0,4,8\}\oplus\{0,12,24\}\) is the subgroup \(4\mathbb Z_{36}\). The remaining sum \(\{0,9\}\oplus\{0,2\}=\{0,2,9,11\}\) contains exactly one representative of each residue class modulo 4. Therefore \(Q\oplus C_0=\mathbb Z_{36}\).

Similarly,

\[
C_1=\{0,3,6\}\oplus\{0,18\}.
\]

The sum \(\{0,9\}\oplus\{0,18\}\) is \(9\mathbb Z_{36}\), while \(\{0,4,8\}\oplus\{0,3,6\}\) contains exactly one representative of each residue class modulo 9. Indeed, its residues are \(0,3,6,4,7,1,8,2,5\). Hence \(Q\oplus C_1=\mathbb Z_{36}\). Applying these two factorizations in the four residue classes modulo 4 proves \(P\oplus K=G\).

For aperiodicity, the order of the translation stabilizer of a finite set divides its cardinality, because the set is a union of stabilizer cosets. A nontrivial stabilizer of either \(K\) or \(P\) must therefore contain an element of order 2 or 3. In \(\mathbb Z_{144}\), the corresponding prime-order subgroups contain 72 or 48, respectively. But \(0\in K\) and \(72,48\notin K\), so neither can stabilize \(K\). Also \(0\in P\), \(72\notin P\), \(1\in P\), and \(49\notin P\). Thus neither 72 nor 48 stabilizes \(P\). Both stabilizers are trivial. \(\square\)

## Supported graph and cover certificate

Choose a set \(T\subseteq G\) of \(r\ge1\) labels such that the translates \(t-K\), \(t\in T\), are pairwise disjoint. Define

\[
B=\mathop{\dot\bigcup}_{t\in T}(t-K),
\qquad
p\longrightarrow q\quad\Longleftrightarrow\quad
p,q\in P\text{ and }q-p\in B.
\]

For each label \(t\), let \(F_t:P\to P\) be determined by the unique equation

\[
p+t=F_t(p)+k_t(p),\qquad k_t(p)\in K.
\]

**Proposition 2.** Each \(F_t\) is a permutation of \(P\). The supported graph is regular of indegree and outdegree \(r\), and its fractional outneighborhood cover number is exactly \(24/r\).

**Proof.** The factorization \(P\oplus K=G\) implies

\[
(P-P)\cap(K-K)=\{0\}.
\]

Since \((-K)-(-K)=K-K\), the sums in \(P+(-K)\) are also distinct. Their number is 144, so \(P\oplus(-K)=G\). For any desired output \(q\in P\), the equation \(q-t=p-k\), with \(p\in P\) and \(k\in K\), therefore has a unique solution. This is exactly a unique predecessor for \(F_t\).

For a fixed source, two different labels cannot produce the same target: the resulting difference \(q-p\) would belong to two of the disjoint sets \(t-K\). The same argument applies to incoming edges. The union of the \(r\) permutation relations consequently has exactly \(r\) distinct outgoing and incoming edges at every vertex.

For clarity, define the fractional cover problem by

\[
\tau(D)=\min\left\{\sum_{q\in P}w_q:
w_q\ge0,\quad
\sum_{q\in N^+(p)}w_q\ge1\ \text{for every }p\in P\right\}.
\]

The uniform vector \(w_q=1/r\) is feasible and has total \(24/r\). Conversely, summing all 24 cover inequalities and using indegree \(r\) gives \(r\sum_qw_q\ge24\). Thus \(\tau(D)=24/r\). \(\square\)

A label produces a loop if and only if \(t\in K\). Indeed, \(F_t(p)=p\) forces \(t=k_t(p)\in K\), and if \(t\in K\), uniqueness makes \(F_t\) the identity on all of \(P\).

These induced maps need not be a group action. For a path with labels \(t_0,\ldots,t_{\ell-1}\), the exact return identity is

\[
p_\ell-p_0=\sum_{j=0}^{\ell-1}t_j-\sum_{j=0}^{\ell-1}k_{t_j}(p_j).
\]

The carries depend on the evolving state; arbitrary choices of elements of \(K\) do not suffice to realize a path.

## Residue class and internal label

Write \(P_i=P\cap(i+4\mathbb Z_{144})\), so each \(P_i\) contains six vertices. Let

\[
m_e=|\{t\in T:t\equiv e\pmod4\}|,
\qquad e\in\{0,1,2,3\}.
\]

A label of residue \(e\) maps \(P_i\) bijectively to \(P_{i+e}\). Therefore every directional relation \(P_i\to P_{i+e}\) is regular in both outdegree and indegree, with degree \(m_e\). For \(t=4a+e\), the induced within-sheet increment is \(a+\lfloor(i+e)/4\rfloor\); the carry must be retained when different residue classes are compared.

**Lemma 3.** Every label \(t\equiv0\pmod4\) produces a directed cycle of length at most 3. Hence a loop-, digon-, and triangle-free graph from this tiling must have \(m_0=0\).

**Proof.** Write \(t=4a\), with \(a\in\mathbb Z_{36}\). On any sheet the map is obtained from the unique decomposition \(c+a=c'+q\), with \(q\in Q\).

First parameterize \(C_0\) by

\[
c=12u+2v,\qquad u\in\mathbb Z_3,\quad v\in\{0,1\},
\]

and write \(q=4h+9j\), with \(h\in\{0,1,2\}\), \(j\in\{0,1\}\). Reduction modulo 4 gives

\[
2v+a\equiv2v'+j\pmod4.
\]

Thus \(j\equiv a\pmod2\) and

\[
v'\equiv v+\left\lfloor\frac a2\right\rfloor\pmod2.
\]

If \(a\equiv0\) or \(1\pmod4\), each three-point fiber of \(v\) is preserved. The permutation on such a fiber has a cycle of length at most 3. It remains to consider \(a\equiv2,3\pmod4\).

On \(C_1\), use the unique coordinates

\[
c=3i+18z,\qquad i\in\{0,1,2\},\quad z\in\mathbb Z_2.
\]

Reduction of \(c+a=c'+4h+9j\) modulo 3 fixes \(h\) to be the representative of \(a\bmod3\) in \(\{0,1,2\}\). Define

\[
d=\frac{a-4h}{3}\pmod{12},
\]

using its representative in \(\{0,\ldots,11\}\). After division by 3, the projection equation becomes

\[
i+6z+d\equiv i'+6z'+3j\pmod{12}.
\]

If \([x]_3\) denotes the representative of \(x\bmod3\) in \(\{0,1,2\}\), the unique solution is

\[
i'=[i+d]_3,\qquad
z'=z+\left\lfloor\frac{i+d}{6}\right\rfloor\pmod2.
\]

To check the second formula explicitly, put \(L=\lfloor(i+d)/3\rfloor\). The remaining equation is \(2(z'-z)+j\equiv L\pmod4\). Thus \(j\equiv L\pmod2\), and \(z'-z\equiv\lfloor L/2\rfloor=\lfloor(i+d)/6\rfloor\pmod2\). Changing the representative of \(d\) by 12 does not change the map.

Since \(3d\equiv a\pmod4\), one has \(d\equiv-a\pmod4\). Our remaining cases therefore have

\[
d\in\{1,2,5,6,9,10\}\pmod{12}.
\]

For \(d=6,9\), the coordinate \(i\) is fixed, so the map permutes each two-point fiber and has a cycle of length at most 2. For \(d=1,2,5,10\), the quotient map cycles through all three values of \(i\). Its third iterate changes \(z\) by

\[
\sum_{i=0}^{2}\left\lfloor\frac{i+d}{6}\right\rfloor
=0,0,2,4,
\]

respectively. All four values are even. The third iterate is therefore the identity, yielding a directed 3-cycle on this sheet. This exhausts every \(a\). \(\square\)

## Three-sheet obstruction

The following lemma is independent of the particular tiling.

**Lemma 4.** Let \(A,B,C\) be disjoint sets of six vertices. Assume all six directional bipartite relations are regular in both indegree and outdegree, with

\[
d(A\to B)=d(B\to C)=3,
\]

\[
d(B\to A)=d(C\to B)=b\ge2,
\qquad
d(A\to C)=d(C\to A)=c\ge2.
\]

Then the graph contains a digon or a directed triangle.

**Proof.** Suppose neither exists. For \(x\in A\) and \(z\in C\), put

\[
U_x=N^+(x)\cap B,\qquad V_z=N^-(z)\cap B.
\]

Both sets have size 3. If \(z\to x\), triangle-freeness requires \(U_x\cap V_z=\varnothing\), so they are complementary triples.

Consider the undirected bipartite support of the relation \(C\to A\). Within each connected component, all sets \(U_x\) on its \(A\)-side are equal: two \(A\)-vertices sharing a \(C\)-neighbor have the same complement of \(V_z\), and this propagates along paths. Each component contains equally many \(A\)- and \(C\)-vertices, because the relation is \(c\)-regular on both sides. Each side has at least \(c\ge2\) vertices.

Fix any \(y\in B\). Its three inneighbors in \(A\) must be a union of entire component sides, since membership of \(y\) in \(U_x\) is constant within a component. A sum of positive component sizes, each at least 2, can equal 3 only by selecting a single component of size 3. The remaining three \(A\)-vertices must also form a single component, because they cannot split into component sizes of at least 2. Thus there are exactly two components, with sides \(A_i,C_i\), \(i\in\{0,1\}\), each a triple.

Let \(B_i\) be the common value of \(U_x\) for \(x\in A_i\). The sets \(B_0,B_1\) are disjoint: otherwise a vertex in their intersection would receive six edges from \(A\), contradicting its indegree 3. Hence they partition \(B\). The complement relation gives the complete directed relations

\[
A_i\to B_i,\qquad B_{1-i}\to C_i.
\]

Digon-freeness therefore confines the reverse relations to \(C_i\to B_i\) and \(B_i\to A_{1-i}\). For any \(z\in C_i\) and \(x\in A_{1-i}\), the outneighbors of \(z\) in \(B_i\) and the inneighbors of \(x\) in \(B_i\) each number \(b\ge2\). Since \(|B_i|=3\), the two sets intersect. There is a path \(z\to y\to x\), and triangle-freeness forbids \(x\to z\).

Consequently every edge from \(A_i\) to \(C\) must end in \(C_i\). The reverse relation \(C\to A\) also stays within these paired triples by the component definition. At any vertex of \(A_i\), the incoming and outgoing neighbor sets inside \(C_i\) are disjoint and each has size \(c\). This requires \(2c\le3\), contradicting \(c\ge2\). \(\square\)

## Degree-eight exclusion

**Theorem 5.** No selection of eight pairwise disjoint translates \(t-K\) produces a supported graph of directed girth at least 4.

**Proof.** Assume such a graph exists. Lemma 3 gives \(m_0=0\). Digon-freeness between opposite residue classes gives \(2m_2\le6\), and digon-freeness between consecutive residue classes gives \(m_1+m_3\le6\). Since \(m_1+m_2+m_3=8\), it follows that \(m_2\ge2\).

Take an edge from \(P_2\) to \(P_0\), which exists because \(m_2>0\). The outneighbors of its endpoint in \(P_1\) and the inneighbors of its starting point in \(P_1\) each number \(m_1\). Their intersection would close a directed triangle, so \(2m_1\le6\). Using the intermediate class \(P_3\) in the same argument gives \(2m_3\le6\).

Thus each of \(m_1,m_2,m_3\) is at most 3, and their sum is 8. The only possibilities are

\[
(m_1,m_2,m_3)\in\{(3,2,3),(3,3,2),(2,3,3)\}.
\]

If \(m_1=3\), apply Lemma 4 to \((A,B,C)=(P_0,P_1,P_2)\), with \(b=m_3\) and \(c=m_2\). Both are at least 2. If \(m_3=3\), apply the lemma to \((A,B,C)=(P_2,P_1,P_0)\), with \(b=m_1\) and \(c=m_2\). These applications cover all three possibilities and give a contradiction. \(\square\)

At degree eight, Proposition 2 would give the competitive cover value \(24/8=3\), but Theorem 5 forces a cycle of length at most 3. No degree-eight SAT instance is needed to establish this exclusion.

## Residual degree-seven case

For seven labels, the same reasoning gives

\[
m_0=0,\qquad 1\le m_2\le3,\qquad m_1,m_3\le3,
\qquad m_1+m_2+m_3=7.
\]

The six initially possible triples are

\[
(m_1,m_2,m_3)\in
\{(3,1,3),(2,2,3),(3,2,2),(1,3,3),(2,3,2),(3,3,1)\}.
\]

Lemma 4 excludes \((2,2,3)\) and \((3,2,2)\). The residual possibilities are exactly the following necessary count patterns:

\[
(m_1,m_2,m_3)\in
\{(3,1,3),(1,3,3),(2,3,2),(3,3,1)\}.
\]

No existence assertion is made for any of them. A triangle-free degree-seven graph would have exact uniform cover value \(24/7\), matching the same-order, same-degree reference \(C_{24}(1,\ldots,7)\). A degree-seven graph of girth 4 would not be a Caccetta–Häggkvist counterexample; any returned object's actual girth must be checked independently.

The exact degree-six control is \(T=P_1\). Since \(P_1\oplus(-K)=1+4\mathbb Z_{144}\), its six translates partition that residue class, and the supported graph has every edge from \(P_i\) to every vertex of \(P_{i+1}\). It has degree 6, directed girth 4, and exact cover value 4. This control and any degree-seven diagnostic use the one fixed tiling above; no extension to other tilings is part of this note.

## Review status

The factorization, aperiodicity, and internal-label arithmetic were independently derived by the tiling auditor. The three-sheet lemma was independently derived and checked by the graph-trade auditor and its reviewer. Both auditors subsequently read the complete assembled note and returned a passing review of every mathematical section, including the projection arithmetic, degree-eight exclusion, four residual degree-seven patterns, and degree-six control. The research lead also independently checked the complete proof and reread the cited primary-source specialization. The minor requirement \(r\ge1\) was made explicit in the construction. These reviews used symbolic derivation and source reading, without graph generation or computational search.
