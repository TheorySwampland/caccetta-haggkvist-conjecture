# Complete half-integral dual initialization

## Selected development

The [packing-initialized diagnostic](direction_cover_packing_result.md) eliminated integral rejecting duals, but all 64 returned graphs still failed the selected covering gate. Its dominant fractional pattern admits a stronger five-owner half-integral certificate, while its best known seven-cycle core admits a seven-owner half-integral certificate. The next selected diagnostic supplies the complete half-integral rejection family at initialization, through shared row-intersection variables. It does not expand the eighteen observed coefficient patterns independently or load any old graph or cut.

Root selects one fresh ten-label run with every off-diagonal arc free, all outgoing rows nonempty and all digons and triangles excluded. The strict full-cover target remains `tau<10/3`. At most 64 graph/oracle pairs, 64 SAT queries and 128 exact PPL LP solves are allowed, under the unchanged 60-second supervised worker limit and 32 MiB artifact cap. There is no fixed primal denominator, incoming-degree condition, graph symmetry or prescribed positive support.

This note combines the mathematical specification and run protocol. The [worker](direction_cover_half.py), [supervisor](direction_cover_half_run.py) and [independent acceptor](direction_cover_half_accept.py) are source derivatives of their frozen packing predecessors. The broader mother-conjecture goal and independent source lane remain active; this finite diagnostic does not redefine the objective.

## Complete coefficient reduction

For a loopless sinkless adjacency `E`, let a feasible outgoing-cover dual satisfy

\[
y\ge0,\qquad E^{\mathsf T}y\le\boldsymbol1.
\]

Every coordinate satisfies `y_u<=1`, since row `u` has a destination whose column constraint includes it. Thus a half-integral feasible dual has only the values `0,1/2,1`. Its mass is a multiple of `1/2`, so rejection of the strict `10/3` gate requires mass at least `7/2`.

If such a vector has larger mass, decrease positive coordinates in steps of `1/2` until the mass is exactly `7/2`. Coordinatewise decrease preserves dual feasibility. Decreasing a unit coordinate to one half is allowed; there is no parity gap. Let `H` be the unit owners and `L` the half-unit owners of this reduced vector. They are disjoint and satisfy

\[
2|H|+|L|=7.
\]

The possibilities `(abs(H),abs(L))` are `(0,7)`, `(1,5)`, `(2,3)` and `(3,1)`. In the last case dual feasibility says precisely that the four positive outgoing rows are pairwise disjoint: every pair contains at least one unit owner. Therefore that case is already excluded by the complete four-owner packing family.

For each of the other three cases, a destination overloads the dual exactly when either two selected owners share it and at least one of them is in `H`, or three owners from `L` share it. Define `R_ab` to mean that owners `a,b` share some destination and `T_abc` to mean that all three owners share some destination. The required cut is

\[
\bigvee_{\substack{\{a,b\}\subseteq H\cup L\\\{a,b\}\cap H\ne\varnothing}} R_{ab}
\quad\lor\quad
\bigvee_{\{a,b,c\}\subseteq L}T_{abc}.
\tag{1}
\]

All 120 choices with `(0,7)`, all 1,260 choices with `(1,5)` and all 2,520 choices with `(2,3)` are retained. Along with the 210 four-owner packing constraints, this is exactly the condition that no feasible half-integral dual has mass at least `10/3`. It is necessary for the full-cover gate, without claiming equivalence to that gate: general feasible duals need not be half-integral.

The preceding five-owner strengthening is one member of `(2,3)`. Its proof shows why optimal-dual coefficient complexity can be unnecessary for a strong rejection cut: a lower-mass dual can cut more graphs while still rejecting the target threshold. No conclusion about lower primal cover or the old graph's optimum follows. The new initialization does not restrict later exact PPL duals to this coefficient set.

## Shared incidence representation

The arc variables are the original ordered off-diagonal pairs, numbered 1 through 90. Auxiliary variables follow these exact blocks:

| Variable | Meaning | Count | Number |
| --- | --- | --- | --- |
| `q_abv` | `E_av AND E_bv`, `a<b`, `v` outside the pair | 360 | 91–450 |
| `R_ab` | OR of the eight corresponding `q_abv` | 45 | 451–495 |
| `t_abcv` | `q_abv AND E_cv`, `a<b<c`, `v` outside the triple | 840 | 496–1335 |
| `T_abc` | OR of the seven corresponding `t_abcv` | 120 | 1336–1455 |

Owner pairs and triples are lexicographic; eligible destinations are ascending. Each conjunction `z <-> (x AND y)` uses the three clauses `[-z,x]`, `[-z,y]`, `[z,-x,-y]`. Each disjunction `z <-> OR(x_i)` uses `[-z,x_1,...,x_k]` and every `[-x_i,z]`. These are equivalences in both directions. In particular, the existing canonical pair conjunction makes the shorter definition of `t` exactly equivalent to the conjunction of its three original arcs.

Every complete arc assignment therefore has a unique extension to all auxiliaries. Their shared definitions impose no graph restriction by themselves. Destinations belonging to other owners of a cut remain eligible; only owners of the individual conjunction are excluded because self-loops are absent.

The base CNF has these blocks in order:

| Block | Clause count | Literal count |
| --- | --- | --- |
| Nonempty rows, digons and oriented triangles | 295 | 900 |
| Pair-destination conjunctions | 1,080 | 2,520 |
| Pair intersections | 405 | 1,125 |
| Triple-destination conjunctions using canonical pairs | 2,520 | 5,880 |
| Triple intersections | 960 | 2,640 |
| Four-owner packing, six `R` literals each | 210 | 1,260 |
| `(0,7)`, thirty-five `T` literals each | 120 | 4,200 |
| `(1,5)`, five `R` and ten `T` literals each | 1,260 | 18,900 |
| `(2,3)`, seven `R` and one `T` literal each | 2,520 | 20,160 |
| Total | 9,370 | 57,585 |

Within each half-integral block, enumerate `H` lexicographically and then `L` lexicographically from the remaining owners. Within a clause, list the eligible pairs from the sorted union `H union L`, then the triples from `L`. This determines the literal CNF without sorting away duplicates or changing its order.

The initial variable count is 1,455. Later general-dual cuts retain the predecessor's exact maximal-false-subset column encoding, with selectors starting at `1456+10*k` for zero-based round `k`. Its ten all-column selectors never overlap the shared initialization variables.

## Control and independent verification

Only two complete literal initial-model assignments are evaluated before target querying. The seven-cycle with steps one and two, padded by three duplicate-row sources, has girth four and satisfies the old four-owner packing conditions. It fails the new family because its original seven rows send at most two arcs to any destination. The ten-cycle with steps one, two and three has girth four, and uniform primal and dual weights `1/3` give its exact full cover `10/3`. Weak duality prevents a feasible half-integral dual of mass `7/2`, so it passes the new initialization. It is a positive control for this relaxation, with equality rather than strict improvement at the target gate.

No old standalone AND fixture is replayed, and neither control calls SAT or LP. The worker records the full deterministic auxiliary assignment and every violated clause. Both controls satisfy every base clause before index 5,470; only new half-integral clauses may fail. They are controls and are not supplied as solver seeds.

The independent acceptor reconstructs the full formula and variable maps. It checks every pair conjunction on eight assignments; every triple-destination conjunction on sixteen assignments to its three original arcs and output, with its canonical pair value derived independently; every pair-intersection equivalence on 512 assignments; and every triple-intersection equivalence on 256 assignments. Every saved graph also receives direct checks of all 210 packing constraints and all 3,900 half-integral cuts, independently of the auxiliary SAT values. All new general-dual column encodings retain their complete local truth-table checks.

The remaining acceptance pipeline is unchanged: full CNF and native SAT assignment binding; exact nonnegative primal/dual feasibility and equal objective; independent BFS and Boolean girth; positive-support induction with inherited feasible weights; primitive clone order, actual minimum outdegree and counterexample predicate. No graph is selected merely because one optimum has a particular support. The [acceptance protocol](direction_cover_half_accept.md) fixes one invocation with its own 120-second alarm including output writing.

## Resource and provenance

The supervisor retains the already reviewed process-group lifecycle, with source validation, Sage startup, literal controls and all worker activity inside the 60-second allowance. The 32 MiB artifact cap is sampled while the worker lives; observation overshoot and cleanup are reported explicitly. A live execution handle is polled to terminal, never restarted because of an observation timeout. Final inventory and serialization occur after worker termination.

Stop at the first full-cover improvement or compact counterexample predicate, a non-SAT or invalid return, the prescribed 64 pairs, or a supervised limit. Proof logging remains disabled: a solver UNSAT without a separately checked proof is not an exclusion. The stricter initialization preserves the selected full-cover gate, and does not supply complete coverage for opportunistic higher-girth or other induced-support witnesses.

The nine source bindings are this combined note, the new worker, supervisor, acceptor and acceptance protocol, the old packing worker and acceptor, the preceding packing result, and unchanged `direction_kernel_global_run.py` cleanup helper. The three tool bindings remain the Sage launcher, Sage Python and CaDiCaL. The baseline is `a01b41383c6f6ae0966d66bcea6fe1d74153f6b1`; all 75 historical output audits retain their bytes.

The freeze schema is `ch77-cover-half-freeze-v1`. Parameters are `n=10`, `threshold="10/3"`, `max_rounds=64`, `worker_wall_seconds=60`, `artifact_byte_cap=33554432`, `packing_owner_count=4` and `half_integral_dual=true`.

From the research unit, root owns the sole invocation after complete source review and freeze:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_cover_half_run.py --freeze <reviewed-freeze-json>
~~~

No follow-up limit increase or second run follows automatically. Actual outcome and any evidence-supported next allocation will be recorded separately.
