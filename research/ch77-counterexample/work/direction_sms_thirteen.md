# Thirteen-vertex global diagnostic

## Decision

The objective remains a complete finite counterexample to the mother Caccetta–Häggkvist conjecture in [ENTRY](../ENTRY.md). Owner's direction review requires genuine breadth beyond local circulant repair. This allocation uses every off-diagonal adjacency variable freely and keeps independently conceived complete construction inputs as a separate research lane.

The [checked small-order result](direction_sms_proof_result.md) proves full outgoing cover at least `9/2` for every nonempty loopless sinkless graph of order at most ten and girth at least five. The previous 23 accepted graphs returned to two familiar nine-vertex supports. The next diagnostic therefore changes the order to thirteen, retaining the complete graph domain and the inclusive cover target four:

\[
n=13,\qquad g(E)\ge5,\qquad
\tau^+(E)=\min\{\boldsymbol1^{\mathsf T}x:x\ge0,\ Ex\ge\boldsymbol1\}\le4.
\]

All 156 possible arcs are variables. No degree profile, incoming balance, automorphism, prescribed support or strong connectivity is imposed. No saved graph or previous endpoint seeds the run. Orders eleven and twelve remain open; this allocation does not exclude them.

Order thirteen has an attainable calibration beyond the proved small-order bound: the literal graph with successors `i+1,i+2,i+3 modulo 13` has girth five and exact cover `13/3<9/2`. This supplies a control only. Finding a cover below `9/2` would show growth in actual cyclic structure, without necessarily improving on this known control. The target remains cover at most four, with equality accepted.

## Formula

The [five-owner initialization](direction_sms_packing.md#necessary-initialization) applies without an order-ten assumption. In a sinkless graph every nonnegative integral feasible dual coordinate is zero or one, and its positive-owner rows are pairwise disjoint. Thus an integral dual of mass greater than four exists exactly when five outgoing rows are pairwise disjoint. Every target graph must have an intersecting pair among each five-owner set.

For zero-based vertices, retain row-major off-diagonal arc numbering

\[
E_{uv}\longleftrightarrow 12u+v+1-\boldsymbol1[v>u].
\]

The initial formula contains thirteen nonempty-row clauses and all directed cycles of lengths two, three and four, each represented once by fixing its least vertex first. These are respectively 13, 78, 572 and 4,290 clauses. Shared-head variables `q_abv` express `E_av AND E_bv`, for lexicographic pairs `a<b` and ascending heads outside the pair. The 858 variables occupy 157 through 1,014. Each conjunction uses `(-q,E_av)`, `(-q,E_bv)` and `(q,-E_av,-E_bv)`.

The 78 variables `R_ab` occupy 1,015 through 1,092 in pair order, each equivalent to the disjunction of its eleven `q_abv` variables. Each equivalence uses one twelve-literal clause and eleven binary clauses. Finally, for each of the 1,287 lexicographically ordered five-owner sets, append the ten-literal disjunction of its pair-intersection variables.

| Part | Added variable | Clause | Literal |
| --- | ---: | ---: | ---: |
| Complete topology | 156 | 4,953 | 19,188 |
| Shared-head conjunction | 858 | 2,574 | 6,006 |
| Pair intersection | 78 | 936 | 2,652 |
| Five-owner requirement | 0 | 1,287 | 12,870 |
| Total | 1,092 | 9,750 | 40,716 |

The topology and auxiliary definitions occupy zero-based clause indices zero through 8,462. Initialization can first fail at index 8,463. Rational separation remains the exact maximal-false-subset encoding in [the original protocol](direction_sms.md#rational-separation): any fixed dual of mass greater than four must overload at least one column of a genuine target. The thirteen new selectors in round `k` are `1093+13k` through `1105+13k`. All cuts are necessary in every labeling; no old rejecting dual is transplanted into the initial formula. A retained base and ordered cut deltas reconstruct every supplied CNF byte.

The independent weighted-column truth check now admits up to twelve positive owners. A positive clause is false on exactly the submasks of the complement of its arc mask. Boolean downward closure forms the union of these false assignments, and every resulting truth value is compared with its directly computed weighted column load. This retains exhaustive assignment checking while avoiding a separate scan of every clause at every assignment. Selector-false clauses hold through their guard literal.

## Literal control

Before importing Sage or starting the native solver, the worker checks and saves two complete graphs with exact 1,092-variable assignments and rational certificates. They calibrate the changed order, auxiliary range and initialization. Neither invokes SAT or LP or seeds a target query.

* The positive initialization control has vertices zero through twelve and arcs `i -> i+1,i+2,i+3 modulo 13`. Uniform-third primal and dual weights make every row and column load exactly one, certifying exact cover `13/3`. Four steps have total at most twelve and cannot return modulo thirteen; five steps `3,3,3,3,1` return with distinct intermediate vertices. Five disjoint outgoing rows would require fifteen distinct heads, so all five-owner clauses pass. Its cover exceeds four, so it is not a positive instance of the counterexample gate.
* The negative initialization control is the directed five-cycle on zero through four, together with vertices five through twelve each having row `{1}` and indegree zero. Unit primal and dual weights on the original cycle, zero elsewhere, certify cover five. The girth remains five. The original five rows are pairwise disjoint, so initialization fails while all topology and auxiliary definitions pass.

The independent acceptor reconstructs both controls, checks all assignment entries and clauses, verifies matching primal/dual inequalities, and independently computes girth by BFS and Boolean powers. It enumerates the 1,287 owner sets directly for each complete target graph and each literal control. Local exhaustive truth checks cover 6,864 conjunction assignments and 319,488 disjunction assignments, including both values of each output variable. These are validation of the new encoding; the old native four-vertex control is not replayed.

## Native contract and certificate

The native directed SMS binary and its private libraries retain their accepted bytes from [the build record](direction_sms_build.md). The sole inherited input is [the four-vertex control receipt](direction_sms_control_accept.json), SHA-256 `e58d0ac436cbe219b4c43581b5e02ad5280bc55e8b22bc11cf7b5375a68574c6`. Its old worker, acceptor and nested tool/source bindings are verified without rerunning historical mathematics or native enumeration. That control checks 218 directed isomorphism classes at order four; it does not itself establish correctness at arbitrary order.

Each fresh native call uses `--vertices 13 --directed --dimacs <supplied-cnf> --cutoff 0 --sym-break-clauses <witness-file>`. Every complete signed model, including auxiliary variables, must satisfy the supplied formula and saved symmetry clauses. The independent acceptor reconstructs every completed symmetry witness and proves preservation of strip-minimal target labelings. It does not claim an independently verified isomorphism census or that every emitted graph has proved global minimality. Native return code zero remains UNKNOWN; code twenty alone remains unverified UNSAT and cannot exclude the domain.

For each completed SAT graph, two exact PPL solves produce full primal and dual certificates. Independent rational verification proves feasibility, equal objectives and therefore the full optimum. The positive-coordinate induced graph receives its transferred feasible cover and exact compact integer expansion parameters; optimality of that restricted cover is not assumed. The [finite expansion argument](direction_sms.md#counterexample-implication) applies at the full closed gate and also to any detected compact-support counterexample. Such a candidate triggers separate materialization and independent graph acceptance before any mother-conjecture counterexample is reported.

The new acceptor also derives the sink strongly connected components of each positive-coordinate induced graph. Each component retains all positive outgoing mass from its rows, so its restricted cover is feasible. The acceptor verifies these graph and rational facts directly; it does not assume the small-order theorem as an acceptance condition. A full cover below `9/2` implies, by the separately proved theorem, that every such sink component has at least eleven vertices. This provides a structural diagnostic that adding acyclic padding to an old nine-vertex support cannot satisfy.

## Resource and review

One fresh allocation allows at most 64 native calls, 128 exact LP solves and 64 completed pairs, under a shared 60-second wall allowance and observed 32 MiB archive allowance. The supervisor includes binding validation, Sage startup, worker and native descendants in its wall scope, observes transient CNF files in storage, and records limit observations and process-group cleanup. Cleanup can exceed the observation deadline. Posttermination hashing and terminal serialization are recorded separately. There is no automatic restart, endpoint continuation or limit increase.

The standalone acceptor has a 120-second alarm including serialization and invokes no solver or optimizer. An interrupted final attempt remains unverified; complete saved prefix evidence can be accepted. Larger weighted-column masks and eleven-input equivalences increase validation work compared with order ten; the previous runtime is not projected onto this allocation.

Root and an independent reviewer read the new [worker](direction_sms_thirteen.py), [supervisor](direction_sms_thirteen_run.py), [acceptor](direction_sms_thirteen_accept.py) and this protocol before freeze. The freeze binds these four new files, the two unchanged build records and existing cleanup helper as seven sources, five unchanged tools and one old control receipt. Baseline commit is `291c46c781a46599b82acd8ab3e46ce7cf527d86`. Root verifies all 187 preceding audit source bindings at that audit's unique introducing commit and against the initial worktree, and preserves all 81 historical audits and old research archives.

From the research unit:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_sms_thirteen_run.py --freeze <reviewed-freeze-json> --mode target --out <new-artifact-directory>
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_sms_thirteen_accept.py <completed-artifact-directory> --output <new-acceptance-json>
~~~

The result must report the actual finite prefix, full and support cover scopes, cyclic-component sizes, resources and any unfinished tail. A generated cover below `9/2` meets the structural diagnostic without necessarily improving on the literal control; a new extremal benchmark needs a separate comparison and a counterexample needs complete acceptance. A flat or inconclusive window does not automatically renew this allocation. Independent complete-source exploration continues alongside it, and the full mother-conjecture objective remains active unless an actual counterexample is delivered.
