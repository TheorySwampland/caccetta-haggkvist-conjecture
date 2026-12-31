# Incremental complete-adjacency generation

Status: frozen proposal and protocol, 2026-09-12. This note authorizes one finite diagnostic after implementation review; it records no build, solver outcome, discovered graph or exclusion. The mother-conjecture counterexample remains the goal.

## Construction question

Can one incremental solver generate a complete CH77 graph while all outgoing rows change jointly, using explicit digon and triangle exclusions followed by stronger constraints on witnessed short-cycle vertex sets?

The target is a loopless simple digraph on 77 labeled vertices, with exactly seven distinct outgoing neighbors at every vertex and no directed cycle of length at most eleven. All 5,852 ordered-pair adjacency variables are free. There is no graph seed, warm start, supplied child, fixed arc, fixed row, cycle anchor, prescribed incidence, equal-indegree condition, support condition or symmetry restriction. A complete passing graph would have 539 arcs and directly satisfy the CH77 counterexample predicate.

The input consists only of these parameters and the deterministic encoding and separation rules below. Its adjacency is not obtained by inverse expansion or modification of a known child.

## Measured reason for the change

The [new fractional seed experiment](https://github.com/TheorySwampland/caccetta-haggkvist-conjecture/blob/main/research/ch77-counterexample/work/new_fractional.md) completed only two of 64 coordinated repairs; 62 stopped at the repair limit, and independent replay counted 739 removal events creating empty rows. Here every returned relaxation graph already has all 539 arcs and exact outdegree seven. Simultaneous row feasibility is handled by the solver, with no intermediate empty-row repair accepted as a graph.

The [earlier direct cycle-cut pilot](https://github.com/TheorySwampland/caccetta-haggkvist-conjecture/blob/main/research/ch77-counterexample/work/sat-note.md) added 937 individual cycle cuts over 30 rounds but still returned triangles; its repeated processes lost learned clauses. This model includes every triangle inequality before its first solve. Each later order block excludes all cyclic orientations on its vertex set, and one solver retains its learned clauses through every target round.

This is a strengthened direct-adjacency search, using the induced-subgraph order idea already proved in [joint graph and continuous-cover optimization](https://github.com/TheorySwampland/caccetta-haggkvist-conjecture/blob/main/research/ch77-counterexample/work/direction_separation.md). That completed ten-state girth-four pilot used explicit triangles and did not exercise larger dynamic order blocks. Its continuous graph/cover relaxation gap is absent here. These differences justify the finite diagnostic; they do not imply efficient convergence or a new mathematical construction theorem.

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

Retain every complete SAT-returned graph, including those with forbidden cycles. Record its actual girth, all shortest-per-root cycle witnesses, exact degree sequences, adjacency hash, changed-row count relative to the preceding graph, active original-clause prefix, solver timing and separation timing. These relaxation graphs are not accepted CH77 objects.

## Resource and control

The environment is pinned to Python 3.13.2 and `python-sat==1.9.dev15`, supplied ephemerally through `uv`. The selected backend is Glucose 4.2.1, exposed by PySAT as `glucose42`. Its inspected local source implements `solve_limited(expect_interrupt=True)`, `interrupt()`, and incremental mode. No unsupported CaDiCaL interrupt API is used.

There are two fixed controls, each with its own worker and a five-second hard limit from readiness. The controls are implementation fixtures and do not constitute graph discovery.

* At \(n=11,r=1\), fix every adjacency bit to the directed eleven-cycle and add the single full eleven-vertex order block. Expected raw result: UNSAT. Independently, its cycle edges demand a strict cyclic chain in a total order, a direct contradiction. No general UNSAT proof claim is inferred from the solver alone.
* At \(n=12,r=1\), fix every adjacency bit to the directed twelve-cycle and add all twelve eleven-vertex blocks. Expected raw result: SAT, with a complete model satisfying the original CNF. Every proper induced subgraph of this cycle is acyclic.

Only after both controls meet their expected conditions may the one target worker start. The parent permits at most twenty seconds of startup for each worker to load its frozen initial CNF and bootstrap the solver. It then receives a ready message carrying a monotonic timestamp and sends a `go` handshake. Time from that ready timestamp includes solving, graph checking, separation, adding blocks and incremental persistence.

The target receives one solver object, at most 32 complete relaxation graphs, at most eight new blocks per graph and at most 256 dynamic blocks. Its internal timer requests solver interruption after 117 seconds, reserving three seconds for persistence inside the parent's strict 120-second hard deadline. A worker still alive at the hard deadline is killed and reaped; the parent allows up to three additional seconds only for reaping. Each control analogously requests interruption after two seconds and has a five-second hard deadline. The parent records raw timestamps, return codes and measured resource use.

The target stops on a fully checked girth-at-least-twelve graph, a solver false or unknown return, the internal deadline, the complete-graph limit, the block limit or an implementation error. Reaching 32 graphs is `INCOMPLETE`, never UNSAT. A false return is `SOLVER_REPORTED_UNSAT` without an independently checked general proof. A passing graph is `SAT_CANDIDATE` pending root's independent acceptance. A failed control prevents target launch. There is no retry, resumed solve or enlarged run.

After the worker exits, the parent performs finite artifact finalization only: it reconstructs and compresses at most the initial formula plus 256 blocks, with at most 32 saved target models. This adds no solver work. Its elapsed time is recorded separately from the target deadline.

## Artifact contract

The requested output directory must not exist. Preparation creates it once, freezes byte-identical source and protocol copies, and hashes the complete initial models and runtime source before the first control solve. `--prepare-only` consumes its own output directory and cannot later be resumed; a target invocation also refuses every existing directory.

The default directory is `work/direction_incremental_order_artifact/`. Its `frozen.json` records the source, protocol, dependency and runtime-source hashes, exact limits, and initial formula hashes. `manifest.json` records the control and target lifecycle. Each instance directory contains:

* `encoding.json`: complete arc-index matrix, threshold-variable records, one-based inclusive clause-category and row ranges, optional fixed control adjacency, and every initial control order block.
* `initial.cnf.gz` and `final.cnf.gz`: exact original DIMACS, with no learned clauses. `final.json` binds raw and compressed hashes and identifies the committed prefix.
* `checkpoint.json` and `events.jsonl`: atomic state checkpoints and flushed raw solve-start, solve-return, block and completion records.
* `model-0001.json.gz` and subsequent model files: every persisted raw assignment, decoded graph, active variable and clause counts, active block count, raw solver status, solver statistics and timings. The raw model is saved before decoding or validation; `decode_status` and `separation_status` distinguish pending and completed processing if an error or hard kill intervenes.
* `block-0001.json` and subsequent block files: sorted vertex set, actual origin cycle, parent round, greedy padding trace and incidence scores, ranking and coverage metadata, all pair-order indices, variable and clause ranges, and exact appended original clauses. The corresponding model's `block_selection` retains every ranked proposal, including proposals outside the selected batch.
* `wrapper.json`, `stdout.log` and `stderr.log`: parent timing, raw process status, resource measurements and logs.

A block is written before insertion but is committed only after all its clauses have been appended and its checkpoint is saved. If a hard kill intervenes, a pending block might have been partly loaded. It is explicitly listed as uncommitted and excluded from the final completely committed original prefix; no subsequent model is asserted for it. Every saved model identifies its exact active prefix. Fully written model files are enumerated during finalization even if the worker was killed before adding their names to its checkpoint. Partial files are disclosed.

Root's separate standard-library acceptor is responsible for reconstructing model semantics and checking every saved assignment against its exact CNF prefix, the controls, every added order block and witness, independent graph acceptance, and the difference between a search cutoff and a proof. Exhaustive oriented four-vertex order tests require no additional SAT calls. The generator's final predicate is evidence to check, not a substitute for that acceptance.

## Execution after review

From the research-unit directory, the single full invocation is:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 --with python-sat==1.9.dev15 python work/direction_incremental_order.py --run
```

A separate preparation-only invocation requires its own nonexistent destination:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 --with python-sat==1.9.dev15 python work/direction_incremental_order.py --prepare-only --output-directory <new-directory>
```

The finite outcome will measure whether simultaneous exact row feasibility and retained induced-order constraints overcome the two recorded failure mechanisms. Accumulating blocks may still become as expensive as a global reachability encoding. A timeout, a subtarget graph or an unchanged known benchmark supplies no exclusion of CH77 and no automatic reason to extend this batch.
