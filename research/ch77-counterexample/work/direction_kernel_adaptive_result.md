# Adaptive kernel correction and fractional input

The selected correction and independent acceptance are complete. There are 24 strict kernel updates and a lower scalar objective, but every decoded graph still has girth two. No counterexample or new extremal benchmark is established. The full research goal remains active.

## Selection

Root reread [ENTRY](../ENTRY.md) in full and classified the preceding batch as progress: the global kernel method had produced independently accepted complete objects and an exact diagnosis of its failed step selection. The full finite mother-CH counterexample remains the objective. Neither a scalar optimization result nor an independently motivated input replaces that goal.

The selected [correction](direction_kernel_adaptive.md) retains the ten-label, budget-three domain, threshold `1/90`, accepted initial kernel and its already certified first gradient oracle. The old controls and first two target oracles are inherited by immutable byte bindings. They are not rerun. Every subsequent linear oracle still chooses all transition rows and destination capacities together, without symmetry, incoming-degree balance or a prescribed support.

The old first segment has strict descent only below `1/90`, outside the original grid. The correction adds the largest dyadic step not exceeding the proved rational cubic bound, while retaining all seven original candidates and their tie order. Its first additional step is `1/256`; the rational bound `1/182` is retained as a certificate, not used as the mixing coefficient. A positive exact oracle gap guarantees strict descent among the candidates. Zero gap certifies first-order stationarity on the selected convex polytope, while the finite grid can still find descent in this nonconvex objective.

The arithmetic choice avoids introducing the arbitrary denominator of the cubic bound into every new state. One external sixty-second limit includes input validation, Sage startup, all new work and worker writes. At most 23 fresh gradient oracles remain from the original cumulative cap of 24. The exact least common denominator of each completed kernel and cap vector is recorded; exceeding 8192 bits stops further oracle work after preserving the boundary point. A weighted counterexample certificate takes priority over that resource guard. Integer decimal-string limits are explicitly disabled for these bound exact records.

## Outcome

The single supervised run finishes normally at `combined_gradient_oracle_limit`. Its lifecycle is 11.842757750011515 seconds, including validation and startup; the worker's final result reports 11.40503120800713 seconds. Root polled execution session 50237 to terminal zero. The worker also exits zero, the isolated process group is absent, no termination signal fires and no deadline overshoot occurs. Posttermination inventory and serialization take a separately recorded 0.005663749994710088 seconds. The archive contains 59 files and no partial record.

The sole [independent acceptance](direction_kernel_adaptive_accept.json) returns `ACCEPTED` in 0.5660904159885831 verification seconds under its own 120-second alarm, which also covers exclusive output writing. It returns terminal zero directly, without a continuing process handle. The acceptance SHA-256 is `c94128dea7933cfa7af5d721a999d3ff420e9b1ce4e1e75b484584cc82061b77`. No worker, supervisor or solver is imported by acceptance; frozen independent arithmetic and the strict graph verifier are reused. Old controls and oracle certificates are bound by their prior accepted bytes, without replay. All three stderr files are empty.

The correction completes 46 LP solves giving 23 fresh exact primal-dual gradient certificates. All 24 candidate lists accept strict improvements. They evaluate 168 original-grid costs and 24 additional safe costs. The extra candidate is selected at steps one and three; the original grid supplies the other 22 selected steps. All 47 fresh kernel evaluations and 94 complete graph occurrences pass independent graph, covering, trace and rational arithmetic checks. The complete trajectory and checkpoint agree, with no orphan or weighted witness. Including the inherited original control and target work, the two batches have 52 LP solves, 26 certified linear oracles, 24 gradient oracles and 108 graph-evaluation occurrences.

The scalar objective decreases from 8100 to approximately 5450.472496713402, a decrease of about 32.71 percent. The exact terminal fraction, all kernel entries, capacities, certificates and actual graphs are retained in [step 24](direction_kernel_adaptive_artifact/step-0024.json), SHA-256 `efb39acbfa981cf72073cd763555af6a28b5e19d7e02376836a2ee13fbca6cc2`. The first accepted objective is exactly `16944072075/2097152`. Selected checkpoints show the difference between scalar descent and graph progress; the decimal columns below are summaries of exact archived fractions.

| Accepted update | Selected step | Objective F | Raw girth | Threshold girth | State denominator bits |
| --- | --- | --- | --- | --- | --- |
| 1 | 1/256 | 8079.563177 | 2 | 2 | 9 |
| 2 | 1/2 | 6076.415925 | 2 | 2 | 10 |
| 4 | 1/2 | 5876.807844 | 2 | 2 | 19 |
| 8 | 1/8 | 5565.663187 | 2 | 2 | 30 |
| 24 | 1/16 | 5450.472497 | 2 | 2 | 95 |

Unlike the original stalled diagnostic, this correction actually reaches fractional oracle capacities. All eleven even-indexed new oracles from four through 24 have cap vector `(0,0,1/2,1,0,0,1/2,0,1/2,1/2)` and objective F=6075. Their full kernels need not be identical. The other twelve new oracles have integral caps, deterministic kernels and F=8100. All new oracles have raw and threshold girth two, as do all 24 accepted mixtures. The new graph occurrences contain twenty distinct labeled adjacency hashes, without an isomorphism classification.

There are six distinct accepted raw adjacencies and six distinct accepted threshold adjacencies. Raw support stops changing at update six. Threshold adjacency is identical from update eight through update 24, comprising seventeen states and sixteen further updates. From oracle nine through 24, the returned complete kernel/cap states alternate between two literal states, first seen at oracles seven and ten; this finite repetition does not assert which future oracle would be selected. The final state common denominator is `19807040628566084398385987584`, with bit length 95. The 8192-bit arithmetic guard is not reached.

All 24 recorded input gaps are positive. The last gap, approximately 100.82958333291748, belongs to the input of update 24. No gradient oracle is computed for its accepted output, so terminal stationarity or nonstationarity is not certified. The stopping reason is the selected oracle count, not the old grid failure, a numerical tolerance or a completed stationary-point test.

## Literal terminal cover

The terminal state hash is `9bcfb8a16853a46637b46484b5a4be616d7d9437d76037513454180c5ee4a1c9`. Its raw graph hash is `0e616443477eb47ba81f3f9472217e292f399f98576df9985f09e120ebfc8c4a`; its threshold graph hash is `e6b20130a5233a3e901584bc005de0dd59a50d6c86e38851ca8eee539ff8f975`. The following table gives both complete outgoing adjacency lists using zero-based labels.

| Row | Raw destination | Threshold destination |
| --- | --- | --- |
| 0 | 2, 3, 6, 8, 9 | 2, 3, 6, 8, 9 |
| 1 | 2, 3, 6, 8, 9 | 2, 3, 6, 8, 9 |
| 2 | 3, 8, 9 | 3, 8, 9 |
| 3 | 2, 6 | 2, 6 |
| 4 | 2, 3, 6, 8, 9 | 2, 3, 6, 8, 9 |
| 5 | 3, 6, 8, 9 | 3, 6, 8, 9 |
| 6 | 3, 8 | 3 |
| 7 | 3, 6, 8 | 3, 6 |
| 8 | 2, 6, 7, 9 | 6, 9 |
| 9 | 6, 8 | 6, 8 |

Every row in both graphs contains label three or six. Assigning weight one to those two labels and zero elsewhere gives a feasible outgoing cover of mass two. Conversely, raw rows three and six have disjoint outgoing sets `{2,6}` and `{3,8}`. Giving each of these rows unit dual weight is feasible and has value two. The threshold version changes the latter set to `{3}`, preserving disjointness. Hence both full ordinary covering optima are exactly two. Root and an independent reviewer checked this proof directly from the literal rows, without an LP or another graph-verifier invocation.

Both graphs contain the digon `3→6→3`, so their actual girth is two. The run's saved raw cover of mass three and threshold cover of approximately 3.0010398683482955 are valid but nonoptimal. The manual certificate improves the initial full-graph optimum three to two at unchanged girth two. It is a familiar covering/girth pair and supplies neither a counterexample nor a new extremal benchmark. These exact full-graph optima are a separate postrun paper result, not a claim that the worker minimized its decoded covers.

## Independent input

The parallel [facility-location note](direction_kernel_facility.md) connects the shared-cap domain to the standard cardinality-constrained assignment LP. A separately proved loopless padding of Li–Svensson's star instance into the actual ten-label, budget-three domain has fractional optimum `4/3` and integral-cap optimum two. An explicit feasible kernel and a matching nontrivial dual prove both optimality and the unique cap vector `(2/3,2/3,2/3,2/3,1/3,0,0,0,0,0)`. Every optimal row splits its transition mass; dummy assignments remain nonunique.

The input has a decisive direct-extraction limit. At every optimum its positive-cap core has five labels. Each core row's second-largest entry is at least `1/9`, so both its raw graph and its `1/90`-threshold graph have minimum outdegree two. A five-vertex graph with that property has a digon or triangle. Consequently no optimal tie-break supplies the girth-four target, and the prescribed cover mass remains at least three. This result does not classify arbitrary induced graphs, optimized replacement covers, different linear costs or subsequent gradient trajectories.

The primary manuscript's displayed date, LP and star figure were read directly; the retrieved PDF hash and secondary source checks are recorded in the note. Independent reviewers and root checked the primal, dual, cap uniqueness, integral comparison, nonmetric-padding limitation and all-optimum short-cycle argument. The note used document retrieval and manual proof only. No facility LP solve or new initialization was selected.

## Interpretation

The two questions are distinct. The adaptive correction tests whether a repaired scalar step can progress through new globally chosen directions and improve complete graph scores. The facility input proves that the same polytope does not intrinsically force deterministic kernels, but its own optima cannot reach the desired girth. Neither result removes the fact that a strict convex mixture preserves every old positive support arc.

Actual graph girth and the exact feasible cover must therefore be evaluated together. A girth-four graph with cover below `10/3` would meet this diagnostic's partial comparison; a weighted counterexample requires mass at most actual girth minus one and separate exact finite expansion and acceptance. Feasible covers are not silently promoted to optimal covers. A finite stopping point does not exclude the full domain or settle historical UNKNOWN searches.

The completed correction establishes the intended step repair and actual fractional target states. It also supplies a clear late topology plateau despite continuing scalar descent. This does not justify automatic continuation on the same endpoint, a changed threshold, or a run of the facility control. Renewed constructive work should address removal of active short cycles while retaining complete feasible outgoing demands, or develop an independently motivated source with a plausible actual-girth–cover gain. The scope remains the full mother conjecture; these observations do not exclude the global kernel domain.

## Review and provenance

Root read the complete new worker, supervisor, independent acceptor, protocols and mathematical basis before the sole generation and acceptance invocations. Separate reviewers checked the safe dyadic rule, cubic expansion, denominator boundary, witness priority, reuse schema, checkpoint and count chronology. Final static review tightened a post-trigger progress condition before freeze; no execution source changed after the run. AST parsing checked syntax without importing a research module or building a model. There was no separate control invocation, solver preflight or historical mathematical replay.

The worker, protocol and supervisor froze at `f64616782d03097c0107db0ab3f8756e05636fb210e24cf551ba29407f883e65`, `29d000d012f85e8a0801ce74156389974591f50c171d7d876417d019197acbe8`, and `954aad1e0eced106cc616e2f459891284ef5babd0b1528d93d061e27dfc3c07b`. The acceptor and protocol froze at `45c0ae79eea456db6b7f1dabb4bc34648d0ab5023468a0a17e1d18a140ebdacc` and `aacacb5ae42bde125756d4cc3af1c2eb4f240f7d0ee2ffcbc66488062a963aec`. Runtime identities are checked again in the actual run: SageMath 10.9 with Python 3.14.3 for generation, and pinned Python 3.13.2 for supervision and acceptance. The immutable records retain exact executable hashes and dedicated temporary paths.

The [new audit](../output/kernel-adaptive-check.json) binds this batch at its unique introducing Git commit. All 72 earlier audit files and all prior execution records remain byte-identical against baseline `ce5fbd81650c8496850e02d7a87e6169d449e81a`. No later computation is selected by this result record.
