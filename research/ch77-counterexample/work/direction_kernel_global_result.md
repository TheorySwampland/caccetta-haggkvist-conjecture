# Global kernel diagnostic

The first shared-cap kernel diagnostic completed normally and passed independent acceptance. Its first gradient oracle supplies a strictly improving infinitesimal direction, but none of the seven prescribed step sizes improves the nonlinear objective. No state update was accepted, and neither returned graph improves actual girth or a covering benchmark. The complete mother-conjecture objective remains open.

## Allocation

The [protocol](direction_kernel_global.md) permits all ninety off-diagonal transitions and all ten destination capacities to vary together, with total capacity at most three. It imposes no input graph, symmetry, fixed incoming degree or positive-support size. The initial linear cost is fixed independently of an adjacency. This tests a whole-graph optimization method for the existing weighted formulation; it does not claim a stronger relaxation or a new representation theorem.

The [extraction theory](direction_kernel_rounding.md) was reviewed before execution. It separates exact zero returns, threshold extraction, corrected outgoing covers and independent row rounding. Strict convex mixtures retain every old support cycle. This is a limitation to measure, rather than a reason to identify lower polynomial cost with better graph structure. No probabilistic rounding or CH77 kernel computation was selected.

## Execution

The single Sage worker stopped with `dyadic_grid_stall`. Its final result reports 6.560815250035375 seconds from worker initialization; the external supervisor records 7.091702958976384 seconds including startup and all worker activity. There was no deadline signal, overshoot or unfinished stage. The supervisor confirmed zero worker exit and absence of the process group; root polled its execution handle to terminal zero exit. Posttermination inventory and terminal serialization took 0.002417332958430052 seconds of separate bookkeeping.

All three selected controls passed inside that same allocation. There were exactly three certified linear oracles: one fractional control, one target initialization and one target gradient oracle. Their separate primal and dual programs account for six started and completed LP solves. The pure arithmetic controls evaluated five kernels and ten graph occurrences. The two target kernels account for four further graph occurrences. All seven dyadic trial costs were evaluated, but no mixture was accepted or evaluated as a new target graph.

The sole [independent acceptance](direction_kernel_global_accept.json) returned `ACCEPTED` in 0.024165916023775935 seconds of verification under its predeclared 120-second deadline, which also covered output writing. The invocation returned terminal zero directly. It imports no generator or Sage, makes no solver call, and independently checks all three rational primal-dual certificates, the complete grid, every decoded graph by BFS and Boolean powers, every outgoing-cover inequality and the complete archive and checkpoint. There are thirteen archived files, no orphan or partial record, and no weighted witness. Worker, supervisor and acceptance stderr files are empty. No frozen source or protocol was changed after execution.

## Returned object

Both target kernels are deterministic: each row has exactly one entry equal to one. The following lists give their destination for source labels zero through nine; all other entries are zero.

| Object | Destination list | Positive capacity labels | Actual girth | Cover mass | F |
| --- | --- | --- | ---: | ---: | ---: |
| Initial kernel P | 3, 3, 9, 6, 6, 6, 3, 6, 6, 6 | 3, 6, 9 | 2 | 3 | 8100 |
| Gradient oracle Q | 8, 8, 8, 2, 8, 8, 8, 8, 7, 8 | 2, 7, 8 | 2 | 3 | 8100 |

Each listed capacity is one; every other capacity is zero. At both endpoints the raw and threshold graphs coincide and retained mass h is one. Their digon witnesses are respectively `3→6→3` and `7→8→7`. The graph hashes are `36f33e277529bec7730ea46356590c7aced7cf2bd446eadf8012bdedde9a3113` and `ab3caeb732be279ff01f5f1e0314e82c3899017a604e6cfd52b3305f9bd97b3e`.

The oracle changes all ten rows and moves the three unit capacities to a disjoint label set. Nevertheless, the actual observed objects remain simple functional graphs; their positive-capacity cores are isomorphic digons with one additional incoming vertex. The unrestricted domain has therefore been exercised, but this run has not demonstrated useful fractional target capacities or diverse high-girth topology. This observation concerns these two outputs, not every feasible kernel or every optimal linear-oracle solution.

The initial linear objective is 115872. For the gradient objective, the current kernel has value 16200 and the certified returned optimum is 8100, giving exact gap 8100. Thus the current point is not first-order stationary. A recorded step file is not an accepted transition: the accepted-state count is zero, and the terminal state remains P with state hash `0962e8bece5e2b59e0601e053b98ed99fc8b9977b90999be2e1f834b4f5945b3`.

## Step diagnosis

The separate [paper-only step analysis](direction_kernel_step.md) uses the literal accepted matrices, without another solve or trial. Along their simultaneous kernel/cap mixture it gives

\[
F((1-\gamma)P+\gamma Q)
=8100+8100\gamma(1-\gamma)(90\gamma-1).
\]

Strict descent on this line occurs exactly for `0<gamma<1/90`. The smallest prescribed positive step was `1/64`. The full step ties the starting cost, while all six proper grid mixtures make it worse. This explains the finite-grid stall despite a positive certified gradient gap; it is not a timeout, stationary-point certificate, local minimum or all-graph exclusion.

Smaller steps alone do not supply a graph improvement. Throughout the improving interval, every new Q arc falls below the threshold `1/90`, so the extracted graph is exactly P. Its retained transition mass is `1-gamma`, and the selected transferred cover has mass `3/(1-gamma)>3`. In fact every point of the entire segment has raw and threshold girth two. The step note supplies a general rational cubic descent rule, but no computation with that rule occurred in this batch.

## Assessment

This run identifies a concrete bottleneck in the selected global method. It supports correcting finite step selection before interpreting a stall as exhausted descent. It does not establish that such a correction yields competitive graph topology: threshold loss and the concentration of the observed oracle solutions remain separate issues. A further development decision must evaluate complete graphs after genuine updates, rather than report a repaired scalar objective as the research goal.

The fixed invocation and its acceptance are complete. There was no restart, additional seed, larger target, alternate threshold, extra optimizer, historical replay or continuation on either kernel. The preceding local girth-five graph was not used as input. The independently rediscovered PushTASEP source was recognized as overlapping the earlier conservative-transfer family and closed analytically before any scan. The broader construction objective and historical UNKNOWN outcomes remain unchanged.

The [batch audit](../output/kernel-global-check.json) binds the reviewed theory, frozen implementation, complete archive, independent acceptance, step diagnosis and direction decision while preserving all seventy-one earlier audits.
