# Simultaneous expansion along a type cycle

For the projective-complement port family, a directed type cycle of length \(k\) carrying at least three owners at every step forces an actual directed cycle of length at most \(3k\). If \(k\ge2\) and one of these flows has at least four owners, the bound improves to \(2k\). These statements couple the selected layers under one ownership; they do not assume that separately minimizing neighborhood unions can coexist.

The improved bound excludes the balanced type-count example stored in [direction_alternative.json](direction_alternative.json): its opposite flows of size four between types three and four force girth at most four. This is an exclusion of that count control and every wiring realizing it. It does not exclude every balanced count matrix or the full eight-block routing family.

## Fixed ownership and a simple type cycle

Block \(j\) has a point set \(V_j\) and distinct input-row identities indexed by projective lines in that block. A row indexed by line \(L\) has outgoing neighborhood \(V_j\setminus L\). Let \(U_j\) be the set of owners assigned rows of block \(j\) by one fixed bijective wiring, and put

\[
n_{ij}=|V_i\cap U_j|.
\tag{1}
\]

Consider a directed simple type cycle \(i_0,i_1,\ldots,i_{k-1},i_0\), with distinct block types when \(k\ge2\). Set

\[
S_a=V_{i_a}\cap U_{i_{a+1}},
\qquad a\pmod k.
\tag{2}
\]

Every owner in \(S_a\) has all its outgoing neighbors in the next block. If three owners are selected from each \(S_a\), the induced graph on those selected owners has arcs only from one layer to the next. Distinct selected owners in one layer have distinct assigned lines in the next block, because the global wiring is injective on row identities. The only geometric fact needed below is

\[
|L\cap L'|\le1\qquad\text{for distinct excluded lines }L,L'.
\tag{3}
\]

The selected subgraph retains all arcs between its vertices. It is used as a certificate inside the full graph; no owner or row demand is removed from the proposed full wiring.

## Three owners per layer leave a positive-outdegree core

Suppose every \(|S_a|\ge3\), and choose exactly three owners per layer. Repeatedly delete any sink of their induced graph. As long as two next-layer points remain, a deleted sink's excluded line contains both points.

Assume some layer were about to lose its second vertex, and consider the first such event across all layers. Every layer still contains at least two vertices immediately before that deletion. Let \(u\) be the first deleted owner from this layer, and \(v\) the owner now about to be deleted. At the time \(u\) was removed, its excluded line contained every then-remaining point of the next layer. It therefore contains the at least two points still present in that next layer now. The excluded line of \(v\) also contains those points, because \(v\) is a sink. This contradicts (3) and the distinctness of the two row identities.

Thus no layer loses a second vertex, regardless of the order of sink deletions. When peeling stops, each layer retains at least two vertices, and every remaining vertex has positive outdegree in the remaining graph. A finite graph with positive minimum outdegree contains a directed cycle. There were at most \(3k\) selected vertices, so the full graph has a cycle of length at most \(3k\).

This argument also works for \(k=1\): at the first attempted second deletion, the same two still-present points lie on both deleted owners' excluded lines. Hence an internal flow of size at least three forces a cycle of length at most three.

The proof uses nested surviving point sets under one simultaneous deletion process. It does not replace successive sets by independent local minimizers.

## A fourth owner improves the bound

Assume \(k\ge2\), all \(|S_a|\ge3\), and some \(|S_b|\ge4\). Suppose for contradiction that the full graph had no cycle of length at most \(2k\).

For every selection of three owners per layer, the preceding argument supplies a cycle in its \(3k\)-vertex induced graph. Every arc advances exactly one layer, so every simple cycle has length \(k\), \(2k\), or \(3k\). The first two possibilities are excluded by assumption. Consequently every such selection contains a spanning directed \(3k\)-cycle.

There can be no additional arc in this selected graph. Any additional arc shortcuts the spanning cycle and produces a shorter cycle; since its length is still a positive multiple of \(k\), it is at most \(2k\). Therefore each selected owner has exactly one outgoing neighbor among the three selected points of the next layer.

Fix three owners in every layer other than \(b\), including one fixed owner \(u\) in its predecessor layer. These layers are distinct because \(k\ge2\). Choose four distinct candidate points in \(S_b\). Each of their four three-point subsets can be used as layer \(b\). Under every such choice, the fixed owner \(u\) would have exactly one outgoing neighbor in that triple.

Let \(a\) be the number of its outgoing neighbors among the four candidate points. Each point occurs in three of the four triples, so summing these four purported outdegrees gives

\[
3a=4,
\tag{4}
\]

which is impossible for an integer \(a\). The assumption was false: an actual directed cycle of length at most \(2k\) exists.

This bound does not require selecting the four points to minimize a neighborhood union. The contradiction uses all four triples with the same fixed preceding owner and the same fixed choices in all other layers.

## Consequence at target girth twelve

Define a directed graph on the eight types by including \(i\to j\) exactly when \(n_{ij}\ge3\). For target girth at least twelve, the two bounds imply:

* There is no loop and no directed type cycle of length two or three.
* Every directed type cycle of length four or five has flow exactly three on every one of its arcs. Any flow at least four on such a cycle would force an actual cycle of length at most eight or ten.

These are necessary conditions on the type counts. They do not make a count matrix sufficient for a high-girth wiring: point-line compatibility and longer port paths remain additional constraints. They also do not prohibit all directed type cycles of length six or more.

In the stored balanced control, \(n_{34}=n_{43}=4\), with types numbered from zero. The two-layer bound gives girth at most four for every realizing wiring. This strengthens the earlier diagonal and opposite-flow tests, which that control had passed. Other type-count matrices require separate analysis.

## Exact finite control and the remaining limitation

The checker verifies the two supplied projective geometries directly: all pairs of distinct lines meet once, and every pair of distinct points belongs to a unique line. It checks all point triples, finding 234 noncollinear triples for order three and 1,120 for order four. For a noncollinear triple, the three lines through its complementary pairs are distinct, and their complement rows meet the triple in the three separate singleton heads.

That observation gives explicit partial controls showing why flows equal to three need care. For each \(k=2,3,4,5\), choose three noncollinear points in each of \(k\) actual blocks and assign the complementary-pair lines so that the selected owners induce a single directed \(3k\)-cycle. All other owners remain unassigned sinks. The result stores these partial injective assignments and their cycles. They can be extended to port bijections, but such extensions may introduce shorter cycles; these controls are not complete target wirings.

The checker also considers every abstract \(3\times3\) omitted-incidence pattern whose distinct rows have intersection at most one. There are 334 patterns. It tests all 111,556 ordered pairs as two consecutive layer transitions, using Boolean return products to check their cycles of lengths two, four and six. Every pair has one of these cycles; the twelve pairs with girth six are precisely spanning six-cycle controls with no additional selected arcs. This complete finite control is separate from the general sink-peeling proof.

Finally, all sixteen binary adjacency patterns on four points are checked against the four triple sums in (4). None has all four sums equal to one.

Only the consumed geometry, block-type, offset and stored-count fields of [direction_alternative.json](direction_alternative.json) are hashed as input. This allows unrelated canonical annotations to change without invalidating the finite check. The exact projected input fields, their SHA-256, the source hashes, the finite counts, the partial controls and the stored-count rejection are saved in [port_expansion.json](port_expansion.json).

From the research-unit directory:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/port_expansion.py --output /private/tmp/ch77-port-expansion-replay.json
```

The finite diagnostic uses no solver, no target wiring trial, and no type-count feasibility search. Its mathematical fields and hashes reproduce exactly; elapsed time may differ. The general cycle bounds and the rejection of one count control are established. The full mixed eight-block girth-twelve problem remains unresolved by these results.
