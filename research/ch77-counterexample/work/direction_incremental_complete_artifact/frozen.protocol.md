# Complete coverage of reported cycle witnesses

Status: frozen proposal for exactly one coverage correction, 2026-09-12. This note records no corrected build, solver outcome, discovered graph or exclusion. The original [incremental order protocol](https://github.com/TheorySwampland/caccetta-haggkvist-conjecture/blob/main/research/ch77-counterexample/work/direction_incremental_order.md), source and artifacts remain unchanged. The mother-conjecture counterexample remains the goal.

## Construction question

Can the same incremental complete-adjacency generator make progress after every reported short-cycle witness is eliminated at each completed correction batch?

The target is a loopless simple digraph on 77 labeled vertices, with exactly seven distinct outgoing neighbors at every vertex and no directed cycle of length at most eleven. All 5,852 ordered-pair adjacency variables are free. There is no graph seed, warm start, supplied child, fixed arc, fixed row, cycle anchor, prescribed incidence, equal-indegree condition, support condition or symmetry restriction. A complete passing graph would have 539 arcs and directly satisfy the CH77 counterexample predicate.

The input consists only of these parameters and the deterministic encoding and separation rules below. Its adjacency is not obtained by inverse expansion or modification of a known child. The initial formula, solver, order-block selector, 32-graph limit, eight-order-block batch limit and 120-second hard deadline are unchanged from the original diagnostic. The sole search change appends a direct cycle clause for every reported short witness whose vertex set is not contained in any one selected order block.

## Measured reason for the change

The original complete-adjacency diagnostic returned 32 complete exact-degree-seven graphs, each of girth four, and stopped at its graph limit. It installed 248 order blocks, with no target restart, deadline interruption or partial artifact. The complete original [manifest](https://github.com/TheorySwampland/caccetta-haggkvist-conjecture/blob/main/research/ch77-counterexample/work/direction_incremental_order_artifact/manifest.json) preserves the run.

Across its 31 transitions, the preceding graphs supplied 1,842 recorded cycle occurrences, of which 1,831 were four-cycles. The selected order blocks covered only 458 of those occurrences, including 454 four-cycles. Direct edge checks in the next graphs found that 1,098 old cycle occurrences survived, including 1,092 four-cycles. These are occurrences in the recorded sequence, not counts of distinct cycles over the entire search space. Root and the generator contributor obtained the same numbers by separate read-only extraction.

The subsequent [frozen diagnosis](https://github.com/TheorySwampland/caccetta-haggkvist-conjecture/blob/main/research/ch77-counterexample/work/direction_incremental_order_diagnosis.json) binds every original model and independently records these counts. Its status is `VERIFIED_DIAGNOSIS`, with no new graph generation or solver call. Its SHA-256 is `6858e77f92fa04654dc40b515d320cd277e3599739d3c6963bb35a5dc6973127`; the corrected generator checks and records this exact hash before any control solve. Original independent acceptance also passed all 32 assignments and 248 blocks before the corrected execution.

Thus the observed plateau includes persistence of unconstrained old witnesses. The correction addresses that measured coverage failure while preserving the stronger order blocks and every finite resource limit. It does not add a global four-cycle encoding or a broader parameter search. New four-cycles can still appear; complete coverage of previously reported witnesses is the precise property being tested.

Direct cycle clauses were already used by the [earlier cycle-cut pilot](https://github.com/TheorySwampland/caccetta-haggkvist-conjecture/blob/main/research/ch77-counterexample/work/sat-note.md). This correction combines them with all initial triangle exclusions, one retained incremental solver, complete exact-degree rows and the unchanged induced-order blocks. The claim is a focused repair of this generator's observed omission, not a new graph-theoretic construction theorem.

## Exact initial model

For every distinct ordered pair choose a binary variable \(E_{uv}\), indexed by increasing tail and then increasing head. The diagonal has no variable and is identically zero. Require

\[
\sum_{v\ne u}E_{uv}=7
\]

for each target row. Add all 2,926 digon clauses and both oriented triangle clauses for each unordered triple, giving 146,300 triangle clauses.

Exact cardinality uses fully defined threshold variables rather than an opaque library counter. For a row with ascending head literals \(a_1,\ldots,a_m\), allocate \(s_{i,j}\) for \(1\le i\le m\) and \(1\le j\le\min(i,r+1)\). Its meaning is that at least \(j\) of the first \(i\) row literals are true. With boundary values \(s_{i,0}=1\) and \(s_{i,j}=0\) when \(j>i\), encode

\[
s_{i,j}\longleftrightarrow s_{i-1,j}\lor(a_i\land s_{i-1,j-1}).
\]

Writing \(s=s_{i,j}\), \(p=s_{i-1,j}\), \(q=s_{i-1,j-1}\), the four clauses are \((\neg p\lor s)\), \((\neg a_i\lor\neg q\lor s)\), \((\neg s\lor p\lor a_i)\), and \((\neg s\lor p\lor q)\). True or tautological clauses are omitted; false constants and repeated literals are removed. The units \(s_{m,r}\) and \(\neg s_{m,r+1}\) force exact degree. All threshold indices and clause ranges are persisted. This recurrence supplies a deterministic satisfying extension for every exact-degree row and rejects every other row.

## Order block

For an eleven-vertex set \(S\), give each unordered pair \(u<v\) a fresh variable \(O_{uv}\), meaning that \(u\) precedes \(v\) in this block's order. For every \(u<v<w\), add

\[
(\neg O_{uv}\lor\neg O_{vw}\lor O_{uw}),\qquad
(O_{uv}\lor O_{vw}\lor\neg O_{uw}).
\]

These forbid the two directed triangles in the pair-order tournament. A tournament without a directed triangle is transitive: if a shortest directed cycle had length greater than three, its chord would produce a shorter one. Thus these clauses specify a total order. Add \(E_{uv}\Rightarrow O_{uv}\) and \(E_{vu}\Rightarrow\neg O_{uv}\) for each pair in \(S\).

The block has exactly 55 new variables, 330 transitivity clauses and 110 adjacency implications. It has an extension precisely when the graph induced on \(S\) is acyclic. Each block has its own independent order. Sharing one order across blocks would wrongly exclude allowed long cycles.

Every digraph of girth at least twelve satisfies every such block, because an induced graph on eleven vertices cannot contain an allowed cycle. Conversely, if a relaxation contains a witnessed cycle of length at most eleven, any eleven-vertex set containing that cycle fails its acyclicity block. Adding the block therefore removes that complete relaxation without excluding a CH77 target. This is an exact finite separation principle, not a claim about its required number of rounds.

## Frozen separation rule

After each SAT return, persist its raw assignment before decoding, then persist its decoded complete graph before full-clause checking and cycle separation. A decoding failure therefore retains the raw solver response. Check every original active clause and exact graph degree. Directed BFS finds one shortest cycle through each root, using ascending adjacency order. Rotate each cycle so that its smallest label comes first, deduplicate identical directed cycles, and sort by length and then lexicographically. A separate Boolean matrix-power implementation computes actual girth and must agree with BFS.

For each recorded cycle of length four through eleven in that order, start with its vertex set. Repeatedly add an outside vertex maximizing the number of current arcs between it and the current set, counting both directions; break ties by the smallest label. Stop at eleven vertices. Deduplicate the resulting sorted vertex sets, retaining the first origin cycle and its padding trace while recording every origin-cycle index. An actual cycle inside an already active block is an implementation error.

For every distinct proposed set, count all recorded cycle witnesses whose vertex sets it contains and all current arcs induced on it. Rank the proposals by witnessed-cycle coverage descending, induced arc count descending, and vertex tuple ascending. Select the first eight, or every proposal if fewer than eight exist. This is one fixed selector, with no scan over alternative rules. Persist the complete ranked proposal list, selected sets, padding steps and incidence scores, and covered cycle indices. Append the selected blocks' original clauses to the same solver and preserve all learned clauses. No phase preference, graph input, restart, alternative objective or automatic retry is supplied.

The selector is byte-for-byte unchanged in source. Before appending its selected batch, identify every recorded short cycle \(C=(v_0,\ldots,v_{\ell-1})\) for which no selected eleven-set contains all its vertices. For each such residual cycle append

\[
\bigvee_{i=0}^{\ell-1}\neg E_{v_i v_{i+1}},\qquad v_\ell=v_0.
\]

Each clause says that at least one witnessed arc must disappear. It is necessary for every CH77 graph because \(\ell\le11\). A witness contained in one selected order block is already excluded by that block. Merely being contained in the union of different selected vertex sets does not constitute coverage.

Put all residual cycle clauses immediately after the first selected block's 440 order clauses. The other selected blocks carry no residual clauses. This adds no variables, order blocks or candidate rounds, and at most 77 clauses per batch because BFS recorded at most one cycle per root before deduplication. A graph-limit run has at most 31 completed batches, hence at most 2,387 residual clauses. The entire 32nd graph is still checked, but no unused batch is generated after the graph limit.

After all selected blocks of a batch are installed, every recorded short witness is excluded. A subsequent SAT graph therefore cannot preserve all arcs of any such witness. This does not exclude short cycles that were not reported, nor prevent creation of new ones. If a deadline interrupts a batch, only fully committed blocks and their residual clauses are retained, and complete coverage is not asserted for the interrupted batch.

Retain every complete SAT-returned graph, including those with forbidden cycles. Record its actual girth, all shortest-per-root cycle witnesses, exact degree sequences, adjacency hash, changed-row count relative to the preceding graph, active original-clause prefix, solver timing and separation timing. These relaxation graphs are not accepted CH77 objects.

## Resource and control

The environment is pinned to Python 3.13.2 and `python-sat==1.9.dev15`, supplied ephemerally through `uv`. The selected backend is Glucose 4.2.1, exposed by PySAT as `glucose42`. Its inspected local source implements `solve_limited(expect_interrupt=True)`, `interrupt()`, and incremental mode. No unsupported CaDiCaL interrupt API is used.

There are two fixed controls, each with its own worker and a five-second hard limit from readiness. The controls are implementation fixtures and do not constitute graph discovery. This invocation repeats those two controls before its sole corrected target process; together with the original diagnostic, there are four fixed-control calls and two separately frozen target diagnostics. No other call is selected.

* At \(n=11,r=1\), fix every adjacency bit to the directed eleven-cycle and add the single full eleven-vertex order block. Expected raw result: UNSAT. Independently, its cycle edges demand a strict cyclic chain in a total order, a direct contradiction. No general UNSAT proof claim is inferred from the solver alone.
* At \(n=12,r=1\), fix every adjacency bit to the directed twelve-cycle and add all twelve eleven-vertex blocks. Expected raw result: SAT, with a complete model satisfying the original CNF. Every proper induced subgraph of this cycle is acyclic.

Only after both controls meet their expected conditions may the one target worker start. The parent permits at most twenty seconds of startup for each worker to load its frozen initial CNF and bootstrap the solver. It then receives a ready message carrying a monotonic timestamp and sends a `go` handshake. Time from that ready timestamp includes solving, graph checking, separation, adding blocks and incremental persistence.

The target receives one solver object, at most 32 complete relaxation graphs, at most eight new order blocks per graph and at most 256 dynamic order blocks. The first block of each batch additionally carries that batch's residual clauses. Its internal timer requests solver interruption after 117 seconds, reserving three seconds for persistence inside the parent's strict 120-second hard deadline. A worker still alive at the hard deadline is killed and reaped; the parent allows up to three additional seconds only for reaping. Each control analogously requests interruption after two seconds and has a five-second hard deadline. The parent records raw timestamps, return codes and measured resource use.

The target stops on a fully checked girth-at-least-twelve graph, a solver false or unknown return, the internal deadline, the complete-graph limit, the block limit or an implementation error. Reaching 32 graphs is `INCOMPLETE`, never UNSAT. A false return is `SOLVER_REPORTED_UNSAT` without an independently checked general proof. A passing graph is `SAT_CANDIDATE` pending root's independent acceptance. A failed control prevents target launch. There is no retry, resumed solve or enlarged run.

After the worker exits, the parent performs finite artifact finalization only: it reconstructs and compresses at most the initial formula plus 256 order blocks and 2,387 residual clauses, with at most 32 saved target models. This adds no solver work. Its elapsed time is recorded separately from the target deadline.

## Artifact contract

The requested output directory must not exist. Preparation creates it once, freezes byte-identical source and protocol copies, and hashes the complete initial models and runtime source before the first control solve. `--prepare-only` consumes its own output directory and cannot later be resumed; a target invocation also refuses every existing directory.

The default directory is `work/direction_incremental_complete_artifact/`, with schema `ch77-incremental-complete-v1`. Its `frozen.json` records the source, protocol, dependency and runtime-source hashes, exact limits, the predecessor source hash, the unchanged-selector declaration and initial formula hashes. `manifest.json` records the control and target lifecycle and global residual supplement count. Each instance directory contains:

* `encoding.json`: complete arc-index matrix, threshold-variable records, one-based inclusive clause-category and row ranges, optional fixed control adjacency, and every initial control order block.
* `initial.cnf.gz` and `final.cnf.gz`: exact original DIMACS, with no learned clauses. `final.json` binds raw and compressed hashes and identifies the committed prefix.
* `checkpoint.json` and `events.jsonl`: atomic state checkpoints and flushed raw solve-start, solve-return, block and completion records.
* `model-0001.json.gz` and subsequent model files: every persisted raw assignment, decoded graph, active variable and clause counts, active order-block and residual-clause counts, raw solver status, solver statistics and timings. The raw model is saved before decoding or validation; `decode_status` and `separation_status` distinguish pending and completed processing if an error or hard kill intervenes. When a batch is planned, `residual_supplement` records all residual cycle indices, cycles, direct clauses and their count.
* `block-0001.json` and subsequent block files: sorted vertex set, actual origin cycle, parent round, greedy padding trace and incidence scores, ranking and coverage metadata, all pair-order indices, variable and clause ranges, and exact appended original clauses. `order_clause_count` is always 440. The first selected block additionally records `residual_cycle_indices`, `residual_cycles`, `residual_clauses` and `residual_clause_count`; its `clauses` array appends those residual clauses after the 440 order clauses, and its inclusive `clause_range` includes both. Every other block has an empty residual supplement. The corresponding model's unchanged `block_selection` retains every ranked proposal, including proposals outside the selected batch.
* `wrapper.json`, `stdout.log` and `stderr.log`: parent timing, raw process status, resource measurements and logs.

A block is written before insertion but is committed only after all its clauses have been appended and its checkpoint is saved. If a hard kill intervenes, a pending block might have been partly loaded. It is explicitly listed as uncommitted and excluded from the final completely committed original prefix; no subsequent model is asserted for it. Every saved model identifies its exact active prefix. Fully written model files are enumerated during finalization even if the worker was killed before adding their names to its checkpoint. Partial files are disclosed.

The checkpoint's `active_residual_clause_count`, each model's field of the same name, final artifact's `residual_clause_count`, and manifest's `global_residual_supplement_count` count actual committed direct cycle clauses, separately from order-block counts. An interruption before first-block commit does not count its planned residual clauses as active.

All three initial original DIMACS files must have exactly the predecessor's raw hashes; preparation rejects any mismatch before the first control solve. The expected values are:

| Instance | Variable | Clause | Raw SHA-256 |
| --- | ---: | ---: | --- |
| Eleven-cycle control | 374 | 1,661 | `8131b1052cf4b7460144fca9a8d60a10aeff5035a70476f911dc826450e4fc26` |
| Twelve-cycle control | 1,044 | 6,794 | `e11e375be448c34d0a89e846da08051fe5c594ad38b1bb8597185d11836cd5fd` |
| CH77 target | 50,512 | 321,552 | `752ce0c2facccd1e039d378ad2b0f84027c83b04b0e6b0cb1d88d647d07e3b13` |

Root's separate standard-library acceptor is responsible for reconstructing model semantics and checking every saved assignment against its exact CNF prefix, the controls, every added order block, every residual clause and witness, complete witness elimination across completed batches, independent graph acceptance, and the difference between a search cutoff and a proof. Exhaustive oriented four-vertex order tests require no additional SAT calls. The generator's final predicate is evidence to check, not a substitute for that acceptance.

## Execution after review

From the research-unit directory, the single full invocation is:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 --with python-sat==1.9.dev15 python work/direction_incremental_complete.py --run
```

A separate preparation-only invocation requires its own nonexistent destination:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 --with python-sat==1.9.dev15 python work/direction_incremental_complete.py --prepare-only --output-directory <new-directory>
```

The finite outcome will distinguish elimination of previously reported witnesses from genuine improvement in actual girth. If every old witness disappears but girth remains four, the corrected run establishes fresh-cycle replacement as the next observed obstacle. This is the single selected correction to the completed diagnostic. A timeout, a subtarget graph or an unchanged known benchmark supplies no exclusion of CH77 and no automatic reason for another correction, parameter change or larger batch.
