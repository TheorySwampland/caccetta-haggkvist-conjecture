# Four-outside-vertex probe

A bounded probe at base order \(16\) found no failure of the twelve-disjoint-neighborhood argument. It sampled 6,498 compatible attachment models across every outside-DAG class. This is not an exclusion of order \(16\), and no low-fractional-objective candidate was found.

The four files establishing [the order-15 exclusion](weighted_three.md) were left unchanged during this probe.

## Model size

Attach four vertices to a fixed directed \(12\)-cycle. Their induced digraph is acyclic. Enumerating all \(2^6=64\) subsets of forward arcs in a four-vertex topological order and identifying them under all \(4!=24\) relabelings gives 31 outside-DAG classes. This classification was computed directly; no external catalogue was assumed.

The [three-outsider excursion condition](weighted_three.md) extends to four outsiders:

\[
1\le(j-i)\bmod12\le d_F(z,w)+2
\]

for each reachable outside pair, entry position \(i\) at \(z\), and exit position \(j\) at \(w\). An outside path now has at most three arcs, so the bound is at most five. The same decomposition into positive cyclic advances proves that the condition excludes every directed cycle shorter than \(12\), including cycles with several outside excursions.

For an outside vertex \(z\), the entry set lies in a cyclic interval of length

\[
L_z=\min_{\substack{w\text{ a reachable}\\\text{outside sink}}}
\bigl(d_F(z,w)+2\bigr)\le5.
\]

Choose a source with largest \(L_z\) as the rotation anchor. Its nonempty entry set has \(2^{L_z-1}\) normalized choices; another vertex has \(12\cdot2^{L_z-1}\) nonempty choices, plus the empty set if it is not a source. The unique large-gap normalization remains valid because an entry set of span at most four has a gap of at least eight on the 12-cycle.

The exact product count across the 31 representatives is **10,316,448 entry families before exit compatibility is tested**. The largest individual class is the directed path on four vertices, with

\[
16\cdot97\cdot49\cdot25=1,901,200
\]

families. These counts describe this normalized model; they are not graph-isomorphism counts.

## Bounded run

The probe used seed \(20260911\), at most 20,000 random draws per class, at most 400 compatible graphs per class, and a global 28-second stop condition. It terminated after exhausting those per-class bounds in approximately 1.23 seconds, without reaching the runtime limit.

| Quantity | Recorded value |
| --- | ---: |
| Outside-DAG class sampled | 31 |
| Distinct entry family sampled | 506,646 |
| Compatible maximal-exit graph sampled | 6,498 |
| Graph with twelve disjoint outgoing neighborhoods | 6,498 |
| Packing defect found | 0 |

For each sampled entry family, the probe adds every compatible exit, rejects an empty sink-exit set, and checks a vertex cover of size at most four in the competition graph. Every returned cover is checked directly: each target belongs to at most one selected outgoing neighborhood. Directed BFS separately checks strong connectivity and girth for three sample graphs per class; the excursion argument establishes girth for the entire model.

A packing defect would mean only that this particular integral dual certificate is unavailable. It would still require an exact fractional LP calculation, and \(\tau\le11\) would require denominator clearing and full expanded-graph verification. The probe found no such defect.

## Safe order-16 structural condition

The [proved exclusion through order 15](weighted_three.md) supplies two safe structural conditions at order \(16\). Any feasible weighted CH77 base of that order must itself be strongly connected: a smaller sink component would already be excluded.

Every vertex then has outdegree at most five. To prove this, choose a shortest directed cycle through a given vertex \(v\). Its length is at least \(12\), and \(v\) has no outgoing arc to a later vertex on that cycle other than its successor, since such an arc would shorten the cycle through \(v\). Therefore

\[
d^+(v)\le1+\bigl(16-\text{length of the chosen cycle}\bigr)\le5.
\]

Thus strong connectivity, positive indegree, and base outdegree at most five are safe conditions for the order-16 weighted search. They do not by themselves rule out a solution.

Separately, the unit has an [independently DRAT-checked order-16 SAT result](sat_weighted_order16_recheck.json) for its fixed integer weighted CH77 encoding. The present sampling does not establish the stronger assertion \(\tau(Q)\ge12\) for every order-16 base.

The finite model size and bounded run make a complete attachment enumeration a plausible later calculation. It has not been performed here. A complete run should retain its coverage argument and every packing certificate, or evaluate exact fractional LPs at the first packing defects. Incrementally intersecting sink-exit sets can reject partial entry assignments before visiting the full product.

An unproved research question for handoff is whether every strongly connected digraph of sufficiently large girth \(g\), with order at most \(2g-2\), has \(g\) vertices with pairwise-disjoint outgoing neighborhoods. The current proof and sampling do not establish that statement, and this batch undertook no further investigation of it.

## Reproduction

From the research-unit directory, with the cache environment in [README.md](../README.md):

~~~sh
uv run work/weighted_four_probe.py --output work/weighted_four_probe_result.json
~~~

The [probe](weighted_four_probe.py) uses only the Python standard library and one process. It imports the already-reviewed graph and cover helpers from the frozen three-outsider generator. The [record](weighted_four_probe_result.json) contains per-class counts, stop reasons, seed, runtime limit, actual runtime, and hashes of both source files. No full enumeration or order-16 exclusion is claimed.
