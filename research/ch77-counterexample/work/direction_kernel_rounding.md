# Kernel extraction

This note develops a continuous construction proposal toward the complete counterexample objective in [ENTRY](../ENTRY.md), together with exact ways to extract a finite digraph. It supplies no competitive kernel or counterexample. Root has selected one [ten-state diagnostic](direction_kernel_global.md) with shared-cap budget three and an exact linear oracle that changes all rows together. No CH77 initialization, projected-gradient run, graph generation, or optimization was executed for this note. The selected diagnostic has a separate protocol; the mathematical scope here does not authorize another run.

The [stochastic-factor note](direction_stochastic_factor.md) already proves that column-max kernel cost is exactly the outgoing-cover formulation and that nonnegative power traces detect actual returns. Those facts are credited here rather than presented as a new graph class. The contributions below make extraction, support loss, row rounding, and initialization limitations explicit.

## Feasibility

Fix integers \(n\ge2\), \(K\ge2\), and a positive real cap budget \(W\). Choose a kernel \(P\) and a shared cap vector \(x\) satisfying

\[
P_{ii}=0,\qquad P_{ij}\ge0,\qquad
\sum_jP_{ij}=1,\qquad
P_{ij}\le x_j,\qquad
x_j\ge0,\qquad \sum_jx_j\le W.
\]

Every coordinate of \(P\) is at most one. One may also impose \(x_j\le1\) without losing a feasible kernel, by replacing each larger cap by one. If \(A\) is the support adjacency, then

\[
\sum_{j:A_{ij}=1}x_j\ge\sum_jP_{ij}=1.
\]

Thus \(x\) is an outgoing cover. Conversely, any outgoing cover of a sinkless graph permits each row to be filled to total one under its shared destination capacities, using only the allowed arcs. Optimizing \(\sum_jx_j\) for a fixed allowed adjacency therefore reproduces the existing covering problem. The filling may use a proper subset of those arcs; equality of the resulting support is not required.

Nonnegativity is essential to the return certificate:

\[
\operatorname{tr}(P^k)=0
\quad\Longleftrightarrow\quad
\operatorname{supp}(P)\text{ has no closed walk of length }k.
\]

If all these traces vanish for \(2\le k\le K\), the support has no directed cycle of length at most \(K\). A rational feasible pair with \(W\le K\) would then yield a mother-conjecture counterexample by the already established positive-support restriction and integer expansion. Zero cap coordinates have zero incoming kernel columns and are discarded before expansion. No loop or empty outgoing row is introduced on the positive-cap support.

## Mixture support

For nonnegative kernels \(P,Q\) and \(0<t<1\),

\[
\operatorname{supp}((1-t)P+tQ)
=\operatorname{supp}(P)\cup\operatorname{supp}(Q).
\]

Every old directed cycle therefore survives a strict convex mixture. A mixture can also create new cycles using arcs from both kernels, so its girth can be smaller than both parental girths. In particular, a decreasing continuous return objective does not itself establish improving support girth.

If \((P,x)\) and \((Q,y)\) are feasible for the same budget, their simultaneous convex mixture remains feasible. This permits continuous updates, but removing an old positive arc requires reaching a zero coordinate or applying a separate extraction rule. A claim about raw support must be checked on the actual returned kernel, not inferred from the direction of objective change.

## Threshold extraction

Choose \(\eta>0\) and define the complete threshold graph by

\[
i\longrightarrow j
\quad\Longleftrightarrow\quad
i\ne j\text{ and }P_{ij}\ge\eta.
\]

Let its retained row mass and minimum retained mass be

\[
h_i=\sum_{j:P_{ij}\ge\eta}P_{ij},\qquad
h=\min_i h_i.
\]

If \(h>0\), the vector \(x/h\) covers this threshold graph, because

\[
\sum_{j:P_{ij}\ge\eta}\frac{x_j}{h}
\ge\frac{h_i}{h}\ge1.
\]

Its cover cost is consequently at most \(W/h\). One may clamp this cover coordinatewise to \(z_j=\min\{1,x_j/h\}\): a row containing a clamped coordinate still receives at least one, and all other rows keep their former sums. A universal estimate is

\[
h>1-(n-1)\eta.
\]

Indeed, each discarded off-diagonal entry is strictly below \(\eta\), and there are at most \(n-1\) such entries. If none is discarded, its discarded mass is zero, still strictly below \((n-1)\eta\) because \(n\ge2\) and \(\eta>0\). Thus every row has retained mass strictly above the displayed lower bound, as does their finite minimum. Exact retained masses can be substantially stronger. A positive lower bound certifies \(h>0\); the measured rational \(h\) remains the relevant certificate. In the selected ten-state diagnostic, \(\eta=1/90\) gives \(h>9/10\), hence \(W/h<10/3\) at \(W=3\).

A retained directed \(k\)-cycle contributes its nonnegative arc product in each of its \(k\) cyclic starting positions. Hence it forces

\[
\operatorname{tr}(P^k)\ge k\eta^k.
\]

The strict inequalities

\[
\operatorname{tr}(P^k)<k\eta^k
\qquad(2\le k\le K)
\]

therefore certify the absence of all forbidden cycles in the threshold graph. Equality is insufficient. Jointly with \(h>0\), these inequalities give an exact girth-and-cover certificate. A sufficient counterexample condition is \(W/h\le K\), followed by the positive-support and integer-expansion checks. When the available cap cost is exactly \(K\), a loss \(h<1\) prevents that particular upper bound from reaching the target; it does not exclude a cheaper cover of the extracted graph.

### Fixed cap

Suppose instead that \(P_{ij}\le1/r\), with an integer \(1\le r\le n-1\). Sort a row's \(n-1\) off-diagonal entries as \(p_1\ge\cdots\ge p_{n-1}\). Then

\[
1\le\frac{r-1}{r}+(n-r)p_r,
\qquad
p_r\ge\eta_*:=\frac1{r(n-r)}.
\]

Retaining every entry at least \(\eta_*\) guarantees at least \(r\) distinct outneighbors in every row. This constant is sharp: take \(r-1\) entries equal to \(1/r\) and all remaining \(n-r\) entries equal to \(\eta_*\). These values sum to one and satisfy the cap. The equality case explains why retention must use \(\ge\eta_*\), not \(>\eta_*\); the latter rule retains fewer than \(r\) entries in this example, including at the boundary \(r=n-1\).

At CH77 the bound is \(\eta_*=1/490\). If the strict trace inequalities above hold through eleven, thresholding and retaining any seven outgoing arcs per row give a complete CH77 counterexample. This is a sufficient extraction test, with no assertion that a competitive kernel has been constructed.

## Independent row rounding

For the fixed cap, put \(X=rP\). Each off-diagonal row lies in the hypersimplex

\[
0\le X_{ij}\le1,\qquad \sum_{j\ne i}X_{ij}=r.
\]

This polytope is the convex hull of the indicator vectors of \(r\)-element subsets. Indeed, a nonintegral point has at least two fractional coordinates because its coordinate sum is integral; moving a small amount between those two coordinates proves it is not an extreme point. Thus each row admits a distribution on \(r\)-element subsets with marginal inclusion probabilities \(X_{ij}\).

Choose these distributions independently for different source rows. Every resulting graph has exactly \(r\) distinct outgoing neighbors per vertex and no loops. For a simple directed cycle \(C\), each required arc belongs to a different source row, so

\[
\Pr(C\text{ is retained})=\prod_{(i,j)\in C}X_{ij}.
\]

Let \(Z\) count simple directed cycles of lengths two through \(K\), counted up to cyclic rotation. Each such cycle contributes its product exactly \(k\) times to \(\operatorname{tr}(X^k)\) at its own length \(k\). The trace also contains other nonnegative closed-walk terms. Therefore

\[
\mathbb E Z
\le Q_K(X):=\sum_{k=2}^{K}\frac{\operatorname{tr}(X^k)}k,
\qquad
\Pr(Z=0)\ge1-Q_K(X).
\]

An exact rational feasible \(X\) with \(Q_K(X)<1\) consequently supplies a positive-probability construction of a graph with no forbidden cycle. This is an existence and success-probability bound. No rounding implementation, distribution, number of attempts, or execution is selected by the theorem. Each actual output still requires exact graph acceptance. Directly checking a rounded graph can succeed without this sufficient upper bound having reached one.

### Shared-cap expansion

The same argument applies to rational shared caps, but independence must be assigned to individual expanded source vertices. It must not be assigned only to the original base labels.

Choose a positive integer \(q\) clearing the denominators of \(x\), and let \(m_j=qx_j\). Discard zero-cap labels and replace each remaining label \(j\) by \(m_j\) independent vertices \((j,b)\), where \(1\le b\le m_j\). The expanded order is

\[
N=\sum_jm_j=q\sum_jx_j.
\]

On this full expanded state set define

\[
\widehat P_{(i,a),(j,b)}=\frac{P_{ij}}{m_j},
\qquad
\widehat X=q\widehat P,
\qquad
\widehat X_{(i,a),(j,b)}=\frac{P_{ij}}{x_j}.
\]

These expressions only use positive-cap destination labels. Their entries lie in \([0,1]\) after multiplication by \(q\), and every row of \(\widehat X\) sums to \(q\). Since \(P_{ii}=0\), no arc is permitted within a base fiber, including any loop. Each surviving fiber \(i\) consequently has \(N-m_i\ge q\), so \(1\le q\le N-1\). Thus every expanded source row can independently be rounded to exactly \(q\) distinct destinations.

To compare traces, put \(S=\{j:x_j>0\}\) and \(P_S=P[S,S]\). Define \(C_{(i,a),j}=\mathbf1_{i=j}\) and \(D_{j,(i,a)}=\mathbf1_{i=j}/m_j\) for \(i,j\in S\). Then \(DC=I_S\) and \(\widehat P=CP_SD\). Cyclicity of the rectangular trace gives

\[
\operatorname{tr}(\widehat P^k)=\operatorname{tr}(P_S^k)=\operatorname{tr}(P^k),
\qquad
\operatorname{tr}(\widehat X^k)=q^k\operatorname{tr}(P^k).
\]

Here the right-hand trace may be taken on the original base matrix: its zero-cap columns are zero, so they contribute no closed walk. Applying the preceding row-rounding argument on the expanded vertex set yields

\[
\mathbb E Z\le
\sum_{k=2}^{K}\frac{q^k\operatorname{tr}(P^k)}k.
\]

In particular,

\[
\sum_{k=2}^{K}\frac{q^k\operatorname{tr}(P^k)}k<1
\]

is sufficient for a positive chance of obtaining an expanded graph with exact outdegree \(q\) and no directed cycle of length at most \(K\). If \(\sum_jx_j\le K\), then \(\lceil N/q\rceil\le K\), so an accepted output is a mother-conjecture counterexample.

A simple cycle of expanded vertices can revisit the same base label using distinct clones. Its outgoing choices remain independent because the source clones are distinct. Its projected base sequence is a closed walk, possibly with repeated labels, and is already included in \(\operatorname{tr}(P^k)\). Thus the displayed bound handles repeated base labels; replacing it by a sum over simple base cycles would be invalid. Larger choices of \(q\) can make this sufficient return bound harder to satisfy, so denominator cost cannot be ignored.

## Uniform stationarity

For the uniform off-diagonal kernel \(P_0=(J-I)/(n-1)\), every matrix power has the form \(a_kI+b_kJ\). A feasible affine perturbation \(H\) has \(H\mathbf1=0\) and zero diagonal, whence

\[
\left.\frac{d}{dt}\operatorname{tr}((P_0+tH)^k)\right|_{t=0}
=k\operatorname{tr}(P_0^{k-1}H)=0.
\]

Uniform initialization is therefore first-order stationary for every polynomial in these traces under the row-sum and diagonal constraints. A plain gradient method can stall there. Varying cap coordinates does not change this fact for an objective that depends only on \(P\).

Stationarity does not prove local optimality. For the CH77 scaling \(X_0=a(J-I)\), \(a=7/76\), and \(Q_{11}(X)=\sum_{k=2}^{11}\operatorname{tr}(X^k)/k\), choose any nonzero skew-symmetric \(H\) with zero row sums, for example an oriented triangle circulation. Since \(H^\mathsf T=-H\),

\[
D^2Q_{11}(X_0)[H,H]
=\left(\sum_{k=2}^{11}(k-1)(-a)^{k-2}\right)\operatorname{tr}(H^2)<0.
\]

The scalar factor is

\[
\frac{1-11a^{10}-10a^{11}}{(1+a)^2}>0,
\]

and \(\operatorname{tr}(H^2)=-\lVert H\rVert_F^2<0\). A sufficiently small perturbation stays feasible and decreases the objective. This checks an escape from the uniform saddle; it supplies neither a competitive kernel nor a convergence guarantee. No CH77 perturbation or projected-gradient computation was selected. Simultaneous updates of all rows are also not a proof of global optimization and may encounter other stationary points.

## Scope

The extraction and skew-perturbation arguments received a separate paper-only check before this note was written. A subsequent full-document independent review accepted all mathematical claims and suggested explicit parameter domains and wording corrections at the fixed-cap endpoint and in the configuration overlap; these are incorporated. Root's full read also accepted the theory. The present editorial amendments make the universal threshold estimate strict and expand the source provenance and configuration proof; root has reread and accepted these amendments, and the note is frozen. No mathematical execution was used for either review.

The independent construction screen also rediscovered a neighboring excluded configuration source. The single-species PushTASEP definition is in §1.1 of [arXiv:2310.09740v2](https://arxiv.org/html/2310.09740v2), version dated 2 September 2024, accessed 13 September 2026. The HTML masthead separately displays 24 August 2026; that displayed date is recorded separately and is not identified with the v2 version date. The source supplies the rule: move a selected particle to its first vacant clockwise site. The following finite-graph parameter claims were independently derived and checked on paper.

For integers \(1\le k<m\), take all \(k\)-subsets of the \(m\) cyclic sites as states. There are \(\binom mk\) states and exactly \(k\) distinct successors from each state, because different selected particles remove different occupied sites. Put \(q=m-k\). On a nonempty closed walk no site can remain vacant throughout: cutting the cyclic order at such a site makes every move strictly increase the sum of the occupied positions in the resulting linear order. A move cannot cross that permanently vacant site, because it would stop there. This strict potential increase contradicts return to the initial state.

Thus each of the \(q\) initially vacant sites must be a move destination. The initially occupied site vacated by the first move must also be a destination before the state returns. These are \(q+1\) distinct destinations, so every nonempty closed walk has at least \(q+1\) moves. Conversely, fix \(k-1\) particles and move the remaining particle successively around the other \(q+1\) sites. Each step is legal and the visited states are distinct until return, giving a directed cycle of length \(q+1\). The exact girth is therefore \(m-k+1\).

For any fixed \(k\)-subset, that subset and its \(k(m-k)\) distinct single-element exchanges give

\[
\binom mk\ge1+k(m-k),
\qquad
\left\lceil\frac{\binom mk}{k}\right\rceil\ge m-k+1.
\]

This complete family cannot violate CH. Cyclically labeling the holes, recording the particle counts between them, and forgetting absolute positions recovers the [existing conservative-transfer construction](direction_construction_input.md), up to orientation. It does not select another family scan. The surviving kernel proposal concerns a different optimization geometry for the complete adjacency problem, with its current limits recorded above.
