# Balanced orientation of a triangle complex

This one prescribed orientation pair raises full-graph girth from three to four at the same order 15, incoming/outgoing degree three and ordinary covering optimum five. Both graphs are strongly connected. However, their selected support reductions end at a directed triangle and a directed five-cycle. The terminal change has \(\Delta g=\Delta\tau=2\), with covering gap one on each side. The test supplies no benchmark improvement or reason to try another role assignment.

The full graphs, matching traces, exact covers and support chains are in [direction_independent_trial.json](direction_independent_trial.json). The [source](direction_independent_trial.py) uses no candidate-family solver or scan. Finite construction checks took 0.003400 seconds against a five-second budget. Seven exact ordinary-cover problems, each with a separate primal and dual PPL solve, and their support checks took 0.152941 seconds against a further five-second budget after Sage setup. No second pair was constructed.

## Literal construction and predicted effect

States are the 15 two-element subsets of \(\{0,1,2,3,4,5\}\), labeled lexicographically. Two states are adjacent in the underlying undirected graph exactly when they are disjoint. Every underlying triangle consists of three pairs partitioning the six ground elements, so the 15 triangles are exactly the perfect matchings of \(K_6\). Every state belongs to three triangles; every underlying edge belongs to exactly one.

The incidence graph between states and triangles is therefore a three-regular bipartite graph. Its sole role assignment is defined canonically:

1. Label each triangle by its sorted triple of state labels and order those triples lexicographically.
2. Role zero is the lexicographically least vector assigning a distinct incident triangle to each state, in state order. Greedy lexicographic choices are accepted only when an augmenting-path matching check proves that the remaining assignment can be completed.
3. Delete those incidences. Role one is the same lexicographically least matching in the two-regular remainder. Role two consists of the remaining incidences.

Every state and every triangle sees each role exactly once. The record stores both complete matching vectors, the remaining matching, every accepted prefix, and all earlier rejected choices. This is a deterministic finite construction, with no choice among role variants after seeing the graph.

Within a triangle whose role-ordered states are \((a,b,c)\), the control uses

\[
a\to b,\quad b\to c,\quad c\to a,
\]

whereas the candidate uses

\[
a\to b,\quad a\to c,\quad b\to c.
\]

The unique-triangle property makes this a consistent orientation of every underlying edge, with no loop or digon. In the control each state contributes one outgoing arc in each of its three triangles. In the candidate it contributes two arcs as role zero, one as role one and none as role two. Thus both incoming and outgoing degrees remain exactly three. The candidate makes every underlying triangle transitive, so it has no directed triangle. The predeclared prediction was only \(g_{\rm control}=3\), \(g_{\rm candidate}\ge4\) at unchanged ordinary cover; uniqueness and support retention were explicitly unproved.

The construction changes outgoing rows by orienting local triangles; it does not permute a frozen system of covering rows. Nevertheless, regularity supplies the exact covering cost: \(x=y=\tfrac13\mathbf1\) gives feasible ordinary primal and dual vectors of value five on each complete graph. No equality constraint, minimum-core contraction or graph deletion is imposed in obtaining these original optima.

## Actual graph and support

BFS and Boolean matrix powers independently give full girths three and four. Both graphs have one SCC on all 15 states, but both adjacency determinants are zero. Their uniform positive covers are optimal and nonunique. The primitive uniform expansions are the same graphs at \((N,r)=(15,3)\), with integer slacks nine and six, respectively.

Because of singularity, the test used the existing exact PPL helper on each graph. It then restricted to the returned positive support, reoptimized that induced graph, and repeated until the selected optimum was positive. Every demand of the currently stated graph was preserved during its own LP. SCCs and sink SCCs were recorded at every stage.

| Chain | Current order | Current girth | Exact current \(\tau\) | Returned support size |
| --- | ---: | ---: | ---: | ---: |
| Control | 15 | 3 | 5 | 10 |
| Control, first induced support | 10 | 3 | 5 | 5 |
| Control, second induced support | 5 | 3 | 4 | 4 |
| Control, third induced support | 4 | 3 | 3 | 3 |
| Control, terminal induced support | 3 | 3 | 3 | 3 |
| Candidate | 15 | 4 | 5 | 5 |
| Candidate, terminal induced support | 5 | 5 | 5 | 5 |

The candidate's original optimal support is the directed cycle \(0\to9\to4\to6\to11\to0\), with weight one at those five original state labels and zero elsewhere. The control's terminal triangle is \(1\to12\to8\to1\). Its value three is **not** the value of an optimal cover of the original 15-state control: induced row deletion and reoptimization reduce the optimum along the recorded chain. The four-state intermediate control has a transient source and a unique three-state sink SCC; that sink is exactly the terminal support. Every other graph in the displayed chains is strongly connected.

Both terminal cycle graphs have unique all-one optima, primitive degree one and integer slack one. The exact weighted verifier checks the two full uniform expansions and both terminal expansions. Thus the full-graph change \((g,\tau)=(3,5)\to(4,5)\) becomes \((3,3)\to(5,5)\) after this recorded support analysis: no improvement in covering gap survives.

These are specific exact PPL-selected support chains, not an enumeration of every optimal vector or every induced subgraph. Their failure closes this bounded test under its stopping rule; it proves no universal exclusion of all balanced triangle orientations.

## Comparison and boundary

The same-order, same-degree reference \(C_{15}(1,2,3)\) has girth five and exact cover five. The candidate therefore returns one step earlier at identical order and degree. At girth four and order at most 15, the supplied reference \(C_{13}(1,2,3,4)\) has cover \(13/4\), below the candidate's five by \(7/4\). Both reference graphs and their ordinary certificates are checked in the record; neither is a new construction seed or a claimed global optimum over its entire budget class.

The present degree-three parameters already lie in a proved CH range. The reviewed Shen bound, cited in the [contraction note](direction_core_contraction.md), gives

\[
g\le\max\{\lceil15/3\rceil,2\cdot3-2\}=5.
\]

Consequently neither degree-three graph here could be an unweighted counterexample even before its actual girth is checked. The terminal cycle supports are also nonqualifying. No larger construction, different matching, role trade or claimed scaling effect follows from this test.

For a read-only replay using stored exact certificates, run `env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/direction_independent_trial.py --check` from the research-unit directory. This reconstructs the one pair and all recorded support/SCC comparisons without a new PPL call. Source hashes bind the constructor and all read-only helpers; timing is retained as original run metadata.
