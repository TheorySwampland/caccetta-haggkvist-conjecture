# CH77 counterexample exploration

The objective is a complete counterexample to the Caccetta–Häggkvist conjecture. CH77 is the preferred starting point, not a restriction on the research: 77 vertices, exact outdegree seven and directed girth at least twelve. See [ENTRY.md](ENTRY.md) and the [exact acceptance condition](input/statement.md).

**The exploration is active. No counterexample or new extremal benchmark has been established.** Restricted exclusions do not settle the full problem; historical UNKNOWN results remain UNKNOWN.

## Current direction

The latest [packing-initialized global diagnostic](work/direction_cover_packing_result.md) completes the preceding method question: all 210 four-owner packing conditions are supplied together while every one of the 90 ten-label arcs remains free. Its sole run and independent acceptance check 64 complete graphs, exact covering pairs and new cuts. All rejecting duals are now fractional. The best full cover improves from the preceding batch's `15/4` to `7/2`, still above the selected strict `10/3` comparison; all eight best positive cores are exactly the known `C7(1,2)`.

This is progress in global generation, with no counterexample, new extremal benchmark or exclusion. The next method question concerns compact fractional incidence constraints: all 120 seven-owner half-unit conditions are sound and add a condition not implied by the initial packing family. The most frequent nonuniform dual also admits a proved stronger five-owner cut with denominator two. Their implementation and cost have not been tested, and no further run or local repair of the recovered seven-cycle is selected automatically.

The independent source lane now has a [common cyclic-interval covering theorem](work/direction_quadratic_interval.md): arbitrary outgoing rows that are intervals in one common cyclic order satisfy `g <= ceil(tau)`. It survives sink-free induced state restriction and positive vertex expansion. A finite-field quadratic/Chebotarev construction can avoid any prescribed finite range of returns, but this theorem excludes it at its actual girth. The `(r,L)=(7,11)` source therefore requires a prime above 77. No prime scan or numerical graph was needed. The independent mechanism was investigated on its own terms and closed with a complete scoped proof; nearby source variants are not selected.

The preceding [global dual-cut run](work/direction_cover_dual_result.md) had learned 61 differently labeled unit-four obstructions in 64 rounds, which motivated the present initialization. Its artifacts remain unchanged. Earlier independent results also remain available: the [full preference-game theorem](work/direction_preference_game.md) proves `minimum outdegree * girth <= order` when the minimum outdegree is positive, while the [kernel boundary theorem](work/direction_kernel_boundary.md) permits feasible arc deletion but cannot lower optimal cover by deletion alone. The broader allocation continues to pair global adjacency generation with independent construction sources, under the full mother-conjecture objective.

The preceding [adaptive kernel correction](work/direction_kernel_adaptive_result.md) makes 24 strictly improving updates with all outgoing rows and destination capacities jointly free. It repairs the preceding diagnostic's proved step-selection defect, retains its two accepted input oracles, and performs 23 fresh gradient oracles. Independent acceptance passes all 47 new kernel evaluations and 94 complete graph occurrences. The scalar objective falls from 8100 to about 5450.47; fractional oracle capacities are now actually reached. Every new raw and threshold graph nevertheless has girth two.

The sole supervised correction ends normally at the prescribed oracle count in 11.842757750 seconds; independent acceptance takes 0.566090416 seconds. Raw support stops changing after update six, and the threshold graph stays identical from update eight through 24. This completes the selected correction without a counterexample or new extremal benchmark. Further scalar decrease on this endpoint is not selected automatically. The next construction question is how to remove active short cycles while retaining feasible outgoing demands; global freedom and fractional capacities alone have not achieved it.

The reviewed [extraction note](work/direction_kernel_rounding.md) makes the main limitation explicit: a strict convex mixture retains the union of both supports, so decreasing short-return traces can leave every old short cycle intact. Threshold extraction provides an exact covering-cost bound and must be judged by actual graph girth. Independent row rounding supplies a separate sufficient existence certificate, including repeated base labels after expansion; no rounding trial or CH77 kernel run is selected by that theorem.

An independently sourced [facility-location input](work/direction_kernel_facility.md) proves that the same ten-label, budget-three domain can force fractional capacities and split transitions in every optimal row. Exact primal and dual certificates give cost `4/3`, against integral-cap optimum two. Its scope is also settled: every optimum has raw and threshold girth at most three, so changing the optimal tie-break cannot supply the girth-four target. This is an analytical input-design result, with no solver run or substitution into the adaptive diagnostic.

Owner requested a renewed review of the concentration on local circulant variants. The [current decision](work/direction.md#current-allocation) distinguishes two issues: earlier literal circulant repair, and the more recent tendency to build tractable templates, select one covering optimum and then collect local exclusions. Recent geometry, reset and incidence constructions did change real structure; describing all of them as circulants would be inaccurate.

Automatic local variants remain paused. The constructive work now gives a finite development window to global adjacency generation and to an independently sourced mechanism. A transparent return theorem is useful but is not required before a complete irregular graph can be tested. Candidate retention includes distinct actual-girth–mass tradeoffs, with exact covering certificates used for evaluation and acceptance.

The preceding [girth-completion diagnostic](work/direction_girth_flow_result.md) demonstrates an actual improvement beyond the previous exchange minimum. A new exact threshold-and-Hall theorem checks complete three-row redistributions while preserving every degree. Its sole run finds a complete graph of girth five by changing three arcs in rows 28, 38 and 58; independent acceptance checks the graph and all 433,354 preceding or successful profile records. The update has exact rank two. The [standalone graph](work/direction_girth_flow_graph.json) still has full cover eleven and is not a counterexample or new extremal benchmark.

This remains a local diagnostic; a noncirculant input and a successful escape do not resolve the independent-source gap. The selected test ends here, without automatic continuation on its output. A separately developed [conservative resource-transfer source](work/direction_construction_input.md) has exact girth but disjoint outgoing demands force cover at least girth; rotation compression creates loops or digons. That route closes analytically without a run. Complete adjacency generation with arbitrary incoming degrees remains open beyond these scoped questions.

The preceding analytical follow-up separates an [interacting row model](work/direction_return_interaction.md) from a new construction input. A two-by-two determinant gives exact bilinear short-trace objectives for two arbitrary outgoing rows or three rows preserving all degrees. Pure two-row girth feasibility has a simpler distance-threshold criterion. That batch supplied reviewed formulas without an optimizer or target run; the later girth-completion diagnostic uses a separately selected finite problem and retains the old execution records unchanged.

Independent source review gives two further decisions. The [total-order coalition representation](work/direction_coalition_order.md) requires a thirteen-color graph in which every directed cycle uses at least twelve colors; no useful independent input has been found. The [turn-dynamics analysis](work/direction_independent_source.md) excludes the entire ordinary full pair-state source, even with arbitrary transition deletion, by a short-cycle packing count and Shen's bound. Its local covering decomposition also identifies the precise additional hypotheses needed for retained-state exclusions. These results do not exclude general weighted or irregular graphs and do not select a neighboring source scan.

The earlier computational [balanced-exchange diagnostic](work/direction_return_exchange_result.md) starts from a new graph assembled from seven disjoint perfect matchings and preserves all incoming and outgoing degrees. Exact signed trace optimization coordinates changes in up to fourteen rows. The first run and one justified continuation make 231 strict moves, raising girth from two to four and ending at a certified exchange-local minimum with one four-cycle left. All 232 distinct graphs and 4,930,546 optimized representatives pass independent acceptance. The endpoint is strongly connected on all 77 vertices and is not vertex-transitive, but its exact cover remains eleven and it is not a new extremal benchmark.

The [reviewed limitation](work/direction_return_exchange.md) matters: this block rule has exactly the same stationary points as ordinary two-edge switches, and cannot escape an unrestricted outgoing-row minimum. The diagnostic tested a different degree invariant from a fresh graph. It supplies no controlled comparison with the older input and selects no third run or automatic endpoint repair. A separate [coalition aggregation rule](work/direction_coalition.md) preserves short-return constraints with structured parent disagreement beyond a single weighted threshold, but still lacks a competitive independent parent family.

The preceding [complete-row return descent](work/direction_return_result.md) makes a different transition: preserve exact degree seven while minimizing the lexicographic counts of all short closed walks. A [first-return theorem](work/direction_return_row.md) gives the exact best replacement of any one outgoing row by sorting return-count profiles. The unplanted starting graph improves from girth four to seven in 128 moves, then to eight in one evidence-supported continuation of 39 moves. Both complete trajectories pass independent acceptance. The final full scan certifies a single-row local minimum, with no counterexample or global exclusion.

Exact component extraction identifies the terminal cyclic core as the known \(C_{52}(1,\ldots,7)\), with cover \(52/7\) and girth eight. All 25 rows with cost-preserving alternatives lie in its acyclic exterior. The fixed trajectory is complete; no tie scan or local repair of this circulant core is selected. The gain shows that complete-row return descent can raise girth from an unplanted input, without establishing a new extremal benchmark.

The preceding [unplanted CH77 diagnostic](work/direction_incremental_order_result.md) permits all 5,852 arcs to vary and retains one incremental solver, with complete degree constraints and every digon and triangle forbidden initially. It produced 32 complete graphs, all of girth four. One correction adds direct clauses for every reported short cycle missed by the selected eleven-vertex order blocks. Its 32 graphs also have girth four, although all 1,934 preceding reported witnesses disappear. Later four-cycles include both previously unreported cycles and cycles using new arcs. Both independent acceptances passed; the target remains UNKNOWN, with no new benchmark.

This diagnostic window is complete. More changed rows and complete removal of reported witnesses establish intermediate effects, not improved girth. Further global-method work must address whole short-return coverage and compare with the existing exact reachability encodings before another run. The independent construction lane remains open, without an automatic return to circulant repair, inverse calibration or a larger solver limit.

The preceding [state-elimination review](work/direction_state_calibration_result.md) also identifies repeated inverse calibration as a source of concentration. Two reviewed and exactly checked controls show that [amalgamation](work/direction_amalgamation.md) and [acyclic suppression](work/direction_dag_suppression.md) can improve fair induced-subgraph comparisons, but both return known children. The line-graph universality argument was already in the earlier rectangle note. These calibration questions are closed; renewed construction needs a way to obtain an unknown complete graph independently of reverse-expanding its intended answer. Historical UNKNOWN targets retain their status.

A new [selection regression](work/direction_support_selection.md) makes this correction concrete. One 70-vertex strong graph has a unique optimal cover supported on a triangle, yet contains the known 64-vertex noncirculant control with a better girth–mass tradeoff. All three prescribed shortest-cycle deletion branches recover that control exactly. This diagnoses a selection limitation; it is not a new benchmark or evidence of a missed counterexample in historical runs.

The [convex generation operator](work/direction_convex_generation.md) combines complete adjacency matrices while preserving a forbidden-cycle bound. Its exact planted calibration identifies a loss caused by prematurely trimming parental rows; the [unplanted joint-parent control](work/direction_convex_synthesis.md) then returned SAT in 0.481321 seconds. All arcs were free, but its child is exactly the known 22-vertex degree-seven circulant, with uniquely optimal cover \(22/7\). This validates the operator on the control, without a new topology or benchmark.

The next [global construction test](work/direction_root_cut.md) selected a necessary counterexample property: a small cycle-hitting set at every root, with all adjacency and all root partitions chosen together. The unrestricted order-21, degree-seven, girth-four target remains UNKNOWN. One proof-logging call stopped at its storage cap after 66.14 seconds; one explicitly recorded correction without proof logging reached its 300-second limit. Both fixed controls passed, and neither target call establishes an exclusion.

The separate [fusion diagnostic](work/direction_cut_fusion.md) accepted seven contractions from 100 to 93 vertices while preserving girth four and small rooted cuts, but every returned exact optimum remained four on the original four-cycle. The fixed chain is complete.

The subsequent [positive-core construction](work/direction_positive_cut_lex.md) now achieves the proposed intermediate conjunction. Its final graph has 4,752 vertices, exact incoming and outgoing degree 1,387, girth four, and a unique strictly positive primal and dual optimum of value \(4752/1387<4\). Every root has a certified hitting set of weight at most \(1386/1387<1\). The [invertible expansion proof](work/direction_positive_cut_unique.md) and two different rooted four-cycle counts also establish that the graph is not vertex-transitive, hence not circulant.

This is a successful intermediate construction, not a counterexample or new extremal benchmark: its cover is \(3+591/1387\), and its integer slack is 591. The same operations give unique positive examples approaching three from above while preserving that slack; their repetition cannot cross the threshold. A prescribed 16-vertex induced control has lower cover \(16/5\), but rooted cut value exactly one everywhere. Both objects are retained. Further work must address the actual covering gap; positivity, uniqueness and strict rooted cuts are available diagnostics rather than sufficient discovery criteria.

The [suppression diagnostic](work/direction_suppression_result.md) tested simultaneous deletion and shortcutting of independent vertex sets on a complete irregular graph of girth twelve. All 1,390 sets were evaluated; the seven selected graphs have cover equal to their girths, six through twelve. One correction of the selection rule found an explicit surviving row-packing obstruction for every set, so no LP was needed. The subsequent [one-branch cycle theorem](work/direction_cycle_branch.md) explains this persistence from full outgoing rows, without another search or a fixed-period assumption. Arbitrary induced graphs remain outside that conclusion.

The [global closure diagnostic](work/direction_square_result.md) chooses all arcs of a degree-three parent jointly and seeks at least seven distinct one-or-two-step destinations at every vertex. Its 22-vertex target has no prescribed symmetry, indegree or cycle backbone. Both fixed controls passed; the sole 120-second target call returned UNKNOWN, with no candidate graph. Independent acceptance verified the saved formulas, controls and exact loop-preserving closure, without turning timeout into an exclusion.

In parallel, [directed block reflection](work/direction_switch.md) supplied a different mechanism: preserve all closed-walk counts while changing outgoing covering demands. A fixed pair lowers full cover from \(9/2\) to \(25/6\), but both graphs have the same best induced-subgraph cover four at girth four. The calibration therefore does not improve the retained benchmark. A separate [sufficient strict-gain criterion](work/direction_switch_gain.md) gives explicit improving weights under stated invertibility and positivity hypotheses; no qualifying parent has been found.

The latest [joint reflection synthesis](work/direction_switch_synthesis_result.md) directly seeks a parent of exact cover four and a reflected child of cover at most \(47/12\). An initial twelve-vertex uniform-degree proposal was [excluded analytically](work/direction_switch_parent.md) before any solve. The executed sixteen-vertex model therefore chooses variable outgoing degrees and rational certificates together, permitting singular matrices. Both controls passed; its one 120-second target call returned UNKNOWN without a candidate. The independently proposed [adjacency shear](work/direction_shear.md) closed analytically because an induced parent graph already dominates its full child.

Earlier structural work remains scoped. The [Hall projection](work/direction_attachment_hall.md) explains the fixed shared-attachment limitation; the [phase-product diagnostic](work/direction_phase_product.md) loses its apparent saving under fair component selection. Neither result selects a neighboring attachment, clock or product search.

## Research record

| Record | Purpose |
| --- | --- |
| [Direction](work/direction.md) | Current allocation, renewal policy and historical construction checkpoints |
| [Assessment](output/report.md) | Reviewed results, exclusions, unresolved search outcomes and limitations |
| [Log](work/log.md) | Coordination, source checks, corrections and batch history |
| [Latest batch record](output/packing-separation-check.json) | Complete packing initialization, accepted fractional dual sequence, known best cores and global interval obstruction |
| [Cover-dual record](output/cover-separation-check.json) | Exact global dual-cut generation and the repeated unit-four obstruction |
| [Adaptive kernel record](output/kernel-adaptive-check.json) | Accepted adaptive global trajectory, exact topology plateau and independently sourced fractional-input control |
| [Kernel diagnosis record](output/kernel-global-check.json) | Global shared-cap diagnostic, exact positive-gap grid failure and extraction limitation |
| [Girth-completion record](output/girth-flow-check.json) | Exact three-row completion, independently accepted rank-two girth gain and separate resource-transfer obstruction |
| [Interaction/source record](output/interaction-source-check.json) | Exact interacting-row interfaces, distance completion, coalition input equivalence and turn-source limit |
| [Balanced-exchange record](output/balanced-exchange-check.json) | Fresh balanced input, exact simultaneous exchanges, terminal single four-cycle and independent acceptance |
| [Outgoing-row descent record](output/return-descent-check.json) | Exact complete-row descent, actual girth gain, terminal row minimum and retained component |
| [Incremental construction record](output/incremental-order-check.json) | Two complete unplanted model sequences, witness-coverage correction and independent acceptance |
| [State-elimination record](output/state-elimination-check.json) | Exact operator controls, induced comparison and calibration stopping decision |
| [Reflection synthesis record](output/reflection-synthesis-check.json) | Joint adjacency/certificate synthesis, parent obstruction and shear comparison |
| [Closure/reflection record](output/square-switch-check.json) | Free-parent closure diagnostic, matrix reflection calibration and analytic criteria |
| [Suppression record](output/suppression-check.json) | Global shortcut diagnostic, packing correction and independent acceptance |
| [Positive-core record](output/positive-cut-check.json) | Complete positive-core construction, uniqueness, root cuts and retained comparison |
| [All-root diagnostic record](output/root-cut-check.json) | Unrestricted target, operational correction and fusion acceptance |
| [Portfolio reset record](output/portfolio-reset-check.json) | Direction reassessment, selection calibration and convex diagnostic |
| [Weighted formulation](work/weighted.md) | Exact covering certificates and finite expansion to ordinary digraphs |
| [Verification basis](work/verification-note.md) | Independent acceptance of literal graph data |

The fixed circulant, noncirculant and other known examples are controls. Recovering one is a valid diagnostic outcome, and does not justify local repair or another neighboring parameter automatically.

## Workspace

* `input/` contains fixed source snapshots; ongoing research leaves them unchanged.
* `work/` contains reproducible code, derivation, experiment and intermediate graph data.
* `output/` contains reviewed findings and the current research assessment, when available.

## Environment

Run commands from this directory. Python is pinned to CPython 3.13.2 and managed with `uv`; the initial project has no third-party Python dependency. The shell's default Python bytecode and `uv` cache directories are outside the writable workspace, so use writable temporary cache directories:

```sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv sync --locked
uv run work/baseline.py --output-dir work/baseline
```

The baseline generator writes three comparison objects, none a counterexample: the degree-7 circulants on 77 and 78 vertices, and the graph obtained by deleting vertex 0 from the latter. The deleted graph has minimum outdegree 6; its `target_r` metadata does not change its actual degree.

The exact weighted LP generator uses the separately installed SageMath 10.9 with its PPL backend. Its stored rational certificates can be verified with plain Python and require no Sage installation. The ejection search uses the C++ standard library; compilation and replay commands are in its method note. The exact search uses installed CaDiCaL and DRAT-trim, with bounded run and direct certificate-check commands in its note.

## Verification

```sh
uv run python -m unittest discover -s work -p test_verify.py -v
uv run work/verify.py work/baseline/circulant77.json --ch77 --output work/baseline/circulant77.verification.json
uv run work/verify.py work/baseline/circulant78.json --output work/baseline/circulant78.verification.json
uv run work/verify.py work/baseline/deleted78.json --output work/baseline/deleted78.verification.json
```

The verifier reads exact JSON data with `n`, `r` and `adjacency` keys. It independently computes directed girth by BFS and Boolean matrix powers, reports a shortest directed cycle, and binds the report to the raw file and canonical adjacency SHA-256. `--ch77` additionally requires the exact CH77 parameters. Exit status 0 means verification executed consistently; the `is_counterexample` field determines acceptance. A valid graph with a short cycle correctly receives `false`.

The 16-test suite passed under the pinned Python version, including exhaustive comparison against simple-cycle enumeration on all 4,165 loopless digraphs with one through four vertices. This validates the small-graph behavior and relevant input boundaries; acceptance of any future large candidate still requires running both algorithms on that exact object.

The [anchored SAT implementation](work/sat_anchor.md) uses the reviewed cycle decomposition and has its own eight-test suite. Its completed 90-second CH77 run remains UNKNOWN. The [weighted SAT search](work/sat_weighted.md), combined with the [small-base lemma](work/weighted_small_base.md) and [three-outsider enumeration](work/weighted_three.md), requires at least 17 vertices in every viable positive weighted CH77 sink component. Orders 15 and 16 have independently checked UNSAT certificates. Both the initial and [refined order-17 search](work/sat_weighted_refined.md) remain UNKNOWN after their 60-second limits. That stage's 60 tests passed. The [weighted verifier](work/verify_weighted.py) checks expansion, thinning, padding and exported graph bytes; its schema and reproduction command are in the verification note. The [fractional search](work/fractional_search.md) checked 178 distinct graphs without improving the best value of 67/6.

## Coordination

Research material and commits are confined to this unit. Parallel contributors own separate files; the research lead reviews shared interfaces and stages explicit paths after inspecting both working-tree and staged diffs. No repository-wide staging or unrelated changes are included.
