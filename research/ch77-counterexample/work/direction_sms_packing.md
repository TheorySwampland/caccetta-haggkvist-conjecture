# Complete integral packing initialization

## Decision

The full finite mother Caccetta–Häggkvist counterexample remains the objective in [ENTRY](../ENTRY.md). Owner's direction review continues to govern allocation: all adjacency variables are free, and independently motivated complete sources receive a separate structural assessment. A change in terminology or a local circulant perturbation does not count as a new mechanism.

The preceding [directed SMS window](direction_sms_result.md) accepted 16 complete ten-vertex graphs with girth five. All exact rejecting duals were integral, with masses five, six or seven. This allocation tests whether installing the complete integral obstruction at the outset moves generation beyond that observed bottleneck. It uses a fresh formula and no saved endpoint. It is a recalibration of the existing packing mechanism to the closed threshold four, not a new construction source or theorem.

The selected target is unchanged: a loopless, sinkless ten-vertex digraph with girth at least five and full outgoing-cover optimum

\[
\tau^+(E)=\min\{\boldsymbol1^{\mathsf T}x:x\ge0,\ Ex\ge\boldsymbol1\}\le4.
\]

All 90 off-diagonal arcs are free. There is no imposed automorphism, positive support, denominator, indegree balance, strong connectivity or minimum outdegree two. Equality at four passes. Positive-support integer expansion of a rational feasible primal of mass at most four gives a complete finite mother counterexample, by the reduction in [the preceding protocol](direction_sms.md#counterexample-implication). The worker additionally recognizes an actual compact-support counterexample even if the full-cover gate fails.

## Necessary initialization

For a feasible integral dual \(y\ge0\), \(E^{\mathsf T}y\le\boldsymbol1\), sinklessness implies \(y_i\le1\): choose any head in row \(i\). Its positive coordinates are therefore unit coordinates whose corresponding outgoing rows are pairwise disjoint. Conversely, any collection of pairwise disjoint outgoing rows gives a feasible unit dual supported on their owners.

Consequently, an integral feasible dual of mass greater than four exists if and only if some five owners have pairwise disjoint outgoing rows. A graph with \(\tau^+(E)\le4\) must satisfy, for each of the 252 five-owner sets \(S\),

\[
\bigvee_{\{a,b\}\subset S}\ \bigvee_{v\notin\{a,b\}}(E_{av}\land E_{bv}).
\]

The restriction on \(v\) loses no common head because loops are forbidden. These conditions exclude exactly the feasible integral dual obstructions above four. They do not eliminate all fractional obstructions, imply the target gate or guarantee a better cover value. Previous four-owner constraints cannot be transferred: dual mass four is compatible with the selected closed boundary.

## Exact formula

The original row-major off-diagonal arc numbering is unchanged. Its sinkless, digon, triangle and four-cycle clauses occupy the first 1,555 clauses and contain 5,940 literals. For lexicographically ordered pairs \(a<b\) and ascending heads outside the pair, use 360 variables numbered 91 through 450 for

\[
q_{abv}\ \longleftrightarrow\ E_{av}\land E_{bv}.
\]

Each conjunction uses the three clauses \((-q,E_{av}),(-q,E_{bv}),(q,-E_{av},-E_{bv})\). Next use the 45 variables 451 through 495, in the same pair order, for \(R_{ab}\leftrightarrow\bigvee_vq_{abv}\). Each equivalence uses one nine-literal clause and eight binary clauses. Finally append, in lexicographic owner-set order, the 252 ten-literal clauses \(\bigvee_{\{a,b\}\subset S}R_{ab}\).

| Part | Added variable | Clause | Literal |
| --- | ---: | ---: | ---: |
| Original topology | 90 | 1,555 | 5,940 |
| Shared-head conjunction | 360 | 1,080 | 2,520 |
| Pair intersection | 45 | 405 | 1,125 |
| Five-owner requirement | 0 | 252 | 2,520 |
| Total | 495 | 3,292 | 12,105 |

The topology plus all auxiliary equivalences occupies zero-based clause indices 0 through 3,039. An exact auxiliary assignment can violate initialization only in indices 3,040 through 3,291. New rational rejection cuts use selectors 496 through 505 in round zero, increasing by ten per round. The exact dual-cut derivation, maximal-false-subset encoding, ordered base-plus-delta reconstruction and independent weighted-column truth checks are inherited from [the preceding protocol](direction_sms.md#rational-separation), with this new variable offset. All true target graphs satisfy every cut in every labeling; their strip-minimal representatives survive the native symmetry clauses.

## Literal control

Before importing Sage or invoking the native solver, the worker saves two fully specified examples in `controls.json`, including complete 495-variable assignments, exact primal and dual vectors, loads, graph data and every violated base-clause index. Neither example supplies a search seed or invokes SAT or LP.

* The positive initialization control is the graph on vertices 0 through 8 with arcs \(i\to i+1,i+2\pmod9\), plus vertex 9 with outgoing row \(\{1,2\}\) and no incoming arcs. Its girth is five: a return of fewer than five positive steps of size one or two cannot wrap around nine, and a five-step return exists. Primal and dual weights one half on the nine original vertices and zero on vertex 9 certify optimum \(9/2\). Among original rows, intersection occurs exactly for adjacent row indices on the nine-cycle, whose independence number is four; duplicating row zero cannot enlarge a disjoint-row collection. Thus all 252 clauses pass. This is a positive control for initialization only; its cover fails the full target.
* The negative initialization control is the directed five-cycle on vertices 0 through 4, plus vertices 5 through 9 each with outgoing row \(\{1\}\) and no incoming arcs. Its girth is five, and unit primal and dual weights on the original cycle, zero elsewhere, certify optimum five. The original five outgoing rows are disjoint. The graph satisfies the original topology and every auxiliary equivalence but fails the five-owner requirement.

The independent acceptor reconstructs both graphs and assignments, checks girth by BFS and Boolean reachability, verifies every rational primal and dual inequality and equality, checks clause failures and directly enumerates the 252 owner sets. Local truth tables additionally check the conjunction and eight-input disjunction equivalences. These controls calibrate the new encoding without claiming a positive instance of the counterexample gate.

## Inherited native control

The binary, dynamic libraries, Sage launcher and Sage Python retain their previously accepted bytes. The sole frozen input is [the earlier four-vertex control receipt](direction_sms_control_accept.json), SHA-256 `e58d0ac436cbe219b4c43581b5e02ad5280bc55e8b22bc11cf7b5375a68574c6`. It accepted exactly 218 independently derived directed isomorphism classes from all 4,096 labeled graphs, together with the symmetry witness checks and closed-cover boundary fixture. The receipt and its nested old source/tool bindings are hash-verified. Its worker and acceptor hashes identify the immutable original implementation; they are not required to equal the new derivative hashes. No historical mathematical acceptance or native enumeration is replayed.

The native contract remains the reviewed one in [the original protocol](direction_sms.md#native-contract-and-symmetry-witness) and [build record](direction_sms_build.md): fresh directed queries, `--cutoff 0`, complete signed model export including all auxiliary variables, exact supplied-CNF satisfaction and structural validation of every completed symmetry witness. The four-vertex control does not establish an unrestricted correctness theorem for the native implementation. Witness checking independently proves preservation of canonical target labelings, not that every emitted ten-vertex graph has independently proved global minimality. No ten-vertex isomorphism census or proof-checked UNSAT is selected. Return code zero is UNKNOWN; code twenty alone supplies no exclusion proof.

## Allocation and review

One fresh target allocation permits at most 64 native SAT calls, 128 exact PPL solves and 64 complete primal/dual pairs, with 60 seconds and 32 MiB for the worker and all descendants. The [supervisor](direction_sms_packing_run.py) includes binding validation and Sage startup, samples transient CNFs in the byte allowance, and records overshoot and process-group cleanup. Terminal hashing occurs after termination. There is no automatic restart, endpoint continuation or allowance increase. The separate [acceptor](direction_sms_packing_accept.py) has a 120-second alarm including final serialization and calls no solver or optimizer. An interrupted final attempt remains unverified; a fully saved prefix may be accepted.

Root and an independent reviewer read the new [worker](direction_sms_packing.py), supervisor, acceptor and this protocol before freeze. The seven frozen source paths are those four new files, the two immutable build records and the existing cleanup helper `direction_kernel_global_run.py`. Five unchanged tool files and the one inherited control receipt are bound separately. The baseline is `a11afb1742ee033ee2a3334b2b7212b4bbca8689`; all 79 historical output audits and old research archives retain their bytes. Root verified all 124 sources of the preceding audit both at its unique introducing commit and against the initial working tree.

From the research unit:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_sms_packing_run.py --freeze <reviewed-freeze-json> --mode target --out <new-artifact-directory>
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_sms_packing_accept.py <completed-artifact-directory> --output <new-acceptance-json>
~~~

The result note must distinguish actual new evidence from initialization controls and inherited evidence, report whether fractional rejection appears, and use that outcome to decide the next allocation. Neither failure in this finite window nor closure of an independent complete source resolves the mother conjecture.
