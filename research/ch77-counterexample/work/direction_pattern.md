# Exact induced patterns in Razborov's theorem

Figure 1 contains three four-vertex patterns, each with four arcs. The exact adjacency lists below distinguish the pendant patterns from three-edge stars: each pendant includes the horizontal arc across the top of the printed diagram.

This is a transcription and structural-control record. It supplies no counterexample and starts no graph-family search.

## Primary location and quantifier

The source is Razborov, [arXiv:1107.2247v2](https://arxiv.org/pdf/1107.2247v2), Figure 1 on printed page 3, and Claim 2.2 and Theorem 3.1 on printed page 7. Both complete pages and a five-times-scale crop of Figure 1 were visually inspected from the [saved primary PDF](direction_extremal_source.pdf); its hash is bound in the result.

Theorem 3.1 assumes an oriented graph with no directed triangle and no induced copy of **any of the three patterns**. It concludes that some outdegree is at most \((n-1)/3\). All three absences are simultaneous hypotheses. The theorem does not supply three separate one-pattern exclusions. Claim 2.2 states that all three are absent from the paper's extremal construction.

## Complete adjacency

For the twisted circle, label the left, top, right and bottom vertices \(0,1,2,3\), respectively. The complete outgoing rows are

~~~text
0: 1,3
1: 2
2: 3
3:
~~~

Thus it is a directed three-edge path \(0\to1\to2\to3\) together with \(0\to3\). The other two unordered vertex pairs are nonedges.

For each pendant, label the upper-left vertex \(0\), center \(1\), upper-right vertex \(2\), and bottom vertex \(3\). The in-pendant has

~~~text
0: 1,2
1: 2
2:
3: 1
~~~

The out-pendant has

~~~text
0: 1,2
1: 2,3
2:
3:
~~~

Both contain the transitive triangle \(0\to1\to2\), \(0\to2\), and one pendant edge at its middle vertex. A transitive triangle is not a directed cycle; all three displayed patterns are acyclic.

## Exact twin and partition check

Two nonadjacent vertices are false twins if they have identical incoming and outgoing adjacency to every other vertex. Every pair in one independent fiber of a blowup has this property. None of these three patterns has such a pair.

There are exactly two nonadjacent pairs in each pattern. The following table gives a distinguishing arc and nonarc for all six pairs.

| Pattern | Pair | Present arc | Absent arc |
| --- | --- | --- | --- |
| Twisted circle | \(0,2\) | \(0\to1\) | \(2\to1\) |
| Twisted circle | \(1,3\) | \(1\to2\) | \(3\to2\) |
| In-pendant | \(0,3\) | \(0\to2\) | \(3\to2\) |
| In-pendant | \(2,3\) | \(0\to2\) | \(0\to3\) |
| Out-pendant | \(0,3\) | \(0\to1\) | \(3\to1\) |
| Out-pendant | \(2,3\) | \(0\to2\) | \(0\to3\) |

The checker also verifies the stronger finite partition property used in Claim 2.2. A partition is externally uniform if, for each ordered pair of distinct blocks, either all possible arcs between the blocks are present or all are absent. Internal block adjacency is unrestricted. Four vertices have fifteen set partitions; remove the one-block and all-singleton partitions, leaving thirteen cases. Every remaining partition of every pattern fails external uniformity. The record retains all 39 partitions with a specific present arc and absent arc between the same ordered pair of blocks. Restricted-growth enumeration lists every set partition exactly once, so this is a complete four-vertex check.

The [weighted-transfer note](direction_pattern_weighted.md) proves the independent-fiber implication and its covering consequence. Its threshold is \(\tau\le3\): a triangle-free qualifying positive support must contain at least one of these patterns. This does not impose a necessary pattern on every girth-twelve representation with \(\tau\le11\), nor on an intermediate benchmark with \(3<\tau<10/3\). The triangle theorem alone has the weaker numerical threshold.

## One containing graph and its support

Take eight vertices and the complete outgoing rule \(u\to u+1,u+3\pmod8\):

~~~text
0: 1,3
1: 2,4
2: 3,5
3: 4,6
4: 5,7
5: 0,6
6: 1,7
7: 0,2
~~~

This graph has no loop or digon. It has no directed triangle because the sum of three steps from \(\{1,3\}\) is one of \(3,5,7,9\), none divisible by eight. The cycle \(0\to3\to4\to7\to0\) has length four, so the girth is exactly four. Vertices \(0,1,2,3\) induce the twisted circle with the displayed labeling.

Every incoming and outgoing degree is two. Hence the primal and dual

\[
x=y=(1/2,\ldots,1/2)
\]

have every row and column sum exactly one, proving \(\tau=4\). This optimal cover has full positive support and retains the twisted circle. It misses both pendant patterns: the underlying graph is bipartite by parity, whereas each pendant contains an underlying triangle.

There is also an optimal primal

\[
x'=(1,1,0,0,1,1,0,0),
\]

matched by the same dual \(y\). Its support, on original labels \(0,1,4,5\), is exactly the directed four-cycle. This support has no induced copy of any pattern. Thus one optimum can retain the pattern while another loses it; a pattern observed in a larger graph cannot simply be asserted to survive arbitrary optimal-support deletion.

The control has \(\tau=4>g-1=3\). It is a detector and support-boundary control, not weighted counterexample eligibility or a new circulant seed.

## Reproduction

[direction_pattern.py](direction_pattern.py) uses the standard library. It verifies the six twin distinctions, all 39 proper partition obstructions, the complete containing graph, exact primal/dual arithmetic, all induced four-vertex occurrences and both support graphs. BFS and Boolean relation powers independently agree on each girth. The [result](direction_pattern.json) binds the source, note and unchanged primary PDF. No solver or candidate-family scan is used.

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_pattern.py --output /private/tmp/ch77-pattern-replay.json
~~~
