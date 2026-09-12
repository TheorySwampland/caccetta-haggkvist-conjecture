# Concatenation source and transit cost

2026-09-12. Figure 1 of Chudnovsky et al. supplies a seven-type weighted destination-sharing pattern outside the cyclic-shift expression considered in that paper. Its direct three-phase closure has girth six and exact ordinary covering value \(2003/182\); this is not a competitive CH construction. The matching between the second and third phases alone costs seven units of cover. The [completed shared-subset correction](direction_concatenation_return.md) reduces this loss and proves a general obstruction for the resulting maximal-complement closure family.

## Source

Maria Chudnovsky, Patrick Hompe, Alex Scott, Paul Seymour and Sophie Spirkl, [*Concatenating bipartite graphs*, author PDF](https://web.math.princeton.edu/~pds/papers/chain/paper.pdf), dated September 21, 2018, revised October 1, 2022. The inspected file has 67 PDF pages and SHA-256 `35a0e33a8f5b4b45f6d26bcbe0471f10fa8b01b995929584e0a6c6e47dc5f485`. Figure 1 is on printed page 5 (PDF page 7); its explanation begins on printed page 4. The published article is *Electronic Journal of Combinatorics* **29**(2), P2.47 (2022), [DOI 10.37236/8451](https://doi.org/10.37236/8451). The hash identifies the inspected author version, not the publisher PDF.

The figure and complete adjacent explanatory pages were inspected visually. A second agent independently transcribed all seven neighborhoods, checked the displayed weights and matching, and confirmed their source meaning without an uncertain edge. Source use here is limited to the explicit example, its stated parameters and the definitions of the constrained problems; it does not independently validate the paper's general theorems.

## Figure transcription

Index each of the three rows from left to right by \(1,\ldots,7\), naming the rows \(A,B,C\). Their vertex multiplicities in the figure are respectively

\[
a=(5,5,3,3,3,4,4),\qquad
b=(4,4,3,3,3,5,5),\qquad b.
\]

Every middle vertex \(B_i\) is joined to precisely its corresponding bottom vertex \(C_i\). The top-to-middle matrix \(M\) has the following row support:

| Top index \(i\) | Middle neighbor index |
| --- | --- |
| 1 | 1, 3, 4, 5 |
| 2 | 2, 3, 4, 5 |
| 3 | 3, 6, 7 |
| 4 | 4, 6, 7 |
| 5 | 5, 6, 7 |
| 6 | 1, 2, 6 |
| 7 | 1, 2, 7 |

In particular,

\[
Mb=13\mathbf1_7,\qquad M^{\mathsf T}a=13\mathbf1_7,
\qquad \mathbf1^{\mathsf T}a=\mathbf1^{\mathsf T}b=27.
\tag{1}
\]

The authors replace every figure vertex by an independent set of the displayed size and every figure edge by all edges between the corresponding sets. This gives 81 vertices, with 27 in each part, and is \((13/27,1/9)\)-biconstrained: every vertex sees at least fraction \(13/27\) across \(A,B\), and at least fraction \(1/9\) across \(B,C\), in both directions. Each \(C\)-vertex has precisely 13 second neighbors in \(A\). Their conclusion is \(\psi(13/27,1/9)=13/27\), where \(\psi\) denotes the guaranteed fraction of second neighbors in \(A\) for some vertex in \(C\) under those biconstraints. This \(\psi\) is not the ordinary directed covering optimum used below. The paper uses the example to refute its proposed cyclic-shift expression for \(\psi\), and explains how to make the second bipartite graph exactly 3-regular within each pair of matching fibers.

There is a part-label typo in the paragraph below the figure: it attributes degrees 3, 4 and 5 to the \(A,B\) layers. Those layers have degree 13 by (1); the varying degrees are across \(B,C\), consistent with the paragraph's explicit instruction to delete edges only between the second and third rows. Both visual inspections identified this discrepancy. It does not change the transcribed graph or the computations here.

The following structural description is our transcription, not an additional source theorem: \(M=I+Q\), where \(Q\) consists of complete cyclic connections between the index blocks \(\{1,2\}\), \(\{3,4,5\}\), \(\{6,7\}\). Destination sharing is complete within a succeeding block, with a separate diagonal matching. The determinant is \(\det M=1+2\cdot3\cdot2=13\).

## Directed closure and exact certificate

The following closure is our construction, not the authors' example or a claimed CH counterexample. Use 21 distinct vertices \(A_i,B_i,C_i\) and arcs

\[
A_i\to B_j\iff M_{ij}=1,\qquad
B_i\to C_i,\qquad
C_i\to A_j\iff M_{ji}=0.
\tag{2}
\]

All arcs progress through the three phases. A triangle would require both \(M_{ij}=1\) and \(M_{ij}=0\), so it cannot occur. There is a six-cycle \(A_1B_1C_1A_2B_2C_2A_1\). Hence this graph is oriented, has minimum outdegree one and directed girth exactly six. Its 21 outdegrees, ordered by \(A,B,C\), are

\[
(4,4,3,3,3,3,3;\ 1,1,1,1,1,1,1;\ 4,4,4,4,4,3,3).
\]

For a digraph adjacency matrix \(D\), use the ordinary covering program

\[
\tau(D)=\min\{\mathbf1^{\mathsf T}x:Dx\ge\mathbf1,\ x\ge0\},
\]

whose dual maximizes \(\mathbf1^{\mathsf T}y\) subject to \(D^{\mathsf T}y\le\mathbf1\), \(y\ge0\). In the phase order above,

\[
D=\begin{pmatrix}0&M&0\\0&0&I\\(J-M)^{\mathsf T}&0&0\end{pmatrix},\qquad
x=\left(\frac a{14},\frac b{13},\mathbf1_7\right),\qquad
y=\left(\frac a{13},\mathbf1_7,\frac b{14}\right).
\tag{3}
\]

Here \(J\) is the seven-by-seven all-ones matrix. Equation (1) and the two total sums give all 21 primal and all 21 dual equalities explicitly:

\[
Dx=\left(\frac{Mb}{13},\mathbf1_7,
\frac{(J-M)^{\mathsf T}a}{14}\right)=\mathbf1_{21},
\qquad
D^{\mathsf T}y=\left(\frac{(J-M)b}{14},
\frac{M^{\mathsf T}a}{13},\mathbf1_7\right)=\mathbf1_{21}.
\]

Consequently,

\[
\tau(D)=\mathbf1^{\mathsf T}x=\mathbf1^{\mathsf T}y
=\frac{27}{13}+7+\frac{27}{14}
=\frac{2003}{182}\approx11.00549.
\tag{4}
\]

The fixed 21-vertex graph was checked with exact rational arithmetic: every equality in (3) was satisfied, and breadth-first search independently returned girth six. No candidate search or large expansion was run. Replacing its types by the source multiplicities \((a,b,b)\) gives a defined 81-vertex closure with minimum outdegree three and girth six; aggregation of fiber weights shows that its covering optimum is again (4).

## Scope and correction

For every row \(B_i\), (2) forces \(x_{C_i}\ge1\). These seven disjoint transit demands explain the measured seven-unit loss; the improved two-step overlap in the source does not itself improve a CH benchmark. Directly assigning the seven rows of \(M\) to seven destination vertices cannot avoid both loops and digons either: \(M\) has 23 nonzero entries, whereas an oriented seven-vertex graph has at most \(\binom72=21\) arcs. This count concerns this exact matrix and these identifications only.

The concrete correction question is to replace the singleton targets \(C_i\) by selected target types \(C_S\), where \(\varnothing\ne S\subseteq\{1,\ldots,7\}\), with

\[
B_i\to C_S\iff i\in S,\qquad
C_S\to A_j\iff N_M(j)\cap S=\varnothing.
\tag{5}
\]

Keep \(A\to B\) prescribed by \(M\). This lets several middle rows use the same destination. It preserves absence of triangles: \(A_j\to B_i\to C_S\) requires \(i\in N_M(j)\cap S\), preventing the return \(C_S\to A_j\). The [separate derivation](direction_concatenation_return.md) gives a complete three-subset correction with full cover \(105/13\) and final positive-support cover \(15/2\), still of girth six. It also proves that every admissible full closure of the form (5) has girth six and cover at least \(79/13>5\), superseding the proposed optimization over all 51 available subset types. The general proof and support limitations are local research results, not assertions from the source paper.
