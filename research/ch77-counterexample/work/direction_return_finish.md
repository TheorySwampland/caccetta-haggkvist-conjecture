# Bounded continuation to an exact row minimum

Status: frozen protocol before execution, 2026-09-13. This continuation has not been imported, built or executed at freeze. Root owns its sole invocation and records the source and protocol hashes before that invocation. The mother-conjecture counterexample remains the goal.

## Evidence and question

The [preceding exact descent](direction_return_descent.json) committed 128 strict improvements in 4.060654291999526 seconds, raised actual girth from four to seven, and stopped at its declared `MOVE_LIMIT`. Its [independent acceptance](direction_return_descent_accept.json) passed in 3.5005414999905042 seconds and checked every saved graph, trace, row optimum and transition. No complete row-local-minimum scan was performed at the final graph.

This observed constructive progress warrants one finite continuation of the same trajectory. Starting at that accepted final graph, does the unchanged exact row rule reach a CH77 candidate or its first row-local minimum within 1,024 additional accepted moves and sixty seconds? This is a development window for the successful trace-descent mechanism. It is not a third correction of the earlier SAT diagnostic. No further continuation is preauthorized by this protocol.

## Frozen provenance

The driver is [direction_return_finish.py](direction_return_finish.py). It imports [the original engine](direction_return_descent.py) through `importlib` only after verifying its SHA-256, then changes only the in-memory constant `engine.MAX_MOVES` from 128 to 1,024. It calls the same `engine.descend` function. The original source, protocol and results remain unchanged on disk.

The fixed provenance is:

* Original engine SHA-256: `ce00497e435f12ba02bbccc8e7edc0f6edfe15b87a69bc73d1b9390ad268a43a`.
* Original protocol SHA-256: `bf7ceb862dbf2ba29dbf4b176de3cbd0df7c2e3bbb451af176b44518f436fb37`.
* Predecessor result SHA-256: `fff31b540c64dc19405d691adc0571ebba00c2825d686a47f8fc209af55512b4`.
* Predecessor acceptance SHA-256: `6e716ef620840732284e1747a6df10eb98b413164598dae341f1fad630bbc0ac`.
* Original independent acceptor source SHA-256: `bf547644c54dac5427f5695781b9e0476756a1a507593a825bc849e82532cde1`.
* Sole input: predecessor state 128, adjacency SHA-256 `01c9eb88954ff9a705442c5158a7e702b12f96098ebd51dfcb6f368e1e3a2361`.

The driver verifies these existing bytes and the acceptance links before importing the engine or starting the diagnostic. The input has 77 vertices, exact outdegree seven and actual girth seven. Its trace vector for lengths two through eleven is `[0,0,0,0,0,17227,1598976,41646915,558470380,4869470496]`. State zero of this continuation copies that exact adjacency and records `accepted_from_iteration: null`; subsequent state and iteration indices count only this continuation. The cumulative number of accepted moves is 128 plus the continuation's `accepted_moves`.

## Unchanged mechanism and scope

The objective, row-domain theorem, first-return recurrence and strict transition rule are exactly those of the [original protocol](direction_return_descent.md) and [row-return proof](direction_return_row.md). Keep `N=77`, `R=7` and `K=11`. Each complete iteration computes the exact lexicographic optimum over every seven-element outgoing-row subset for all 77 roots. It selects the smallest trace delta, then root label, then sorted new row, and accepts only a strictly negative lexicographic delta. Direct sparse integer matrix powers independently verify each proposed accepted delta; complete adjacency checks and BFS verify each committed state.

There is no equal-cost move, randomization, alternate graph, restart, new constraint, degree change or new row rule. The inherited zero traces through length six remain zero under strict lexicographic descent. Later coordinates may increase when an earlier positive coordinate decreases.

The original semantic controls, covering 162 complete four-vertex graphs and 1,944 row replacements plus a fixed directed twelve-cycle, already passed independent acceptance. The driver binds that result and acceptance without rerunning those controls. Its `controls` record is exactly an `ACCEPTED_PREDECESSOR` reference, with no current-run control duration or additional semantic-control count. There are zero solver calls.

## Stop and persistence

The first applicable engine outcome stops this single continuation:

* `CH77_CANDIDATE`: a committed state has zero traces through length eleven and verified actual girth at least twelve. Root's independent acceptance remains required before a counterexample claim.
* `ROW_LOCAL_MINIMUM`: a complete 77-row scan has all exact minimum deltas zero. This excludes strict improvement by any single outgoing-row replacement at that graph. Zero-cost row moves, coordinated replacements and global optimality remain unresolved.
* `MOVE_LIMIT`: 1,024 additional strict improvements are committed without a candidate. No subsequent scan is started.
* `UNKNOWN_LIMIT`: the sixty-second `SIGALRM` interrupts initial trace computation, a row scan or proposed-state verification. Pending work gives no local-minimum certificate.
* `ERROR`: a computation or verification fails; retain completed work without a successful research conclusion.

One standard-library process runs under pinned Python 3.13.2. Provenance checks, engine import and the exclusive output marker precede the alarm. The alarm covers the initial trace computation and all subsequent graph work. A ready message supplies the PID, monotonic start and sixty-second limit for root's external supervision.

The inherited engine replaces its committed journal snapshot atomically, retaining only complete iterations and accepted graphs. Pending metadata stores the next iteration number, phase and completed-row count; it stores no incomplete proposal values or unverified candidate graph. Alarm expiry or an error preserves the preceding complete state. Finalization disables the alarm and serializes at most 1,025 states and 1,024 complete iterations. Its duration is emitted separately in stdout and must be retained in root's execution log. The final write atomically replaces the exclusive launch marker once; any existing output or partial file prevents another invocation.

## Artifact contract

The sole default report is `work/direction_return_finish.json`, schema `ch77-return-finish-v1`. The only optional CLI value is `--output` with a nonexistent report path. The source and protocol hashes are recorded in `frozen` before the diagnostic.

The `frozen` object includes `source_sha256`, `protocol_sha256`, `engine_sha256`, `engine_protocol_sha256`, `predecessor_result` with path/hash/state index/adjacency hash, and `predecessor_acceptance` with path/hash/original acceptor source hash. It also records `K`, `n`, `r`, `trace_lengths: [2,3,4,5,6,7,8,9,10,11]`, `max_accepted_moves: 1024`, `wall_seconds: 60`, Python/platform, `solver_calls: 0`, `restarts: 0`, and `semantic_controls_rerun: false`.

The top-level `controls` object is `{status: "ACCEPTED_PREDECESSOR", result_sha256: ..., acceptance_sha256: ...}`. The `target` schema is unchanged from the original descent: complete `states`, complete `iterations` with all 77 row proposals and the chosen move, `accepted_moves`, `complete_iteration_count`, terminal `status`, and explicit `pending`. Public trace and delta arrays use lengths two through eleven. State zero is predecessor state 128, not the original SAT graph. Timing, resource, error and persistence fields follow the original lifecycle.

Root's separate acceptor should hash-check the original generator and acceptor, bind the accepted predecessor graph, and independently check all retained state traces, complete row optima, global choices, transitions and stopping scope. It must not rerun graph generation or substitute the imported engine's mathematics for independent verification. Local minimality does not imply the mother conjecture or exclude all CH77 graphs.

## Execution after review

From the research-unit directory, root's sole invocation is:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_return_finish.py
```

Retain stdout and stderr in new files. This protocol records a selected continuation, not an executed result.
