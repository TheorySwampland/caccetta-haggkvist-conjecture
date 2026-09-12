# Packing-initialized global separation result

The [selected diagnostic](direction_cover_packing.md) completed its one fresh global run and independent acceptance. All 64 ten-label graphs satisfy the complete four-owner packing family; all 64 rejecting duals are fractional. The best full cover is `7/2`, improving the preceding batch's `15/4` but remaining above the selected strict `10/3` comparison. All eight best positive cores are exactly the known `C7(1,2)`. No counterexample, new extremal benchmark or finite-domain exclusion was obtained.

## Scope and execution

Every one of the 90 off-diagonal arcs remained free, subject to nonempty outgoing rows, digon and triangle exclusions, and the necessary four-owner packing condition. The 360 shared conjunctions and 210 packing clauses give 450 initial variables and 1,585 clauses. There was no fixed support, graph symmetry, incoming-degree condition, graph seed, inherited learned cut or primal denominator cap.

The worker used one fresh CaDiCaL process per complete master and two exact PPL LPs per returned graph. The sole invocation, execution session `5949`, was polled to terminal exit zero without a restart. It completed 64 SAT queries, 128 LP solves, 64 exact graph/cover pairs and 64 cuts, then reported `ROUND_LIMIT`. The supervisor reported `WORKER_EXITED`, with lifecycle `4.4591010410222225` seconds, worker return zero, leader reaped and process group absent. Neither the 60-second allowance nor the 32 MiB artifact cap fired; no signal or partial file was recorded.

The 265-file archive occupies 11,043,609 bytes including `terminal.json`; all 65 stderr files are empty. The first queried CNF has 450 variables and 1,585 clauses; the last has 1,080 variables and 8,759 clauses. The final cut is saved but was not queried. All 64 native solver statuses are SAT; there is no solver UNSAT claim to interpret.

The supervisor's terminal SHA-256 is `db3fac4e235ef5d10d8694b6f1fdb2ba18a75d65380e0891ae2d60cf255c0669`. The nine frozen source and three tool bindings are in [bindings.json](direction_cover_packing_artifact/bindings.json). They were checked before launch, during worker entry and during acceptance, and remained unchanged afterward. Root fully read the selected source and protocol before the freeze. Independent static review accepted the shared-AND semantics, every count and offset, unchanged cleanup and the qualified rejecting-dual observation. No separate preflight model, control, solver or research-source import preceded the run.

## Independent acceptance

The sole [independent acceptance](direction_cover_packing_accept.json) returned exit zero and `CHECKED_SAVED_EVIDENCE`. It checked every cumulative CNF, complete SAT assignment, full graph, rational primal/dual pair, sound dual cut, induced support and exact primitive expansion. Independent BFS and Boolean powers agree on all full and support girths. It made no solver or optimizer call and did not materialize clone graphs.

The new initialization received 2,880 truth assignments across all 360 conjunction definitions, the eight recorded template assignments, and both complete 450-literal padded controls. Direct neighborhood-intersection checks cover all 210 four-owner subsets of every saved target graph, separately from the auxiliary CNF. The 640 newly learned weighted columns received 83,632 local truth assignments; the predecessor's old fixture suite was not replayed.

The recorded acceptance time before output serialization is `0.6967667079879902` seconds. Its separate 120-second alarm remained active through exclusive output writing; the recorded metric is not the complete acceptance wall time. Acceptance SHA-256: `0ce117a0fcc3ca47eeac0ad380600b529be1a2da5f97c25c07d34f3a5808776d`.

## Exact outcome

There are 64 distinct labeled full adjacencies and 62 distinct labeled support adjacencies. Full arc counts range from 21 to 36. These are literal hash counts, without an isomorphism-diversity claim. Every full and selected support graph has girth four.

| Full covering optimum | Occurrence |
| --- | --- |
| `7/2` | 8 |
| `26/7` | 1 |
| `15/4` | 38 |
| `19/5` | 4 |
| `23/6` | 5 |
| `4` | 6 |
| `25/6` | 2 |

Support orders are four in three cases, seven in forty, eight in seventeen, nine in two and ten in two. The primitive `(order, minimum outdegree)` pairs are `(4,1)` three times, `(7,2)` eight times, `(12,3)` twice, `(15,4)` thirty-eight times, `(19,5)` four times, `(20,5)` once, `(23,6)` five times, `(25,6)` twice and `(26,7)` once. None passes the compact mother-conjecture predicate.

The new initialization removes the previously dominant integral dual rejection mechanism. Every feasible integral dual now has mass at most three: sinklessness bounds each integer coordinate by one, and four positive coordinates would give four pairwise disjoint outgoing rows. Thus any dual rejecting the strict gate must be fractional. The observed least dual denominators are two in eleven cases, three in two, four in thirty-eight, five in four, six in seven and seven in two. Integer objective values remain possible with fractional optimizers, as the six mass-four outcomes illustrate.

There are eighteen sorted denominator/coefficient patterns in this finite run. Twenty-four cuts have denominator four and sorted numerator vector `(0,0,0,1,1,1,1,3,4,4)`, the already known `15/4` substitution pattern. The remaining mass-`15/4` cuts have two other coefficient patterns. An optimum value does not determine a unique dual shape. None of these counts classifies all feasible fractional obstructions.

## Sparse fractional cut

The dominant twenty-four-cut pattern admits a stronger necessary cut using only five nonzero coordinates and denominator two. Name its two unit-weight owners `H1,H2`, its weight-`3/4` owner `M` and its four weight-`1/4` owners `L1,...,L4`. Choose any two light owners `A,B`. Define a new vector by assigning weight one to `H1,H2`, weight `1/2` to `M,A,B` and zero elsewhere. Its total mass is `7/2`, still above the selected strict threshold.

For any adjacency, a column overloaded by this new vector must contain either both heavy owners, a heavy owner together with one of the three selected half-weight owners, or all three half-weight owners. The original vector overloads the same column in each case: its load is at least two, at least `1+1/4`, or at least `3/4+1/4+1/4=5/4`, respectively. Thus the new overload disjunction implies the old one and is at least as strong as a necessary constraint on future qualifying graphs. Taking the contrapositive also shows that every graph feasible for the old dual is feasible for the new dual, so the replacement rejects the graph that produced the original certificate.

This is a columnwise implication on arbitrary adjacency assignments, with no graph-symmetry or girth assumption needed for the implication itself. Soundness for the target still uses the existing dual-cut theorem and the replacement mass `7/2`. Any of the six light-owner pairs gives such a strengthening. The resulting sorted numerator pattern is `(0,0,0,0,0,1,1,1,2,2)` with denominator two, which already occurs once in this run. The replacement lowers the selected dual certificate's objective while strengthening its cut; it does not change the old graph's certified optimum `15/4` or supply a better primal cover. Root and an independent reviewer derived and checked the argument, and the reviewer obtained a separate subordinate check. No replacement cut was implemented or executed, and no frozen certificate was changed.

## Identification of every best core

The eight mass-`7/2` supports have seven vertices, every weight `1/2`, and exactly the following relabelings of `C7(1,2)`. Each tuple maps cyclic labels `0,...,6` to indices in the saved support adjacency, not to original ten-label vertices. The original labels are retained in each round's support record.

| Round | Cyclic label to support index |
| --- | --- |
| 4 | `(0,3,2,6,1,4,5)` |
| 10 | `(0,2,1,4,3,5,6)` |
| 16 | `(0,3,4,2,6,1,5)` |
| 26 | `(0,2,1,5,4,3,6)` |
| 40 | `(0,1,3,6,4,5,2)` |
| 48 | `(0,3,6,5,1,4,2)` |
| 49 | `(0,5,1,2,3,6,4)` |
| 61 | `(0,4,1,3,5,2,6)` |

For each displayed map `phi`, the saved row at `phi(i)` is exactly `{phi(i+1),phi(i+2)}`, with indices modulo seven. Root and an independent reviewer checked these literal row identities by hand, without another solver, verifier run or graph enumeration. This identifies the positive cores; it does not classify the additional vertices of the full ten-label graphs.

Uniform primal and dual weights `1/2` give all core row and column loads one and both objectives `7/2`. Thus these cores have their own exact optimum `7/2`, beyond the frozen worker's weaker claim that its support weights are transferred feasible weights. The source records' `optimality_claimed:false` fields remain unchanged. Every best core is the established seven-cycle control, so the new batch minimum is a diagnostic improvement rather than a new extremal example.

## Direction decision

The complete packing initialization answers the preceding batch's concrete development question. It eliminates all unit-four relabeling failures in one model and produces fractional failures throughout, while preserving global adjacency freedom. The observed change in returned covering values supports further consideration of global graph/cover coupling. The two bounded traces are not a timing benchmark, an exhaustive comparison or evidence that the selected strict gate is feasible.

The next mechanism question concerns compact families of fractional incidence obstructions. For example, every seven-owner set `S` supports the half-unit vector `y=1_S/2` of mass `7/2`. Therefore a qualifying graph must have some destination receiving at least three arcs from `S`. All 120 such conditions are necessary without assuming graph symmetry. The current packing family does not imply them: the padded `C7(1,2)` control satisfies all four-owner conditions but its original seven owners have column loads at most two. This is an application of the existing dual-cut theorem, not a new invariant, a sufficient gate characterization or a selected follow-up execution.

The uniform half-unit family addresses only part of the observed fractional pattern range. The proved five-owner replacement supplies a more targeted simplification for the most frequent nonuniform pattern, without enumerating its coefficient permutations. Review these compact fractional constraints and their cost before selecting further computation. A plain archive extension, larger round cap, full permutation expansion or local repair of the recovered seven-cycle is not selected here. The global lane retains a finite development window; the independent lane must also continue to receive attention.

The independently motivated [quadratic-dynamics source](direction_quadratic_interval.md) supplied a different, complete mathematical conclusion. Common cyclic-interval outgoing neighborhoods, with arbitrary row ownership and lengths, satisfy `g <= ceil(tau)`. The proof survives sink-free induced state restriction and positive clone expansion. Chebotarev qualitatively constructs finite-field graphs `x -> x^2+{1,...,r}` with prescribed long returns, but this global interval theorem excludes them from the mother-conjecture counterexample direction at their actual girth. In particular, the `(r,L)=(7,11)` least-prime rule necessarily gives a prime above 77. No prime scan, numerical adjacency or competitive input was obtained. Primary source versions, proof details and the precise scope are retained in the note.

This closes that particular source without allocating nearby constant or quotient scans. It also strengthens the criterion for further source work: return avoidance must be evaluated together with outgoing demand sharing, including structural covering obstructions. The full finite mother-conjecture counterexample remains the objective. The [new immutable audit](../output/packing-separation-check.json) preserves all 74 predecessor audit bytes at baseline `2c1135dd2aece5f2f29521314e89a8d0023332ad`; historical UNKNOWN results remain UNKNOWN.
