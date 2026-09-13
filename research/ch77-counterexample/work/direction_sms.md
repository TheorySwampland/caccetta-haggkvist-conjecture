# Directed generation modulo symmetry

## Direction

The objective remains a complete finite counterexample to the mother Caccetta–Häggkvist conjecture. Owner's concern about concentration on local circulant variants is valid for the early repair programme. Recent common-image and irregular constructions change genuine structure, but a succession of nearby tractable families can still narrow the investigation. This allocation changes the complete adjacency generator and independently examines the [Paige multiplication source](direction_paige_source.md). Neither lane starts from a circulant adjacency or requires a closed-form return formula.

Root selects one complete four-vertex enumeration control, followed only after its independent acceptance by one bounded ten-vertex diagnostic. The generator is the pinned directed SAT modulo symmetries implementation described in the [isolated build record](direction_sms_build.md). Its minimality checks act during SAT search. Canonicalizing a completed model for caching would not by itself provide this change in generation.

All 90 off-diagonal arcs of the ten-vertex graph are variable. The hard conditions are nonempty outgoing rows and no directed cycle of length two, three or four. The exact full outgoing-cover target is

\[
\tau^+(E)=\min\{\boldsymbol1^{\mathsf T}x:x\ge0,\ Ex\ge\boldsymbol1\}\le4.
\]

There is no prescribed positive support, fixed denominator, indegree balance, minimum outdegree two, strong connectivity, maximality or graph automorphism. The target is a sufficient mother-counterexample gate; it does not assert that every possible mother counterexample occurs at this order or girth.

## Counterexample implication

If a rational feasible primal has mass at most four, multiply by a common denominator and retain only its positive coordinates. Every retained outgoing demand remains at least that denominator, since omitted weights are zero. Replace each retained vertex by its positive integer number of independent copies, and every retained base arc by all arcs between the corresponding classes. The resulting graph is finite, simple and loopless. Its order is at most four times its actual minimum outdegree, and every directed cycle projects to a closed walk in the base graph. Thus its girth is at least five and exceeds the ceiling in CH. Common integer factors may be divided out before expansion. See the earlier [weighted formulation](weighted.md) for this established reduction.

Equality at four is essential: a feasible primal of mass exactly four passes. A dual of mass exactly four does not reject. No actual positive instance of the full gate is assumed for calibration, because such an instance would itself solve the research objective.

## Base formula

For zero-based distinct vertices, assign

\[
E_{ij}\longleftrightarrow (n-1)i+j+1-\boldsymbol1_{j>i}.
\]

At order ten the initial formula has exactly 90 variables and 1,555 clauses: ten nonempty-row clauses, 45 digon clauses, 240 directed triangle clauses and 1,260 directed four-cycle clauses. A cycle is enumerated once by starting at its least vertex; the remaining vertices are an ordered tuple. Both directed orientations are retained. Each forbidden cycle contributes the disjunction of the negations of its arcs. No old packing or half-integral initialization is imported: those belonged to another threshold.

## Rational separation

Every returned full graph receives exact primal and dual linear optimizations with Sage's PPL backend. The saved rational vectors are accepted independently by checking nonnegativity, every outgoing primal inequality, every incoming dual inequality and equality of the two objective values. The independent checker does not invoke LP.

For a rejecting graph, take its feasible dual \(y\ge0\), with \(E^{\mathsf T}y\le\boldsymbol1\) and \(\sum_i y_i>4\). Write \(y_i=a_i/D\), with nonnegative integers \(a_i\), positive \(D\), and the common gcd removed. Every graph satisfying the desired gate must satisfy

\[
\bigvee_{j=0}^{9}\left[\sum_{i\ne j}a_i E_{ij}\ge D+1\right].
\tag{1}
\]

Otherwise the same dual would be feasible and weak duality would contradict the gate. This reasoning applies to every labeling of every target graph, even though the particular cut is not invariant under arbitrary permutations of an arbitrary nontarget graph. Consequently the strip-minimal labeling of every genuine target survives all learned cuts.

The cut uses the existing maximal-false-subset encoding, with a fresh selector for each destination. For a fixed destination, discard zero-coefficient owners, enumerate subsets of the remaining at most nine owners whose total coefficient is at most \(D\), and retain the inclusion-maximal ones. For each maximal false subset \(B\), add

\[
\neg z_j\ \lor\ \bigvee_{i\notin B,\ i\ne j,\ a_i>0}E_{ij}.
\]

Together with \(\bigvee_j z_j\), this is an existential encoding of (1): a true selector requires its weighted column to exceed \(D\), and any exceeding column can be selected. It need not uniquely determine selectors when a column overloads. The acceptor checks each destination on all assignments of its positive-coefficient owners, at most \(2^9\), as well as rebuilding the exact clauses. Zero-coefficient arcs do not affect the condition; coefficient magnitudes do not increase the local truth-table dimension.

The next query contains the base and every completed earlier cut. The base CNF is archived once, and each cut is archived once as a delta. The transient cumulative CNF is hashed before the native query and removed after its result is recorded. A subsequent independent reconstruction must reproduce its exact header, ordered clauses and SHA-256. Incomplete final publications remain incomplete; no missing CNF is silently reconstructed as an accepted query without its full binding record.

## Native contract and symmetry witness

The pinned [upstream repository](https://github.com/markirch/sat-modulo-symmetries) commit is `63958bd09a871e484c59270a1d0f22d482dc5770`, with adapted CaDiCaL `b023aaf059babf867a7fdfc5fb342d52ffbccb25`. Root consulted the project's [official documentation](https://sat-modulo-symmetries.readthedocs.io/en/latest/) on 2026-09-13, including direct use and the warning that a finite minimality cutoff can leave incomplete symmetry breaking. The executable contract is determined from the pinned local source; some documentation options differ from this revision. The [build receipt](direction_sms_build.json) records isolated dependencies and exact reviewed patches: directed partition bounds and empty-copy destinations, exact signed SAT-model export, and two missing standard includes. No solver execution accompanies the dependency build.

Each query is a fresh native process with `--vertices <n> --directed --dimacs <file> --cutoff 0 --sym-break-clauses <file>`. The default nonzero minimality cutoff is unsuitable for the intended generation because it can allow noncanonical final models. The control also supplies `--all-graphs`. No initial partition, colex ordering or extra propagator is selected.

The native directed comparison order differs from the variable-number order. For each \(i=0,\ldots,n-2\), it compares the outgoing pairs \((i,j)\), \(j>i\), and then the incoming pairs \((j,i)\), \(j>i\). A permutation \(\pi\) maps new positions to old vertices. The canonical representative minimizes this full bit string.

A completed symmetry log is a JSON object with `sym_clauses`, whose entries contain a list of `[sign,u,v]` literals followed by the permutation list. The old upstream Python certificate reader expects another format and is not used. The independent checker builds the ordered list \(M\) of strip arcs not fixed by \(\pi\). If a clause has length \(k+2\), require \(0\le k<|M|\). Each prefix literal at position \(s<k\) must be either \(-E(M_s)\) or \(+E(\pi M_s)\); its last two literals must be exactly \(-E(M_k),+E(\pi M_k)\).

If all clause literals were false, each earlier comparison could not increase under the permutation, and the final comparison would strictly decrease. Thus every strip-minimal graph satisfies the clause. This is an independent preservation proof for each saved witness. It is not a standalone proof that every emitted ten-vertex model is globally strip-minimal; the exhaustive four-vertex control separately tests that behavior at order four.

Native return code 10 denotes SAT, 20 denotes exhausted/UNSAT and 0 denotes UNKNOWN. Target SAT must export exactly one `SMS_MODEL [...]` line with the exact signed value of every variable, including cut selectors. Missing or zero values are errors. The complete model must satisfy the independently reconstructed supplied CNF and every saved symmetry clause, and its first arc variables must match the saved graph. The four-vertex all-graphs control ends with code 20 and exports graphs through native edge-list lines, without a final SAT-model line. Truncated witness JSON is never accepted as a completed log. No LRAT proof is selected; target UNSAT alone is not a checked exclusion.

## Control and acceptance

The control supplies the empty formula `p cnf 12 0` and enumerates all loopless four-vertex digraphs up to directed strip minimality. The independent acceptor separately enumerates all 4,096 labeled graphs and all 24 vertex permutations, derives their canonical orbit set, and checks that the native list contains exactly that set with no repetitions. The expected count is 218, which is a cross-check rather than the basis of completeness. Every native witness must pass the structural preservation check and be satisfied by all independently derived canonical representatives. Four malformed copies of a real witness must be rejected: a repeated permutation entry, zero sign, missing final literal and loop arc.

The acceptor also checks the closed boundary on the directed four-cycle, whose all-one primal and dual vectors have mass four. This fixture verifies the covering predicate only; its girth is four, so it is not a counterexample or a positive instance of the full target. No LP or extra native solver is used for this fixture. Target execution requires the exact saved successful control-acceptance receipt, with the same worker and binary hashes, as its sole frozen input.

For each completely saved target round, independent acceptance checks source/tool/input bindings, artifact inventory, native model, all input and symmetry clauses, full graph structure, girth by BFS and Boolean reachability, rational certificates, cuts and positive-support expansion arithmetic. The worker also stops if the computed positive-support expansion itself satisfies the actual CH counterexample predicate, even when the full cover exceeds four. That would be an independently sufficient counterexample, not satisfaction of the selected full-cover gate. It may accept a complete prefix before a later interruption. An unverified final attempt is separately identified. The acceptor calls no solver and does not replay historical mathematical acceptance. Source and witness checks establish the explicitly described scope, without inferring an isomorphism census of the target window or unrestricted UNSAT.

## Allocation and reproducibility

| Invocation | Worker wall allowance | Artifact cap | Mathematical limit |
| --- | --- | --- | --- |
| Four-vertex control | 30 seconds | 8 MiB | One exhaustive native enumeration |
| Ten-vertex target | 60 seconds | 32 MiB | At most 16 SAT queries, 32 exact LP solves and 16 completed pairs |
| Independent acceptance, each mode | 120 seconds | Exclusive result file | Saved evidence only |

The [supervisor](direction_sms_run.py) includes binding validation, Sage startup and all worker descendants in each wall allowance. It samples all artifact bytes, including transient formulas, while the worker lives. Observation overshoot and cleanup time are recorded; final inventory hashing occurs after termination. The existing process-group cleanup helper is reused with its frozen bytes. Each mode has one allocation and no automatic restart, continuation or limit increase. A failed control prevents target execution; any repair would require a separately recorded, justified allocation.

Root reads the complete [worker](direction_sms_worker.py), supervisor, [independent acceptor](direction_sms_accept.py), this protocol and build receipt before freezing them. The seven source bindings are the worker, supervisor, acceptor, this protocol, both build records and `direction_kernel_global_run.py`. The five tool bindings are the isolated `smsg`, its two private Boost dynamic libraries, Sage launcher and Sage Python. Control inputs are empty, while the target input is its accepted control receipt. The baseline is `e4615c217c6399e9f9c0d66c2b4edcb7f8a8b839`; all 78 historical output audits retain their bytes. The two phase freeze records share source/tool bytes and differ only in their declared control input.

From the research unit:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_sms_run.py --freeze <reviewed-phase-freeze-json> --mode <control-or-target> --out <new-artifact-directory>
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_sms_accept.py <completed-artifact-directory> --output <new-acceptance-json>
~~~

The separate result note records actual invocations, accepted evidence and the next allocation decision. The previous 64-round girth-four window and the excluded quadratic subfamily are not reopened by this selection.
