# One joint-parent synthesis control

The single unplanted control returned **SAT** in 0.481321 seconds of solver time. Four parents of minimum outdegree six combine into a child of minimum outdegree seven. The child is exactly the familiar circulant

\[
N^+(v)=\{v-1,v-2,\ldots,v-7\}\pmod {22}.
\]

Thus the computation validates joint-parent selection without a supplied child or seeded arc set. It does not discover a new topology, improve a construction benchmark, or supply a CH counterexample: its directed girth is four and \(\lceil22/7\rceil=4\). No further parameter run is selected by this result.

## Exact domain

The [generator and checker](direction_convex_synthesis.py) synthesize four arbitrary parent adjacency matrices on the same 22 labeled vertices. Each parent is loopless, has no digon or directed triangle, has every outgoing row between six and eight, and has degree exactly six at vertex \(i\) in parent \(i\), for \(i=0,1,2,3\). The four distinct designated deficit vertices are an explicit restriction on the witness family. Their labels can be fixed by relabeling within that restriction; distinct witnesses are not assumed without loss of generality for arbitrary families.

Every child arc is present if and only if it occurs in at least three parents, and every child row has at least seven outgoing arcs. There is no indegree condition, fixed edge, graph seed, block system, cyclic order, or vertex-transitivity constraint. The result's circulant structure was recognized only after solving. Redundant child digon and triangle exclusions aid propagation without narrowing this domain, by the [girth preservation proof](direction_convex_generation.md).

The CNF uses a shared variable pool and sequential-counter degree constraints. For each child arc \(c\) and its four parental indicators \(x_i\), the six clauses \(\neg c\lor x_i\lor x_j\) and four clauses \(c\lor\neg x_i\lor\neg x_j\lor\neg x_\ell\) enforce exact three-of-four membership. Both cyclic orientations are excluded for every unordered triple of vertices.

## Result and verification

The [JSON result](direction_convex_synthesis.json) contains the complete outgoing adjacency lists for all five graphs, both degree sequences, graph hashes, and solver metadata. The SAT assignment covered every variable and satisfied every CNF clause before graph decoding. Directed BFS and independent exact integer matrix powers agreed on girth; outgoing degree, absence of loops, distinct neighbors, and three-of-four membership were checked directly from the exported adjacency lists.

| Graph | Arc count | Minimum outdegree | Maximum outdegree | Girth | Child arcs absent | Additional arcs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent 0 | 153 | 6 | 8 | 4 | 2 | 1 |
| Parent 1 | 153 | 6 | 8 | 4 | 2 | 1 |
| Parent 2 | 152 | 6 | 7 | 4 | 2 | 0 |
| Parent 3 | 133 | 6 | 7 | 4 | 107 | 86 |
| Child | 154 | 7 | 7 | 4 | 0 | 0 |

Every child indegree is also seven. Its adjacency SHA-256 is `707af54284ce1858eec2985e737d43fc61de111c14d8c28e78c3b441cb7c480f`, calculated from compact JSON of the ordered adjacency rows. A separate direct equality check matched all 154 arcs to the modular rule above.

Root's separate [acceptance program](direction_convex_accept.py) and [acceptance result](direction_convex_accept.json) replay all five graphs through the existing independent BFS and Boolean-matrix acceptance routines and verify exact membership and circulant recognition. They also certify the child's outgoing covering value \(\tau=22/7\) by uniform primal and dual weights \(1/7\). Positive dual weights force every row constraint to be tight; subtracting consecutive interval-row equations gives \(x_v=x_{v-7}\). Since \(\gcd(22,7)=1\), the optimum is uniquely uniform with full support. Its covering gap \(\tau-(g-1)=1/7\) remains positive.

The overlap pattern limits what this success establishes. Three parents already agree almost completely with the selected child, while the fourth differs substantially. Complementary defects are found jointly, but the result does not establish that the solver traversed or selected structurally unfamiliar child graphs. Input freedom and observed output diversity must be assessed separately.

## Reproduction and resource

The one target call used Python 3.13.2, `python-sat==1.9.dev15`, and the CaDiCaL 1.9.5 backend. The deterministic DIMACS has 21,482 variables, 59,029 clauses, and 1,009,513 bytes. Its SHA-256 is `89dc39fa2889e5aafe44041bbf68c1f13eef80d938b8c7b0d6e5ebc55906a778`. Script SHA, full model SHA, UTC timing, and solver statistics are retained in JSON.

The worker's solve CPU time was 0.480157 seconds; including startup, worker user CPU was 0.525042 seconds and system CPU was 0.013162 seconds. Peak worker RSS was 94,633,984 bytes on macOS. The run permitted one solver call with a 120-second timeout and no retry; the call completed normally. No UNSAT proof was requested or checked. The dependency was supplied ephemerally with `uv --with`; project dependencies were not edited.

From the research-unit directory, the following reconstructs and hashes the formula without another solver call:

```sh
uv run --with python-sat==1.9.dev15 python work/direction_convex_synthesis.py --prepare-only
```

The normal invocation refuses to overwrite the existing result, guarding against an accidental repeated target run. Root and an independent child reviewed the encoding before launch. Afterward, the child independently enumerated directed cycles and checked all 462 ordered child-membership bits, all five degree sequences, designated deficit vertices, and exact modular recognition, without a solver call. Its checks passed. Of the 154 child arcs, 113 occur in three parents and 41 occur in all four. No further solve is authorized by this reproduction instruction.
