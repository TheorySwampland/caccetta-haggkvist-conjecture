# Separate the covering system from row ownership

The next direction should hold a qualifying weighted covering system fixed and search globally for a row assignment with large directed girth. This separates the numerical counterexample requirement from the cycle geometry. It offers a concrete way to escape the repeated critical-circulant covering values without continuing to repair a prescribed circulant backbone.

A deterministic 50-by-50 incidence system is supplied below. Its unique covering optimum is the strictly positive, nonuniform vector with twenty-five coordinates \(1/7\) and twenty-five coordinates \(2/7\), of total \(75/7<11\). Every assignment of its fifty rows to fifty vertices preserves this exact optimum. A girth-twelve assignment would therefore expand to a complete 75-vertex, outdegree-seven counterexample. No such assignment has been found or asserted. The constructed loopless control has girth two, and a necessary small-transversal test remains separate from the incidence certificate.

## Relation to the full objective

[ENTRY](../ENTRY.md) asks for a full Caccetta–Häggkvist counterexample, with CH77 as the initial priority. It permits changes of parameters and representation. The recent local theorems are reliable exclusions of their particular families, but continued changes to a fixed cycle power should not become the working definition of the entire problem.

The fractional covering formulation is an equivalent counterexample route: a finite digraph with \(\tau(Q)\le g(Q)-1\) yields an ordinary counterexample by clearing rational denominators and expanding positive vertex weights. The equivalence, including the support issue, is proved in Theorems 5–6 of [St-Louis, Gendron and Hertz, *Total Domination and the Caccetta–Häggkvist Conjecture*](https://www.gerad.ca/~alainh/Caccetta.pdf), the author version dated December 2, 2009, read on September 12, 2026. This note makes no claim about the current general status beyond the repository's unresolved construction objective.

The proposed change is to obtain the covering threshold before doing any target-girth search. A fixed hypergraph whose fractional covering optimum already exceeds the threshold is rejected immediately. Row permutations cannot repair that numerical failure. In particular, simply permuting the rows of another \(C_{78}(1,\ldots,7)\) incidence matrix cannot lower its \(78/7\) objective.

## A hypergraph with unassigned rows

Let \(B\in\{0,1\}^{m\times m}\). Interpret its columns as vertices and its rows as indexed subsets \(H_i\) of those vertices. The rows do not yet have owners. For a bijection

\[
\pi:\{0,\ldots,m-1\}\longrightarrow\{0,\ldots,m-1\},
\]

define a digraph by

\[
N^+(u)=H_{\pi(u)},\qquad A_{uv}=B_{\pi(u),v}.
\tag{1}
\]

The constraints \(Ax\ge\boldsymbol1\) are exactly the constraints \(Bx\ge\boldsymbol1\) in a different order. Consequently the entire feasible covering polyhedron, every primal optimum, and its objective are unchanged by \(\pi\). If \(y\) is a dual vector for \(B\), the corresponding dual row weight in (1) is \(y'_u=y_{\pi(u)}\).

Directed cycles do change. The assignment is not a simultaneous relabeling of rows and columns. It changes which vertex owns each neighborhood while keeping the neighborhoods themselves fixed. A cyclic exchange of many owners is therefore a nonlocal graph move that preserves the covering LP exactly.

This representation is exact: every digraph can be written in this form, for example by taking its adjacency as \(B\) and the identity assignment. A search with one fixed \(B\), however, covers only that incidence system's ownerships. Rejecting all ownerships of one matrix would not exclude other incidence systems.

## A certificate that prevents optimum-support collapse

The distinction between a feasible full-support vector and a unique full-support optimum is essential. The former permits a different optimizer with zero coordinates, as several previous searches demonstrated.

A sufficient exact certificate is

\[
Bx=\boldsymbol1,
\qquad B^{\mathsf T}y=\boldsymbol1,
\qquad x>0,
\qquad y>0,
\qquad \det B\ne0.
\tag{2}
\]

Both vectors are feasible and have equal objectives, because

\[
\boldsymbol1^{\mathsf T}x=y^{\mathsf T}Bx
=y^{\mathsf T}\boldsymbol1.
\]

For any other primal optimum \(z\), duality gives

\[
0=\boldsymbol1^{\mathsf T}z-\boldsymbol1^{\mathsf T}y
=y^{\mathsf T}(Bz-\boldsymbol1).
\]

Every summand is nonnegative and every coordinate of \(y\) is positive. Hence \(Bz=\boldsymbol1\), and invertibility forces \(z=x\). The dual optimum is likewise unique, since positive \(x\) forces all dual columns tight and \(B^{\mathsf T}\) is invertible.

Thus (2) certifies uniqueness, not merely the existence of a displayed optimum. If \(x\) is nonuniform, every ownership has exactly this nonuniform full-support optimum. A solver cannot instead return an equally good uniform vector on a smaller critical circulant support. These statements retain all original row demands; deleting vertices and discarding rows changes the covering problem.

There is also a reason to regard strict full-support systems as more than a heuristic preference. The proof of Theorem 6 in the [primary author paper](https://www.gerad.ca/~alainh/Caccetta.pdf) shows that a minimum-order fractional counterexample has a positive tight optimal vector and nonsingular adjacency. The following short argument sharpens the positivity diagnostic. Every optimal vector must be positive, since a zero coordinate would yield a smaller counterexample after restriction to its support. An optimal vertex of the covering polyhedron then has all \(m\) row constraints active and independent. All optimal vertices coincide, so the optimum is unique. Its dual is \(B^{-\mathsf T}\boldsymbol1\ge0\). If coordinate \(y_i\) were zero, then for sufficiently small \(\varepsilon>0\),

\[
x+\varepsilon B^{-1}e_i
\]

would remain positive, satisfy the covering constraints, and have unchanged objective \(\boldsymbol1^{\mathsf T}x+\varepsilon y_i\). That contradicts uniqueness. Thus the dual is strictly positive as well.

Requiring a nonuniform optimum is still a selected experimental branch, not a proved necessary condition for every counterexample. The full-rank and strict-support criterion itself is consistent with a minimum-order fractional counterexample.

## A seed-free exact incidence family

Take two row classes and two column classes, each of size \(a\). Independently construct four square zero-one blocks whose row and column degrees are

\[
B=
\begin{pmatrix}
B_{11}&B_{12}\\
B_{21}&B_{22}
\end{pmatrix},
\qquad
\begin{pmatrix}
\deg B_{11}&\deg B_{12}\\
\deg B_{21}&\deg B_{22}
\end{pmatrix}
=
\begin{pmatrix}
1&3\\
3&2
\end{pmatrix}.
\tag{3}
\]

Each block is a union of the stated number of independently shuffled permutation matrices, rejecting overlap within the block. No circulant graph or cyclic backbone is used as its source.

Assign integer column weights

\[
w=(\underbrace{1,\ldots,1}_{a},
\underbrace{2,\ldots,2}_{a}).
\]

The block degrees give the exact identities

\[
Bw=7\boldsymbol1,
\qquad B^{\mathsf T}w=7\boldsymbol1.
\tag{4}
\]

Indeed, the first row class contributes \(1+3\cdot2=7\), the second \(3+2\cdot2=7\); the same calculation applies to columns. Therefore \(x=y=w/7\) are positive matching certificates of value \(3a/7\). If \(B\) is nonsingular, this optimum is unique.

At \(a=25\), the system has fifty vertices, integer total 75, demand seven, and exact optimum \(75/7\). Every ownership retains weighted outdegree exactly seven. A loopless girth-twelve ownership would expand to 75 vertices of exact outdegree seven and girth twelve, with \(\lceil75/7\rceil=11\). It would already refute the mother conjecture; padding with two new vertices pointing only into the original graph would also produce a CH77 witness.

The two row cardinalities are four and five, and the optimum is nonuniform. Neither this family nor its ownerships are vertex-transitive degree-seven circulants. No claim is made that the incidence conditions themselves make girth twelve achievable.

The [deterministic control](direction_duality_result.json) uses seed `20260912`. Its first draw has determinant congruent to 86 modulo 101, which certifies nonsingularity over the rationals. Direct integer checks establish both equations (4). The source-bound matrix has SHA-256

```text
e2c15191e2e9758b73255a5bc1bc7fde798169d081dc39e2cb40dab6bf4388ec
```

The stored loopless ownership is a control for the representation and the permuted dual, and has girth two. It is not a candidate counterexample. Its greedy transversal has size fourteen; that is only an upper bound on the minimum transversal size.

## Reject incidence systems before assigning owners

An integral transversal is a vertex set \(T\) meeting every hyperedge \(H_i\). If \(|T|\le g-1\), every ownership is unsuitable for target girth \(g\). For each \(u\in T\), the row \(H_{\pi(u)}\) contains a member of \(T\). Thus every vertex of the induced digraph on \(T\) has an outgoing neighbor there. Following successors gives a directed cycle of length at most \(|T|\), independent of the ownership.

This is an exact cheap-rejection target:

\[
z_v\in\{0,1\},\qquad
\sum_{v\in H_i}z_v\ge1\quad\text{for all }i,
\qquad\sum_v z_v\le g-1.
\tag{5}
\]

A satisfying model explicitly rejects the whole incidence system. A verified UNSAT certificate establishes only the necessary condition that every transversal has size at least \(g\); it does not imply that any ownership has that girth. The incidence control should pass this test before a target-girth assignment run is authorized.

This filter is materially different from inspecting one feasible or optimal fractional vector. A nonuniform vector, a large denominator, or full rank can coexist with a small integral transversal and hence with an ownership-independent short-cycle obstruction.

## Exact ownership constraints and diagnostic

Use binary matching variables \(M_{ui}\), with one row assigned to each vertex and one owner assigned to each row:

\[
\sum_i M_{ui}=1,
\qquad
\sum_u M_{ui}=1.
\tag{6}
\]

Forbid \(M_{ui}\) whenever \(u\in H_i\), which rejects loops. Loops alone are easy to avoid in the supplied incidence family; the resulting control demonstrates that loop avoidance says little about the required girth.

All cycle lengths \(2,\ldots,g-1\) remain mandatory. If an assignment yields a cycle \(u_0,\ldots,u_{\ell-1},u_0\), where row \(i_j\) is owned by \(u_j\), the clause

\[
\bigvee_{j=0}^{\ell-1}\neg M_{u_j i_j}
\tag{7}
\]

is valid because each fixed incidence \(u_{j+1}\in H_{i_j}\) is checked directly. A matching search can add these clauses after each complete candidate, or use a full reachability encoding. Repeated clauses and UNKNOWN outcomes do not establish an exclusion. A final assignment must be checked independently for the bijection, loop rejection, every short cycle and the exact expanded graph.

Equivalently, orient fixed incidence edges from row nodes to column nodes, and matching edges from vertex columns to their owned rows. A directed alternating cycle of length \(2\ell\) is exactly a directed \(\ell\)-cycle in the assigned graph. This bipartite representation isolates the nonlocal matching variable from the fixed covering geometry.

A cycle-spectrum diagnostic is

\[
\operatorname{tr}((PB)^k)=0\qquad(1\le k<g),
\tag{8}
\]

where \(P\) is the row-permutation matrix. The entries count directed walks and are nonnegative, so these equalities are equivalent to excluding all directed cycles shorter than \(g\). The eigenvalues of \(B\) alone do not replace this test: row permutation is not similarity, and it changes the directed cycle spectrum.

The first bounded experiment should therefore have explicit stages: certify the incidence LP and rank; decide the small-transversal filter; only then search row ownership for girth, and independently expand any qualifying witness. For a rejected incidence system, change hyperedges through degree-preserving permutation exchanges within the four blocks of (3). Those changes preserve (4), so they retain the qualifying weighted objective; rank and the transversal obstruction are rechecked. This is a global incidence search with no retained cyclic backbone.

The proposal supplies a new representation, an exact nonuniform full-support control, and an ownership-independent rejection test. It does not supply a high-girth ownership, establish favorable solver complexity, or justify another long run without the stated diagnostics.

## Reproduction

From the research-unit directory, regenerate the exact incidence data and its loopless control with

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_duality.py --output work/direction_duality_result.json
```

The [generator](direction_duality.py) uses only standard Python modules, verifies the block degrees, computes the modular determinant and checks all primal and dual equations before recording the result. It performs no LP solve or target-girth graph search. The existing `split_extension_dual*` artifacts remain frozen and unchanged.
