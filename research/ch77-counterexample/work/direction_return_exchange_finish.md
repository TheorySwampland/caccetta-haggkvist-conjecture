# One continuation of balanced exchange

Status: frozen protocol before execution, 2026-09-13. No driver import, build, control or target execution has occurred at freeze. Root owns one invocation and records the source and protocol hashes before that invocation. The mother-conjecture counterexample remains the goal.

## Evidence and fixed question

The [first balanced-exchange run](direction_return_exchange_run.json) stopped at its sixty-second alarm after 171 strict moves and 171 committed scans. Its 172 complete graphs and 3,634,174 optimized candidate representatives passed [independent acceptance](direction_return_exchange_accept.json), which completed in 65.97162116703112 seconds. The recorded generator time was approximately 60.008298 seconds. Acceptance certified the retained computations, not exchange stationarity: the next scan was interrupted after 1,832 pairs and 13,329 candidates.

Recent strict reductions of the fourth trace persisted late in the run: state 163 lowered it from 44 to 40, state 164 lowered it to 36, and state 169 lowered it to 32, with strict improvements of later coordinates in between. This supplies evidence for one further finite development window. At the accepted endpoint the graph has actual girth four, no digon or triangle, and exactly eight directed four-cycles because its fourth trace is 32. The result is not a counterexample.

The selected question is whether the same deterministic trajectory, continued from its accepted endpoint, reaches its first exchange-local minimum or CH77 within sixty seconds and 341 further strict moves. The cumulative allowance is therefore at most \(171+341=512\) accepted moves, retaining the original move cap. This continuation adds one bounded time window after independent acceptance; it does not retroactively enlarge the first run's recorded limit. No third run is selected, regardless of this continuation's outcome.

## Immutable input and engine

The sole input is state 171 of the first run, with adjacency SHA-256 `e14795dc34c38e40205fdf033fe6b63fbbf88049ee21e6be16bf64ec27e78f60`. Its trace vector for lengths two through eleven is `[0,0,32,13510,133482,954436,6274208,40802049,276011220,1933309576]`. Incoming and outgoing degrees are all seven.

The driver verifies the following immutable files before importing the original engine:

* [Engine](direction_return_exchange_run.py): `330cf2ea36f072b458dcdb1569dad4d90b977f47e6bf2c6feb7d8cc45116fd50`.
* [Original protocol](direction_return_exchange_run.md): `37d06c1afc9c87d0f15c2369e1e5b8ec7514830919131e35172b4b14d296e65b`.
* [Theory](direction_return_exchange.md): `6101891ab1395abe2a349adf32d366d45bbd5a606d41df69957633c3f4ab1591`.
* [Predecessor result](direction_return_exchange_run.json): `9a85c153f540be51a00098406361af333059b6180f2ee720a2a7b80d541500b0`.
* [Predecessor acceptance](direction_return_exchange_accept.json): `2d918ed7ffa2d302b3ebc76cea7c36618aed7cee692a003b99b0b261e0f1e43a`.
* [Original acceptor source](direction_return_exchange_accept.py): `354a091e669323b8d32f0fae961792490105dc143543ee14419c1dc1db49e33b`.

The import uses `importlib`. The only in-memory engine override is `engine.MAX_MOVES = 341`; all mathematical routines and the constants \(n=77,r=7,K=11\) remain unchanged. The driver calls `engine.descend` once. It never invokes the matching constructor or semantic controls. Their accepted predecessor records are referenced directly, with no new control or construction duration claimed.

Continuation state zero copies predecessor state 171 and records `accepted_from_iteration: null`. Local move and iteration counts begin at zero and one respectively. The predecessor's unfinished scan is discarded; the first continuation scan evaluates all pairs again against the unchanged accepted endpoint. It does not reuse incomplete proposal values or infer anything from their counts.

## Unchanged mathematical scope

Every complete scan considers all 2,926 column pairs and every permissible equal-cardinality size, including zero. For each size the original signed-profile sorting rule returns the exact canonical optimum; the global key remains \((f,x,y,m,P,M)\). Only strict lexicographic trace decreases are accepted. All states remain loopless simple graphs with every incoming and outgoing degree seven. Full integer matrix powers and BFS verify each proposed accepted state before atomic commitment.

The [original theory](direction_return_exchange.md) and protocol retain their limitations. A strict balanced-block improvement exists exactly when a legal two-edge-switch improvement exists. An unrestricted outgoing-row local minimum is also balanced-exchange stationary. Larger blocks can alter a step and subsequent trajectory, but they do not enlarge the stationary-point escape set. No zero-cost move, randomization, different row rule, alternate graph or degree change is allowed.

The first balanced input differed from the earlier outgoing-row descent's input. Consequently neither this continuation nor the combined balanced trajectory supplies a controlled comparison of the two methods. Incoming regularity remains a selected diagnostic restriction, not a reduction of all CH77 counterexamples.

## Stop and persistence

The first applicable outcome stops the single invocation:

* `CH77_CANDIDATE`: a committed state has zero traces through eleven and actual girth at least twelve. Separate independent acceptance is still required before claiming a counterexample.
* `EXCHANGE_LOCAL_MINIMUM`: a complete scan certifies no strict improvement in the exact balanced-exchange domain. This is not global optimality or an all-graph exclusion.
* `MOVE_LIMIT`: 341 further strict moves are committed, reaching 512 cumulative accepted moves, without a candidate. No following scan starts.
* `UNKNOWN_LIMIT`: the sixty-second alarm interrupts initial powers, a pair scan or proposed-state verification. No incomplete scan is a stationarity certificate.
* `ERROR`: a caught computational failure occurs after the launch marker. Retain completed work without a successful research conclusion. Prerequisite validation failures occur before that marker and abort without publishing an `ERROR` report.

Provenance and input checks, engine import, finite endpoint degree validation and an exclusive output marker precede the alarm. One process under pinned Python 3.13.2 then runs all descent computation, including initial matrix powers, within a single `SIGALRM` limit of sixty seconds. Ready stdout records PID, monotonic start and limit for external supervision. Source, protocol, engine, theory, input and acceptance hashes, plus Python executable bytes, are bound before descent begins.

The engine keeps the original atomic iteration/state journal. A complete scan interrupted during proposed-state verification retains only pending phase and counts; its uncommitted hash and candidate are discarded. Finalization disables the alarm and serializes at most 342 full states and 341 committed complete scans. The finite persistence stage performs no graph computation; its separately emitted duration must be retained in stdout. The final atomic write replaces only its own exclusive launch marker, and existing output or partial files prevent another invocation.

## Artifact contract

The default report is `work/direction_return_exchange_finish.json`, schema `ch77-return-exchange-finish-v1`. The only CLI option is `--output` with a nonexistent report path.

`frozen` records driver/protocol/engine/original-protocol/theory hashes, `predecessor_result` with path/hash/state index/adjacency hash, and `predecessor_acceptance` with path/hash/original acceptor source hash. It records the unchanged graph and trace parameters, `max_accepted_moves: 341`, `cumulative_max_accepted_moves: 512`, `predecessor_accepted_moves: 171`, `wall_seconds: 60`, Python/platform/executable hash, `solver_calls: 0`, `restarts: 0`, `semantic_controls_rerun: false`, and `construction_rerun: false`.

Both top-level `controls` and `construction` are exactly `{status: "ACCEPTED_PREDECESSOR", result_sha256: ..., acceptance_sha256: ...}`. They refer to the first run's completed records, without suggesting a new construction or replay. `target` keeps the original signed-scan schema: complete states, complete iterations with candidate count/hash and chosen `{x,y,m,P,M,f,delta}`, accepted-move count, complete-iteration count, status and pending metadata. Traces and deltas use lengths two through eleven; `f` uses lengths one through eleven. The canonical candidate serialization and ordering are unchanged.

Root's separate acceptor should bind the original acceptance and endpoint, independently verify every new full graph, trace, complete optimized scan and chosen transition, and check the cumulative move cap. It should not call the generator or rerun already accepted semantic controls and initial construction. Selected-cardinality and actual changed-row histograms can be derived from the retained moves. No third generation run is selected by any terminal result.

## Execution after review

From the research-unit directory, root's sole invocation is:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_return_exchange_finish.py
```

Retain stdout and stderr in new files. This protocol states the selected finite continuation and contains no execution result for it.
