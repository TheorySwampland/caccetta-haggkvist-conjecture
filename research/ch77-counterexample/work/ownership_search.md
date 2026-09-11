# Global ownership pilot

This experiment follows the [direction review](direction.md). It holds an irregular incidence matrix fixed and assigns its complete neighborhoods to vertex labels through a perfect matching. No cyclic order, Hamiltonian cycle, fixed graph row, indegree condition or circulant seed is supplied. Its source is [ownership_search.py](ownership_search.py), with a separate [transversal filter](transversal_filter.py).

The frozen input is the [50-point system](direction_duality_result.json), constructed and proved in [direction_duality.md](direction_duality.md). Its unique optimal covering vector is positive and nonuniform, with total \(75/7\). Every ownership preserves that entire LP. The desired assignment has girth at least twelve; expanding column weights \(1\) or \(2\) would then give an exact 75-vertex, outdegree-seven mother-conjecture counterexample. No such assignment has been found.

## Exact formula

For each vertex \(u\) and abstract row \(i\) not containing \(u\), a Boolean variable chooses whether \(u\) owns row \(i\). Every vertex owns exactly one row and every row has exactly one owner. Pairwise at-most-one clauses and one at-least-one clause per side encode this bijection. Forbidden owner choices are absent, so self-loops cannot occur. Duplicate row contents, if present in another input, remain separate row identities and are permitted by the representation.

An arc variable \(E_{uv}\) is equivalent to the disjunction of all owner choices at \(u\) whose row contains \(v\). Both implications are encoded. For each unordered pair, opposite arcs cannot both be present. Forward reachability implications track paths of at most two, four and eight arcs as needed. A state inherits the preceding shorter state and is forced by composing two preceding states through an intermediate vertex. Only distinct endpoints are stored.

For forbidden bounds three, five and nine, forbid a reverse arc closing the corresponding two-, four- or eight-step state. At bound eleven, forbid a closure formed from an eight-step state, a two-step state and one final arc, along with the separate digon clauses. Every forbidden simple cycle supplies such a decomposition; every represented path in a graph with no forbidden cycle supplies a satisfying extension. Repeated vertices do not produce a missing case because any closed walk contains a simple cycle. These are full girth constraints, not a selected collection of observed cycles.

SAT decoding reconstructs the perfect matching and checks every arc against its selected row. A pinned test must match its specified ownership exactly. The complete graph then passes independent BFS and Boolean matrix girth checks. A target assignment would still need the weighted expansion and full counterexample predicate. Solver SAT at an intermediate cycle bound does not imply that target.

## Gate

The transversal formula chooses at most eleven columns and requires each incidence row to contain a chosen column. Its cardinality counter has exact threshold semantics. A transversal would force a directed cycle of length at most eleven under every ownership, since each vertex of the transversal would have an outgoing neighbor in it.

The [50-point gate](ownership_transversal50.json) returned checked UNSAT with 584 variables and 2,125 clauses. CaDiCaL took 0.535361 seconds and DRAT-trim 0.428962 seconds. Full compressed CNF and proof are retained and hash-bound. Thus this particular immediate obstruction is absent. The graph assignment problem is a different formula and is not proved feasible by this result.

## Recorded run

The [pilot record](ownership_pilot.json) declares the schedule before the first assignment solve: ten seconds at forbidden bound three; after verified SAT, fifteen seconds at bound five; after another verified SAT, twenty seconds at the actual bound eleven. UNKNOWN or UNSAT stops the pilot. No extra anchor or restricted ownership was added between stages.

| Formula | Variables | Clauses | Solver seconds | Result |
| --- | ---: | ---: | ---: | --- |
| [No cycles through length three](ownership_50_bound3.json) | 7,175 | 237,750 | 0.065545 | SAT, independently verified |
| [No cycles through length five](ownership_50_bound5.json) | 9,625 | 357,800 | 15.016191 | UNKNOWN |
| No cycles through length eleven | — | — | — | Not run; the preceding stage stopped the pilot |

The returned graph has 50 vertices, 225 arcs, girth four, and 25 outgoing rows of each size four and five. It is therefore not a circulant or any vertex-transitive graph. Its unique optimal primal remains the full positive vector of total \(75/7\), and the permuted positive dual certifies the same value. This demonstrates that the new variables can change cycle structure while preserving the intended covering geometry. At girth four this covering value is far above the threshold three. It is not an improved high-girth benchmark, and the girth-six UNKNOWN leaves a large unresolved gap to girth twelve.

## Verification and decision

Five [semantic tests](ownership_search_test.py) passed in 0.146 seconds; independent replay took 0.150 seconds. They cover 2,058 three-point incidence/ownership cases, all 6,144 four-point singleton cases including 144 accepted Hamiltonian outcomes, forty cycle-length threshold controls, 3,076 cardinality/allowed-column cases, invalid matching and pinned-decoder rejection. Independent source review checked both formula directions and artifact retention on a checker timeout. The root [audit](../output/ownership-check.json) binds the sources, regenerated CNFs, exact graph/certificate checks and gate proof replay.

Stop this pilot as declared. The next batch needs a new reason to expect longer cycles, such as an incidence-level obstruction or a different composition mechanism; merely extending the same timeout is not the recorded decision. The matrix itself is unresolved, not excluded. The unrelated random48 matrix and its zero-support route were not searched by this program.

## Reproduction

From the unit directory, run the semantic checks with:

    env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python -m unittest discover -s work -p ownership_search_test.py -v

To regenerate a formula, construct OwnershipEncoding from the frozen set_system field and the report's forbidden bound, then call the unchanged write_dimacs helper with an empty cut list. For the gate, construct TransversalEncoding with the same rows and maximum eleven. The run functions accept exact rows, an explicit time limit, an unused output path and an input binding. Recorded proof rechecks need only decompress the retained archives and run DRAT-trim; they do not restart the search.
