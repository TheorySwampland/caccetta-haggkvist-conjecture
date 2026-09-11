# Every individually safe arc of a split circulant

For every proper split of vertex zero in \(C_{78}(1,\ldots,7)\), all individually safe missing arcs are incident to one of the two copies. Their complete set depends only on the two incoming parts and their extrema. Each normalized seed has between 11 and 16 candidates, with 807 candidates in total across all 63 seeds.

This classification concerns the seed **before any additional arc is inserted**, including before the previously used arc \(78\to8\). It does not assert that all individually safe arcs can be added simultaneously.

## Seed and notation

The ordinary vertices are \(O=\{1,\ldots,77\}\). The two copies are \(C=\{0,78\}\), and both have outgoing neighbors \(1,\ldots,7\). Partition the seven incoming tails

\[
T=\{71,\ldots,77\}
\]

into two nonempty sets \(I_0,I_{78}\). Tail \(t\in I_c\) enters copy \(c\); all other original arcs remain unchanged. Put

\[
a_c=\min I_c,\qquad b_c=\max I_c.
\]

Swapping the copies allows the normalization \(71\in I_0\). The six remaining assignments give 63 proper normalized partitions. In the recorded mask convention, bit \(j\) assigns tail \(72+j\) to copy 0 when set, and to copy 78 otherwise; masks 0 through 62 are used, while mask 63 would leave copy 78 without an incoming arc.

Every seed has 79 vertices, 553 arcs and exact outdegree 7. Collapsing the two copies to zero maps every arc to \(C_{78}(1,\ldots,7)\), so a short cycle would project to a forbidden short closed walk. The seed has girth at least 12. If \(c\) is the copy receiving tail 77, the cycle

\[
c,7,14,\ldots,77,c
\]

has length 12, giving equality.

## Complete distance formula

Write \(d(x,y)\) for the directed shortest-path distance in the seed, with \(d(x,x)=0\). For distinct ordinary vertices \(u,v\),

\[
d(u,v)=\left\lceil\frac{(v-u)\bmod78}{7}\right\rceil.
\tag{1}
\]

Indeed, projection gives the lower bound from the base circulant. Every base path ending at an ordinary vertex lifts: an incoming arc chooses its assigned copy, and both copies have all the original outgoing arcs. Thus a shortest base path can be lifted and equality follows.

For a copy \(c\) and an ordinary vertex \(v\),

\[
d(c,v)=\left\lceil\frac v7\right\rceil.
\tag{2}
\]

The same lifting argument applies from either initial copy. For the two distinct copies,

\[
d(0,78)=d(78,0)=12.
\tag{3}
\]

A path between distinct copies projects to a nonempty closed walk at zero in the base, so it has length at least 12. Conversely, any incoming tail of the destination copy is at distance 11 from the starting copy and gives a path of length 12.

For an ordinary vertex \(v\) and a copy \(c\), the last edge must come from \(I_c\). Hence

\[
d(v,c)
=1+\min_{t\in I_c}
\left\lceil\frac{(t-v)\bmod78}{7}\right\rceil.
\tag{4}
\]

This has the following closed form:

\[
d(v,c)=
\begin{cases}
1+\left\lceil(a_c-v)/7\right\rceil,&1\le v\le70,\\
1,&v\in I_c,\\
2,&71\le v<b_c,\ v\notin I_c,\\
12,&b_c<v\le77.
\end{cases}
\tag{5}
\]

For \(v\le70\), all incoming tails are ahead of \(v\), and the smallest tail minimizes (4). For \(v\ge71\), membership in \(I_c\) gives the existing edge. If \(v\notin I_c\) but \(v<b_c\), an incoming tail lies one through six positions ahead, giving distance two. If \(v>b_c\), every incoming tail is behind it, and every positive residue in (4) lies between 72 and 77, giving distance 12.

Together with zero diagonal entries, equations (1)–(5) specify the entire distance matrix. In particular, every distance is finite.

## Safe missing-arc theorem

A missing nonloop arc \(x\to y\) can be added individually while keeping girth at least 12 exactly when

\[
d(y,x)\ge11.
\tag{6}
\]

A new short cycle would use the new arc and an old return path of at most ten edges; conversely, a shortest such return path forms a short cycle with the new arc.

The complete set satisfying (6) is:

1. **Opposite-copy incoming arcs:** for each \(c\in C\) and \(t\in T\setminus I_c\), add the missing arc \(t\to c\). There are seven such arcs in total.
2. **Arcs between the copies:** \(0\to78\) and \(78\to0\).
3. **Additional outgoing arcs from a copy:** for each \(c\in C\), the ordinary targets are exactly

\[
v\in[8,a_c-64]_{\mathbb Z}
\ \cup\
[b_c+1,77]_{\mathbb Z}.
\tag{7}
\]

An integer interval is empty when its lower endpoint exceeds its upper endpoint.

To prove completeness, first take both endpoints ordinary. By (1), a return distance of at least 11 means that the forward step of the proposed arc lies between 1 and 7. Such an ordinary-to-ordinary arc is already present. Thus no missing arc between two ordinary vertices is safe.

For an arc from an ordinary tail to a copy, (2) shows that safety requires the tail to lie in \(T\). The missing arcs among these are precisely the opposite-copy incoming arcs in item 1. Equation (3) proves item 2.

For an arc from a copy \(c\) to an ordinary vertex \(v\), the existing targets \(1,\ldots,7\) are excluded. For \(8\le v\le70\), equation (5) and criterion (6) give

\[
1+\left\lceil(a_c-v)/7\right\rceil\ge11
\quad\Longleftrightarrow\quad
v\le a_c-64.
\]

For \(71\le v\le77\), equation (5) gives safety exactly when \(v>b_c\). This is item 3 and completes the classification.

Under the normalization \(71\in I_0\), the low interval for copy 0 is empty. The low interval for copy 78 always contains 8, since \(a_{78}\ge72\). This recovers the previously used universally safe arc \(78\to8\) without treating it as already present.

The seven opposite-copy incoming arcs preserve the collapse homomorphism. Every other listed arc breaks that particular homomorphism: an arc between the copies projects to a loop, and a new outgoing ordinary target projects to a step outside \(1,\ldots,7\).

## Count

The two intervals in (7) contain

\[
(a_c-71)+(77-b_c)=6-(b_c-a_c)
\]

targets. They are disjoint. Including the seven incoming arcs and two copy-to-copy arcs, the total is

\[
N_{\mathrm{safe}}
=21-\bigl((b_0-a_0)+(b_{78}-a_{78})\bigr).
\tag{8}
\]

The two integer interval hulls of the incoming parts cover all seven tails, so their lengths imply that the sum of their spans is at least 5. Their two maxima are distinct and sum to at most \(77+76\), while their two minima are distinct and sum to at least \(71+72\). Thus the sum of the spans is at most 10. Consequently

\[
11\le N_{\mathrm{safe}}\le16.
\]

The exact distribution over the 63 normalized partitions is:

| Individually safe arcs | Number of partitions |
| ---: | ---: |
| 11 | 16 |
| 12 | 16 |
| 13 | 12 |
| 14 | 8 |
| 15 | 5 |
| 16 | 6 |

The total number of listed arcs across these seeds is 807.

## Supergraph scope and compatibility

Any addition-only supergraph on the same 79 vertices that retains girth at least 12 can use only arcs from this initial list. An initially unsafe missing arc already has a short return path in the seed, and that path remains present after any further additions. This observation covers arbitrary compatible supergraphs, regardless of the order in which their arcs might be added.

The converse is false for arbitrary subsets of the list. Both \(0\to78\) and \(78\to0\) are individually safe in every seed, yet adding them together creates a directed 2-cycle. Compatibility must therefore be checked separately. The present note neither enumerates compatible subsets nor claims that the union of the safe list is admissible.

## Exact check and reproduction

[split_extension_arc.py](split_extension_arc.py) reconstructs all 63 normalized proper partitions. It compares the closed distance formulas against independently implemented directed BFS for every ordered vertex pair, totaling 393,183 distance entries. It checks exact outdegrees, girth 12, and equality between the complete safe-arc formula and a direct scan of every missing nonloop arc using the BFS return distance.

The preserved [result](split_extension_arc_result.json) stores every incoming partition, its extrema, the complete individually safe arc list, and hashes of the seed adjacency and distance matrix. All distance entries and all 807 candidates matched. The complete audit took approximately 0.183 seconds with Python 3.13.2 and only the standard library.

From the research-unit directory, with the cache exports in [README.md](../README.md):

~~~sh
uv run work/split_extension_arc.py --output work/split_extension_arc_recheck.json
~~~

The result binds the source through SHA-256. The audit performs no search over subsets of additions. The universal formulas follow from the distance and return-path arguments above; the finite check covers all normalized proper partitions in the recorded convention.
