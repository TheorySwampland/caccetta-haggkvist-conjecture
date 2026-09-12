# Eulerian orientation of a bipartite graph

This mechanism is excluded by a published theorem with a stronger bound than the required CH threshold. A finite simple bipartite digraph with common positive indegree and outdegree \(d\), and \(m\) vertices in each part, satisfies

\[
g(G)\le2\left\lfloor\frac md\right\rfloor
\le\frac{2m}{d}=\tau(G).
\]

The exact control below verifies the degree, covering and girth conventions. It improves no benchmark. No graph scan, target search or solver call was made.

## Construction mechanism and cheap gate

Following a complete rereading of [ENTRY.md](../ENTRY.md), consider starting from an even-regular undirected bipartite graph and orienting its edges with equal incoming and outgoing degrees. Its undirected cycle geometry supplies a lower bound for directed girth. An Eulerian orientation supplies an exact uniform covering certificate. Neither a circulant order, a fixed incidence matrix and row wiring, a permutation lift, nor a reset state is part of this construction.

For any common indegree and outdegree \(d\), counting arcs from one part to the other forces the two parts to have equal size \(m\). Uniform primal and dual vectors with all coordinates \(1/d\) prove \(\tau(G)=2m/d\). Thus orienting an undirected graph with long cycles initially looks like a way to combine a controlled covering ratio with long directed cycles. The theorem below prevents the required combination in this class.

An elementary gate already handles the first nontrivial girth. For any digon-free bipartite digraph and any feasible nonnegative cover, let \(p\) and \(q\) be its two part masses. Multiplying each row demand by the weight of its owner and summing gives

\[
p+q\le\sum_{u\to v}x_ux_v\le pq
\le\frac{(p+q)^2}{4}.
\]

The middle bound uses the absence of opposing arcs across a vertex pair. Consequently every feasible cover has total at least four. This is a covering obstruction for girth four, not a bound for arbitrary larger girth.

## Full primary theorem and substitution

Seymour and Spirkl's Theorem 4.2 applies to an integer \(k\ge1\), a real \(\alpha>1/(k+1)\), and a bipartition \((A,B)\). Each vertex has outdegree at least \(\alpha\) times the opposite part size and indegree exactly that quantity. The conclusion is directed girth at most \(2k\). The full theorem and proof were inspected on printed pages 5–6 of the author PDF, revised October 5, 2019. This theorem is unconditional; the separate CH-conditional argument following it proves a different assertion. [Author PDF, Theorem 4.2](https://web.math.princeton.edu/~pds/papers/bipch/paper.pdf).

For the proposed orientation, set

\[
\alpha=\frac dm,\qquad k=\left\lfloor\frac md\right\rfloor.
\]

The strict hypothesis is satisfied because \(m/d<k+1\). If \(m/d\) is an integer, then \(\alpha=1/k>1/(k+1)\), so the integer boundary is included. Every vertex has both required degrees exactly. Applying the theorem gives the bound at the start of this note. No strong-connectivity assumption is needed.

This does not resolve the regular CH conjecture for general digraphs. A bipartite double cover need not double the base girth: an even base cycle retains its length, and the least even closed walk can be shorter than twice the shortest odd cycle. The bipartite restriction is material.

## Exact nontransitive control

Take left vertices \(0,\ldots,5\) and right vertices \(6,\ldots,11\). For each left vertex \(u\), orient toward the right labels \(6+j\) listed in its row below; orient every remaining cross pair in the reverse direction.

```text
0: 0,1,2
1: 0,1,2
2: 0,3,4
3: 1,3,5
4: 2,4,5
5: 3,4,5
```

Every row and column of this rectangle has three entries. The resulting orientation of \(K_{6,6}\) therefore has indegree and outdegree three. It is strongly connected and has girth four, with explicit cycles \((0,6,3,9,0)\) and \((0,6,3,7,2,9,0)\) of lengths four and six. The vertices zero and one have identical outgoing neighborhoods; every other vertex has a distinct outgoing neighborhood. This invariant proves that the digraph is not vertex-transitive. This one hand-written graph was not found by enumeration.

Uniform primal and dual vectors \(x=y=\mathbf1/3\) certify exact optimum four. Integer weights all equal to one give \((N,r)=(12,3)\), so

\[
\tau-(g-1)=4-3=1,\qquad
N-r(g-1)=12-3\cdot3=3.
\]

The theorem uses \(\alpha=1/2\) and \(k=2\), giving girth at most four, attained by this control. The covering value also attains the elementary lower bound for digon-free bipartite graphs. It is not a new general girth-four benchmark: for comparison, the standard ten-vertex degree-three critical circulant has ratio \(10/3\), which is smaller. That comparison supplies no search seed here.

## Scope and record

The exclusion covers the regular bipartite graphs themselves, and every strictly positive rational vertex-weight expansion of such a graph: positivity preserves girth and its total cover mass is at least \(\tau(G)\ge g(G)\). It does not exclude arbitrary zero-weight support deletion, which can destroy regularity and raise girth, or general irregular orientations. Those operations are not selected as follow-up mechanisms. No result for all bipartite digraphs at arbitrary girth is claimed.

[direction_external_mechanism.py](direction_external_mechanism.py) and [direction_external_mechanism.json](direction_external_mechanism.json) retain the complete adjacency, uniform exact primal and dual, degree checks, BFS and Boolean-power verification, full weight check, cycle witnesses, nontransitivity invariant and strict parameter substitution. The diagnostic took approximately 0.0011 seconds. The [downloaded primary PDF](direction_external_mechanism.pdf) is bound by SHA-256 with the checker and existing verification helpers.

Reproduce the exact control from the research unit with:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_external_mechanism.py
```

This ends the bounded assessment of one mechanism. The exclusion is a reason to retire this construction scope, not to make another existing proposal the default or to launch a nearby irregular variant automatically.
