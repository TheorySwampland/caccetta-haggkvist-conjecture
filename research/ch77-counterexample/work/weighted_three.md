# Three outside vertices

A complete attachment enumeration proves that every strongly connected digraph of order \(15\) and directed girth \(12\) has twelve vertices with pairwise-disjoint outgoing neighborhoods. Consequently every weighted CH77 base has a sink strongly connected component of order at least **16**.

This is a restricted representation exclusion. It does not exclude general CH77 graphs and does not produce a mother-conjecture counterexample.

## Scope of the graph model

Choose a shortest directed cycle \(C=(c_0,\ldots,c_{11})\). It has no chord: any extra arc between its vertices, together with the returning cycle segment, would make a cycle shorter than \(12\). Label the remaining three vertices \(x_0,x_1,x_2\). Their induced digraph \(F\) is acyclic, since any directed cycle inside it would have length at most three.

Up to relabeling the outside vertices, there are exactly six possibilities for \(F\):

* No arc.
* One arc.
* Two arcs with a common source.
* Two arcs with a common target.
* A path of length two.
* A transitive tournament.

This list follows by the number of arcs. At two arcs the three stated incidence patterns exhaust the possibilities; an acyclic tournament is the only three-arc case. Each representative in the code has \(x_0\) as a source.

Define entry and exit sets

\[
I_z=\{i:c_i\to x_z\},\qquad
J_z=\{j:x_z\to c_j\}.
\]

Strong connectivity requires every source of \(F\) to have nonempty \(I_z\), and every sink of \(F\) to have nonempty \(J_z\). These conditions are also sufficient for strong connectivity: each outside vertex is reached from a source of the acyclic digraph and can reach a sink, while the cycle connects all entry and exit points.

## Complete excursion condition

Let \(d_F(z,w)\) be the length of a shortest directed path from \(x_z\) to \(x_w\) inside \(F\), with \(d_F(z,z)=0\). For a reachable pair and every \(i\in I_z,j\in J_w\), girth at least \(12\) requires

\[
1\le (j-i)\bmod12\le d_F(z,w)+2.
\tag{1}
\]

Indeed, a shortest outside path gives a path from \(c_i\) to \(c_j\) of length \(d_F(z,w)+2\le4\). Equal endpoints give a forbidden short cycle. Otherwise append the returning segment of \(C\); a forward cyclic distance exceeding the path length gives a cycle shorter than \(12\).

Condition (1) is also sufficient. Every cycle meets \(C\), since \(F\) is acyclic. Decompose it into cycle arcs and excursions through outside vertices. A cycle arc advances one position. An excursion advances a positive number of positions bounded above by its length, by (1) and the inequality between shortest-path length and its actual length. The sum of all advances is a positive multiple of \(12\), since the walk returns to its initial cycle vertex. Its length is therefore at least \(12\). The original cycle remains present, so girth is exactly \(12\).

This sufficiency argument accounts for cycles using several separate outside excursions; the enumeration does not merely check each attachment in isolation.

## Finite complete enumeration

For each outside vertex define

\[
L_z=\min_{\substack{w\text{ a sink of }F\\z\leadsto w}}
\bigl(d_F(z,w)+2\bigr).
\]

Every vertex of a finite acyclic digraph reaches a sink, so \(L_z\) is defined and belongs to \(\{2,3,4\}\). Choose a sink attaining the minimum and one of its nonempty exit positions \(j\). Condition (1) places all of \(I_z\) inside the \(L_z\) consecutive positions immediately before \(j\). Thus every admissible nonempty entry set is a subset of a cyclic interval of length \(L_z\).

The generator enumerates exactly those subsets, allowing an empty entry set only when \(x_z\) is not a source. It removes rotational redundancy by rotating \(I_0\) so that its first position is \(0\). More explicitly, every nonempty subset lying in an interval of length at most four has one gap around the 12-cycle larger than all its other gaps. The position following that unique gap is its canonical first position. Hence the normalized possibilities for \(I_0\) are precisely

\[
I_0=\{0\}\cup T,\qquad T\subseteq\{1,\ldots,L_0-1\}.
\]

No graph is lost by this rotation.

For each enumerated entry family, define the maximal compatible exit set

\[
J_w^{\max}=
\bigcap_{\substack{z:d_F(z,w)<\infty\\ i\in I_z}}
\{i+1,\ldots,i+d_F(z,w)+2\}\pmod{12}.
\tag{2}
\]

An intersection over no indices is the whole cycle. Discard a family if \(J_w^{\max}\) is empty for a sink. Every surviving family, with all exits from (2), is strongly connected and has girth \(12\), by the preceding arguments.

Every original graph belongs to this enumeration up to the allowed relabeling and rotation, and it is a subgraph of the corresponding maximal-exit graph. Entry sets and outside arcs are unchanged; only compatible exits may be added. If selected outgoing neighborhoods are disjoint in that supergraph, they remain disjoint after any of these exits are deleted. Thus a packing certificate for each maximal-exit graph proves the claimed result for every original graph.

## Exact certificate

For a graph \(Q\), join two row indices in an auxiliary undirected graph when their outgoing neighborhoods intersect. Deleting at most three vertices covering all auxiliary edges leaves at least twelve rows with pairwise-disjoint outgoing neighborhoods. The generator searches for this cover by branching on the two endpoints of an uncovered edge, to depth at most three.

Every maximal-exit graph had such a cover:

| Outside digraph | Entry family examined | Maximal-exit graph | Packing certificate |
| --- | ---: | ---: | ---: |
| No arc | 1,152 | 1,152 | 1,152 |
| One arc | 2,400 | 528 | 528 |
| Common source | 2,500 | 132 | 132 |
| Common target | 4,800 | 178 | 178 |
| Length-two path | 9,800 | 424 | 424 |
| Transitive tournament | 4,900 | 200 | 200 |
| Total | 25,552 | 2,614 | 2,614 |

These are counts of the stated normalized attachment models, not counts of graph isomorphism classes. Each certificate is stored in [the result file](weighted_three_result.json) as three entry masks, three exit masks, and a mask of the removed rows. Bits \(0,\ldots,11\) denote cycle vertices; bits \(12,13,14\) denote outside vertices. The result binds the generator source and each ordered certificate collection by SHA-256.

No packing defect occurred. No LP solver was required: selecting twelve disjoint rows directly gives the integer dual vector with value \(1\) on those rows and \(0\) elsewhere, whose total is \(12\).

## Weighted consequence

For arbitrary nonnegative weights satisfying

\[
\sum_{u\in N_Q^+(v)}w_u\ge r>0\qquad\text{for every }v,
\]

summing the twelve disjoint-neighborhood inequalities gives

\[
\sum_v w_v\ge12r.
\]

In particular, the fixed base cannot have \(\tau(Q)<12\), and demand \(7\) requires total weight at least \(84\).

Now consider any weighted CH77 base with a sink strongly connected component of order at most \(15\). All its outgoing mass stays in the component, so its weighted inequalities survive. Positive outgoing demand excludes an acyclic singleton sink and ensures a shortest cycle exists. If the shortest cycle has length \(12\) and the component has order \(15\), the enumeration applies. Every other case with order at most \(15\) and girth at least \(12\) leaves at most two vertices outside a shortest cycle, so [the previous lemma](weighted_small_base.md) gives the bound \(rg\ge12r\). At \(r=7\), either case contradicts a total weight of at most \(77\).

Therefore **every viable weighted CH77 base has all its sink strongly connected components of order at least 16**. Equivalently, the ordinary fractional total-domination LP on any base of order at most \(15\), positive minimum outdegree, and girth at least \(12\) has optimum at least \(12\). Arbitrarily deleting vertex rows produces another base, but every resulting base still of order at most \(15\) falls within this same structural exclusion.

## Reproduction and independent check

From the research-unit directory, using the writable cache exports in [README.md](../README.md):

~~~sh
uv run work/weighted_three.py --output work/weighted_three_result.json
uv run work/weighted_three_verify.py work/weighted_three_result.json
~~~

Both commands use only the Python standard library and one process. The recorded run completed the generator in under one second; the separate verifier also completed in under one second on the local machine.

The [generator](weighted_three.py) uses bit masks, rotated windows, outside shortest paths, and a bounded vertex-cover search. It checks strong connectivity and girth by directed BFS for every emitted maximal-exit graph.

The [separate verifier](weighted_three_verify.py) does not import the generator. It reconstructs entry sets using combinations of cycle positions and tests cyclic-window membership directly; it computes outside distances by BFS and exits by explicit modular inequalities. It requires the stored certificate keys to equal the complete independently reconstructed family, checks every selected-row target multiplicity, and verifies girth with Boolean relation powers. Thus it checks both the individual certificates and absence of omitted compatible families.

An additional independent agent review reconstructed all outsider digraph classes, checked the window filter against all \(2^{12}-1\) nonempty cycle masks, and used all outside paths for the excursion test. It recovered the same 25,552 entry families and 2,614 maximal-exit graphs, with every packing certificate valid. The proof and explicit certificates, rather than the review report alone, establish the exclusion.

This result addresses the three-outsider boundary. It makes no claim about four or more outside vertices. The next order that remains for weighted SAT is \(16\); a prospective counterexample still requires an exact expanded graph and the full independent verification specified in the unit statement.
