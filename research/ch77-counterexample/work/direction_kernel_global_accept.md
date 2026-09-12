# Independent acceptance of the global kernel diagnostic

Date: 2026-09-13. This is the pre-execution protocol for [the independent acceptor](direction_kernel_global_accept.py). The [kernel extraction note](direction_kernel_rounding.md) supplies the mathematical reduction; the worker and external supervisor have separately frozen execution protocols. This acceptance uses only pinned CPython 3.13.2 and the standard library. It imports the immutable [strict graph verifier](verify.py) after checking its source hash, and imports neither Sage nor a generator.

## Object and exact arithmetic

The target domain has ten labels. A kernel has zero diagonal, nonnegative entries and every row sum exactly one. Its shared cap vector satisfies `0 <= P[i,j] <= x[j] <= 1` and total cap mass at most three. All saved rational values must be reduced canonical strings: an integer is written as `"0"` or `"1"`, and a noninteger as `"numerator/denominator"`. The acceptor parses these strings with `Fraction`, rejects duplicate JSON keys and nonstandard numeric constants, and performs no floating-point mathematical comparison.

The fixed objective is

\[
F(P)=4050\operatorname{tr}(P^2)+243000\operatorname{tr}(P^3).
\]

The acceptor independently evaluates both traces by explicit sums of length-two and length-three closed-walk products. It checks every off-diagonal gradient entry as `8100*P[j,i] + 729000*sum(P[j,k]*P[k,i])`; diagonal cost entries are zero because the diagonal variables are fixed. Initial costs are reconstructed from the prescribed SHA-256 rule and seed label, without importing the worker or creating another random start.

No active-constraint rank or vertex certificate is required or claimed. The supplied objects are feasible optimal solutions of their stated linear oracles. Their extremality and uniqueness are not part of acceptance.

## Linear certificate

Every saved initial or gradient oracle supplies its full cost matrix, primal kernel and cap vector, and a rational dual. The acceptor checks all primal inequalities, all row equalities and the cap budget. It also checks nonnegative multipliers with

\[
\lambda_i-a_{ij}\le c_{ij},\qquad
\sum_i a_{ij}\le\mu+\nu_j.
\]

There are no diagonal cap multipliers. The dual objective is `sum(lambda) - W*mu - sum(nu)`, where `W=3` for targets and the smaller control uses its own budget. The row prices can be chosen nonnegative here because every cost is nonnegative; this is compatible with the usual free row-equality multipliers.

Exact equality of the feasible primal and dual objective values proves optimality of that linear oracle. The acceptor obtains no new oracle solution and makes no solver call. Linear-oracle optimality neither certifies a nonlinear global minimum of `F` nor proves that a decoded outgoing cover has minimum mass.

## Transition

There is one initial oracle and at most 24 gradient oracles. For every committed step, the acceptor checks the complete prior `(P,x)` pair, its binding to the oracle cost, the rational primal and dual certificate, and the reported linearized gap.

For each of the seven step sizes `1,1/2,1/4,1/8,1/16,1/32,1/64`, it independently mixes both kernel and cap vector, checks feasibility, and evaluates exact `tr2`, `tr3` and `F`. The first step size attaining the strictly lowest improving objective in this order is selected. Exact objective ties keep the earlier grid entry. A saved accepted pair must equal this literal mixture in every coordinate.

If none of these seven mixtures improves the objective, the result is only a finite-grid stall. It does not imply first-order stationarity, absence of improvement at a smaller step, local optimality or global optimality. The archived exact linearized gap is preserved: a positive gap certifies a strictly improving infinitesimal direction, even if every tested positive step fails. A zero gap also does not suppress the prescribed grid evaluation, because the nonlinear objective can have a finite improvement with zero first derivative.

## Graph and cover

The raw support graph contains exactly the positive kernel entries. Its full cover is the saved cap vector, checked directly on every outgoing row. The threshold graph instead contains exactly the entries at least `eta=1/90`. Every vertex and outgoing row is retained; neither a selected support nor an independently optimized cover replaces the reported object.

For the threshold graph the acceptor independently computes every retained kernel row mass and their minimum `h`. For this target it checks the strict bound `h>9/10`. Both the untrimmed cover `x/h` and the canonical clipped cover `z[j]=min(1,x[j]/h)` are reconstructed coordinate by coordinate, including their total masses and every outgoing-row covering sum. Both masses are strictly below `10/3`. Clipping preserves feasibility; neither mass is claimed to be the LP optimum of the graph.

Raw and threshold graphs each receive full loopless-simple validation and independent BFS and Boolean-power girth checks. The actual graph girth is used. Objective descent does not itself imply a girth gain. An objective below one rules out threshold digons and triangles, whereas objective zero rules them out in the entire raw support; these implications are also checked against the literal graph certificates.

A feasible rational outgoing cover of mass at most `girth-1` is a qualifying weighted mother-counterexample certificate. A girth-four graph with mass merely below `10/3` does not meet that condition. A worker flag alone never completes the research goal. If a qualifying weighted certificate appears, root must separately produce its exact positive-support integer expansion, or a complete compact finite-graph representation, and independent validation. Any direct ordinary counterexample claim on the saved graph itself is checked by the strict verifier.

## Control

The one selected semantic suite precedes target work and shares the worker's external time budget.

* The exact linear control has three labels, cap budget `3/2`, fixed costs `(0,2,0,3,1,0)` in off-diagonal row order, and unique feasible kernel entries and caps `1/2`. The acceptor independently checks the saved primal and dual certificate and objective three.
* The six-label threshold control has four caps `99/100` and two caps `1/100`, with its prescribed full adjacency. Both threshold `1/100` and threshold `1/50` are reconstructed, including raw and clipped covers, retained mass and actual girth. This control makes the distinction between kernel return mass, threshold loss and a feasible cover explicit.
* The clockwise and counterclockwise three-cycle kernels and their midpoint are evaluated exactly. The midpoint lowers `F` from `729000` to `188325` while raw support girth drops from three to two. It therefore checks that objective descent is not reported as a girth improvement.

These fixtures are reconstructed from their fixed definitions, not treated as construction parents. The only new target input is the certified initial ten-label oracle solution. The worker may execute at most 52 LP solves: two for the linear control, two for the initial target oracle and two for each of at most 24 gradient oracles. Purely algebraic controls use no LP.

## Archive and interruption

The default archive is `work/direction_kernel_global_artifact/`. The immutable supervisor manifest binds the worker, supervisor, protocols, theory, runtime launch data and resource limits. The terminal supervisor record preserves raw exit and signal information, a complete file inventory with hashes and sizes, worker progress and checkpoint snapshots, and complete oracle and step file lists. The acceptor verifies these bytes and cross-references before mathematical acceptance. An available recorded runtime executable is hash-checked; an unavailable external executable remains explicitly unverified locally, without replacing its saved digest.

Every complete oracle file is independently checked, including a complete oracle that was not followed by a committed step. Such an oracle supplies a candidate and linear certificate; it does not create an accepted transition. Only the atomic checkpoint's complete step prefix supports trajectory claims. All immutable step files must have valid predecessor and oracle references. Pending metadata and started/completed LP counters are checked for their allowed chronology and bounds, but unsaved returns supply no mathematical certificate.

Partial temporary files remain recorded as partial bytes, not complete JSON evidence. A timeout can leave an incomplete initial solve, oracle, grid evaluation or transition. Missing work remains incomplete. A complete terminal certificate retains its mathematical validity even if observed after the external deadline; raw process termination, resource compliance and mathematical evidence are reported separately. No elapsed time, checkpoint label, solver status or incomplete digest turns missing work into an exclusion.

Every worker record has a monotonic timestamp taken after its mathematical data is prepared and before serialization. This is not a durable-publication timestamp. The acceptor reports records prepared after the deadline and the supervisor's lifecycle overshoot, and never infers publication before the deadline merely from `WORKER_EXITED`. It checks counter snapshots in prepared-time order; the final progress file may be older than later complete files or the checkpoint. Error counters are bounded instrumentation only, and an unsaved reported certificate is not accepted as a mathematical certificate.

## Resource and result

The worker's single 60-second external budget includes Sage startup, all controls and both solves for every oracle. Its one-second termination grace is supervisor bookkeeping, not another construction allocation. Acceptance has its own one-shot 120-second `SIGALRM`, covering verification and exclusive output writing. It performs no new solve, random restart, graph-search trial, support enumeration, rounding or replay of a historical trajectory.

After full source review and freeze, root owns the sole acceptance invocation:

```sh
uv run --python 3.13.2 python work/direction_kernel_global_accept.py [artifact-directory] [--output acceptance.json]
```

The default output is `work/direction_kernel_global_accept.json`. Existing output is refused, and a new output is opened in exclusive creation mode. A successful record preserves all source and input bindings, exact checked oracle and transition counts, both graph interpretations and covers, unfinished scope, resource metadata, and the strongest justified result. An acceptance error or deadline is not a successful mathematical verdict. No outcome automatically selects another seed, oracle limit, threshold or target parameter.
