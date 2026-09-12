# Global kernel and shared-cap diagnostic

## Status and objective

This is the selected protocol before execution. The worker has not been imported, built or run for this note. Its source and this protocol must be frozen and bound by the independent supervisor and acceptor before the single invocation. The objective in [ENTRY.md](../ENTRY.md) remains a complete mother Caccetta–Häggkvist counterexample. A partial covering improvement is evidence about this method, not completion of that objective.

The selected change is an executable update of every stochastic row and every shared destination cap, with exact extraction of a graph and a feasible outgoing cover. The basic kernel–cover equivalence is already in [Stochastic factorization](direction_stochastic_factor.md); no new representation claim is made. The [rounding and extraction note](direction_kernel_rounding.md) supplies the corresponding support, threshold and covering proofs. This diagnostic does not use its separate 77-state projected method or probabilistic rounding construction.

Earlier [fixed-girth fractional search](fractional_search.md) evaluated covers after graph changes, while [joint adjacency and cover optimization](direction_separation.md) exposed a weak adjacency-product relaxation. Fixed-weight row knapsack would still treat shared mass as fixed during an owner update. The present oracle instead changes all rows and their common column caps simultaneously. It has no supplied adjacency, prescribed child, cycle order, degree regularity, incoming balance, positive support size or fixed weight catalogue.

## Exact domain

Fix \(n=10\), \(W=3\), and \(\eta=1/90\). Choose a rational nonnegative matrix \(P\) and rational caps \(x\) satisfying

\[
P_{ii}=0,\qquad \sum_{j\ne i}P_{ij}=1,\qquad
0\le P_{ij}\le x_j\le1,\qquad \sum_jx_j\le3.
\]

There are 90 off-diagonal kernel variables and ten cap variables. This feasible polytope is nonempty, for example at \(P_{ij}=x_j=1/9\) off the diagonal; that uniform point is not supplied as an initial state. The support of every feasible kernel is a complete sink-free graph with ordinary feasible cover \(x\). No claim is made that this reformulation removes the nonconvex return condition or strengthens the old linear relaxation.

The fixed polynomial cost is

\[
F(P)=4050\operatorname{tr}(P^2)+243000\operatorname{tr}(P^3)
=\frac{\operatorname{tr}(P^2)}{2\eta^2}
+\frac{\operatorname{tr}(P^3)}{3\eta^3}.
\]

Every term is nonnegative. Thus \(F(P)=0\) means that the raw support has no digon or triangle; with its cover of mass at most three, this would give a weighted mother-counterexample witness. Positive cost, even very small cost, never certifies raw support girth.

## Exact oracle and certificate

For a nonnegative rational cost array \(c_{ij}\), minimize

\[
\sum_{i\ne j}c_{ij}P_{ij}
\]

over the entire displayed polytope. The worker obtains an exact PPL primal solution and separately solves the following dual. Use nonnegative row prices \(\lambda_i\), capacity prices \(a_{ij}\), a mass price \(\mu\), and upper-cap prices \(\nu_j\):

\[
\lambda_i-a_{ij}\le c_{ij},\qquad
\sum_{i\ne j}a_{ij}\le\mu+\nu_j.
\]

Maximize

\[
\sum_i\lambda_i-3\mu-\sum_j\nu_j.
\]

For every feasible primal and dual,

\[
\begin{aligned}
\sum_i\lambda_i
&=\sum_{i\ne j}\lambda_iP_{ij}\\
&\le\sum_{i\ne j}c_{ij}P_{ij}+\sum_{i\ne j}a_{ij}P_{ij}\\
&\le\sum_{i\ne j}c_{ij}P_{ij}+\sum_jx_j(\mu+\nu_j)\\
&\le\sum_{i\ne j}c_{ij}P_{ij}+3\mu+\sum_j\nu_j.
\end{aligned}
\]

The standard equality-row dual initially permits unrestricted \(\lambda_i\). When \(c\ge0\), replacing a negative \(\lambda_i\) by zero preserves every arc inequality, since \(-a_{ij}\le0\le c_{ij}\), and does not lower the objective. Consequently nonnegative row prices lose no optimal value. Compact primal feasibility and ordinary finite linear-program duality give attaining certificates. For the three-state control, replace the budget coefficient three by \(3/2\).

The worker and independent acceptor check every rational primal and dual inequality and exact equality of their objectives. The resulting objects are called oracle kernels or oracle solutions. Vertex status is not independently certified and is not needed by the method. No numerical objective or solver status alone is accepted as optimality evidence.

## Initialization and update

For each ordered pair \(i\ne j\), initialize the linear cost with

~~~text
1 + int(SHA256("kernel-global/20260913/{i}/{j}")[:4], 16)
~~~

The text uses decimal labels, ASCII encoding and the first four hexadecimal digest characters. Put \(c_{ii}=0\). This deterministic nonnegative cost rule supplies no graph or covering vector. The initial exact oracle solution is the first complete state. Its cost matrix and hash are retained. The solver may choose among equal optima; no uniqueness claim or repeated solve to select another optimum is made.

At a current state \((P,x)\), compute the off-diagonal gradient

\[
c_{ij}=8100P_{ji}+729000(P^2)_{ji},\qquad i\ne j.
\]

All these costs are nonnegative. The next oracle jointly returns \((Q,y)\). Its exact first-order gap is

\[
\Delta=\sum_{i\ne j}c_{ij}(P_{ij}-Q_{ij})\ge0.
\]

Retain and evaluate the complete oracle kernel, even when its full-step polynomial cost is worse. Unless that object yields a weighted counterexample witness, evaluate precisely the seven rational mixtures

\[
(P_\gamma,x_\gamma)=((1-\gamma)P+\gamma Q,(1-\gamma)x+\gamma y),
\qquad
\gamma\in\{1,1/2,1/4,1/8,1/16,1/32,1/64\}.
\]

Choose the mixture with strictly smallest \(F\) below the current value. Break equal minimum values by the displayed order, so the larger step is preferred. If no mixture strictly improves, stop with `dyadic_grid_stall`. Record whether \(\Delta=0\); a positive-gap grid stall does not imply first-order stationarity. Even a zero gap is not a global minimum certificate for the nonconvex cost.

Only the oracle kernel and an accepted mixture receive complete raw and threshold graph evaluations. Unchosen mixtures receive exact second-trace, third-trace and cost calculations only. There is no additional graph optimizer, covering LP, induced-support reoptimization, rounding trial, seed restart or parameter change.

## Extraction and interpretation

For each evaluated kernel, keep every arc with \(P_{ij}>0\) in its raw graph. Separately keep exactly the arcs with \(P_{ij}\ge\eta\) in the threshold graph, including equality. Define

\[
h=\min_i\sum_{j:P_{ij}\ge\eta}P_{ij},\qquad
z_j=\min\{1,x_j/h\}.
\]

The worker retains the full graph, all original row data, \(h\), the uncapped vector \(x/h\), and the canonical capped vector \(z\). These are feasible covers, not asserted optima. Since each discarded entry is strictly below \(\eta\), every retained row has transition mass greater than \(1-9\eta=9/10\); in particular \(h>0\), so this extraction always leaves nonempty rows.

The canonical cover has total mass strictly below \(10/3\). If the threshold graph has girth at least four, that is a partial improvement against the ten-state comparison \(C_{10}(1,2,3)\), whose ordinary cover is \(10/3\). This comparison does not assert an improvement over every degree-matched expanded graph. If the actual graph girth exceeds one plus its feasible cover mass, or equals that integer boundary, the exact condition is instead \(\sum z_j\le g-1\), which yields a mother-counterexample witness.

The sufficient trace gate is

\[
\operatorname{tr}(P^2)<2\eta^2,\qquad
\operatorname{tr}(P^3)<3\eta^3.
\]

It excludes a retained digon or triangle because such a cycle contributes at least the corresponding bound to the trace. In particular \(F(P)<1\) suffices. Actual BFS on the complete extracted graph may establish girth four before these sufficient bounds hold.

A strict interior mixture has positive support equal to the union of the two endpoint supports. Its raw support girth therefore cannot improve on that of the current kernel. The algorithm relies on exact endpoints and threshold extraction to obtain different short-cycle structure, and charges discarded transition mass through \(h\). A lower polynomial cost alone is never called a girth gain. The controls explicitly exhibit a lower cost accompanied by worse raw girth.

The complete raw or threshold graph is tested against its actual girth and feasible cover mass. Zero cover coordinates have no incoming arc; deleting those source vertices preserves all surviving covering demands and all cycles. A qualifying witness records that positive support, exact integer multiplicities after denominator clearing and common-factor removal, its actual weighted minimum outgoing degree, expanded order and exact ceiling comparison. The worker stops, but does not claim that an explicit expanded graph has already been generated or independently accepted. Root completes that required construction and acceptance next.

## Minimal control

The controls run once, before the target, in the same Sage worker and inside the same external sixty-second budget.

The only control LP uses three vertices, budget \(3/2\), and off-diagonal costs

\[
(c_{01},c_{02},c_{10},c_{12},c_{20},c_{21})=(0,2,0,3,1,0).
\]

Its unique feasible kernel has every off-diagonal entry \(1/2\) and every cap \(1/2\), so the optimum is three. The explicit dual \(\lambda=(5,6,1)\), \(\mu=6\), \(\nu=0\), with capacity prices \((5,3,6,3,0,1)\) in the same order, also has value three. Any exact optimal dual returned by the solver is accepted. This checks rational caps and a substantive shared-budget constraint, rather than only a fixed graph with uniform integral prices.

The first pure arithmetic control has labels \((a_0,a_1,a_2,a_3,u,v)=(0,1,2,3,4,5)\), rows

~~~text
[[1,4], [2,5], [3,5], [0,4], [1,5], [3,4]]
~~~

and weights \((1-\varepsilon)^4,\varepsilon,\varepsilon\), where \(\varepsilon=1/100\). Put \(P_{ij}=x_j\) on these arcs and zero elsewhere. Every row is tight. Its second and third traces are \(2\varepsilon^2\) and \(6\varepsilon^2(1-\varepsilon)\). At threshold \(\varepsilon\), equality retains the short arcs, girth is two and \(h=1\). At threshold \(2\varepsilon\), girth is four, \(h=99/100\), and the canonical cover is \((1,1,1,1,1/99,1/99)\). This checks both the boundary convention and the cost of deletion.

The second pure arithmetic control uses a directed three-cycle permutation kernel and its reverse, with caps all one. Each endpoint has girth three and cost 729000. Their midpoint has girth two but cost 188325. This checks the support-union issue and the distinction between cost and actual girth. These known controls are never construction parents and do not calibrate a line search against a desired child.

## Resource and stopping rule

The separate standard-library supervisor launches the worker under Sage's Python in a new process group. Its one sixty-second wall deadline includes Sage startup, the three controls, all primal and dual solves, exact arithmetic, graph evaluation and artifact writes. At its first scheduled observation of the deadline it sends SIGTERM to the process group, waits at most one additional second, then sends SIGKILL if necessary. It records actual observations, signals and elapsed time rather than asserting instantaneous interruption. A Python alarm is not used to interrupt a C solver call. The independent acceptor uses the unit's pinned Python and imports neither this worker nor Sage.

The worker uses the preflighted SageMath 10.9, released 2026-05-04, through `/usr/local/bin/sage`; the observed Sage Python is 3.14.3. Before solving, the worker records and checks that Python version and executable SHA-256 `8613b82ac3d429b4ee02d03200da80a1a863b903b71cd54e9bbe65ae6bff3f78`, then records and checks the loaded Sage version and release date. The supervisor and independent acceptor use the unit's pinned Python 3.13.2. Environment paths are `DOT_SAGE=/private/tmp/ch77-kernel-sage`, `UV_CACHE_DIR=/private/tmp/ch77-uv-cache`, and `PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache`. Historical Sage Python version strings from other runs are not substituted.

The target allows one initial oracle and at most 24 gradient oracles. With the single control oracle and separate primal and dual solves, this is at most 52 LP solves in the whole worker. There are at most 168 dyadic cost evaluations. There are at most 25 target oracle-kernel evaluations and 24 accepted-mixture evaluations, each decoding a raw and a threshold graph. The two pure control suites evaluate five kernels and ten graphs. Thus the complete maximum is 54 kernel evaluations and 108 decoded graph evaluations. Actual started and completed counts are recorded separately, including partial work before an interruption.

Stop on the first weighted counterexample witness, a dyadic grid stall, the 24-gradient-oracle limit, an external resource interruption, or a failed exact check. A failure or interruption is not mathematical infeasibility. No larger order, additional seed, adjacent threshold or continuation is automatically selected.

## Artifact and atomic commitment

Every rational is serialized as canonical `str(Fraction)`: integers are strings such as `"0"`, and nonintegers are strings such as `"1/2"`. Kernel and cost matrices include their zero diagonals. Logical-object hashes use ASCII JSON with sorted keys and compact separators; file hashes cover the complete indented, newline-terminated bytes.

The worker accepts `--output-dir <run-directory>`, `--expect-source-sha256 <hash>` and `--expect-protocol-sha256 <hash>`. It checks its source and protocol hashes before starting. The supervisor creates a fresh run directory and owns stdout, stderr and `terminal.json`; the worker refuses an existing manifest or checkpoint.

* `manifest.json` binds the worker and protocol, exact constants, initial cost rule and matrix, Python identity and the external-limit requirement. It is written before importing Sage. `runtime.json` records the loaded Sage version afterward.
* `progress.json` reports an uncommitted stage, current oracle and solve role, elapsed time and started/completed counts. It never proves that an interrupted oracle or transition finished.
* `controls.json` contains the full rational control certificate and both pure control suites. It is committed only when all controls pass.
* `oracle-0000.json` through `oracle-0024.json` retain each complete target cost array, input state, rational primal/dual certificate, returned-state hash and raw/threshold graph evaluation. A complete oracle can exist without a subsequent step; its candidate and optimality certificate remain reviewable, but it is not an accepted transition.
* `step-0001.json` through `step-0024.json` reference the oracle and previous commit, bind the input state, save all seven exact dyadic costs, the gap and chosen step, and retain the accepted state and its evaluations when strict descent exists.
* `checkpoint.json` is replaced atomically after controls, the initial state, a complete step or a terminal decision. It records the current accepted state, hashes of complete records, counters and any stopping candidate. A newer complete oracle can legitimately lie beyond the last accepted checkpoint.
* `worker-result.json` records normal worker completion. A Python exception instead writes `worker-error.json`; an externally killed worker may produce neither. The supervisor's terminal record distinguishes those cases and preserves the last committed snapshot.

Each artifact records the absolute monotonic time at which its complete record data were prepared, before serialization, and the manifest also records the worker's absolute monotonic start. These timestamps permit comparison with the supervisor deadline; they are not claimed to be exact filesystem publication times. Each artifact is first written to a task-local temporary file and fsynced. Immutable records are installed by an atomic link that refuses replacement; mutable progress and checkpoints use atomic replacement. Interrupted temporary files are not accepted as records. The supervisor does not overwrite mathematical artifacts or promote uncommitted progress into a result.

The independent acceptance must reconstruct costs, derivatives, all oracle inequalities and objective equalities, every dyadic cost and tie decision, each accepted transition, graph thresholds, capped covers, actual girths and any denominator-cleared witness. It also checks the complete-record chain, control scope, stopping decision and counts. No independent solver rerun is needed for an oracle certified by matching rational primal and dual values.
