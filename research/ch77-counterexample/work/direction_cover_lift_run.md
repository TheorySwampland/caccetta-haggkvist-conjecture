# Lifted joint-cover diagnostic protocol

This protocol selects one fresh thirteen-vertex joint adjacency and continuous-cover optimization after the [completed global SAT trajectory](direction_sms_thirteen_result.md). That trajectory returned no full cover below `9/2`, although its cuts preserved the known `13/3` calibration. The present model includes primal covering information throughout graph selection, with the explicit strengthening proved in [the lifting note](direction_cover_lift.md). It revisits the [earlier joint continuous-cover method](direction_separation.md) and credits that method's exact product formulation and support normalization.

The objective from [ENTRY.md](../ENTRY.md) remains a complete finite mother-conjecture counterexample. This diagnostic is a method test within that objective. It is not a replacement target or a claim that thirteen vertices suffice.

## Mathematical specification

All 156 off-diagonal adjacency entries on thirteen labels are free binary variables. Thirteen continuous covering weights and 156 continuous products give 325 variables. Bounds are zero and one. The product inequalities enforce `z_uv = E_uv x_v` at binary adjacency. Every outgoing product row sums to one. The independently reviewed [tight-row normalization](direction_joint_tight.md) preserves each attainable objective threshold over free graphs and smaller supports; it changes the graph through support reduction and does not assert equality feasibility for every fixed graph.

Weights are sorted in decreasing label order by simultaneous vertex relabeling. This imposes no further adjacency ordering at tied weights. Zero weights and sources remain allowed, and every one of the thirteen outgoing demands is retained.

The graph constraints include all 78 digons, 572 oriented triangles and 4,290 oriented four-cycles. Each also has the weighted cycle inequality from the lifting note. The certified bound `tau >= 9/2` at order at most ten supplies `2 W + 7(x_10 + x_11 + x_12) >= 9`. Acyclicity of every four-set supplies `x_4 + ... + x_12 >= 1`. Including twelve ordering rows and the covering ceiling, the model has 10,376 rational constraint rows.

Minimize `W = sum x` subject to `W <= 22/5`. This ceiling lies strictly below the preceding `9/2` platform and above the attainable `13/3` control. Any exact feasible incumbent therefore enters a region not reached by the preceding 64 models. Strictly beating `13/3` is a separate comparison outcome. A cover at most four with actual girth at least five is sufficient for a counterexample. Higher actual girth is evaluated using its own compact expansion and integer CH ceiling.

No graph seed, previous endpoint, degree profile, indegree balance, connectivity condition, fixed positive support, weight spectrum or denominator cap is supplied. No external-loss disjunction from the theory note is implemented. The exact relaxation value of the selected formulation is `117/47`; it remains substantially below four. This is a proved strengthening of the previous bare relaxation at the same order, not a claim of a tight relaxation or faster search.

## Literal calibration

Before the sole optimization call, the worker saves exact literal checks of two complete rational graph assignments. The known thirteen-cycle with steps one, two and three, using weights `1/3`, is evaluated against the target ceiling `22/5`. The known nine-state substituted-five-cycle core, padded by four zero-weight sources and simultaneously relabeled by decreasing weights, is evaluated in the same formulation with the separate control ceiling five. Its full cover is `24/5`. Both controls have tight rows and matching rational primal and dual certificates.

The worker also evaluates the uniform fractional assignment `x=9/47`, `E=z=1/12` against every rational row after relaxing adjacency integrality. Its value is `117/47`. The old uniform assignment `x=E=z=1/12` is retained with every failed row index, with its kind retained in the bound model, rather than being accepted or assigned a predetermined failure count. These literal assignments are not solver starts or target graphs. No fixed-control optimization and no historical mathematical suite is run.

## Execution and provenance

The baseline is commit `2dbf1082ed90d60d0c4cc52fdc378c690680bbf5`. Root verified all 367 source bindings of the preceding audit at that audit's unique introducing commit and current working bytes before new writes, and saved all 82 preceding audit hashes. Historical programs, evidence and audits remain unchanged. Shared current documentation is updated only after the selected work ends.

The new worker, supervisor, independent acceptor, this protocol and the mathematical note receive complete source review before their hashes are frozen. The freeze also binds the inherited cleanup helper, the tight-row proof, the small-order theorem source and receipt, the preceding audit, and the local tools needed for execution. The old proof and native control computations are not replayed. Their historical evidence is credited through the original immutable records.

The supervisor runs through `uv` with CPython 3.13.2. The mathematical worker uses the bound local Sage interpreter and installed SciPy interface to HiGHS. The sparse matrix is built directly from the rational row specification. Floating-point conversion belongs to the numerical search, not the final mathematical certificate.

One target call receives 45 solver seconds. The complete worker lifecycle receives 60 wall seconds including source binding, Sage startup, literal calibration, model construction, optimization, result writing and descendant cleanup. Its archive allowance is 32 MiB, including transient files. The supervisor polls the same process group and records terminal status, actual resource observations, signals, partial files and errors. It does not restart a stopped or slow worker. The inherited cleanup procedure gives TERM one second and KILL/reap two seconds when needed; any lifecycle overshoot is reported rather than hidden.

The solver is requested to use `threads=1` and `parallel=False`, with relative MIP gap zero and console logging enabled. The local SciPy wrapper requires a Boolean parallel option and converts it to HiGHS's string value; the older string `off` would be ignored with a warning in this installation. SciPy's interface warns that the two extra options are forwarded to HiGHS. Warnings and native logs retain their original bytes. Runtime versions, actual options, model hash, complete raw incumbent vector when available, status, message, objective, numerical dual bound, gap and node count are saved. None of the numerical statuses certifies infeasibility or global optimality.

## Independent acceptance

The new acceptor reconstructs the complete rational model, variable maps, cycle enumeration and literal controls without importing the generator. It checks the frozen bindings, archive inventory, execution records and supplied numerical vector before interpreting any graph. Model, runtime and resource acceptance are separate from graph and cover certification.

Only a returned complete integral adjacency that is loopless, sinkless and has girth at least five can trigger fixed-graph exact LP work. At most three PPL solves are selected: a feasible sorted tight-row cover, an ordinary minimum full cover, and its dual. The certificate child has a 60-second process-group allowance including Sage startup and writing. The entire acceptance has a 120-second alarm through exclusive receipt publication and cleanup. Completed vectors and actual call counters are saved as atomic checkpoints; interruption between a return and its checkpoint leaves an unresolved unsaved completion. A missing or failed exact solve is unresolved, not infeasibility. No incumbent means no certificate child and zero PPL calls.

Independent rational checks evaluate the full model at the supplied exact ordered cover, every full outgoing primal inequality, every incoming dual inequality and equal objective values. BFS and Boolean powers separately determine actual girth. Positive-support restriction and sink-component selection retain all corresponding positive outgoing mass. Their transferred covers are only feasible unless separately certified optimal. Primitive integer weights, total order, demand and actual-girth ceiling are checked directly; a prospective counterexample additionally requires complete ordinary graph export and the entry's independent verification before being reported as such.

An ordinary covering certificate can remain mathematically useful if the exact sorted equality-model certificate is missing, but the latter absence prevents claiming that the numerical incumbent passed the full selected model. A partial archive, absent incumbent, timeout or unverified numerical infeasibility does not exclude the target. Saved numerical intermediate objectives without complete graphs are not accepted candidates.

## Allocation and reproduction

This protocol selects one new supervisor invocation and one separate acceptance invocation. It selects no second optimization, seed sweep, neighboring order, longer window or policy change after the result. Completion of the selected allocation leads to a report of the actual outcome, its implications for graph selection, and the independent construction work. The full counterexample objective remains active unless its actual complete witness is obtained and independently verified.

From the research unit, after review and freezing, use fresh paths:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_cover_lift_run.py --freeze <freeze-json> --out <new-artifact-directory>
~~~

The separate acceptance uses:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_cover_lift_accept.py <artifact-directory> --output <new-receipt.json> --certificate-directory <new-sibling-directory>
~~~

The certificate directory is created only when a complete qualifying numerical adjacency triggers exact LP work. Existing evidence paths must never be overwritten. Reproduction is distinct from an automatically selected continuation.
