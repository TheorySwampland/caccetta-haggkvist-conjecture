# Return routing around a necessary transitive pattern

A nonempty triangle-free oriented graph with ordinary covering value below \(16/5\) must contain a transitive five-vertex tournament on the positive support of every such cover. This restriction is independent of the graph order and the number of distinct weights. It supplies a precise starting question about how dense acyclic neighborhoods can share outgoing mass while delaying returns. It does not supply a construction or justify another attachment enumeration, order choice, or solver run.

The distinction matters for the direction review. Completing the order-at-most-ten, two-weight branch establishes a restricted result; it does not show that an improving graph should have that representation. The transitive pattern below is mandatory throughout a larger triangle-free regime. The full mother conjecture also includes other girths: this particular threshold does not impose a transitive tournament on a CH77 cover of total eleven.

## Primary theorem and exact scope

Andrzej Grzesik, *On the Caccetta–Häggkvist Conjecture with a Forbidden Transitive Tournament*, Electronic Journal of Combinatorics **24**(2), P2.19 (2017), Theorem 6, printed page 4, states:

> every oriented graph on \(n\) vertices without \(\vec C_3\) and \(T_5\) has \(\delta^+\le\frac5{16}n\).

Here an oriented graph is finite, loopless, simple, and has no opposing arcs; \(T_5\) is the complete acyclic orientation on five vertices. The saved eight-page publisher PDF is dated May 5, 2017, with submission February 18, 2016 and acceptance April 21, 2017. The displayed theorem and its hypotheses were checked in extracted text and in the page image. Its published proof uses a flag-algebra certificate; this record applies the published theorem and does not independently replay that certificate. [Publisher PDF, Theorem 6](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v24i2p19/pdf), [saved version](direction_transitive_source.pdf).

The saved PDF has SHA-256 `1323152475ccd8328199f9a8381c2e684b866512a66c6df71fc1694ae8eba012`. The statement used here is the proved \(T_5\) case, not the paper's larger conjectural hierarchy.

## Transfer to the ordinary covering problem

For a nonempty graph \(G\) with no empty outgoing row, write

\[
\tau(G)=\min\{\mathbf1^{\mathsf T}x:A_Gx\ge\mathbf1,\ x\ge0\}.
\]

If \(G\) is oriented, directed-triangle-free, and \(T_5\)-free, then

\[
\tau(G)\ge\frac{16}{5}.
\tag{1}
\]

To prove (1), take a rational optimal cover. Such an optimum exists: the all-ones vector is feasible, capping each coordinate at one preserves every demand, and minimization over the resulting rational compact polytope admits a rational optimum. Let \(S\) be its positive support. Every row owned by \(S\) still has mass at least one in \(G[S]\). In particular, \(S\) is nonempty and these retained rows are nonempty.

Choose a positive integer \(d\) clearing the positive coordinates. Replace each \(v\in S\) by an independent fiber of size \(d x_v\), with all directed edges between fibers prescribed by \(G[S]\). The resulting graph has

\[
N=d\tau(G),\qquad \delta^+\ge d.
\]

It remains oriented and directed-triangle-free. A copy of \(T_5\) would use at most one vertex from each independent fiber, since every pair of tournament vertices is adjacent. Its five distinct fiber labels would therefore form a \(T_5\) in \(G[S]\). Thus the expansion is also \(T_5\)-free. Grzesik's theorem gives \(d\le5N/16\), proving (1).

More generally, let \(x\) be **any** feasible cover of an oriented directed-triangle-free graph, and suppose \(\mathbf1^{\mathsf T}x<16/5\). Its positive support must contain \(T_5\): otherwise apply (1) to the induced support, whose optimum is at most the supplied total. This argument also covers irrational supplied weights. It retains all demands on the induced support and does not assume that an optimum is positive on the original graph.

The implication is strict: only a total **below** \(16/5\) forces the pattern by this theorem. In particular, a triangle-counterexample cover of total at most three retains it. A general improvement below the older \(10/3\) benchmark need not cross \(16/5\), and the CH77 threshold eleven is outside this implication. No equivalence between the triangle case and the full mother conjecture is asserted.

## Exact attachment geometry

Fix an induced \(T_5\) with ordered vertices \(t_1,\ldots,t_5\), where \(t_i\to t_j\) exactly when \(i<j\). Put \(U=V(G)\setminus\{t_1,\ldots,t_5\}\). For \(v\in U\), define

\[
I(v)=\{i:t_i\to v\},\qquad O(v)=\{j:v\to t_j\}.
\]

The sets are disjoint by orientedness. If both are nonempty, triangle-freeness forces

\[
\max I(v)<\min O(v).
\tag{2}
\]

Indeed, \(j\in O(v)\) and \(i\in I(v)\) with \(j<i\) give \(v\to t_j\to t_i\to v\). Conversely, the ordering in (2) excludes every triangle using one outside vertex and two tournament vertices. Either set may be empty, and the unconnected tournament positions need not form an interval. No uniform adjacency inside or between attachment classes is imposed.

For any outside arc \(v\to w\), a second necessary condition is

\[
O(w)\cap I(v)=\varnothing.
\tag{3}
\]

An index in the intersection would give \(v\to w\to t_i\to v\). With an oriented graph already chosen on \(U\), conditions (2) and (3), disjointness of each \(I(v),O(v)\), and triangle-freeness of \(G[U]\) are jointly sufficient for triangle-freeness of the whole graph. They cover triangles containing respectively two, one, or zero tournament vertices; the tournament itself is acyclic. In particular, (2) and (3) alone do not rule out outside-only triangles.

Suppose additionally that a positive covering vector is tight on every row, \(A_Gx=\mathbf1\). This is an explicit hypothesis, available for the previously proved minimum-order threshold cores; it is not a pointwise normalization for an arbitrary fixed graph. The external outgoing mass of each tournament vertex satisfies

\[
R_i:=\sum_{v\in U:\ i\in I(v)}x_v
=1-\sum_{j>i}x_{t_j},\qquad
R_{i+1}-R_i=x_{t_{i+1}}>0.
\tag{4}
\]

Thus the later tournament vertices need strictly more external outgoing mass; in particular \(R_5=1\). Formula (4) follows by separating the later tournament vertices from the remaining entries of row \(t_i\). It does not say that the corresponding external neighborhoods are nested.

If a positive dual vector also satisfies \(A_G^{\mathsf T}y=\mathbf1\), the external incoming dual mass is

\[
L_i:=\sum_{v\in U:\ i\in O(v)}y_v
=1-\sum_{j<i}y_{t_j},\qquad
L_i-L_{i+1}=y_{t_i}>0.
\tag{5}
\]

These exact row and column budgets describe the imbalance that a return network must compensate. They impose neither an exterior size nor a weight-value count.

## Existing competitive control

Use the already frozen [64-vertex heterogeneous extremal graph](direction_extremal.md): four cyclically connected cells of size sixteen; the first cell induces \(C_{16}(1,2,3,4,5)\), and each other cell induces \(C_4[C_4]\). It is a known Razborov-class control with indegree and outdegree 21, girth four, and exact covering value

\[
\tau=\frac{64}{21}<\frac{16}{5},\qquad
\tau-3=\frac1{21}>0.
\]

Its first five labels \((0,1,2,3,4)\) induce \(T_5\). Uniform primal and dual vectors \(x=y=\mathbf1/21\) certify its value. The nonzero adjacency determinant \(-8{,}610{,}509{,}061\), together with the positive dual, proves that every optimal primal is this positive vector. Consequently the displayed tournament survives optimal-support reduction. The known construction lies within the previously reviewed Razborov forbidden-pattern class; containing \(T_5\) alone is not an escape from that class.

For this tournament, the external row masses in (4) are \((17,18,19,20,21)/21\), and the external column masses in (5) are \((21,20,19,18,17)/21\). The new checker verifies every actual attachment and every outside arc, all ten tournament arcs, both exact covering certificates, the determinant, and the girth. It reads and binds the existing full graph; it does not scan attachment assignments or candidate graphs.

## Next question and record

The proposed question is whether a return network around the necessary transitive pattern can satisfy (2)–(5) with a competitive exact cover while departing from the known hierarchical extremal constructions. For the actual triangle-counterexample threshold, a retained Razborov escape pattern is also necessary by the separate [weighted pattern theorem](direction_pattern_weighted.md). Neither condition alone predicts feasibility or improvement, and this note does not assert that their joint appearance suffices.

A useful next construction would need to explain how its external routing shares mass without short returns, then compare its complete positive support and exact covering value with a matched reference. Merely containing \(T_5\), changing indegrees, or introducing an induced pattern would not earn a new run. No attachment enumeration, graph family, order cap, LP, or solver is selected here.

[direction_transitive.py](direction_transitive.py) and [direction_transitive.json](direction_transitive.json) preserve the fixed control, exact interface data, primary version, and hashes of the note, code, source PDF, and reused artifacts. From the research unit, replay without changing the saved result:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_transitive.py --check
```

To write a separate replay, replace `--check` with `--output <path>`.
