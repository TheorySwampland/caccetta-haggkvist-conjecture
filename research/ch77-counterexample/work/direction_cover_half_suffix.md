# Accepted-prefix half-integral continuation

This protocol selects one additional invocation to attempt global rounds 54 through 63 of the [accepted half-integral diagnostic](direction_cover_half_result.md). Its first invocation stopped at the archive cap after 54 complete graph/cover pairs and 54 saved cuts. The last saved cut has not been queried. The attempted round-54 CNF has no committed binding and is not an input to this continuation.

The mathematical process is unchanged. This is a finite completion of the selected 64-round window, not a new construction mechanism or a claim that another ten failures imply exhaustion. The complete finite mother-conjecture counterexample remains the goal in [ENTRY.md](../ENTRY.md).

## Allocation and provenance

The baseline is Git commit `37ed02df1fe255fcfb99d1a0b629af9c9403cf1b`. Before the selected execution, root checks the [preceding immutable audit](../output/half-integral-check.json) at its unique introducing commit, confirms a clean baseline, and binds the selected new sources, executable tools and consumed accepted-prefix records. The previous turn was progress: actual generation, independent acceptance, source-attribution correction and a natural commit were completed.

The old run completed 54 SAT calls, 108 exact PPL LP solves, 54 graph/cover pairs and 54 cuts. Its acceptance record is [direction_cover_half_accept.json](direction_cover_half_accept.json), SHA-256 `65191e73d14440b2fbc2d182030d56c4613dd684dea0be75eb135dfa980d3c93`. Its terminal record has SHA-256 `e26c42f4c24da4a226d9af00a1d7d05d4c6144e2dfe8a3269038afd582ff05ca`. These establish the accepted mathematical prefix; their file hashes are checked rather than their old experiments repeated.

The new freeze record has schema `ch77-cover-half-suffix-freeze-v1`, the baseline above, and exactly these parameters:

```json
{
  "n": 10,
  "threshold": "10/3",
  "start_round": 54,
  "max_new_rounds": 10,
  "max_total_rounds": 64,
  "worker_wall_seconds": 60,
  "artifact_byte_cap": 33554432,
  "packing_owner_count": 4,
  "half_integral_dual": true
}
```

Its `sources` array binds nine files: the new worker, supervisor, this protocol, new independent acceptor and acceptance protocol, plus the preceding half-integral worker, acceptor and result, and the unchanged shared cleanup helper. Its three `tools` bindings cover the Sage launcher, Sage Python and CaDiCaL. Each binding has an absolute `path`, exact `bytes` and SHA-256. Root reads the new execution sources and both protocols in full and completes independent review before freezing them. No import, compilation, model construction, separate control or solver run occurs before that selection.

The `inputs` array has exactly 57 bindings: the old acceptance JSON, old terminal JSON, old manifest JSON and old round JSON records 0 through 53. Their consumed bytes must match the acceptance and terminal hash maps. Check the accepted status, counts, source identities, manifest and ordered round/cut references. Hash-map consistency does not require rereading unrelated old CNFs or solver logs. No old graph, LP pair, auxiliary truth table, control or cut semantics is reverified by executing the historical mathematics. The already accepted evidence is explicitly reused. The unbound old `round_054.cnf` is never read as mathematical state.

## Unchanged mathematical state

The [half-integral theorem and encoding](direction_cover_half.md) remain unchanged. All 90 off-diagonal arcs on ten labels are free, outgoing rows are nonempty, and digons and triangles are forbidden. No graph seed, prescribed incoming degree, graph symmetry, primal support or rational denominator is imposed. The master contains the same 210 four-owner packing conditions and 3,900 remaining rejecting half-integral patterns, with unrestricted rational LP duals afterward.

Arc variables are 1 through 90. Pair conjunctions, pair-intersection disjunctions, triple conjunctions and triple-intersection disjunctions retain their original maps through variable 1,455. The base has 9,370 clauses and 57,585 literals. A cut at global round `k` has selectors `1456+10*k` through `1465+10*k`. Append the 54 already accepted cut clause lists in their original order. The first new query, global round 54, therefore has 1,995 variables. Reconstruct it from accepted state, not from the interrupted publication.

Each new round uses the same fresh CaDiCaL invocation, full CNF serialization, exact PPL primal and dual LPs, outgoing-cover convention, actual-girth checks, positive-support transfer and compact expansion arithmetic as the preceding worker. Exact primal and dual objectives must agree. The strict full-cover gain remains `tau < 10/3`; full and transferred-support counterexample predicates retain their actual-girth tests. Any gain or counterexample predicate stops the worker with a saved candidate for independent acceptance. A rejecting dual generates the same exact overloaded-column disjunction and is appended before the next query.

No saturation, maximality clause, compressed archive, changed solver option, additional control, new cut family or denominator scan is part of this continuation. The two original literal controls and the auxiliary-definition checks are reused through the accepted-prefix binding. Independent acceptance checks the truth tables of newly learned weighted columns only.

## Resource and storage scope

The continuation has at most ten new SAT calls, twenty new LP solves, ten new graph/cover pairs and ten new cuts. Global round indices remain 54 through 63. The existing four counter names denote new local counts starting from zero; `cumulative_counts` adds the accepted offsets 54 SAT, 108 LP, 54 pairs and 54 cuts. Final cumulative maxima are 64, 128, 64 and 64 respectively. Partial stages must not increase a completed counter prematurely.

This is a second invocation with additional resources. Its numerical per-run limits are 60 supervised seconds and 33,554,432 bytes in the new archive. They do not preserve the original cumulative resource budget. The old archive stays immutable and retained separately; report both actual runtimes and retained byte totals, including the old observed overshoot. Neither a fresh archive nor inherited mathematical state erases the first run's capacity stop.

Ordinary uncompressed CNFs suffice for the selected suffix question. For any new column, its maximal bad owner subsets form an antichain on at most nine owners, so there are at most 126. To see the bound directly, order the owners uniformly at random: a fixed size-j subset is a prefix with probability `1/binomial(m,j)`, and at most one antichain member can be a prefix. Thus the sum of these probabilities is at most one and the number of members is at most `binomial(m,floor(m/2)) <= 126` for `m <= 9`, including the empty-owner case. Each guarded clause has at most nine arc literals plus one selector, at most 35 serialized bytes with current variable widths. Ten columns and the 52-byte selector disjunction give at most 44,152 CNF bytes per new cut. Header decimal widths remain fixed through global round 63. Starting from the last accepted 739,302-byte queried formula, the ten new formulas have total size at most

\[
10\cdot739302+55\cdot44152=9\,821\,380\text{ bytes}.
\]

The factor 55 is the sum of one through ten: round 54 first incorporates the unqueried cut 53. This bound concerns CNFs, not arbitrary native logs or every other artifact. The original numerical byte cap remains enforced for the new archive, and completion of all ten rounds is not promised. Compression is not implemented or tested for this question.

The supervisor starts its clock before source and accepted-input validation. Validation, helper loading, Sage startup, new SAT/LP work and worker serialization consume that allowance. It monitors all files, including temporaries, in `direction_cover_half_suffix_artifact/`. Atomic rename can make a sampled path disappear; that race is handled without treating a renamed file as a completed mathematical record. Observation overshoot is reported. Cleanup can exceed the work deadline; after termination only file hashing and terminal serialization continue.

An existing new archive prevents another launch. One worker process group is supervised. On a deadline, byte cap, external stop or error, stop and reap the group with the unchanged cleanup helper, escalating to KILL only if needed. Root polls the same confirmed live execution handle until terminal; an observation timeout does not permit a restart. No further suffix, changed limit or local graph repair follows automatically from this allocation.

## Publication and independent acceptance

Keep the preceding atomic mathematical stages for CNF writing/binding, solver start/return/complete, graph publication, separate primal and dual solves, complete pair and cut. New round files retain their global indices. Progress and result records expose both local and cumulative counters; a manifest records the inherited prefix and reused control evidence. The worker's normal `ROUND_LIMIT` means that the original total of 64 pairs has been reached, not that 64 new rounds ran.

An incomplete CNF without a committed round binding, an interrupted solver, a partial LP pair or a saved but unqueried cut remains explicitly incomplete at its corresponding stage. Empty `.tmp`/`.part` lists do not prove mathematical completion. The supervisor owns termination and the terminal inventory; a missing worker result is not replaced by an invented worker status. Solver-reported UNSAT has no proof certificate in this process and remains unverified, not a certified exclusion.

The [independent acceptor](direction_cover_half_suffix_accept.md) uses standard-library exact arithmetic and makes no solver or optimizer call. It checks the consumed prefix bindings and accepted provenance, reconstructs the new complete formulas from the accepted base and cuts, validates all new native SAT models, full graphs, exact primal/dual pairs, newly generated cuts and their local truth tables, and independently checks actual full/support girths and compact expansion parameters. It does not import the worker or replay the historical acceptance suite.

The acceptor has its own 120-second alarm, including exclusive output serialization. A before-serialization duration is labeled as such. Run it once after the supervisor is terminal. Preserve all sources and generated artifacts after execution; any operational failure or later correction requires a separate recorded decision and new owned files. Result interpretation distinguishes the new suffix from the accepted cumulative trajectory, actual topology/cover gains from representation changes, and any remaining construction-source gap from an independently rediscovered existing family.

## Invocation

After full review and freeze, run once from the research-unit directory:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_cover_half_suffix_run.py --freeze /private/tmp/ch77-cover-half-suffix-freeze.json
```

Then run the independent acceptor once under uv Python 3.13.2. Root owns the final result note, README/direction/report/log updates, new immutable audit and unit-only commit after accounting for concurrent work.
