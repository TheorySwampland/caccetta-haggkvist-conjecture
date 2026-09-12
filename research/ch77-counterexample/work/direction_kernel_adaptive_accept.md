# Independent acceptance of the adaptive kernel correction

Date: 2026-09-13. This is the pre-execution protocol for [the adaptive acceptor](direction_kernel_adaptive_accept.py). It checks one selected correction of the accepted [global kernel diagnostic](direction_kernel_global_accept.json), using the rational cubic bound proved in [the exact step note](direction_kernel_step.md). The old run's sources, records, controls and acceptance remain immutable.

## Inherited evidence

The correction starts from the exact accepted initial ten-label kernel and its cap vector, and reuses the already accepted first gradient oracle. The independent acceptor binds the original acceptance, oracle 0, oracle 1 and stalled step by exact SHA-256 values. It checks that the new inherited copies have the same bytes. The old controls and linear-oracle certificates are accepted through this immutable provenance; their validation is not replayed.

The new acceptor imports only the hash-frozen original independent acceptance module's arithmetic and graph helpers. It never calls that module's `main`, archive acceptance, sequence acceptance or controls. It imports neither a worker nor a supervisor, Sage or a solver. The immutable strict graph verifier remains the only graph-verification dependency.

The target remains `n=10`, shared cap budget three and threshold `eta=1/90`, with the same stochastic-row, zero-diagonal and coordinate-cap constraints. At most 23 additional gradient oracles are permitted, so the cumulative gradient-oracle count is at most 24. Each new oracle uses one primal solve and one dual solve in the worker; acceptance performs no solve. The reused gradient is not counted as a fresh oracle call.

## Independent cubic check

For each complete new step, let `D=Q-P`. The acceptor expands every product in each two-step and three-step closed walk using the edge polynomials `P[i,j]+gamma*D[i,j]`. It sums all coefficient placements directly. It does not use the worker's matrix trace identities or interpolate saved trial costs.

The resulting exact polynomial must be

\[
F(P+\gamma D)=F(P)-\Delta\gamma+b\gamma^2+c\gamma^3,
\qquad F(P)=4050\operatorname{tr}(P^2)+243000\operatorname{tr}(P^3).
\]

Its linear coefficient must equal the negative exact gap of the global linear oracle. The acceptor preserves the signs of `b` and `c`, and reconstructs

\[
C=\max(b,0)+\max(c,0),\qquad M=\max(\Delta,C).
\]

For positive gap it computes the rational bound `gamma*=Delta/(2M)` and independently selects the largest dyadic `gamma=2^-k`, with `k>=1`, satisfying `gamma<=gamma*`. Maximality is checked exactly. This dyadic satisfies

\[
F(P+\gamma D)-F(P)\le-\Delta\gamma/2<0.
\]

The acceptor checks this inequality on the literal dyadic mixture. The extra candidate follows the original seven grid entries, in their original order. Duplicate step values remain listed. Strict comparison retains the first occurrence attaining the best objective. For zero gap there is no safe candidate, but all seven original candidates are still evaluated; zero derivative does not preclude finite descent of a nonconvex objective. A completed positive-gap adaptive step cannot stall.

Each listed trial receives independent exact traces and objective evaluation. Those values must also equal the independently expanded polynomial. Both the kernel and cap vector are mixed. Every accepted state must be the complete literal selected mixture and strictly improve the objective. The rule supplies one finite comparison, not an exact minimizer of the cubic and not a convergence guarantee.

A fully checked adaptive stall necessarily has zero gap. Together with the exact global linear-oracle certificate, this establishes first-order stationarity on the selected convex kernel/cap domain: every feasible direction has nonnegative directional derivative. It does not establish nonlinear local or global optimality. An interrupted candidate calculation supplies no such completed-stall conclusion.

## Certificate and graph

Every fresh gradient oracle supplies the complete input state, reconstructed global gradient, rational feasible primal point and rational dual. The frozen independent arithmetic checks all constraints and exact primal–dual equality. This proves only the stated linear-oracle optimum. It proves neither nonlinear local or global optimality nor extremality of the oracle point.

Every fresh oracle kernel and accepted mixture receives full raw-support and threshold-graph validation. The threshold is retained with equality. The acceptor independently reconstructs retained transition row masses, their minimum `h>9/10`, the raw cover `x/h`, and the canonical cover `min(1,x/h)`. Every outgoing row is checked. Both complete graphs receive independent BFS and Boolean-power girth checks. A graph's saved feasible cover is not asserted to have minimum mass.

An objective decrease does not imply a graph-girth increase. The first corrected segment is already known to retain a digon throughout; correcting its step size does not itself improve the extracted graph. A qualifying weighted certificate has cover mass at most actual girth minus one. A girth-four cover of mass merely below `10/3` is partial evidence only. Any weighted certificate still requires root's separate complete integer expansion or exact compact graph representation and independent validation before the mother-counterexample goal can be declared complete.

## Exact arithmetic boundary

After every fresh oracle or accepted-state evaluation, the acceptor recomputes the least common multiple of the denominators of all kernel entries and caps. The archived integer denominator and its bit length must match. A bit length above 8192 is a selected arithmetic stopping boundary; the fully evaluated boundary point remains evidence. A weighted witness takes priority over this resource stop. No further oracle may follow the boundary.

Mixing at `2^-k` gives a denominator dividing `2^k*lcm(L_P,L_Q)`. Choosing dyadic steps avoids introducing the full denominator of the rational cubic bound into every mixture; this is an arithmetic design rationale, not a measured performance claim. The worker and acceptor explicitly disable CPython's integer-to-decimal digit limit before reading or writing the bound exact records. The external time bound and the state-denominator guard remain in force.

## Archive and scope

The fresh archive distinguishes inherited oracle copies, fresh oracle records and fresh step records. The acceptor verifies the supervisor's byte inventory, source and runtime bindings, reference chains, new-work counters and cumulative counters. Only the atomic checkpoint's prefix supports a committed-trajectory count. Every complete fresh oracle or step outside that prefix is still independently verified; it does not silently extend the committed trajectory. Inherited timestamps and bytes remain historical, and are not fresh evaluations.

The worker has one new 60-second external budget, including Sage startup and all new work, with no rerun of old controls or solves. Prepared timestamps describe data before serialization, not durable publication. Resource overshoot and raw process termination remain separate from mathematical validity of complete records. Missing or partial work stays incomplete, and pending instrumentation supplies no unsaved certificate.

The independent acceptor has one 120-second alarm covering its verification and exclusive output writing. It refuses an existing output and keeps that output outside the frozen artifact directory. After complete static source review and freeze, root owns the sole invocation:

```sh
uv run --python 3.13.2 python work/direction_kernel_adaptive_accept.py [artifact-directory] [--output acceptance.json]
```

The default input directory is `work/direction_kernel_adaptive_artifact/`; the default output is `work/direction_kernel_adaptive_accept.json`. Acceptance reports exact new and inherited counts, graph and cover certificates, boundary and unfinished scope, and resource observations. It implies no support exhaustion, all-graph exclusion, graph benchmark, nonlinear optimum or automatic selection of another run.
