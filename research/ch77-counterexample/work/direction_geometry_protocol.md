# Geometry diagnostic protocol

Status: prepared for research-lead review; no graph generation or search has been run under this protocol. The lead must review this complete protocol and [direction_geometry.py](direction_geometry.py) before execution. This is an internal review boundary, not a request for new permission from Owner.

## Question

For the single fixed geometry \(W(3,4)\), can one seeded sequence of whole-cycle Kempe switches remove all bichromatic incidence circuits shorter than 20, while retaining the exact five-color incidence balance? If so, does the resulting 85-vertex, 10-regular digraph still have a short directed cycle using several incidence colors?

The experiment tests additional return control at a fixed full-graph cover cost \(17/2\). It is not a search over q, a support optimization, a parameter sweep, or an exhaustive factorization decision.

## Fixed input

Use precisely the field encoding, point normalization, lexicographic point/line ordering, and successive deterministic perfect matching procedure in [the proposal](direction_geometry.md). The prepared model contains all 85 point representatives, all 85 lines, their incidences, and the initial incidence coloring. Field multiplication uses \(a^2=a+1\). No external graph library or optional numerical package is needed.

The control graph is the graph of this initial coloring. It is retained regardless of the search outcome. The candidate is the best coloring retained from the single trajectory, and is allowed to equal the control.

## Objective

For each of the ten unordered color pairs, decompose the permutation \(f_j^{-1}f_i\), with \(i<j\), into disjoint cycles. Let \(\mathcal L\) be the multiset of their lengths across all ten pairs. A length \(\ell\) here means incidence-circuit length \(2\ell\).

Maximize the following tuple in lexicographic order:

\[
S=\left(\min\{10,\min\mathcal L\},\ -\sum_{\ell\in\mathcal L,\ \ell<10}(10-\ell)^2,\ -|\{\ell\in\mathcal L:\ell<10\}|\right).
\]

The first component improves the shortest forced two-color return. The second distinguishes candidates with the same shortest return by their total squared deficit to the threshold. The third prefers fewer remaining short circuits when both previous components tie. Full directed girth is not evaluated inside the search or used for candidate retention.

## Trajectory

Use Python's standard-library `random.Random(20260912)` and no other random source. Start at the fixed control coloring. There is one trajectory, with no restart and no parameter change.

At every iteration:

1. Choose one of the ten unordered color pairs uniformly.
2. Compute its current permutation cycles in deterministic order, with each cycle rotated to start at its smallest point ID and cycles sorted lexicographically.
3. Choose one of these cycles uniformly and interchange the two incidence colors along its entire alternating incidence circuit. This preserves one edge of each color at every incident point and line.
4. Recompute the score using all ten color pairs.
5. Accept a nonworse score unconditionally. Accept a worse score precisely when the next `randrange(20)` result is zero. Otherwise undo the switch. No random draw is used for this acceptance decision when the score is nonworse.
6. Retain the current coloring only when it strictly improves the best score seen. Keep the first coloring on an exact score tie.

A switch of a whole alternating circuit leaves that selected pair's cycle decomposition unchanged and can alter the other pairs. Its purpose is therefore to reorganize interactions among the color matchings, rather than shorten or lengthen the selected circuit directly.

## Bound and stop

The hard search limit is 200000 proposed switches or 30 seconds of monotonic wall time, whichever occurs first. Check the deadline before each proposal; a proposal that has already begun may finish, and its measured overrun must be reported. Model preparation, the control check, final graph construction, final girth computation, serialization, and independent verification are outside this 30-second search budget.

Stop earlier if the retained score's first component reaches 10. If the initial coloring already reaches 10, report a zero-iteration gate pass. This is success only for the necessary two-color gate. Construct and evaluate the retained candidate after this stopping rule; do not resume the trajectory if a mixed-color short cycle then appears.

Record the seed, Python version, completed proposal count, accepted move sequence, strict-best improvement trace, elapsed search time, stop reason, and exact final score. Each accepted move can be encoded as `[iteration, lower_color, upper_color, minimum_point_on_cycle]`: the current matching pair uniquely determines the whole alternating cycle containing that point. A runtime cutoff may change the number of proposals completed on another machine. The recorded move sequence and proposal count make the retained coloring auditable without interpreting a rerun with a different runtime as an identical experiment.

## Output

Retain the prepared geometry/model, initial control graph, candidate graph, search trace, and verification result as separate JSON artifacts under `work/`, using the `direction_geometry` prefix. Each graph artifact must expose the standard top-level keys `n`, `r`, and `adjacency`, with adjacency targets sorted and vertex IDs matching the prepared geometry. Include hashes binding the code, model, coloring, and adjacency, as applicable.

For both control and retained candidate, report:

* All cycle lengths for each of the ten color pairs, along with their canonical point cycles.
* Exact in- and outdegree at every vertex, the number of arcs, and checks for loops, opposite arcs, and directed triangles.
* Complete directed girth and one shortest directed cycle, obtained by breadth-first search from every vertex.
* For the shortest cycle, its joining lines and the two incidence colors at every arc, so a two-color return can be distinguished from a return involving several colors.
* The fixed values \(n=85\), \(r=10\), \(n/r=\tau=17/2\), CH threshold 9, required girth 10, and the actual girth deficit \(\max(0,10-g)\). Also give the exact mass gap \(\tau-(g-1)=(19-2g)/2\) and vertex gap \(n-r(g-1)=95-10g\).
* The two-color gate result separately from the actual full-graph counterexample verdict.

The implementation's `check` command must reconstruct the proposed adjacency from the saved line orders and validate the geometry and coloring. Then the existing [verify.py](verify.py) must independently read each saved graph and compare its BFS result with its Boolean-matrix girth result. No search helper's cached girth result may substitute for that independent graph check.

The reviewed CLI stages, run from the research-unit directory, are:

```text
uv run work/direction_geometry.py prepare --output work/direction_geometry.model.json
uv run work/direction_geometry.py control --model work/direction_geometry.model.json --output work/direction_geometry.control
uv run work/direction_geometry.py search --model work/direction_geometry.model.json --output work/direction_geometry.search
uv run work/direction_geometry.py check --model work/direction_geometry.model.json --candidate work/direction_geometry.control.candidate.json --output work/direction_geometry.control.check.json
uv run work/direction_geometry.py check --model work/direction_geometry.model.json --candidate work/direction_geometry.search.candidate.json --trace work/direction_geometry.search.trace.json --output work/direction_geometry.search.check.json
uv run work/verify.py work/direction_geometry.control.graph.json --output work/direction_geometry.control.verify.json
uv run work/verify.py work/direction_geometry.search.graph.json --output work/direction_geometry.search.verify.json
```

The `check --trace` stage deterministically verifies the already recorded proposal count with the clock disabled; it does not extend the trajectory or retain a new candidate. A second search invocation, changed seed, changed q, changed score, changed time limit, or adaptive extension is outside this registered diagnostic.

## Interpretation

If the two-color gate is missed, report the best achieved score and an explicit shortest two-color return. This demonstrates failure of the single bounded trajectory only. Do not call it UNSAT or an exclusion of all proper incidence colorings.

If the gate passes but directed girth is below 10, report the shortest remaining return with its line/color certificate. This isolates the multicolor return cost after removal of short permutation-channel returns.

If the actual girth reaches at least 10, the graph is a candidate counterexample and must pass the independent exact graph verifier before any counterexample claim. The explicit finite graph, not the search score, is the acceptance object.

Regardless of result, the full-graph regular-cover equality remains \(17/2\). No induced-support optimum or spectral nonsingularity is claimed. Short cycles in the full graph do not alone exclude a smaller support or zero-weight restriction, and this protocol does not search either possibility.
