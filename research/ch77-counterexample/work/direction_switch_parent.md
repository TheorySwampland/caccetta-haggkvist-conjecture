# Parent obstruction for directed block reflection

Two analytic obstructions narrow the [strict-gain reflection criterion](direction_switch_gain.md). First, an invertible parent without digons or directed triangles and with a strictly positive tight primal cannot satisfy that strict-gain criterion when its reflected and outside blocks have equal size. Equal-sized invertible parents themselves can exist. Second, the natural twelve-vertex, three-outregular, four-vertex-block parent cannot produce any strict gain when it has a tight nonnegative dual. The second statement does not assume invertibility and does not restrict certificate denominators. No graph search or numerical experiment was run for this note.

The obstruction concerns the particular reflection construction, not the Caccetta–Häggkvist conjecture or arbitrary twelve-vertex graphs. A qualifying parent for the sufficient strict-gain lemma remains unconstructed.

## Equal block size

Write

\[
A=\begin{pmatrix}0&B\\C&D\end{pmatrix},\qquad Q=\frac2kJ-I,
\]

where the independent reflected block has positive even size \(k\), every column of \(B\) and row of \(C\) has size zero, \(k/2\), or \(k\), and the graph has no directed cycles of length two or three. Suppose the outside block also has size \(k\), \(A\) is invertible, and \(Ax=\mathbf1\) with \(x>0\).

Both square matrices \(B\) and \(C\) must be invertible. A zero column of \(B\) is impossible. A full column \(B_j=\mathbf1\) would make \(B^{-1}\mathbf1=e_j\), contrary to strict positivity when \(k\ge2\). Therefore every column of \(B\) is a half-set. Every row of \(C\) is nonzero by invertibility. Absence of digons then makes it the complementary half-set of the corresponding column of \(B\).

For outside vertices \(u,v\), an arc \(u\to v\) would create a directed triangle if \(B_u\cap C_v\ne\varnothing\). Thus such an arc requires \(B_u\subseteq B_v\), and the equally sized half-sets must coincide. Distinct columns of an invertible \(B\) cannot coincide. Consequently \(D=0\).

The unique tight dual on the reflected block is now

\[
y_X=B^{-\mathsf T}\mathbf1=\frac2k\mathbf1,
\]

so reflection cannot make one of its coordinates negative. Together with the existing dimension obstruction, a qualifying invertible parent requires the strict inequality \(|Y|>|X|\). For \(k=2\), the reflection itself is the transposition of the two vertices, so no parent size can give a strict covering gain.

## A permutation criterion for tight dual transport

An outgoing-block condition suffices to transport a tight dual, even when the complete switch is not a vertex permutation. Suppose a permutation matrix \(P\) on \(X\) satisfies

\[
QB=PB.
\]

For any \(y\ge0\) satisfying \(A^{\mathsf T}y=\mathbf1\), put \(\widetilde y=(Py_X,y_Y)\). The switched graph has adjacency \(A'=\left(\begin{smallmatrix}0&QB\\CQ&D\end{smallmatrix}\right)\), and

\[
(CQ)^{\mathsf T}y_Y=Q\mathbf1=\mathbf1,
\qquad
(QB)^{\mathsf T}Py_X+D^{\mathsf T}y_Y
=B^{\mathsf T}y_X+D^{\mathsf T}y_Y=\mathbf1.
\]

Thus \(\widetilde y\) is a nonnegative tight dual with the same objective. No condition \(CQ=CP\) is needed. In particular, exceptional incoming half-sets at vertices with no incoming arc from \(X\) do not defeat this transport argument.

## Twelve vertices and outdegree three

**Claim.** Let \(A\) be a loopless zero-one adjacency on twelve vertices, with no directed cycles of length two or three, every outdegree three, and an independent reflected block \(X\) of size four satisfying the literal zero/half/all incidence rule. If a nonnegative tight dual \(A^{\mathsf T}y=\mathbf1\) exists, then both \(A\) and its reflection have covering optimum four.

The uniform primal \(x=\mathbf1/3\) is strictly positive and feasible with objective four before and after reflection. Summing the tight dual equations gives \(3\mathbf1^{\mathsf T}y=12\), hence the parent optimum is four. It remains to transport or replace its dual.

### Outgoing incidence

Let \(f\) be the number of full columns of \(B\). There are \(6-2f\) half-columns, since the four reflected rows together have twelve arcs. Regard a half-column as an edge of a multigraph on the four reflected vertices. Every vertex has half-column degree \(3-f\). Consequently the multiplicities of opposite edges agree:

\[
m_{01}=m_{23}=a,\quad
m_{02}=m_{13}=b,\quad
m_{03}=m_{12}=c,\qquad a+b+c=3-f.
\]

If one of \(a,b,c\) is zero, a double transposition of the four vertices complements every half-set that actually occurs and fixes the zero and full columns. For example, when the family \(\{01,23\}\) is absent, \(P=(01)(23)\) complements each of \(02,13,03,12\). Hence \(QB=PB\), and the preceding tight-dual transport proves equality of covering optima.

The only remaining possibility is \(f=0\) and \(a=b=c=1\). There are six outside vertices \(U_R\), one for every pair \(R\subset X\), with \(B_{U_R}=R\), and two additional outside vertices, called ports, whose \(B\) columns are zero.

### Incoming incidence and allowed routing

At a pair vertex \(U_R\), its \(C\) row is either zero or \(R^c\): a nonzero row must be a complementary half-set because there are no digons. At a port, a nonzero \(C\) row is an arbitrary half-set. A full \(C\) row is impossible because the total outdegree is three.

Call a vertex active when its \(C\) row is nonzero. An active pair vertex has two arcs into \(X\) and exactly one outside arc. An inactive pair vertex has three outside arcs. Triangle-freeness permits an outside arc from \(U_R\) only to an inactive vertex or to an active port whose \(C\) row is exactly \(R^c\). It cannot point to another active pair vertex, since all six pair types are distinct.

Let \(b\) be the number of inactive pair vertices and \(p\in\{0,1,2\}\) the number of active ports. If \(b>0\), then

\[
b\ge p+4.
\tag{1}
\]

Here is a direct proof. There are \(b+2-p\) inactive outside vertices. At most \(p\) inactive pair vertices match an active port and can point to it. When \(b>p\), choose \(b-p\) unmatched inactive pair vertices. Each has at most two possible targets outside the chosen set, so its outdegree three requires an arc inside the set. A chosen set of size at most three would contain a forbidden cycle of length at most three. Thus \(b-p\ge4\). When \(1\le b\le p\), only the cases \((b,p)=(1,1),(1,2),(2,2)\) occur. The first two give at most two available targets. In the last, each of the two inactive pair vertices would need both active ports, while each port can match only one pair vertex. These cases are also impossible.

By (1), there are at most two active \(C\) rows:

\[
(6-b)+p\le2.
\]

The tight dual equation \(C^{\mathsf T}y_Y=\mathbf1\) then forces exactly two active rows. Their half-sets must be complementary, and both associated dual coordinates are one. In particular \(b=p+4\).

Exactly four inactive pair vertices fail to match an active port. To see that the \(p\) matches are distinct and inactive, when \(p=1\) the active port's half-set complements the active pair vertex's \(C\) row, so its matching pair vertex is the opposite pair type; when \(p=2\), the complementary port half-sets match two distinct pair types and every pair vertex is inactive. Each of the four unmatched vertices can point only within the six inactive outside vertices, and thus needs at least one outgoing arc among those four. Their induced graph contains a directed four-cycle. It contains no additional arc, because any chord of a directed four-cycle creates a digon or directed triangle. Therefore each of the four vertices points to both of the other two inactive vertices. Those two cannot point back to the four.

* If \(p=0\), the other two inactive vertices are the two ports. Each port has only the two active pair vertices and the other port as possible targets. Outdegree three forces a digon between the ports.
* If \(p=1\), one of the other inactive vertices is the unique pair vertex matching the active port. It can point only to that port and the remaining inactive port, giving at most two targets.
* If \(p=2\), the other two inactive vertices each match one active port. Either can point only to the other inactive vertex and its matching port, again giving at most two targets.

Every \(b>0\) case is therefore impossible under the tight-dual hypothesis.

### The remaining regular graph

Suppose \(b=0\). If \(p=2\), at least four active pair vertices have no legal outside target. If \(p=1\), at least five active pair vertices must point to the sole inactive port; that port then has at most two available outgoing targets. Thus \(p=0\).

All six pair vertices now have exactly one outside arc, pointing to one of the two inactive ports. No port can point to the other port: if \(w\to z\), then \(z\to U_R\) would be either a digon when \(U_R\to z\), or a directed triangle when \(U_R\to w\). Hence \(z\) would have no outgoing target at all.

Each port therefore points to three pair vertices. It can point only to pair vertices whose single outside arc goes to the other port. Both ports must consequently receive exactly three pair arcs, and each points to the complementary three pair vertices. Every vertex now has indegree three as well as outdegree three. The uniform dual \(\mathbf1/3\) remains feasible after reflection, so the switched covering optimum is four.

This also makes the full-rank-\(B\) parent singular. Its bipartition is \(X\cup\{\text{two ports}\}\) versus the six pair vertices. In the adjacency block from the first part to the second, the sum of the two port rows equals half the sum of the four \(X\) rows. Invertibility therefore fails independently of the covering argument.

## Construction consequence

The twelve-vertex architecture was a concrete attempt to make the sufficient lemma usable. Three-outregularity would give \(x=Sx=\mathbf1/3\) for free, the old cover would be four, and any strict gain would improve the common induced-four-cycle cover. The six pair columns are also the first way that a four-vertex reflection block can have full outgoing rank at outdegree three; outdegree two gives only a balanced collection of four half-columns and cannot have that rank.

The proof above closes this entire twelve-vertex architecture before synthesis, including singular parents with a directly supplied improving child cover. A denominator-six target with child mass at most \(23/6\) is therefore impossible for an analytic reason, and changing the denominator or asking for a smaller positive gain cannot reopen it. The obstruction is the number of outside routing vertices available under the incidence and triangle constraints. A larger or nonuniform parent requires a new complete construction; necessary rank or certificate tests alone do not provide one.
