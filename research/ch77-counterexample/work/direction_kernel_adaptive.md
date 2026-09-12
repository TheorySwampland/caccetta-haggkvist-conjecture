# Adaptive step correction of the global kernel diagnostic

## Status and scope

This is one selected correction before execution. No new worker import, solver call or trajectory has run for this protocol. The [original worker](direction_kernel_global.py), [original protocol](direction_kernel_global.md), accepted artifacts and [step analysis](direction_kernel_step.md) remain immutable. Root launches the correction only after its new worker, supervisor, acceptor and protocols have been read and frozen.

The mother Caccetta–Häggkvist counterexample remains the goal. The measured defect was specific: the accepted first oracle had positive gap 8100, but all seven frozen grid steps failed strict descent. The literal connecting-line cost has strict descent exactly on \(0<\gamma<1/90\). This correction adds a proved step to that grid, retaining the same initial kernel, first oracle, shared-cap domain and extraction rule. It neither supplies a new graph nor asserts that lower weighted return cost implies improved actual girth.

## Unchanged input and domain

Use \(n=10\), cap budget \(W=3\), threshold \(\eta=1/90\), and

\[
P_{ii}=0,\quad P\ge0,\quad P\mathbf1=\mathbf1,\quad
P_{ij}\le x_j\le1,\quad \sum_jx_j\le3,
\qquad
F(P)=4050\operatorname{tr}(P^2)+243000\operatorname{tr}(P^3).
\]

Every kernel row and cap remains free in each new oracle. Caps retain the solver's exact values; there is no column-max normalization, fixed support, incoming balance, degree restriction, reseed or prescribed child. The exact rational primal and dual models, graph evaluation, threshold convention and cover \(z_j=\min(1,x_j/h)\) are reused from the hash-checked original worker.

The correction reads the accepted initial kernel \(P\) from `oracle-0000.json` and its already accepted first gradient oracle \(Q\) from `oracle-0001.json`. It copies those two files byte for byte into the new artifact directory under the names `reused-oracle-0000.json` and `reused-oracle-0001.json`. The old controls, initial solve and first oracle solve are not repeated. Their immutable [acceptance](direction_kernel_global_accept.json), original first-step record and worker result bind this reuse.

The pinned predecessor acceptance hash is `2539a5d27e649a230b800e43b315d922ed4ec43a28182289c961547fa3333dcb`. The reused oracle hashes are respectively `f4ea9bf4b5d38a5e6ac9d89cf77c80d2cc22476f4d168e16e8c9ec24543809eb` and `7aa795bb3fa89beccab86c25c28ded8e63c828e7bfd37d551468962bc18045cd`. The step-analysis hash is `b97c5b4f0c01e42d84b0a0f6375a3c385bc32a255eb2359f2c7d41c5077099c2`. The worker lists and checks every other source and predecessor hash in its literal binding table before importing the original helper module.

## Additional candidate

For a current kernel \(P\), an exact oracle kernel \(Q\), and \(D=Q-P\), write

\[
F(P+\gamma D)=F(P)-\Delta\gamma+b\gamma^2+c\gamma^3.
\]

The coefficients are

\[
\begin{aligned}
\Delta&=\langle\nabla F(P),P-Q\rangle,\\
b&=4050\operatorname{tr}(D^2)+729000\operatorname{tr}(PD^2),\\
c&=243000\operatorname{tr}(D^3).
\end{aligned}
\]

When \(\Delta>0\), let \(C=\max(b,0)+\max(c,0)\), \(M=\max(\Delta,C)\), and \(\gamma_* =\Delta/(2M)\). Add the largest dyadic number \(\widehat\gamma=2^{-k}\le\gamma_*\), with \(k\ge1\). Exact integer comparisons determine \(k\); no floating logarithm is used. The rational bound and its dyadic rounding are both retained.

Since \(0<\widehat\gamma\le\gamma_*\le1/2\),

\[
F(P+\widehat\gamma D)-F(P)
\le-\Delta\widehat\gamma+C\widehat\gamma^2
\le-\frac{\Delta\widehat\gamma}{2}<0.
\]

Thus the dyadic candidate preserves the proved strict-descent guarantee while avoiding insertion of an arbitrary coefficient denominator into every new state. It is not asserted to minimize the cubic. If \(\Delta=0\), no additional candidate is prescribed.

The ordered candidate list is the original seven steps \(1,1/2,\ldots,1/64\), followed by this extra dyadic step when present. Duplicate values remain in the list. Compute every listed cost exactly and select the first occurrence of the smallest value strictly below the current cost. Caps use the same convex coefficient as the kernel. The first reused line has \(\gamma_*=1/182\), so its additional candidate is \(1/256\), which is its sole strictly improving listed candidate.

The first thresholded graph is known from the paper analysis to remain the old digon-containing graph. No graph-gain claim follows from that expected first cost decrease. The finite question is whether subsequent genuinely new accepted kernels and globally optimized oracle directions improve the recorded complete-graph scores within this correction's budget.

## Resource and stopping rule

One new external sixty-second wall budget includes source and predecessor validation, Sage startup, line arithmetic, new primal/dual solves, graph evaluation and snapshot writes. It does not rely on a Python alarm during a C solver call. The supervisor records actual deadline observations and any termination or reaping delay. Runtime paths and the checked Sage/Python identity remain those of the original accepted diagnostic.

At most 23 new gradient oracles are permitted, numbered 2 through 24. There is no control or initial-oracle solve. Thus this correction starts at most 46 LP solves; combined with the six completed predecessor solves, the two batches start at most 52. Together they contain the original one control oracle and at most 25 target oracles, of which at most 24 are gradient oracles.

The correction evaluates at most 24 candidate lists, each with seven original-grid costs and at most one extra safe cost. It evaluates at most 23 new oracle kernels and 24 accepted mixture kernels, each decoding the complete raw and threshold graphs. Reused oracle graph evaluations are read from the accepted records, not rerun. New and cumulative counters distinguish these operations.

After each complete new oracle-kernel or accepted-state evaluation, compute the least common multiple of all denominators in its \(P\) entries and cap vector \(x\). Record that exact denominator and its bit length. If the length exceeds 8192, retain the completed object and stop normally before any further LP. A valid weighted counterexample witness takes priority over this guard and is never discarded. One point crossing the boundary may therefore be fully archived. The guard concerns kernel and cap denominators; it is not a global bound on every intermediate coefficient.

Python's decimal integer-string conversion limit is explicitly disabled in the new worker and acceptor so that exact cubic coefficients and boundary records can be serialized. This does not remove the external wall deadline or the kernel-denominator guard. The setting is recorded in runtime metadata; frozen original helpers are not changed.

Other stopping reasons are a weighted counterexample witness, no strict decrease among the prescribed candidates, completion of gradient oracle 24, a resource interruption or a failed exact check. A positive-gap candidate list must contain the proved strict step; failure of that check is an implementation error, not a stationary result. A weighted witness triggers root's separate exact expansion and acceptance work. No run flag by itself claims the full goal complete. No further continuation is automatically selected.

## Artifact interface

The new worker owns `direction_kernel_adaptive.py` and this protocol. Its CLI is `--output-dir <directory> --expect-source-sha256 <hash> --expect-protocol-sha256 <hash>`. The independent supervisor creates a fresh directory and owns `supervisor.json`, logs and `terminal.json`. It imports no mathematical worker. The new acceptor may reuse hash-checked independent mathematical helpers, but runs no solver and does not replay the old controls or archive acceptance.

All new worker records have schema `kernel-adaptive-v1` and the original exact rational serialization. The two reused oracle copies retain their original bytes and original schema. New records keep `record_prepared_monotonic_seconds`; this is a preparation timestamp, not an asserted exact publication time.

* `manifest.json` and `runtime.json` bind the new worker/protocol, frozen helpers, input hashes, constants, runtime identity, dyadic rule and denominator guard.
* `reuse.json` has `source_bindings`, `predecessor_acceptance`, `historical_counts`, `copied_oracles`, `initial_state_sha256` and `first_oracle_state_sha256`. Its predecessor object has `file`, `sha256` and status `ACCEPTED`. Each copied oracle reference has `file` and `sha256`.
* The first new record `step-0001.json` references `reused-oracle-0001.json`. No new `oracle-0000.json` or `oracle-0001.json` is created. New `oracle-0002.json` through `oracle-0024.json` otherwise retain the original oracle-record structure and exact primal/dual certificates.
* Each new step has `cubic` fields `gap`, `b`, `c`, `positive_remainder_bound`, `max_bound`, `safe_gamma`, `safe_dyadic_gamma` and `dyadic_exponent`, plus the three trace products used for the quadratic and cubic coefficients. Its `candidate_trials` contain `kind`, `gamma`, `trace_two`, `trace_three` and `F`, with grid entries first. It retains the chosen step, accepted state and graph evaluation only when strict descent occurs.
* Every evaluated new kernel adds `state_denominator`, with integer-string `common_denominator` and integer `bit_length`, to its existing evaluation object. A denominator stop identifies the retained record in `denominator_boundary_record`.
* `progress.json`, `checkpoint.json`, `worker-result.json` and any `worker-error.json` retain the original lifecycle conventions. Initially the current state is reused \(P\), `last_complete_oracle` refers to reused \(Q\), and `last_commit` refers to `reuse.json`. Completed orphan oracle records remain valid candidates even without a committed next step.

The original counter names now count correction-only work. Two new counter names are `safe_cost_evaluations` and `coefficient_calculations`; `dyadic_cost_evaluations` counts only the original seven-grid evaluations. Every new top-level record also carries `cumulative_counts`, adding the pinned historical counts and treating absent historical new-counter fields as zero. The historical counts are LP started/completed 6, certified oracles 3, target oracles 2, gradient oracles 1, grid costs 7, kernel evaluations 7, graph evaluations 14, and accepted steps 0.

Writes preserve the original fsynced temporary-file and atomic-publication rules. Reused oracle copies use the same exclusive atomic publication but preserve their exact old bytes. The independent acceptor checks source and input bindings, reused state identities, new oracle certificates, cubic coefficients, dyadic maximality, every candidate and tie, graph extraction, denominator guards, record chain and both counter scopes. Mathematical validity of a complete record remains distinct from its measured completion time or the scope of an interrupted transition.
