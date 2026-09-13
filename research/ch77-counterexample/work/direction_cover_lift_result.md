# Lifted joint-cover result

The [selected joint optimization](direction_cover_lift_run.md) returns no integer feasible graph within its one 45-second solver allowance. The worker terminates normally, and [independent acceptance](direction_cover_lift_accept.json) verifies the complete model, all four literal calibration assignments and the saved execution. No candidate, new extremal benchmark or target exclusion results. The full mother-conjecture counterexample objective remains active.

The [mathematical strengthening](direction_cover_lift.md) is established: the specified continuous relaxation has exact value `117/47`, compared with `13/12` for the previous bare formulation at this order. The numerical log reaches this bound and supplies no better final bound. Thus the selected trial demonstrates a stronger relaxation while leaving integer feasible-graph discovery unresolved. The known `13/3` control satisfies the entire target model, so the target itself is certainly feasible.

## Model and calibration

All 156 off-diagonal arcs are free. The model has 325 variables, 10,376 rational rows and 53,463 sparse matrix entries. It combines exact binary adjacency products, thirteen tight outgoing covering rows, decreasing weight order, every directed cycle inequality of lengths two through four, and the corresponding weighted cycle inequalities. The checked small-order cover theorem supplies the new tail-weight inequality; induced acyclic four-sets supply another. The objective is minimum total cover, with ceiling `22/5`. There is no graph seed, denominator cap, degree profile, balance requirement, fixed positive support or connectivity restriction.

The [target model](direction_cover_lift_artifact/model.json) contains 3,732,304 bytes with SHA-256 `b66423605ca2302621c9de9e85ee93662384389bfc990357c78c01a0adb6324f`. The auxiliary model changes only the cover ceiling to five for the nonuniform literal control. It contains 3,732,298 bytes with SHA-256 `fb84c2a30e9ecc81f62ed6c41c21228e761820e29989906b3e2c7706f890d1e4`.

The independent acceptor reconstructs both full models and evaluates all 10,376 rows for each of four complete assignments, totaling 41,504 rational row evaluations:

| Assignment | Objective | Exact outcome |
| --- | ---: | --- |
| Thirteen-cycle with steps one, two and three | `13/3` | Target model feasible; girth five; matching primal and dual |
| Nine-state substituted-five-cycle core plus four zero-weight sources | `24/5` | Auxiliary ceiling-five model feasible; girth five; matching primal and dual |
| New uniform fractional-arc witness | `117/47` | Entire continuous relaxation feasible |
| Old uniform fractional-arc witness | `13/12` | 4,942 violated rows |

The old witness fails all 78 weighted digon rows, 572 weighted triangle rows and 4,290 weighted four-cycle rows, together with the small-order lift and acyclic-four tail rows. Every failed index is saved, and the acceptor derives the failure counts from the independently reconstructed rows. The new fractional witness has no violation. These are exact assigned controls, with no fixed-control optimization or target warm start.

The lifting lemma also gives larger-order covering bounds `99/29`, `54/19` and `117/47` at orders eleven, twelve and thirteen, respectively, under girth at least five. Its full proof handles induced sinks before using the small-order theorem. These bounds leave the counterexample threshold four open. The theory note further provides an explicit convex decomposition showing that separately imposing ideal external-row-loss disjunctions does not raise this particular root relaxation above `117/47`. Such disjunctions were not included in the executed model.

## Execution

Baseline is `2dbf1082ed90d60d0c4cc52fdc378c690680bbf5`. The [freeze](direction_cover_lift_freeze.json), SHA-256 `7e32a3299db06dc69426610f7bd1dcac4ae44bde3403b813cd9523f69f7d3dd3`, binds nine sources, six tools and three inputs. The inputs are the original small-order proof receipt, the preceding thirteen-vertex audit and installed SciPy distribution metadata. The [tool inspection](direction_cover_lift_tools.json) records the local interface and binary hashes without a separate solver probe. All new source, mathematical and acceptance reviews precede the freeze and sole launch.

The observed worker runtime is Sage 10.9, dated 2026-05-04, with Python 3.14.3, NumPy 2.4.4 and SciPy 1.17.1. The untouched [native stdout](direction_cover_lift_artifact/stdout.log) identifies HiGHS 1.12.0 with its literal build identifier `10.9+`. The latter is retained as reported and is not presented as an upstream source commit. The supervisor and separate acceptor use CPython 3.13.2 through `uv`.

Exactly one numerical MILP call starts and returns. It takes 45.01155487500364 seconds against the requested 45-second solver limit. Its [raw result](direction_cover_lift_artifact/raw.json) has SciPy status one, time-limit message, `success=false` and `x=null`. There is no returned vector, decoded graph or incumbent file. The raw objective, node-count, dual-bound and gap fields are also null. The native log separately reports 205 nodes, 187,212 LP iterations, maximum sub-MIP depth four, zero repair LPs and final numerical dual bound `2.48936170213`. These are log observations; the exact relaxation theorem follows from rational inequalities and its explicit witness.

The whole supervised worker lifecycle takes 47.5754957079771 seconds within its 60-second allowance. Its status is `WORKER_EXITED`, worker code zero; the worker's own status is `SOLVER_RETURNED`. The native descendants are reaped and the process group is absent. There is no supervisor error, external stop request, signal, restart, external deadline intervention or artifact-cap observation. The numerical solver reaches its own time limit normally. Stderr is empty.

The archive has twelve files and 7,592,033 bytes including the terminal record. It has 7,590,002 bytes before terminal serialization, equal to the maximum live size observed by the supervisor, below the 32 MiB allowance. The [terminal](direction_cover_lift_artifact/terminal.json) has SHA-256 `72a8d41bf26d0b539be15419833b6af17de4ab6050dd049b7b295532187e01e3`. There is no partial artifact or residual process.

## Acceptance and outcome scope

The sole separate acceptance returns `CHECKED_SAVED_EVIDENCE` in 0.5130307080107741 seconds before serialization, under its 120-second alarm through exclusive receipt writing. Its SHA-256 is `632a451007f978b5e1686b2409030f80da06e0d78c402660a7e3c298fffb30e5`. It checks the original freeze bytes as well as the archived semantic copy, every archive hash, model and variable maps, complete control assignments, runtime bindings, recorded counters and the null raw vector. Original native output is preserved byte for byte.

There is no certificate-child invocation, certificate directory or exact PPL solve. The implemented conditional ordered-cover, ordinary primal/dual, positive-support and sink-component paths therefore remain unexercised in this execution. Their source received full review before freezing; the present receipt does not claim a target graph, a target covering certificate or an executed expansion check. HiGHS's internal LP work is separately visible in the native log and is not included in the zero exact-PPL count.

The finite target's search status remains unresolved. The verified literal control proves feasibility at `13/3`; it is an existing object used for calibration. No numerical result is promoted to a global optimality or infeasibility proof, and the known control is not described as a discovered graph. No repeat solve, extended allowance or changed parameter follows this result.

## Independent construction and next question

The independently conceived [conservative chip-firing source](direction_chip_firing.md) supplies a complete state set and every legal fixed-batch update before comparison with older composition constructions. Its primitive transport-kernel vector makes every return length a multiple of an explicit period. A sink-drain potential proves that every nonempty finite state restriction has a vertex with at most one retained firing, excluding ordinary unweighted counterexamples throughout the stated source.

The weighted conclusion is separate. A phase coloring gives outgoing-cover mass at least the primitive period. For the explicit seven-processor star, the period and full-source girth are twelve when the resource total is at least 36; for smaller totals the full source contains a sink. This closes that full star family and its positive complete vertex expansions. Expansions of arbitrary restrictions remain outside the exclusion because their actual girth can exceed the period. The shared composition state set is credited to the existing resource-transfer and redistribution notes; the fixed single update per donor and the potential obstruction are the differences that matter. No source graph, solver, optimizer or parameter scan was executed.

This batch replaces the old uniform relaxation with a provably stronger one, and tests whether that change suffices for integer graph discovery in a bounded allocation. It did not produce an incumbent. The next constructive question is how to enforce more coherent discrete adjacency and covering information while keeping the graph globally free. The explicit local-disjunction limitation narrows one tempting strengthening: separately convexifying those losses cannot repair this root bound. A further formulation or search policy needs a concrete mechanism and an assessable complete-graph outcome. The independent complete-construction lane remains open, with actual return and full outgoing demands examined together. Neither a local circulant repair nor an automatic continuation of the just-completed MILP is selected.
