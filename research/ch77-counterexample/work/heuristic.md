# Ejection search

## Result

The deterministic run of 10,000,000 proposals did not produce a CH77 counterexample. Its best graph has 77 vertices, 532 arcs, directed girth 12, seven vertices of outdegree 6, and 70 vertices of outdegree 7. The complete adjacency data is [heuristic_ejection_best.json](heuristic_ejection_best.json); it has seven fewer arcs than the 539 required by CH77. Its `r` is the actual minimum outdegree 6, while `target_r` records the search target 7. Consequently its actual Caccetta–Häggkvist threshold is 13, and girth 12 does not violate the mother conjecture.

The run accepted 672,050 proposals: 669,061 kept the arc count unchanged, 1,417 reduced it, and 1,572 increased it. These are accepted-move counts, not counts of distinct graphs. The best count remained 532 throughout; restarting at the stored best graph can restore arcs without being an accepted proposal. The full trace is [heuristic_ejection_run.jsonl](heuristic_ejection_run.jsonl).

The saved graph differs from the labeled seed by 205 deleted and 205 added arcs. This difference is not merely relabeling: its indegrees range from 3 to 11, whereas the seed's indegrees are all 6 or 7. Thus the search reached an isomorphism class beyond the starting deleted circulant. This is a structural observation about an insufficient-degree graph, not a larger CH exclusion.

## Method

[heuristic_ejection.cpp](heuristic_ejection.cpp) starts with the graph on labels 0 through 76 obtained by deleting label 77 from the 78-vertex circulant with forward steps 1 through 7. The initial graph has 532 arcs and directed girth 12.

Every maintained state has no loops or repeated arcs, outdegree at most 7, and no directed cycle of length at most 11. A proposal selects a deficient tail and a random absent arc from it. Before inserting the arc, it repeatedly finds a shortest return path of length at most 10 and removes a random edge on that path. It abandons the proposal if four removals are needed. Otherwise it inserts the proposed arc, with arc-count change equal to one minus the number of removed arcs.

These operations preserve the cycle invariant: deleting arcs cannot create a cycle; every cycle created by the one new arc consists of that arc and a return path; insertion happens only after all return paths of length at most 10 have disappeared. The chosen tail was deficient before insertion, so its outdegree remains at most 7.

Moves that do not lower the arc count are accepted. A move with negative change `delta` is accepted with probability `exp(delta / temperature)`, where the source gives the exact deterministic cooling schedule. Every 50,000 proposals the process restarts at its stored best graph. Among graphs with the same maximum arc count, the stored representative maximizes the number of arcs absent from the labeled seed. This tie rule measures label-dependent diversity and does not itself certify nonisomorphism; the indegree comparison independently certifies it for the delivered representative.

The run uses one CPU thread, the C++ standard library, and `std::mt19937_64` with seed 770701. Invalid endpoint choices and abandoned repairs count toward the proposal limit. Floating-point acceptance uses the platform math library, so exact trace reproduction is asserted for the tested environment, not for every C++ platform.

## Verification

[heuristic_analyze.py](heuristic_analyze.py) invokes the independently written [verify.py](verify.py). Directed BFS and exact Boolean matrix powers both give girth 12, and the verifier reports `is_counterexample: false`. The analysis binds the result to the adjacency digest `232f23b7bdc46ca6dae12e061932e1a954d5e03aeab7a2fced84c6d1362dba2d` and records the complete result in [heuristic_ejection_analysis.json](heuristic_ejection_analysis.json).

The analysis also checks every missing arc against directed shortest-path distances. Exactly 241 missing arcs can individually be inserted without creating a cycle of length at most 11, but every one has a tail already of outdegree 7. None of the seven deficient tails has a safe additional arc. Therefore this particular graph cannot be completed by adding arcs alone: the first added arc at any deficient tail already violates the required girth, and further additions cannot remove that violation. This does not rule out removing, replacing, or jointly rearranging existing arcs.

The compiler was Apple clang 21.0.0 (`clang-2100.1.1.101`), targeting `arm64-apple-darwin25.5.0`; `-Wall -Wextra -pedantic` produced no diagnostics. A second complete run reproduced the saved adjacency and trace byte for byte, and a second analysis reproduced the report byte for byte. From the research-unit root, reproduce the run with:

```sh
mkdir -p .aux
clang++ -O3 -Wall -Wextra -pedantic -std=c++17 work/heuristic_ejection.cpp -o .aux/heuristic_ejection
.aux/heuristic_ejection 770701 10000000 .aux/heuristic_ejection_replay.json > .aux/heuristic_ejection_replay.jsonl
cmp work/heuristic_ejection_best.json .aux/heuristic_ejection_replay.json
cmp work/heuristic_ejection_run.jsonl .aux/heuristic_ejection_replay.jsonl
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/heuristic_analyze.py work/heuristic_ejection_best.json --output .aux/heuristic_ejection_analysis_replay.json
cmp work/heuristic_ejection_analysis.json .aux/heuristic_ejection_analysis_replay.json
```

## Scope

The search permits arbitrary labeled target choices and does not impose circulant symmetry or equal indegree. Nevertheless, it is a bounded heuristic from one seed with a particular ejection and acceptance rule. It does not enumerate its neighborhood completely, prove a maximum of 532 arcs, exclude all CH77 graphs, or establish the mother conjecture. The unresolved task remains constructing and independently verifying an actual complete counterexample. An informative next experiment would permit larger coordinated repairs that can move beyond the observed seven-arc deficit without permanently reducing the girth.
