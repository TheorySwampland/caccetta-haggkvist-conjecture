# The general normalized Frobenius bound is CH-equivalent

Primary-source check, 2026-09-12. No proved universal inequality of the requested strength was identified. More decisively, the precise universal statement below is equivalent to the corresponding Caccetta–Häggkvist statement, even with the proposed nonstrict inequality. This equivalence is derived here; it is not attributed to a paper. It leaves open an obstruction using the additional projective-block geometry, fixed order, nonsingularity, or specified singular values in [the port proposal](direction_alternative.md).

## Source finding

St-Louis, Gendron and Hertz define fractional total domination by minimizing \(\mathbf1^{\mathsf T}x\) subject to \(Ax\ge\mathbf1\), \(x\ge0\). The assertion that its optimum exceeds \(g(D)-1\) is their Conjecture 2, and Theorem 6 proves its equivalence to CH. Thus the paper proves an equivalence, not the covering inequality. The inspected author manuscript is dated December 2, 2009; those labels and printed pages 2, 4–6 refer to that version. Its scope excludes loops and digons. The final publication is *Discrete Optimization* 9(4), 236–240 (2012), DOI 10.1016/j.disopt.2012.07.004. The publisher metadata and abstract were checked, but theorem numbering is taken only from the inspected manuscript. [Author manuscript](https://www.gerad.ca/~alainh/Caccetta.pdf), [publisher record](https://www.sciencedirect.com/science/article/pii/S1572528612000473).

The regular case is also not a known general theorem: Steiner explicitly states the regular Behzad–Chartrand–Wall conjecture separately from CH and describes both as open. The inspected version is *Openly disjoint cycles and directed tree-width of regular digraphs*, arXiv:2604.13700v2, submitted April 26, 2026, Section 1, Conjectures 1 and 2. The arXiv record supplies that version date; the rendered manuscript displays a different title-page date, August 24, 2026. This status check does not rely on the outdated title returned by some search results. [Versioned primary preprint](https://arxiv.org/html/2604.13700v2), [version record](https://arxiv.org/abs/2604.13700v2).

Kirkland's *Girth and subdominant eigenvalues for stochastic matrices*, *Electronic Journal of Linear Algebra* 12, 25–41 (January 2005), DOI 10.13001/1081-3810.1143, proves an applicable but different result. Theorem 1.1, printed page 26, gives \(|\lambda_2|\ge(n-1)^{-1/(h-1)}\) for stochastic matrices whose support has girth \(h\). It follows from a vanishing power trace and bounds an eigenvalue modulus, not the Frobenius norm by \(h-1\). At order 144 and target girth twelve, the elementary consequence \(|\lambda_2|\ge143^{-1/11}\) is compatible with the port matrix's second singular value one. The paper alone supplies no exclusion of the port family. [Journal record](https://journals.uwyo.edu/index.php/ela/article/view/287), [published PDF](https://journals.uwyo.edu/index.php/ela/article/download/287/287/287).

## Exact matrix statement

Fix an integer \(g\ge2\). Consider every finite square zero-one matrix \(A\) with zero diagonal, and a vector \(x>0\), for which

\[
T=A\operatorname{diag}(x),\qquad
T\mathbf1=\mathbf1,\qquad
\mathbf1^{\mathsf T}T=\mathbf1^{\mathsf T},\qquad
\operatorname{tr}(T^k)=0\quad(1\le k<g).
\]

Write \(d_j^-\) for column \(j\)'s number of ones. Column stochasticity gives

\[
d_j^-x_j=1,\qquad x_j=\frac1{d_j^-}\in\mathbb Q_{>0},\qquad
\lVert T\rVert_F^2
=\sum_j d_j^-x_j^2
=\sum_jx_j.
\]

In particular, rationality does not have to be imposed separately. Positivity makes \(A\) and \(T\) have the same support. The trace conditions say precisely that this support has no directed cycle of length less than \(g\): a diagonal product records a positive closed walk, and every positive-length closed walk contains a directed cycle no longer than the walk. No cancellation is possible.

Let \(\mathrm{CH}_g\) be the assertion that every finite loopless simple digraph of minimum outdegree at least \(r\ge1\) and girth at least \(g\) has more than \(r(g-1)\) vertices. Let \(\mathrm M_g^{>}\) and \(\mathrm M_g^{\ge}\) assert, respectively, that every matrix above has

\[
\lVert T\rVert_F^2>g-1
\quad\hbox{or}\quad
\lVert T\rVert_F^2\ge g-1.
\]

Then

\[
\mathrm{CH}_g
\quad\Longleftrightarrow\quad
\mathrm M_g^{>}
\quad\Longleftrightarrow\quad
\mathrm M_g^{\ge}.
\]

This quantifies over all finite orders. It is not an equivalence between unrestricted CH and a single 144-row projective incidence family. Quantifying over all \(g\) gives the full mother conjecture; fixing \(g=12\) gives its girth-twelve threshold assertion.

## From CH to the strict matrix inequality

Choose an integer \(q>0\) for which every \(q x_i\) is a positive integer. Replace vertex \(i\) of the support by an independent set of \(q x_i\) clones, with all arcs from the clones of \(i\) to the clones of \(j\) exactly when \(A_{ij}=1\).

Every resulting vertex has exactly

\[
\sum_{j:A_{ij}=1}q x_j=q
\]

outneighbors, because \(Ax=\mathbf1\). Its order is \(q\sum_i x_i\). The graph is simple and loopless. A cycle projects to a closed walk in the original support, and every original cycle lifts by choosing one clone per vertex. Thus girth is preserved exactly, including when the projected walk repeats vertices.

Applying \(\mathrm{CH}_g\) gives \(q\sum_i x_i>q(g-1)\), which is \(\mathrm M_g^{>}\). The strict matrix statement trivially implies the nonstrict one.

## From a CH violation to a strict matrix violation

Suppose \(\mathrm{CH}_g\) fails: a digraph of order \(n\), minimum outdegree at least \(r\), and girth at least \(g\) satisfies \(n\le r(g-1)\).

Retain exactly \(r\) outgoing arcs at every vertex. This cannot introduce a cycle. Then take a sink strongly connected component. No retained outgoing arc leaves it, so the resulting digraph \(D\) is strongly connected and exactly \(r\)-outregular. Its order \(n_0\le n\) still satisfies \(n_0/r\le g-1\), and its girth is at least \(g\).

### Removing the equality case

Choose any integer \(m\ge g\). Substitute a directed \(m\)-cycle for every vertex of \(D\), and add all arcs between two clusters whenever the corresponding base arc exists. Call the result \(H\). It is strongly connected, loopless and simple, has

\[
N=n_0m,\qquad R=rm+1,
\qquad
\frac NR=\frac{n_0m}{rm+1}<\frac{n_0}{r}\le g-1.
\]

The girth of \(H\) is exactly \(\min\{g(D),m\}\), hence at least \(g\). Indeed, a cycle confined to one cluster has length at least \(m\). For a cycle using cross-cluster arcs, suppress its within-cluster steps; the cross-cluster arcs project to a nonempty closed walk in \(D\). Their number is at least \(g(D)\), and cannot exceed the original cycle's length. Conversely, internal cluster cycles and lifts of base shortest cycles attain the two bounds. This handles mixed cycles, not just cycles with a simple base projection.

This substitution is necessary for the proof using only \(\ge\): it converts the possible equality \(n_0/r=g-1\) into a strict violation of the proposed norm lower bound.

### Stationary cloning

Let \(C\) be the adjacency matrix of \(H\). Its transition matrix \(P=C/R\) is rational, irreducible and row stochastic. It has a positive rational stationary probability vector \(\pi\), so

\[
\sum_i\pi_i C_{ij}=R\pi_j.
\]

Rationality follows by solving the stationary equations together with \(\sum_i\pi_i=1\): the unique stationary solution of a finite irreducible rational transition matrix is rational. Periodicity does not prevent existence, positivity or uniqueness of this stationary vector.

Clear denominators and write \(a_i=c\pi_i\in\mathbb Z_{>0}\). Replace vertex \(i\) by \(a_i\) independent clones, again retaining complete bipartite arcs exactly over arcs of \(H\). Let \(\widehat A\) be the resulting binary adjacency matrix, and give each clone of \(j\) the column value

\[
\widehat x_{(j,b)}=\frac1{R a_j}\qquad(1\le b\le a_j).
\]

For any clone of \(i\), the row sum of \(\widehat T=\widehat A\operatorname{diag}(\widehat x)\) is

\[
\sum_{j:C_{ij}=1}a_j\frac1{Ra_j}
=\frac{d_H^+(i)}R=1.
\]

For any clone of \(j\), the column sum is

\[
\sum_{i:C_{ij}=1}a_i\frac1{Ra_j}
=\frac{\sum_i a_i C_{ij}}{Ra_j}=1.
\]

Thus \(\widehat T\) is doubly stochastic and all its nonzero entries in each column agree. Independent cloning preserves girth by the earlier projection-and-lifting argument. Finally,

\[
\lVert\widehat T\rVert_F^2
=\sum_{j=1}^N\sum_{b=1}^{a_j}\frac1{Ra_j}
=\frac NR<g-1.
\]

It violates \(\mathrm M_g^{\ge}\), completing the equivalence. The produced support is strongly connected, so adding strong connectivity to the general matrix assertion does not escape this reduction.

## Consequence for the port proposal

At the target, the exact identity \(\lVert T\rVert_F^2=523/48<11\) is already its qualifying weighted ratio. Proving \(\lVert T\rVert_F^2\ge11\) from column constancy, double stochasticity and eleven zero power traces alone, uniformly over all orders, would prove \(\mathrm{CH}_{12}\). It is not a cheap independent filter extracted from known matrix theory.

The reduction uses independent clones and generally creates repeated rows and a singular support matrix. It does not preserve the port instance's nonsingularity, unique positive optimum, two local projective-plane types, order 144, or fixed singular spectrum. Those additional constraints can therefore support a narrower obstruction without being covered by the equivalence proof. No equivalence is claimed for an assertion restricted to those additional hypotheses.

Normality is also not supplied by double stochasticity. Power traces are sums of powers of eigenvalues; the Frobenius norm is the sum of squared singular values. They agree in the relevant squared-modulus sense for normal matrices, but normality has already been excluded for a target port wiring. Any usable spectral contradiction must respect the remaining nonnormal possibilities.

## Review scope

The literature search covered primary sources on fractional total domination, the current regular CH problem, and stochastic-matrix girth bounds. Search absence is not an exhaustive bibliographic theorem. The explicit reduction above is the stronger reason to reject a universal norm bound as an already available shortcut. It is a mathematical equivalence, not a proof of either side and not a counterexample construction. No target wiring, solver run, or new outer-family search was performed. Source URLs, versions and downloaded PDF hashes are recorded in [port_literature.json](port_literature.json).
