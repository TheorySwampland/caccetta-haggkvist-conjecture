# Independent acceptance of complete half-integral separation

The [acceptor](direction_cover_half_accept.py) is a transparent source derivative of the frozen [packing acceptor](direction_cover_packing_accept.py), SHA-256 `46c9a510f46229439b0ec9bf667012a5658b47554ecc0d340933f4800193438f`. It neither imports nor executes its predecessor, and it makes no worker, solver or optimizer call. The [selected protocol](direction_cover_half.md) retains ten labels, actual girth at least four, strict full cover `tau<10/3`, at most 64 queried graphs, and a supervised 60-second and 32-MiB allocation. No execution is recorded by writing this document.

## Independent initial formula

The acceptor reconstructs every initial clause and variable, in the declared order. The ninety off-diagonal arcs and 295 hard graph clauses are unchanged. Variables 91–450 define the 360 common-head conjunctions `q[a,b,v]`. Variables 451–495 define the 45 pair-intersection indicators `R[a,b]` as the OR of their eight eligible conjunctions. Variables 496–1335 define the 840 common-head triples `t[a,b,c,v]` using the same destination in `q[a,b,v]` and the third arc. Variables 1336–1455 define the 120 triple-intersection indicators `T[a,b,c]` as the OR of their seven eligible triple conjunctions.

Each equivalence is checked under every local assignment. All 360 `q` definitions receive eight assignments; all 45 `R` definitions receive 512; all 840 `t` definitions receive sixteen assignments to their three original arcs and their output, with `q` independently derived from its original arcs; and all 120 `T` definitions receive 256. These are 2,880, 23,040, 13,440 and 30,720 checks respectively, totaling 70,080. The truth checks verify both output values and every individual definition, without a SAT call.

The next 210 clauses require some pairwise intersection among every four owners, now using six `R` literals each. For a half-integral dual write its coordinates as one on `H`, one-half on `L`, and zero elsewhere. The 3,900 added clauses have `|H|=0,1,2` and `|L|=7-2|H|`, with disjoint owner sets. Their literals are the pair-intersection indicators touching `H`, followed by the triple-intersection indicators entirely in `L`. There are 120 clauses of length 35, 1,260 of length 15, and 2,520 of length eight. The complete initial formula has 1,455 variables, 9,370 clauses and 57,585 literals; its half-integral suffix starts at zero-based clause index 5,470. Learned dual-cut selectors begin at `1456+10*k` for zero-based round `k`.

For each target graph the acceptor also reads incoming owner masks directly from its adjacency and tests all 3,900 inequalities: some column must have `2*|incoming intersect H|+|incoming intersect L|>2`. This does not use the auxiliary variables or their clauses. It separately checks the direct outgoing-neighborhood intersection condition for all 210 four-owner subsets. Every complete SAT assignment must match the independently derived values of every arc, `q`, `R`, `t` and `T`, as well as satisfy the entire reconstructed cumulative CNF.

These conditions cover every rejecting half-integral dual. Sinklessness bounds each feasible dual coordinate by one. A rejecting half-integral vector has integer numerator sum at least seven. Four unit coordinates already violate a unit-four condition. With at most two unit coordinates, lowering selected half coordinates gives one of the displayed patterns. With exactly three unit coordinates, one half coordinate suffices, and the corresponding overlap requirement is already the unit-four clause on those four owners. Thus any rejecting half-integral dual has a forbidden subvector. This does not cover arbitrary rational duals or characterize the strict gate.

## Selected controls

Only the two newly selected literal controls are reconstructed: the padded `C7(1,2)` and the full `C10(1,2,3)`. Both have girth four and pass every unit-four condition. Their complete 1,455-literal auxiliary assignments are derived from actual common destinations. The former fails the half-integral suffix; the latter satisfies the full initialization. Every recorded violated-clause index is reconstructed and must be at least 5,470. The positive control's uniform primal and dual vectors `1/3` are checked directly, proving optimum `10/3`; equality does not meet the strict target. No historical fixture suite or control LP is replayed.

## Retained verification and scope

The predecessor's exact primal/dual feasibility and objective equality, full graph and positive-support checks, independent BFS and Boolean-power girth, primitive clone multiplicities, compact counterexample predicate, cumulative learned-cut validation and complete weighted-column truth tables remain. Positive-support weights are transferred feasible weights, without a support-optimum claim. Clone graphs are not materialized; their complete adjacency is specified by the independently checked multiplicities and base arcs.

The new schema and baseline `a01b41383c6f6ae0966d66bcea6fe1d74153f6b1` bind the exact nine-source bundle and three tools from the selected protocol. Source, runtime, inventory, launch, resource, counter and atomic-checkpoint checks remain separate from mathematical certificates. All saved complete SAT models, graphs and individual LP certificates are checked; worker-committed graph/cover pairs are counted separately. Partial writes and unsaved returns remain incomplete. Solver UNSAT without an independently checked proof, a timeout and a round cap never establish exclusion. The strict full-cover cuts do not establish completeness for opportunistic higher-girth or induced-support witnesses.

## Sole invocation

After root's complete source review and freeze, root owns one invocation:

~~~sh
uv run --python 3.13.2 python work/direction_cover_half_accept.py [artifact-directory] [--output acceptance.json]
~~~

The defaults are `work/direction_cover_half_artifact/` and `work/direction_cover_half_accept.json`. Only CPython 3.13.2's standard library is used. The acceptor's own 120-second alarm includes verification and exclusive output writing. Existing output and an output placed inside the input archive are refused. The saved pre-serialization duration is labeled accordingly. Acceptance does not authorize a replay, another solver invocation or a change of research scope.
