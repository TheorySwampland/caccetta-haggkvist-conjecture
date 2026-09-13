# CH77 counterexample exploration

The objective is a complete counterexample to the Caccetta–Häggkvist conjecture. CH77 is the preferred starting point, not a restriction on the research: 77 vertices, exact outdegree seven and directed girth at least twelve. See [ENTRY.md](ENTRY.md) and the [exact acceptance condition](input/statement.md).

**The exploration is active. No counterexample or new extremal benchmark has been established.** Restricted exclusions do not settle the full problem; historical UNKNOWN results remain UNKNOWN.

## Current direction

Owner's request to revisit concentration on local circulant variants continues to guide allocation. The objective remains a complete finite mother-conjecture counterexample, with CH77 preferred. Globally free adjacency and independently motivated complete inputs remain available; actual outgoing demands and short returns govern whether to develop a method further.

The [full integer-budget assessment](work/direction_full_budget_projection.md) closes a specific method question. With every nonnegative multiplicity projection of budget at most sixteen retained exactly, the thirteen-vertex continuous model reduces to thirteen covering weights and has minimum between 83/27 and 19/6. Even after adding every raw adjacency deficit, a formal product assignment survives at 19/6. These conditions therefore cannot alone make the current continuous model certify the target four. This analytical upper bound makes an additional computation of its exact minimum unnecessary for that decision.

Retaining actual row choices gives a different result. In a thirteen-vertex binary graph satisfying the integer-budget deficits, a full cover with every coordinate at most 1/3 must have at least seven coordinates equal to 1/3. With only six, the same thirteen rows would have to realize twenty different three-head neighborhoods. Thus the six-third, seven-sixth weight profile satisfying the full projection family cannot be realized by an eligible binary graph. The remaining question concerns shared adjacency and complete covering demands, beyond scalar projections.

An independent complete construction brief proposes near-unanimous improvement in strict orders. Comparing its actual rule and return argument identifies the existing majority and coalition-order mechanism. Its additional necessary degree count does not decide CH77, and no repeated permutation search follows. The preceding [binary syndrome source](work/direction_syndrome_source.md) and other source-specific results keep their recorded scope.

This batch is analytical and executes no mathematical program, solver, model build, graph generation or scan. No counterexample or new extremal benchmark is established. Orders eleven through thirteen at cover at most four remain open. The next useful development must address compatible outgoing neighborhoods or a concrete degree/return improvement in a complete construction; neither another neighboring solver window nor a new source label is selected automatically. Direct CH77 adjacency and other orders and girths remain in scope; the thirteen-vertex covering window is one sufficient route, not a required intermediate objective. The next independent construction brief is now assigned to a complete external return network around the triangle branch’s necessary transitive five-vertex pattern, with no prescribed exterior size or topology.

## Research record

| Record | Purpose |
| --- | --- |
| [Direction](work/direction.md) | Current allocation, renewal policy and historical construction checkpoints |
| [Assessment](output/report.md) | Reviewed results, exclusions, unresolved search outcomes and limitations |
| [Log](work/log.md) | Coordination, source checks, corrections and batch history |
| [Latest batch record](output/full-budget-check.json) | Complete budget-projection limitation and a binary neighborhood compatibility condition |
| [Integer-cover record](output/integer-cover-check.json) | Integer multiplicity deficit, complete covering projections, and binary syndrome return bounds |
| [Optimality record](output/cover-optimality-check.json) | Optimality-coupling assessment, unique positive fractional control, and nonbacktracking induced-support expansion exclusion |
| [Row-hull record](output/row-hull-check.json) | Exact row-hull and degree-projection comparisons, explicit remaining fractional points, and full zero-sum expansion exclusion |
| [Cover-lift record](output/cover-lift-check.json) | Stronger joint relaxation, accepted time-limit run without an incumbent, and complete chip-firing source scope |
| [Thirteen-vertex SMS record](output/sms-thirteen-check.json) | Accepted globally free trajectory, exact support scope and surviving literal endpoint model |
| [SMS proof record](output/sms-proof-check.json) | Independently checked DRAT refutation, sharp small-order cover bound, and complete positive-redistribution source obstruction |
| [SMS packing record](output/sms-packing-check.json) | Complete five-owner initialization, accepted fractional outputs and support classification, historical terminal UNSAT without proof |
| [Directed SMS record](output/sms-generation-check.json) | Accepted native control and first global diagnostic, integral-obstruction diagnosis and Paige-loop source exclusion |
| [Quadratic return record](output/quadratic-return-check.json) | Arbitrary-girth compatibility, quotient exclusion of the identified long-girth subfamily, full-pool and short-return restrictions, and independent source comparison |
| [Half-integral suffix record](output/half-suffix-check.json) | Accepted ten-round suffix, complete 64-pair mathematical window, honest cumulative resources and quadratic common-image analysis |
| [Half-integral record](output/half-integral-check.json) | Complete half-integral initialization, accepted capacity-limited prefix, exact representative structures and projective-source subgroup analysis |
| [Packing record](output/packing-separation-check.json) | Complete packing initialization, accepted fractional dual sequence, known best cores and global interval obstruction |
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
