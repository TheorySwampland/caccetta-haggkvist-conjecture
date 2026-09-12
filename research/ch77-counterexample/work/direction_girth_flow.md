# Three-row completion by thresholds and integer flow

Status: frozen pre-execution protocol, 2026-09-13; static review passed. No import, build, control or target execution has occurred at freeze. Root owns the sole invocation and records the source, protocol and theory hashes before that invocation. The mother-conjecture counterexample remains the goal.

## Selected question

For the accepted balanced-exchange endpoint, does any replacement of at most three outgoing rows preserve every incoming and outgoing degree and raise actual girth from four to at least five? This is one finite diagnostic of a fixed complete graph. It is not another run of the rank-one exchange descent, and it does not select an automatic escalation for any outcome.

The [input result](direction_return_exchange_finish.json) is the terminal graph of the completed exchange continuation. Its [independent acceptance](direction_return_exchange_finish_accept.json) certifies exchange-local minimality, 77 vertices, exact incoming and outgoing degree seven, and exactly one directed four-cycle, with no shorter cycle. The unique cycle is `12 -> 55 -> 59 -> 58 -> 12`.

The [new theorem](direction_girth_flow_theory.md) proves two relevant facts. First, an arbitrary degree-preserving replacement of two complete rows is still a sum of legal two-edge-switch rank-one responses, so it cannot remove this endpoint's last four-cycle. Three rows can have rank two and are the first row count not excluded by that argument. Second, a three-row pure-girth completion is exactly described by 56 threshold profiles and seven Hall cut inequalities per profile. This provides a tractable test of the actual coordinated completion domain, without asserting that a solution must exist.

The method remains local to the selected graph and row count. The earlier [gate interface](direction_gate_interface.md) already supplied a weighted return formula; the [interaction note](direction_return_interaction.md) developed threshold domains and rank-two interaction. This diagnostic implements the exact three-row reduction with column demands. A success at girth five is constructive progress but still falls short of CH77's girth-twelve requirement.

## Frozen provenance

The sole initial adjacency is local state 60 of `direction_return_exchange_finish.json`, SHA-256 `0c042256de7404e00249bd320256d03f50434751a002dcc6cb4cc99e83c7d7aa`. The source verifies these immutable dependencies before launch:

* Input result: `9d314d37e28b17da7da6623e936d62b3d1c6b4a363a3bf1ad41b4e4537198dea`.
* Input acceptance: `026b8eecab84b61c2c3e8fe3cddb392e43d499a7cd26471d7aaf09f75528d75f`.
* Prior generator source: `f6cb3c0eaccb56a6879da4440b2aed0c64fb59b002f84c6fdea51fd097f42006`.
* Prior generator protocol: `ba12979dc88e2bd29d116c150e59f0d33dcb43fb825e52df6b5e45b555d18d39`.
* Prior acceptor source: `cae6a48369715821fb9d92529efe83ca32821dd73b496b71cf49cb12b97f82a6`.
* New theorem: `da73c3d8544132293b503893e3b1cecbb8f5a892917ee0b3118e958539c7f832`.

The new source and protocol report their own byte hashes at launch. The generator does not bind or import the new acceptor, so there is no circular source-hash dependency. Python version, executable path and executable-byte hash are retained. No prior generator is imported, and no old artifact is modified.

## Complete domain

Set \(n=77,r=7,g=5\). Under the common alarm, preflight checks all graph degrees and independently enumerates every simple directed cycle of lengths two through four. Cycles are recorded once by using their smallest vertex as the start, with orientation preserved. Preflight must find exactly the prescribed four-cycle and nothing shorter.

Enumerate source triples in increasing lexicographic order and retain only triples intersecting \(\{12,55,58,59\}\). There are exactly

\[
\binom{77}{3}-\binom{73}{3}=10,954
\]

such triples. Every other triple leaves the four-cycle intact and cannot give girth five. Those skipped triples are excluded by this argument, not recorded as executed flow checks. A replacement of fewer than three rows can be extended to a three-row selection with some rows unchanged, so the complete triple domain also covers changes of at most three rows.

For sorted roots \(S=(s_0,s_1,s_2)\), clear their outgoing rows to obtain \(B\). The preflight result and the fact that \(S\) hits the unique short cycle certify \(g(B)\ge5\). No all-root girth calculation on every \(B\) is needed. Define the sorted destination union \(T\) of the three old rows and the old column demands \(t_x\in\{1,2,3\}\). Their sum is 21. The union is the full allowed destination domain because all other rows are fixed and every column sum must remain unchanged.

Three reverse BFS computations on \(B\) give exact \(d_B(x,s_j)\), including distance zero and unreachable values. Store those distances for every \(x\in T\), with `null` denoting infinity. The checker may instead use forward BFS from the destinations.

Enumerate \((a,b,c)\in\{1,2,3,4\}^3\) in lexicographic order, retaining exactly those with \(5\le a+b+c\le10\). The resulting 56 profiles define

\[
L=\begin{pmatrix}
5&a&5-c\\
5-a&5&b\\
c&5-b&5
\end{pmatrix}.
\]

Destination \(x\) is allowed in root row \(i\) exactly when \(x\ne s_i\) and \(1+d_B(x,s_j)\ge L_{ij}\) for every \(j\). The theorem proves that these profiles cover every girth-five completion, and every full assignment within a profile's allowed domain has the required girth. They are sufficient domains as well as necessary coverage; intermediate replacements need not be individually safe.

Represent the allowed rows of each destination by a three-bit mask. Scan the seven nonempty row masks \(X=1,\ldots,7\) in that order. The first strict failure of

\[
7|X|\le\sum_{x\in T}\min\{t_x,\operatorname{popcount}(X\mathbin{\&}M_x)\}
\]

is a complete negative certificate for that profile. Its positive deficit is the left side minus the saved right side. Together with the domains and demands, it reconstructs the source/sink cut specified in the theorem.

If all seven inequalities pass, construct one integer maximum flow. Node zero is the source, nodes one through three are row nodes, nodes four through \(3+|T|\) are destination nodes in sorted-head order, and node \(4+|T|\) is the sink. Capacities are seven from source to rows, one on allowed row/destination arcs, and \(t_x\) from each destination to sink. Edmonds–Karp BFS scans residual node indices in ascending order. A full flow has value 21 and gives the three replacement rows directly.

Decode and check the entire completed adjacency, every degree and actual girth by BFS. Stop at the first verified completion. The graph's actual girth determines whether it merely passes this girth-five diagnostic or already meets CH77; the default successful claim is only a girth-five completion.

## Selected semantic control

The single control suite runs after preflight and before target enumeration, under the same sixty-second alarm. It has exactly three parts.

* Threshold coverage: enumerate all \(5^6=15,625\) off-diagonal root-cost tables with entries one through five, in order `[R01,R10,R12,R21,R20,R02]`. Directly check the three two-root cycle sums and two three-root cycle sums against five, and compare with existence of a dominated one of the 56 profiles. Diagonal safety is fixed at five in this abstract control. Record the first covering profile index or `null`.
* Hall and flow: use demand families `(r,t)=(1,[1,1,1]), (2,[2,2,2]), (2,[1,2,3])`. Enumerate all 512 three-destination mask assignments for each family. Enumerate raw exact-row subsets and retain precisely those with the prescribed column demands; record both the raw enumeration count and actual demand-compatible count. For every mask assignment compare raw feasibility, all seven Hall inequalities and integer maximum flow. A full flow must decode to one of the raw feasible assignments. These are 1,536 mask instances, not 1,536 graph-generation trials.
* Rank-two positive graph: begin with three disjoint digons, adjacency `[[1],[0],[3],[2],[5],[4]]`, and roots `[0,2,4]`. Enumerate all column-demand-compatible assignments on heads `[1,3,5]` and all 56 profiles, comparing profile feasibility with complete-graph girth. The fixed simultaneous replacement rows `[[3],[5],[1]]` form a directed six-cycle. Its three changed rows in the destination basis have differences `[-1,1,0]`, `[0,-1,1]`, `[1,0,-1]`; a nonzero two-by-two minor and zero sum certify rank two.

The tiny controls preserve their own demand data but are never construction parents. No additional target seed, threshold parameter or repair sweep is selected. Completed suite summaries contain exact counts and ordered case hashes; an interrupted suite reports only its current name and completed-case count.

## Artifact contract

The default report is `work/direction_girth_flow.json`, schema `ch77-girth-flow-v1`. Only `--output <nonexistent-path>` is optional. The `frozen` object records the new source/protocol/theory hashes, immutable predecessor bindings, graph parameters, cycle, 10,954-block and 56-profile counts, sixty-second bound, runtime data, zero solver calls and zero restarts. Here `solver_calls: 0` means external SAT, LP or general optimizer calls; the explicitly described integer-flow algorithms do execute.

`preflight` records the verified input adjacency, its hash, degree sequences, girth and complete list of short cycles. `controls` records the three suite summaries and their wall time. Partial preflight or controls have explicit incomplete status and do not present unfinished calculations as verified results.

`target.blocks` contains only committed blocks. Each has its one-based `block_index`, sorted `roots`, sorted `heads`, `demands`, `distances` indexed by destination then root, certified `base_girth_lower_bound: 5`, `profiles_checked`, `profile_sha256`, a seven-entry `first_failed_mask_histogram`, status, `passing_profile` and `flow`. A rejected block checks all 56 profiles. A successful block ends at its first passing profile and stores its value-21 flow and three rows. `target.solution` additionally stores the complete adjacency, graph hash, girth, degrees and the precisely checked CH77 flag. Blocks and their solution are committed in one snapshot replacement.

Each profile contributes the canonical record `{abc, allowed_masks, first_failed_mask, rhs}`. Masks are indexed by sorted destination. Failure stores the first failed mask in one through seven and its right-hand capacity; passage stores `null` for both fields. The stream is profile order, serialized as `json.dumps(record,sort_keys=True,separators=(',',':')).encode()+b'\n'` and SHA-256 hashed. The implementation's `ensure_ascii=False` has identical bytes here because all keys and data are ASCII or integers. The profile stream can be independently reconstructed from each complete block's distances and demands; its histogram makes the cut distribution inspectable without retaining all profile records.

The threshold-control stream uses `{costs,cycle_safe,covering_profile_index}`. The Hall-control stream uses `{r,demands,allowed_masks,raw_feasible_count,first_failed_mask,rhs,flow_value}`, in family order and lexicographic mask order. The positive assignment stream uses `{rows,girth,threshold_covered}` in raw row-subset product order after demand filtering; the positive profile stream uses the same profile record and order as the target. All use the same canonical encoding.

`target.profiles_checked` counts only profiles of committed blocks. `target.blocks_checked` is the number of those blocks. `target.pending` contains only `{block_index,roots,phase,profiles_completed}`, with phase `block_setup`, `profile_scan` or `checking_solution`. If an alarm arrives after a profile passes Hall but before full candidate verification and block commitment, only pending counts survive; there is no uncommitted flow, candidate or checksum claim. `phase_at_stop` distinguishes preflight, controls and target work.

## Outcome and time bound

The sole run stops at the first of:

* `FOUND_COMPLETION`: a complete verified degree-preserving graph has actual girth at least five. It does not certify that all earlier or later graphs in any larger domain were searched.
* `NO_THREE_ROW_COMPLETION`: every one of the 10,954 relevant blocks and all 56 profiles per block were checked with negative Hall evidence. Together with the preserved-cycle argument for the other triples, this excludes a girth-five completion changing at most three rows of this fixed input while preserving all degrees.
* `UNKNOWN_LIMIT`: the alarm interrupts preflight, controls or target work. A prefix cannot establish exhaustion, and pending calculations provide no negative certificate.
* `ERROR`: a caught failure after the launch marker prevents a successful conclusion. Prelaunch source/input/hash validation failures abort without publishing an `ERROR` report.

If the alarm arrives after a terminal snapshot has been fully committed, preserve its `FOUND_COMPLETION` or `NO_THREE_ROW_COMPLETION` status and separately record `alarm_fired: true`. `UNKNOWN_LIMIT` applies when no terminal conclusion has been completely committed; elapsed time does not erase completed evidence or complete an unfinished prefix.

Even a fully verified negative result does not prove three-row optimality of the complete short-trace vector: a move might retain the four-cycle and lower later traces. It also leaves larger row sets, different degree sequences, other input graphs and the mother conjecture unresolved. No outcome automatically selects another run.

Only immutable provenance and runtime checks precede the exclusive launch marker. A ready message supplies PID, monotonic start and the sixty-second limit. The single alarm covers input graph/cycle preflight, all controls, all distance and profile calculations, any flow construction, and complete candidate verification. The source uses only the standard library under Python 3.13.2.

After computation, disable the alarm and serialize the finite journal, containing at most 10,954 complete block records and one completion graph. The persistence stage performs no new graph work and has its duration printed separately in stdout. The final atomic write replaces only its own launch marker; an existing output or `.part` file prevents a new invocation. Preserve stdout and stderr as new files.

Root's sole command, after full static review and freeze, is:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_girth_flow.py
```

Independent acceptance must reconstruct preflight, controls, every committed distance/domain/profile stream and Hall cut, any positive flow/graph, exact prefix order, counts and stopping scope. It must not import this generator or restart the diagnostic. This protocol records a selected finite question, not an executed result.
