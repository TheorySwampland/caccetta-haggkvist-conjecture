# Thirteen-vertex generation result

The [frozen global diagnostic](direction_sms_thirteen.md) completes all 64 selected rounds and passes [independent acceptance](direction_sms_thirteen_accept.json). Every full graph has girth five. The smallest full outgoing cover remains `9/2`; no generated graph reaches the literal control's `13/3`, the structural diagnostic below `9/2`, or the counterexample gate at four. The mother-conjecture counterexample objective remains active.

The output contains larger strongly connected positive supports, but neither support size nor a new rational denominator by itself establishes a competitive new core. The final necessary-condition formula still admits the known control, including after the last unqueried cut. This is evidence about the selected generation trajectory, not an exclusion of the thirteen-vertex domain.

## Accepted execution

Baseline commit is `291c46c781a46599b82acd8ab3e46ce7cf527d86`. The [freeze](direction_sms_thirteen_freeze.json), SHA-256 `6664ebd65dbbcb75ab25f84097c6bf0a06c5fdba3609c94255f1c4402e2709b5`, binds seven sources, five unchanged tools and the one inherited native-control receipt. The initial formula has all 156 off-diagonal arcs free, 1,092 variables, 9,750 clauses and 40,716 literals. No previous endpoint, fixed adjacency, degree profile or positive support is imposed.

One supervised invocation makes 64 native SAT calls, 128 exact PPL solves, 64 matching primal/dual pairs and 64 rational cuts. Every native result is SAT. The worker returns `ROUND_LIMIT` normally; its supervisor returns `WORKER_EXITED` with worker code zero. Lifecycle time is 28.765236292034388 seconds within the selected 60-second allowance, including binding validation, Sage startup and cleanup. There is no timeout, storage-cap observation, restart, external interruption, remaining process group or supervisor error.

The archive contains 330 files and 13,687,170 bytes including its terminal record. Peak observed storage is 14,083,128 bytes, including transient CNFs, below the 32 MiB allowance. The [terminal](direction_sms_thirteen_artifact/terminal.json) has SHA-256 `4c7ed17d5a938848efdf81fda05f7a7bc743f46a34d963ae2efd0c5dbe2502e0`. Native output retains its original bytes.

The sole independent acceptance takes 3.862719291995745 seconds before serialization; its 120-second alarm includes exclusive receipt writing. It invokes no solver or optimizer. It reconstructs 64 supplied CNFs, validates 64 complete signed models and graph records, proves 64 full-cover optima by matching rational certificates, and checks all 64 rational cuts. Additional checks cover 43,722 symmetry witnesses, 389,376 weighted-column assignments, 82,368 target five-owner sets, 6,864 conjunction assignments, 319,488 disjunction assignments and 64 positive-support SCC extractions. Receipt SHA-256 is `b7dd62b88de77b167a3f1535182a84638efd40a38700be690777626c6f1fa639`.

The new literal controls also pass their exact intended checks: `C13_step123` has girth five and cover `13/3` and satisfies initialization; the padded five-cycle has girth five and cover five and violates nine five-owner clauses. Each complete assignment contains 1,092 variables. These two controls require no SAT or LP call and do not seed the target. The old four-vertex native control and historical mathematical suites are not replayed.

## Graph and cover

| Exact full cover | Occurrence |
| --- | ---: |
| `9/2` | 13 |
| `19/4` | 1 |
| `24/5` | 45 |
| `29/6` | 1 |
| `34/7` | 1 |
| `44/9` | 1 |
| `49/10` | 1 |
| `5` | 1 |

Every full graph and selected positive support has actual girth five. Full arc counts range from 26 through 58. Positive support orders are nine in 51 rounds, ten in seven rounds and eleven in six rounds. Every selected positive support is itself one strongly connected component; these larger supports are not acyclic padding. Each transferred support cover is feasible, but the frozen acceptance does not assert that it is optimal.

The eleven-vertex supports occur in rounds 3, 12, 32, 35, 42 and 55, with transferred masses `29/6`, `19/4`, `24/5`, `5`, `49/10` and `34/7`, respectively. All primitive support expansions have their CH ceiling equal to the actual girth, so none is a counterexample. The extra denominators and larger support sizes do not improve the best value.

The separately reviewed [support analysis](direction_sms_thirteen_structure.md) explains much of this apparent growth. All seven ten-vertex supports and the eleven-vertex support in round 35 have covering reductions to the familiar nine-vertex five-cycle-with-substituted-five-cycle core, with exact optimum `24/5`. In particular, round 7's transferred `44/9` and round 35's transferred five exceed their support optima. Round 12 has a dominated duplicate outgoing row; deletion preserves cover but only the range `9/2` through `19/4` is established. Rounds 3 and 32 receive exact adjacency descriptions without support-optimality claims. For rounds 42 and 55, the saved full dual is zero outside the support, giving matching restricted certificates and exact support optima `49/10` and `34/7`.

These are additional paper consequences of complete row comparisons, column-containment transfers and displayed rational certificates. Root and an independent reviewer read the proofs against the saved rows. One additional read-only invocation compares six fixed hand-supplied descriptions with the saved supports; all pass. It is a supplied-map comparison, with no permutation search or optimization. Its inline source remains in the tool-call record and no separate timer is instrumented; the tool wrapper reports 0.1 seconds. The frozen acceptance remains unchanged and does not acquire these later support-optimality claims. No full graph or nine-vertex support census is asserted.

## Unqueried endpoint

The final native query is round 63. It includes 63 preceding cuts and has 1,911 variables and 22,981 clauses. Its newly produced cut adds thirteen selectors and 105 clauses. The resulting 1,924-variable, 23,086-clause conjunction has not been sent to the native solver. The completed round cap is not exhaustion or UNSAT.

One separately reviewed [literal endpoint checker](direction_sms_thirteen_endpoint.py) performs an additional direct certificate check, without a solver, LP solve, graph generation or girth replay. It uses the already accepted control assignment and extends it to all 64 cut-selector blocks. For a normalized cut with coefficients `a` and denominator `D`, three outgoing arcs at each control vertex imply

\[
\sum_{v=0}^{12}\sum_{u\to v}a_u
=3\sum_{u=0}^{12}a_u
\ge\frac{27}{2}D>13D.
\]

At least one column therefore exceeds `D`; its selector can be true and the others false. This works for every archived cut because all rejecting dual masses are at least `9/2`. The same averaging argument applies in every labeling to every three-outregular graph on thirteen vertices. Thus this entire hard-girth subdomain survives the 64 rational cuts, rather than only one specially labeled example.

The [saved endpoint certificate](direction_sms_thirteen_endpoint.json) contains a complete 1,924-literal model and an overloaded-column witness for each cut. The checker reconstructs and directly evaluates all 23,086 clauses. Its reconstructed 605,615-byte CNF has SHA-256 `c0e7cca2eaf848dcf25a6bbd5080416dca9ca6fc54273ff371e1438439eb481a`; certificate SHA-256 is `bc2736573e0916c097c1196c0d20b99bcbb8e3819eb54078ab60f6f3957c24b8`. The one check takes 0.07338708295719698 seconds before serialization under a 30-second alarm including writing.

This proves satisfiability of the exact base-plus-64-cuts necessary-condition formula. It includes no native symmetry clauses and makes no claim that the literal labeling is canonical. The control's cover is `13/3>4`, so this is not a certificate for the counterexample target. Reproduce the additional check with a new output path:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_sms_thirteen_endpoint.py --output <new-certificate-json>
~~~

## Independent source and direction

The independently conceived source brief uses all acyclic orientations of a connected simple undirected graph on at least two vertices, with every legal source-to-sink reversal as an update. Its edge-count proof shows that every closed walk has length divisible by the underlying order; topological sweeps attain that order. Disjoint full outgoing neighborhoods of the sweep states provide the corresponding integral covering obstruction.

A narrow comparison identifies an exact repetition of [the existing asynchronous source-flip construction](direction_new_mechanism.md): the state set, complete updates, retained demands and componentwise conclusion `g=h, tau>=h` all agree. The independently reviewed proof is another proof of the existing obstruction. No new source note, graph, parameter scan or neighboring state-deletion experiment is produced. This outcome is recorded as recurrence of an existing mechanism, without a novelty claim.

The selected thirteen-vertex window ends here. Its accepted larger supports and exact endpoint witness make the bottleneck more specific: the current trajectory has not reached an attainable lower-cover region that all its saved cuts preserve. Further investment should address generation or selection using this evidence, rather than automatically extending the same trajectory, changing a neighboring parameter or treating another familiar core as a new construction. One concrete research question is whether primal-cover information can prioritize globally generated models; the [earlier joint adjacency/continuous-cover pilot](direction_separation.md) is an existing mechanism with a recorded relaxation gap, so a revisit would need an explicit improvement in coupling rather than a new name. The previous sharp bound through order ten remains valid; orders eleven through thirteen are not excluded at the cover-at-most-four gate by this batch. No additional generation policy or run is selected here.
