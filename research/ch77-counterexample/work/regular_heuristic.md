# Exact-degree heuristic

## Result

The bounded search found no new retained graph. It completed 300,000 proposals from \(C_{78}(1,\ldots,7)\) in 37.41 seconds. Its C++ instrumentation reported 18,981 proposals passing exact outdegree seven and the full girth check; every one was recognized as a relabeling of the seed. These recognized proposals were discarded, so all 300,000 attempts started from the same fixed labeled seed.

No unequal-indegree graph or other unrecognized valid graph was accepted. The independently persisted objects are the seed and a positive control obtained by interchanging labels 0 and 1. Both have exact outdegree and indegree seven, directed girth 12, and exact fractional optimum \(78/7\). Neither is a counterexample.

The aggregate count 18,981 is a generator-reported observation. Those individual proposals were not stored, and no independent full replay of the 300,000-proposal run is claimed. The complete graphs, exact LP certificates and independent cycle checks for the retained seed and control are in [regular_heuristic_result.json](regular_heuristic_result.json). The [raw search result](regular_heuristic_search.json) and [run log](regular_heuristic_run.jsonl) record the parameters and counts.

## Purpose

Every graph with 78 vertices and exact outdegree seven has the feasible covering vector \(x_v=1/7\), so

\[
\tau(Q)\le78/7.
\]

If its indegrees also all equal seven, \(y_v=1/7\) is a feasible dual attaining the same value. Thus unequal indegrees are necessary for a strict improvement below \(78/7\), although they are not sufficient. This motivates preserving outdegree exactly while allowing incoming degrees to change independently.

The target remains \(\tau\le11\) at girth 12, followed by rational denominator clearing and independent verification of the expanded mother-conjecture counterexample. No new qualifying state was produced in this batch.

## Proposal

[regular_heuristic.cpp](regular_heuristic.cpp) alternates two constructions. It does not restrict changes to two-edge target switches, which would preserve indegrees.

* Row refill frees 3, 7, 14, 21 or 28 outgoing rows, chosen either consecutively or randomly. It rebuilds them in a random order using currently safe targets. Some proposals favor original targets to improve completion probability. A row is completed only when seven distinct safe targets are available.
* Cycle repair simultaneously changes one or two targets in each of 2, 3, 4, 7, 14 or 21 chosen rows. Those temporary proposals have exact outdegree seven but may contain short cycles. The repair selects an edge of a detected short cycle and replaces its target with a currently safe absent target, preserving that row's degree. It permits up to 48 repairs. Some proposals forbid immediate restoration of the initially removed arcs; some prefer targets with larger current indegree.

The refill construction may temporarily have empty rows. The cycle-repair construction may temporarily have short cycles. Neither temporary object is an accepted state.

For a replacement \(u\to v\), safety means there is no directed return path of length at most 10 from \(v\) to \(u\). The program computes these distances by BFS from \(u\) in the reversed graph. Removing an outgoing edge of \(u\) cannot shorten a return path. A safe replacement creates no new short cycle, while removing an edge of the chosen cycle destroys that cycle. For a batch of arcs sharing a tail in row refill, any simple cycle can use only one of those outgoing arcs, so the same return-path test applies jointly.

After either construction finishes, the program checks the entire graph for looplessness, distinct targets, exactly seven targets per row, and absence of a directed cycle of length at most 11. Only a complete passing proposal could become a state. A row-overlap reconstruction attempts to recognize a cyclic ordering; recognition succeeds only after all seven forward targets at every vertex are explicitly checked. Under the strict seven-target condition, that check certifies the complete adjacency isomorphism.

Recognized seed relabelings are not retained. Other valid graphs would be retained, with full adjacency and the simultaneous changed-row list; the run would stop upon finding unequal indegree or after eight new states. Neither stopping condition occurred. The run reached its 300,000-proposal limit before its 45-second search limit.

## Verification

[regular_heuristic.py](regular_heuristic.py) attaches exact PPL primal and dual certificates to every retained state and the control, and invokes the independent BFS/Boolean-matrix verifier. It would expand a qualifying vector on its positive support and verify the resulting graph. [regular_heuristic_verify.py](regular_heuristic_verify.py) checks those objects again using standard-library rational arithmetic, explicitly binds the LP to demand 1 and lower weight 0, checks the relabeling control and any persisted row transitions, and binds the files and source by hashes. The [verification report](regular_heuristic_verification.json) passes with one retained state and zero retained transitions.

An additional [compiled driver](regular_heuristic_check.cpp) calls the actual C++ acceptance predicates on 30 externally supplied fixtures. They include the seed and relabeling control, the 77-vertex short-cycle graph padded to order 78, an 11-cycle-producing boundary replacement, a digon, a loop, and deterministic multirow changes. [regular_heuristic_check.py](regular_heuristic_check.py) compares the results with independent BFS and Boolean matrix powers and checks returned short-cycle edges. All 30 fixtures passed; the [fixture report](regular_heuristic_check.json) records the checks. This tests the compiled predicates without claiming exhaustive graph coverage or replaying all rejected proposals.

Independent agent review checked the proposal invariants, the strict-degree recognition condition, the exact LP certificates and the distinction between generator counts and persisted evidence.

## Reproduction

The search used Apple clang 21.0.0 and deterministic seed 772001 on one CPU. The search compile accepted a structured-binding capture as a C++20 extension in C++17 mode; the commands below explicitly select C++20. The fixture driver renames the unused search entry point, which can produce an incidental missing-return diagnostic for that renamed function. The total search, compilation and certificate checking stayed within the 60-second computation allocation.

From the research-unit root:

~~~sh
mkdir -p .aux
clang++ -O3 -Wall -Wextra -pedantic -std=c++20 work/regular_heuristic.cpp -o .aux/regular_heuristic
.aux/regular_heuristic 772001 300000 45 work/regular_heuristic_search.json > work/regular_heuristic_run.jsonl
DOT_SAGE=/private/tmp/ch77-weighted-sage UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run /usr/local/bin/sage -python work/regular_heuristic.py work/regular_heuristic_search.json --output work/regular_heuristic_result.json
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/regular_heuristic_verify.py work/regular_heuristic_result.json --output work/regular_heuristic_verification.json
clang++ -O3 -Wall -Wextra -pedantic -std=c++20 work/regular_heuristic_check.cpp -o .aux/regular_heuristic_check
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/regular_heuristic_check.py --executable .aux/regular_heuristic_check --output work/regular_heuristic_check.json
~~~

The time bound can stop a slower replay before 300,000 proposals. The recorded iteration count and fixed random seed specify the completed sampling run; the result is not an exhaustive neighborhood search.

## Scope

The experiment preserves the degree constraint at every accepted state and permits independent changes to incoming degrees. Its failure does not prove that all degree-seven girth-12 graphs on 78 vertices are regular, that every valid modification is a relabeling, or that the mother conjecture holds. It leaves the central construction gap unchanged. Larger coordinated changes or exact row-repair methods remain separate possibilities.
