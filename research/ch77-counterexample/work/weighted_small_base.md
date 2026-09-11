# Small weighted base

Every positive weighted blow-up that could satisfy CH77 has a base sink strongly connected component of order at least **15**. This excludes a class of weighted representations; it does not exclude general CH77 graphs or resolve the mother conjecture.

## Disjoint neighborhood lemma

Let \(Q\) be a strongly connected loopless digraph of directed girth \(g\ge7\). Suppose a shortest directed cycle contains all but \(t\le2\) vertices. Then \(Q\) has \(g\) vertices whose outgoing neighborhoods are pairwise disjoint.

Write the shortest cycle as \(c_0c_1\cdots c_{g-1}c_0\), with indices modulo \(g\). It has no chords: a chord together with the returning cycle segment would give a shorter directed cycle. For an off-cycle vertex \(z\), define

\[
I_z=\{i:c_i\to z\},\qquad J_z=\{j:z\to c_j\}.
\]

A path \(c_i\to z\to c_j\) forces the forward cyclic distance from \(i\) to \(j\) to belong to \(\{1,2\}\). Distance zero gives a directed 2-cycle, and a distance larger than two gives a cycle shorter than \(g\). Likewise a path through two distinct outsiders forces that distance to belong to \(\{1,2,3\}\).

Define the competition graph on the rows of \(Q\): two rows are adjacent when their outgoing neighborhoods intersect. We prove that its edges can be covered by at most \(t\) vertices. The remaining at least \(g\) rows prove the lemma.

### Zero or one outsider

For \(t=0\), each row has a distinct singleton outgoing neighborhood.

For \(t=1\), strong connectivity makes \(I_z,J_z\) nonempty. The length-two restriction gives exactly two interface types:

* \(I_z=\{i\}\), with nonempty \(J_z\subseteq\{i+1,i+2\}\). Every competition edge meets \(z\), so delete row \(z\).
* \(I_z=\{i,i+1\}\), with \(J_z=\{i+2\}\). The competition edges are \(c_ic_{i+1}\) and \(zc_{i+1}\), so delete row \(c_{i+1}\).

To see that these types are exhaustive, fix any \(j\in J_z\). The restriction gives \(I_z\subseteq\{j-2,j-1\}\). If both possible indices occur, intersect their permitted target sets to obtain \(J_z=\{j\}\).

### Two unjoined outsiders

Suppose there is no arc between \(x,y\). Each interface has one of the two types above. Select its specified row for deletion. These at most two choices cover every competition edge except possibly \(xy\).

If either interface has singleton \(I_z\), its selected row is \(x\) or \(y\), covering \(xy\). Otherwise both \(J_x,J_y\) are singletons. An edge \(xy\) then requires \(J_x=J_y\); the two previously selected cycle rows coincide, leaving a second deletion available for \(x\). Thus two deletions suffice.

### Two joined outsiders

Suppose \(x\to y\). The reverse arc is impossible because \(g\ge7\). Strong connectivity implies \(I_x\ne\varnothing\) and \(J_y\ne\varnothing\); the other two interfaces may be empty.

Fix \(j_0\in J_y\). The length-three restriction places \(I_x\) inside the three consecutive indices \(j_0-3,j_0-2,j_0-1\). Rotate the cycle and choose integer representatives so that

\[
\min I_x=0,\quad \max I_x=a\in\{0,1,2\},\quad
\min J_y=d,\quad \max J_y=e,\quad a+1\le d\le e\le3.
\]

Indeed, the source endpoints \(0,a\) restrict \(J_y\) to the intersection of \(\{1,2,3\}\) and \(\{a+1,a+2,a+3\}\). As \(g\ge7\), these representatives have no extra identifications modulo \(g\).

The full graph is contained in the supergraph with interfaces

\[
I_x=[0,a],\qquad J_x=[a+1,2],\qquad
I_y=[e-2,d-1],\qquad J_y=[d,e],
\]

together with the cycle and \(x\to y\). Intervals here contain integers; an interval whose lower endpoint exceeds its upper endpoint is empty. The bounds on \(J_x\) follow by intersecting the length-two restrictions for source endpoints \(0,a\). The bounds on \(I_y\) follow by intersecting those for target endpoints \(d,e\). Enlarging an interface only adds competition edges, so it suffices to cover each displayed supergraph.

There are precisely ten triples \(0\le a\le2\), \(a+1\le d\le e\le3\). These row deletions suffice:

| \(a\) | \(d\) | \(e\) | Delete |
|---:|---:|---:|---|
| 0 | 1 | 1 | \(c_0,x\) |
| 0 | 1 | 2 | \(x,y\) |
| 0 | 1 | 3 | \(x,y\) |
| 0 | 2 | 2 | \(c_1,x\) |
| 0 | 2 | 3 | \(x,y\) |
| 0 | 3 | 3 | \(c_2,x\) |
| 1 | 2 | 2 | \(c_1,x\) |
| 1 | 2 | 3 | \(c_1,y\) |
| 1 | 3 | 3 | \(c_1,c_2\) |
| 2 | 3 | 3 | \(c_1,c_2\) |

This is a finite symbolic certificate valid for every \(g\ge7\). All nontrivial row intersections are among \(c_{-1},c_0,c_1,c_2,x,y\). Their outgoing targets belong to \(\{c_0,c_1,c_2,c_3,x,y\}\). Every other cycle row has a distinct singleton target outside that set. The cycle labels from \(-1\) through \(3\) are distinct for every \(g\ge7\), and the boundary relation \(c_{-1}\to c_0\) is unchanged. Consequently checking the six displayed local rows proves each entry for all such \(g\), rather than only for tested cycle lengths. Removing the listed two rows leaves four disjoint local rows and \(g-4\) disjoint other rows. This completes the proof.

## Weighted consequence

Assign nonnegative vertex weights \(w_v\) such that every outgoing neighborhood has weight at least \(r>0\). Summing the \(g\) pairwise-disjoint neighborhood inequalities gives

\[
\sum_v w_v\ge rg.
\]

For a proposed positive integer weighted CH77 base, each outgoing mass is at least 7 and the total weight is at most 77. Restrict to a sink strongly connected component. Its outgoing neighborhoods remain inside the component, so all weighted inequalities survive. If the original base has at most 14 vertices, this component also has at most 14 vertices and girth at least 12. A shortest cycle leaves at most two outsiders, and the lemma forces its weight to be at least \(7\cdot12=84\), a contradiction. More generally, every sink component of an admissible weighted base has at least 15 vertices.

## Reproduction

[weighted_small_base.py](weighted_small_base.py) checks the ten symbolic certificates with exact set operations, checks their cycle embeddings, and exhausts the permitted one-outsider and unjoined two-outsider interfaces at cycle lengths 7 and 12. These checks substantiate the finite certificates; the reduction above proves their exhaustive scope and validity for every \(g\ge7\).

From the research unit directory, after setting the cache environment variables documented in [README.md](../README.md):

```sh
uv run work/weighted_small_base.py
```

The checker uses only the Python standard library and prints its result as JSON. It does not enumerate all base digraphs.
