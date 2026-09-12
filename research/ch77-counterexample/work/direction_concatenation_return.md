# Shared transit and complement return

The [source construction](direction_concatenation_source.md) saves two-step reachability through shared destinations, but its direct directed closure has seven separate transit demands. This follow-up replaces those matching destinations by shared subsets. The explicit correction reduces the full covering optimum from \(2003/182\) to \(105/13\), and then to \(15/2\) through successive zero-weight deletion and reoptimization. It remains far from the actual girth-six threshold five.

A structural argument also settles the proposed optimization over all transit subsets: every full maximal-complement closure below has girth six and covering optimum strictly greater than five. No target optimizer or neighboring parameter search is needed. These are local derivations, not claims attributed to the source paper.

## Complete adjacency rule

Let \(M\) be a square zero-one matrix of order \(m\), with every diagonal entry one. Its row support is \(R_i\subseteq[m]\). Choose a finite nonempty family \(\mathcal S\) of nonempty subsets of \([m]\), with

\[
\bigcup_{S\in\mathcal S}S=[m],
\qquad
T(S)=\{i:R_i\cap S=\varnothing\}\ne\varnothing.
\]

The three disjoint vertex classes are \(A_i,B_i\), for \(i\in[m]\), and \(C_S\), for \(S\in\mathcal S\). Put

\[
A_i\to B_j\iff M_{ij}=1,\qquad
B_j\to C_S\iff j\in S,\qquad
C_S\to A_i\iff i\in T(S).
\tag{1}
\]

Thus every row is nonempty. Each return row contains **all** indices avoiding its transit subset. This maximality is part of the definition. Distinct copies of an identical subset add no new cover option; their weights can be aggregated.

## Actual girth

All cycles have length divisible by three. A three-cycle would require \(j\in R_i\cap S\) and \(i\in T(S)\), which is impossible.

The return sets cannot be a chain under inclusion. Otherwise their finite nonempty chain would have a nonempty intersection. But

\[
\bigcap_{S\in\mathcal S}T(S)=\varnothing:
\]

an index in the intersection would have a nonempty row disjoint from \(\bigcup\mathcal S=[m]\).

Choose incomparable return sets \(T(S),T(Q)\), and indices

\[
i\in T(S)\setminus T(Q),\qquad
j\in T(Q)\setminus T(S).
\]

There exist \(b\in R_i\cap Q\) and \(c\in R_j\cap S\). Consequently

\[
A_i\to B_b\to C_Q\to A_j\to B_c\to C_S\to A_i
\tag{2}
\]

is a six-cycle. The two \(B\)-vertices are distinct: \(b=c\) would give \(b\in R_i\cap S\), contrary to \(i\in T(S)\). The other vertices are distinct by their classes and the incomparable sets. Hence every graph in (1) has **exact girth six**. This proof only needs nonempty rows of \(M\); it does not use its diagonal.

## Cover obstruction

Write feasible vertex weights as \((\alpha,\beta,\gamma)\) on \((A,B,C)\). The \(A\)-rows give \(M\beta\ge\mathbf1\), hence \(\sum\beta\ge\tau(M)\), where \(\tau(M)\) is the ordinary row-cover optimum.

The remaining inequalities are

\[
\sum_{S\ni j}\gamma_S\ge1\quad(j\in[m]),
\qquad
\sum_{i\in T(S)}\alpha_i\ge1\quad(S\in\mathcal S).
\]

The diagonal condition implies \(S\cap T(S)=\varnothing\). Put \(a=\sum_i\alpha_i\) and \(c=\sum_S\gamma_S\). Multiplying the first group of constraints by \(\alpha_j\), the second by \(\gamma_S\), and adding yields

\[
a+c
\le
\sum_{S}\gamma_S\sum_{i\in S\cup T(S)}\alpha_i
\le ac.
\]

Both totals are positive. Since \(ac\le(a+c)^2/4\), it follows that \(a+c\ge4\), and therefore

\[
\tau(D)\ge\tau(M)+4.
\tag{3}
\]

Admissibility also prevents any all-one column of \(M\): a subset covering such a column would have an empty return set. In particular \(m\ge2\). Summing the row constraints gives \(m\le(m-1)\sum_j\beta_j\), so \(\tau(M)\ge m/(m-1)>1\). Equations (2)–(3) prove

\[
g(D)=6,\qquad \tau(D)\ge5+\frac1{m-1}>5.
\]

This closes the full maximal-complement family and its full positive integer blowups at the mother-conjecture threshold. It does not close arbitrary return-arc deletion or arbitrary positive-support restriction: either can destroy the maximality needed in (2); support restriction can also lose the paired diagonal used in (3).

## Fixed source correction

Use the seven-row matrix in the source note, now with zero-based labels. Put

\[
U=\{0,1\},\qquad V=\{2,3,4\},\qquad W=\{5,6\}.
\]

Then \(M\) is the identity plus the complete connections \(U\to V\to W\to U\). For this matrix,

\[
\tau(M)=27/13,\qquad
\tau(D)\ge79/13>5.
\]

There are exactly 51 nonempty transit subsets with a nonempty return set, obtained by checking the 127 nonempty subsets of seven indices. This is a complete domain description, not enumeration of its \(2^{51}\) possible families. The obstruction above supersedes the contemplated family optimizer.

The original matching uses the seven singleton subsets and has 21 vertices. Choose instead only

\[
\mathcal S=\{U,V,W\},\qquad T(U)=V,\quad T(V)=W,\quad T(W)=U.
\]

The corrected graph has 17 vertices and is strongly connected: its three-step projection connects every \(A\)-group to both other groups, and every intermediate vertex lies on such a route. Its ordinary minimum outdegree is one and its actual girth is six.

Let

\[
a_0=(5,5,3,3,3,4,4),\qquad
b_0=(4,4,3,3,3,5,5),
\qquad
u=(1/2,1/2,1/3,1/3,1/3,1/2,1/2).
\]

Exact primal and dual certificates, in class order \(A,B,C\), are

\[
x=(u,b_0/13,\mathbf1_3),
\qquad
y=(a_0/13,u,\mathbf1_3).
\]

Every primal row and dual column is tight. Their common value is

\[
\tau(D)=27/13+3+3=105/13.
\]

This reduces the measured transit cost but does not approach the threshold sufficiently. The improvement over the full matching control is \(533/182\).

## Support and component check

For the 17-vertex graph, an alternative optimal primal assigns its \(A\)-mass one to each of \(A_0,A_2,A_5\), and zero to the four other \(A\)-vertices. The \(B\)-weights remain \(b_0/13\), and all three \(C\)-weights remain one.

Delete the zero-weight \(A\)-vertices. Reoptimization on this 13-vertex graph reduces the \(B\)-weights to \(1/2\) on \(B_0,B_2,B_5\), zero elsewhere. Each of its three \(A\)-rows sees two of those selected \(B\)-vertices. Deleting the four zero \(B\)-vertices leaves a nine-vertex strongly connected graph with class weights

\[
x=(\mathbf1_3,\tfrac12\mathbf1_3,\mathbf1_3),
\qquad
y=(\tfrac12\mathbf1_3,\mathbf1_3,\mathbf1_3),
\qquad
\tau=15/2.
\]

The resulting adjacency is invertible, with determinant two, so its positive tight solution is unique. Its girth remains six. The primitive expansion has \(N=15,r=2,g=6\), rational gap \(5/2\) and integer slack five. It is a noncompetitive degree-two object, not a new extremal graph.

The matching control has a unique positive optimum: \(M\) and \(J-M\) have determinants 13 and 14, respectively, and its displayed dual is positive. Its full graph is strongly connected because the seven distinct row supports of \(M\) are pairwise incomparable; every ordered pair of distinct \(A\)-vertices has a three-step route. Thus the support and component checks preserve a genuine decrease from \(2003/182\) to \(15/2\), while preserving the negative benchmark assessment.

## Verification and decision

The [exact checker](direction_concatenation_return.py) reconstructs the matching control, the shared three-subset correction and both successive supports. It verifies all primal and dual inequalities with rational arithmetic, directed girths and strong connectivity by graph traversal, determinant claims by rational elimination, and the 51-type domain. The [result](direction_concatenation_return.json) records the literal graphs, certificates and checker hash. The batch audit separately binds this note to the source transcription. No numerical optimizer is used, and no family enumeration is claimed.

The named seven-unit transit loss was reduced in a complete construction. The general obstruction now closes the proposed full maximal-complement optimization. Arbitrary missing returns, altered pairings and supports outside this form remain different questions; the theorem does not select them for a new run. The full mother-conjecture counterexample remains unresolved.
