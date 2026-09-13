# Checked fixed formula and small-order cover bound

The [fixed proof allocation](direction_sms_proof.md) succeeds. Ordinary CaDiCaL produces a refutation of the exact reconstructed formula, a separate DRAT-trim process verifies it, and the [independent saved-evidence acceptance](direction_sms_proof_accept.json) passes. This establishes a finite covering theorem:

\[
\boxed{\quad n\le10,\quad D\text{ nonempty, loopless and sinkless},\quad g(D)\ge5
\quad\Longrightarrow\quad \tau^+(D)\ge\frac92.\quad}
\]

Equality is attained at orders nine and ten. In particular, the full-cover-at-most-four counterexample gate is excluded throughout these orders. The mother Caccetta–Häggkvist counterexample objective remains active: this does not exclude arbitrary order, other girth/cover thresholds or all possible weighted cores. No new extremal graph or literature-priority claim is made.

## Accepted proof

The [freeze](direction_sms_proof_freeze.json) binds five reviewed sources, two native tools and two inputs at baseline `7b380d45044e784dd3e39e4aae1eb87aafd2640f`. Its SHA-256 is `0b957a7572b0bc08d5fae7c73d2c83d226a0d9c24aaa843d4f35613647b4e0fa`. One input is the immutable accepted packing receipt; the other is the embedded [installed-tool provenance](direction_sms_proof_tools.json). All nested bindings and the 129-file old archive are hash-checked. No historical graph, LP, native control or full acceptance suite is replayed.

The [retained CNF](direction_sms_proof_artifact/input.cnf) concatenates the accepted base, all 23 accepted rational-cut deltas and exactly the 706 final-query symmetry clauses. It has 725 variables, 6,821 clauses and 156,750 bytes, with SHA-256 `0c4c126d627f047502f05d6a75efa273d7a96bfd1e631b66faee979644110eb2`. The supplied 6,115-clause prefix reproduces its historical SHA-256 `0dbf6223042292c85ce1fd0b405567ed3163c27769e8648ebf0a603fee926105`. The new acceptor reconstructs every byte and directly checks each appended witness independently of the driver's helper import.

The sole ordinary CaDiCaL generation returns code twenty with the exact standalone line `s UNSATISFIABLE`. It writes a [binary DRAT proof](direction_sms_proof_artifact/proof.drat) of 2,896,388 bytes, SHA-256 `13fded65e88dcef997dd4978b286928541adf9e01ff100385d501598474073f8`. Only then does the separate DRAT-trim process run. It returns code zero and the exact standalone line `s VERIFIED` in its [raw log](direction_sms_proof_artifact/checking.stdout). The CNF remains unchanged through both phases. The generated proof has the same hash at generation completion and before and after checking.

The checker reports 3,276 of 6,821 input clauses and 33,163 of 56,092 proof lemmas in its verification core, using 1,719,147 resolution steps and zero RAT lemmas in that core. These are checker statistics; no separate minimized core or alternative formula is extracted. The original complete CNF and complete raw proof are retained.

The driver terminates with `VERIFIED_FIXED_CNF`. Both native processes return normally, their leaders are reaped and their process groups are absent. No interruption, restart, timeout or storage-cap observation occurs. Raw stdout and stderr retain their exact bytes, including native whitespace; both stderr files are empty.

## Resource and acceptance

| Stage | Observed wall time | Selected allowance |
| --- | ---: | ---: |
| Preparation | 0.13692187500419095 seconds | 30 seconds |
| Proof generation, including binding validation and cleanup | 0.8248380000004545 seconds | 60 seconds |
| Independent checking, including binding validation and cleanup | 0.6500619580037892 seconds | 120 seconds |
| Whole driver through posttermination inventory | 1.6205140000092797 seconds | Separate stages above |
| Saved-evidence acceptance before serialization | 0.06793025002116337 seconds | 120 seconds including serialization |

There is exactly one generation call, one proof-checker call and one separate acceptance invocation. The acceptor itself invokes no solver or checker. Its status is `CHECKED_SAVED_EVIDENCE`, with both `verified_fixed_cnf` and the original ten-vertex gate exclusion true. Receipt SHA-256 is `2daa31e77a92f78cbc4a6079ac6205639e18168da8c7781615f23433d0c6cf58`; the [driver terminal](direction_sms_proof_artifact/terminal.json) has SHA-256 `ca2a54f6356a16e9e6a2c96b7f486dd1a2e6a36fd4df93b88b06b55fe3f0c5f8`.

The new archive contains 13 files and 3,209,314 bytes including its terminal record. Generation and checking observe maxima of 3,192,697 and 3,197,114 bytes respectively under the cumulative 32 MiB allowance. Phase and terminal bookkeeping add bytes after the corresponding live observations; the final actual size is reported separately. No historical archive or audit is modified.

## Mathematical consequence

The certificate proves UNSAT for the fixed augmented CNF. The graph theorem additionally uses the complete preservation argument in [the protocol](direction_sms_proof.md#logical-consequence), whose hypotheses are checked against the accepted old data. A target graph satisfies all necessary packing constraints and extends to the conjunction/intersection variables. For every rational cut, falsity would make its fixed vector dual feasible and contradict weak duality. These facts hold in every labeling. A strip-minimal labeling satisfies all 706 independently validated symmetry clauses simultaneously and extends to the cut selectors. Such a graph would therefore give a satisfying assignment of the now-refuted CNF.

The original gate was \(\tau^+\le4\). The actual archived dual masses are `9/2` six times and `24/5` seventeen times, so the same argument excludes the stronger strict condition \(\tau^+<9/2\). Packing remains necessary below five. This gives the lower bound \(\tau^+\ge9/2\) at order ten without changing any formula, cut, old receipt or frozen target.

For smaller nonempty sinkless graphs, add indegree-zero vertices whose outgoing rows duplicate an existing nonempty row until the order is ten. No new directed cycle appears. Extending a primal by zero coordinates is feasible, and restricting any padded primal to the old coordinates is feasible on the old graph; hence exact cover is preserved. The lower bound therefore holds at every order at most ten. This is a lower-bound statement at smaller orders, not a claim that every such order attains equality.

The nine-vertex `C9(1,2)` has girth five and matching uniform-half primal/dual certificates of mass `9/2`. The accepted literal ten-vertex control is its indegree-zero duplicate-row padding, with the same girth and cover. These establish equality at orders nine and ten. The sharper bound and padding inference were independently reviewed in addition to the code-level original-gate acceptance; the result distinguishes these two layers of evidence.

## Direction and independent source

This closes the specific proof gap identified by the previous global diagnostic. Its old `solver_UNSAT_UNVERIFIED` record remains an accurate immutable description of that earlier execution. The present proof and audit supply the additional evidence. The bound requires any new girth-at-least-five, cover-at-most-four search core to have at least eleven vertices. It does not justify returning to local repairs of the two familiar support families, or treating their appearance as an imposed restriction on global generation.

Independent allocation review prefers order thirteen for the next global diagnostic, retaining girth at least five, the inclusive cover-at-most-four target and all 156 off-diagonal arcs as variables. This choice has an attainable calibration below the new small-order bound: the literal graph `C13(1,2,3)` has girth five and exact cover `13/3`, certified by uniform-third primal and dual weights. Four steps have total at most twelve and cannot return modulo thirteen; five steps `3,3,3,3,1` do return. This graph would be a control only, with no planted arcs or degree restrictions. Orders eleven and twelve remain open.

A returned cover below `9/2` would certify growth in actual cyclic structure. Given any such feasible cover, its positive-coordinate induced graph is sinkless. Every sink strongly connected component retains all positive outgoing mass from its rows, so restricting the cover to that component is feasible there with mass below `9/2`. Its girth remains at least five, and the theorem forces each such component to have at least eleven vertices. Adding acyclic padding to an old nine-vertex support cannot meet this criterion. Reaching it would establish method progress, not a new extremal benchmark. No next-order worker, control or trajectory is executed in this proof batch.

The independent [positive redistribution source](direction_redistribution_source.md) develops a complete construction before consulting the old catalogue. States are weak compositions of a resource total among \(d\) coordinates. Every legal move selects one donor and independently gives a positive amount to every other coordinate. Its exact outdegree is a sum of binomial coefficients, its indegree is an elementary symmetric polynomial, and its actual girth is \(d\).

Although the state set agrees with an earlier resource-transfer source, every coordinate now changes; the earlier move changed exactly two coordinates and had a fixed cyclic recipient. The old pure-state disjoint-neighborhood dual no longer applies because all pure states share every fully positive composition as an outneighbor. Its order-based return representation is nevertheless an existing mechanism, with opposite tie-break orders giving an exact majority realization.

A separate analytic certificate closes this entire full source. For \(d=4\), positive row weights proportional to \(\prod_i(x_i+1)\) give an explicit feasible dual of mass `1024/315`, strictly above three. A complete symmetric-polynomial maximum argument and an integer-lattice comparison prove every column inequality uniformly in the resource total. The oriented-graph bound handles \(d=3\), and a constant dual with the symmetric-mean bound handles every \(d\ge5\). Thus the full cover always exceeds \(d-1\), excluding every full graph and every positive expansion retaining all states and edge bundles. Arbitrary state restrictions or arc deletion remain outside the proof.

The source note and its central algebra pass independent full review; root reads the complete derivation and the actual prior construction definitions. No source graph, model, optimizer, parameter scan or numerical verification runs. This is a different complete input with a proved obstruction, not a new competitive counterexample mechanism or a claim that all majority digraphs are excluded.
