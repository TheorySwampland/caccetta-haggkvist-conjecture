# A critical cycle excludes the fixed support-injection family

Every injection of the frozen 29 positive-support owners into the 48 projected original rows has a directed cycle of length at most eight. Thus the supported girth-nine target is excluded for this incidence system. The proof retains all 48 candidate rows and all 29 owners, and covers every directed cyclic order of the critical nine-vertex transversal.

The finite argument is small: 25,920 choices of the cycle rows reduce to six possible intersection patterns and 36 directed cycle cases. In every case, original owner zero must receive row 16 or row 28; that assignment leaves original owner seven with no safe row. The result stores a short return-path certificate for every excluded alternative. No SAT solver or branching search over outside ownerships is used.

## Fixed support and the critical transversal

Use the incidence source and exact positive-support projection in [support_ownership_structure_result.json](support_ownership_structure_result.json), bound to [direction_constructive_result.json](direction_constructive_result.json). The owner set is

\[
P=\{0,2,3,7,8,10,11,12,13,16,17,18,19,20,21,24,28,29,30,31,32,33,35,38,42,44,45,46,47\}.
\tag{1}
\]

For each original indexed row \(i\in\{0,\ldots,47\}\), let \(R_i\) be its intersection with \(P\). An injection \(f:P\hookrightarrow\{0,\ldots,47\}\) defines \(N^+(u)=R_{f(u)}\). The proof imposes no restriction to the 29 tight rows, no inherited lower bound on column counts, and no conditions on the 19 deleted zero-weight owners.

The nine-set

\[
T=\{10,12,17,20,21,38,44,45,47\}
\tag{2}
\]

meets every one of the 48 projected rows, as checked directly. Suppose an injection had directed girth at least nine. Every vertex of \(T\) would have an outgoing neighbor in \(T\), so the induced graph on \(T\) would contain a cycle. Its length must be nine. Any additional arc within \(T\), including a loop, would close a cycle of length at most eight along this spanning cycle. Consequently the induced graph is exactly a directed nine-cycle.

Write its successor permutation as \(\sigma\). The row owned by \(\sigma^{-1}(h)\) must intersect \(T\) in precisely \(\{h\}\). Choosing the cycle rows therefore amounts to choosing one row from each of the following head classes, listed in the increasing order of \(T\):

| Head \(h\) | 10 | 12 | 17 | 20 | 21 | 38 | 44 | 45 | 47 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Number of rows with \(R_i\cap T=\{h\}\) | 4 | 3 | 5 | 3 | 3 | 4 | 2 | 3 | 2 |

These classes are disjoint, so the chosen nine row indices are automatically distinct. Their Cartesian product has exactly 25,920 elements. The other 39 original rows remain available to the twenty owners in \(X=P\setminus T\).

## Outside overlap restricts the cyclic order

Fix a proposed choice of one cycle row per head. For an outside vertex \(x\in X\), consider the cycle owners whose selected rows contain \(x\). Since the row eventually owned by \(x\) also meets \(T\), choose one of its targets \(t\in T\). Every incoming cycle arc \(u\to x\), followed by \(x\to t\) and the cycle segment from \(t\) back to \(u\), gives a simple directed cycle of length

\[
2+d_C(t,u).
\tag{3}
\]

Here \(d_C(t,u)\in\{0,\ldots,8\}\), and the cycle is simple because \(x\notin T\). Girth at least nine requires \(d_C(t,u)\ge7\). Thus

\[
u\in\{\sigma^{-1}(t),\sigma^{-2}(t)\}.
\tag{4}
\]

There can be at most two such incoming cycle owners; if there are two, they are consecutive on the cycle. Their singleton heads, which are their successors, are consecutive as well.

Build an undirected graph on the nine heads, joining two heads when their chosen rows share an outside vertex. A necessary condition is therefore that no outside vertex occur in three chosen rows, and that this head graph be a subgraph of the undirected nine-cycle. In particular it has maximum degree at most two and no cycle component on fewer than nine heads. These conclusions count intersections only on \(X\), not on deleted columns or unselected rows.

The complete Cartesian-product check has the following outcome, using the listed rejection order:

| Outcome | Choices |
| --- | ---: |
| Some outside vertex occurs in at least three selected rows | 25,663 |
| No such triple, but some head has at least three neighbors | 251 |
| A proper cycle component remains | 0 |
| Survives the necessary overlap condition | 6 |

Every rejected choice has a stored witness: its lexicographic product index and either an outside vertex occurring at least three times or a head whose degree exceeds two. The head classes and ordering needed to reconstruct each choice are saved. The six survivors are listed below; each row vector is indexed by the increasing head order in (2), and its entries are original row indices.

| Chosen row vector | Path component sizes | Directed cycle orders |
| --- | --- | ---: |
| 18, 19, 6, 11, 22, 20, 30, 8, 37 | 4, 1, 4 | 8 |
| 18, 19, 12, 11, 22, 20, 30, 8, 37 | 4, 1, 4 | 8 |
| 18, 19, 12, 11, 39, 23, 30, 8, 37 | 6, 1, 2 | 8 |
| 18, 19, 38, 11, 22, 20, 30, 8, 37 | 5, 4 | 4 |
| 18, 19, 38, 11, 39, 23, 30, 8, 37 | 7, 2 | 4 |
| 46, 19, 38, 11, 22, 20, 30, 8, 37 | 5, 4 | 4 |

The path sizes are component multisets; their displayed order has no mathematical significance.

## Complete coverage of directed cycle orders

There are \(8!=40,320\) directed cycles on the nine labeled vertices after representing each cycle with head ten first. This removes only rotation of its written list. It does not identify a cycle with its reversal or assume any incidence automorphism.

In each of the six surviving head graphs, every component is a path, possibly a single vertex. A containing nine-cycle must traverse each nontrivial path contiguously, in one of its two orientations: every internal path vertex already has its two cycle neighbors fixed. Conversely, any cyclic ordering of these oriented path components gives a containing undirected cycle, hence a possible directed order for this necessary screen.

The checker permutes all components, chooses both orientations of every nontrivial path, concatenates them, and then rotates the resulting list so that head ten is first. It removes only duplicate lists produced by cyclic rearrangements of the components. The first three patterns have two nontrivial paths and one isolated vertex, giving \(2^2\cdot2!=8\) orders each. The last three have two nontrivial paths, giving \(2^2=4\) orders each. Thus exactly 36 choice/order pairs remain. Every directed cyclic order compatible with every possible cycle-row selection is covered.

For each pair, the selected row indexed by head \(h\) is assigned to its predecessor \(\sigma^{-1}(h)\). The resulting partial graph contains the directed nine-cycle on \(T\), all selected arcs from \(T\) to \(X\), and no assigned outgoing rows on \(X\). It has girth exactly nine.

## One forced row makes an outside domain empty

Assume the current partial graph \(G\) has no directed cycle of length at most eight. Let \(u\) be unassigned and let \(i\) be an unused original row. The row is individually safe precisely when no vertex of \(R_i\) has a path of length at most seven to \(u\) in \(G\). The length-zero path is included, so loops are rejected.

Indeed, a return path together with a new arc \(u\to v\) closes a cycle of length at most eight. Conversely, any new simple forbidden cycle uses exactly one outgoing arc of the newly assigned owner \(u\); deleting that arc leaves an existing return path of length at most seven. This is the one-row criterion proved in [partial_owner_structure.md](partial_owner_structure.md), with unused rows drawn from the full injection range rather than from a square permutation system.

In every one of the 36 cases, the initial graph leaves original owner zero with a singleton safe domain. It is row 16 in eighteen cases and row 28 in eighteen cases. Their projected neighborhoods, in original vertex labels, are

\[
R_{16}=\{7,16,29,33,47\},\qquad
R_{28}=\{2,7,19,24,45\}.
\tag{5}
\]

Exactly 39 rows are unused at this point. For each of the other 38 rows, the result stores a path of length at most seven from a vertex of that row to owner zero, using only the nine already assigned cycle rows. Thus every girth-nine completion must use the specified singleton row at owner zero. Adding that row is checked to preserve girth nine; in both cases it adds the arc \(0\to7\).

After this forced assignment, exactly 38 original rows remain unused and nineteen outside owners remain unassigned. For original owner seven, every one of those 38 rows has a forbidden return path of length at most seven in the enlarged partial graph. The result stores all these paths as well. Hence owner seven has no possible row, contradicting the existence of a complete injection.

Each stored path is simple, begins in the excluded row's projected neighborhood, ends at the relevant unassigned owner, and uses only arcs already justified by the selected cycle rows and, in the second step, the forced row at zero. Paths of length zero certify loops. The complete certificate consists of

\[
36\,(38+38)=2,736
\]

explicit return paths, together with the 36 cycle assignments and their forced rows. No matching assumption or branching over other outside owners is needed for this final contradiction.

## Verification and exact scope

The [checker](critical_cycle_obstruction.py) reconstructs the full projection from the original source, enumerates every cycle-row choice, verifies every rejection witness, generates all compatible directed orders, computes exact short-return domains, and checks every saved path while producing [critical_cycle_obstruction_result.json](critical_cycle_obstruction_result.json). The result binds the two input artifacts and the proof/checker sources by SHA-256. All exploratory arithmetic and the final finite check fit within the authorized ten-second budget; individual runs used well below one second.

From the research-unit directory:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/critical_cycle_obstruction.py --output /private/tmp/ch77-critical-cycle-replay.json
```

Mathematical fields and source hashes must agree with the stored result; elapsed time may differ. The implication is a complete exclusion for girth at least nine on this fixed support \(P\), for every injection into all 48 original projected rows. Earlier bounded solver runs retain their recorded UNKNOWN status; this is a separate finite proof.

This closes the supported girth-nine target with the supplied weights and demand 441. It does not exclude changing the positive support, changing the incidence system, or reoptimizing a selected-row system to seek a counterexample at girth eight or below. The inherited covering value \(1105/147\) is an upper bound for a general selected-row system, so it cannot supply an unproved lower bound after row deletion. No general Caccetta–Häggkvist or unrestricted CH77 exclusion follows.
