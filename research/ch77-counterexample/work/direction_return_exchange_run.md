# Exact balanced exchange diagnostic

Status: frozen protocol before execution, 2026-09-13. No source import, build, semantic control, initial construction or target scan has run at freeze. Root owns one invocation and records the source, protocol and theory hashes before that invocation. The mother-conjecture counterexample remains the goal.

## Question and overlap

Can exact descent of all short closed-walk traces, while preserving both degree sequences of a newly constructed graph, reach CH77 or provide a useful complete graph before the declared bound? The diagnostic uses 77 vertices and exactly seven incoming and seven outgoing neighbors at every vertex. Incoming regularity is an explicit restriction of this experiment; it is not a normalization of all CH77 counterexamples.

Degree preservation and target switches are established operations. The [earlier exact-degree heuristic](regular_heuristic.md) already discussed two-edge target switches, then used larger outgoing-row refill and cycle repair while permitting indegree variation. Its 300,000 proposals began at the same labeled degree-seven circulant on 78 vertices; recognized seed relabelings were discarded, and no new state was retained. This diagnostic instead constructs one fresh complete regular graph, permits short cycles in retained search states, and chooses exact lexicographic improvements in a fixed balanced-exchange domain. It does not claim to invent degree preservation or two-edge switches.

The [earlier incidence/ownership direction](direction_duality.md) also proposed degree-preserving exchanges inside four prescribed incidence blocks and used closed-walk traces to express the girth condition. That proposal preserved a weighted covering identity before selecting row ownership. The present domain has no such fixed four-block incidence system; its exact signed optimization and stopping certificate apply directly to the complete unweighted adjacency.

The [outgoing-row descent](direction_return_descent.md) and [its one continuation](direction_return_finish.md) optimized complete outgoing rows without preserving indegree. This experiment uses a different initial graph and move domain, so its results will not be a controlled performance comparison with those trajectories. There is no imported old endpoint, circulant parent, target cyclic order, prescribed connectivity or isomorphism filter.

There is a material limitation to the larger exchange blocks. A block's signed response is the sum of legal one-pair two-edge-switch responses. A strictly improving block therefore implies that at least one such two-edge switch strictly improves; conversely the block domain includes every legal two-edge switch. Thus allowing a block of up to fourteen rows does not enlarge the set of stationary graphs beyond this two-edge-switch neighborhood. A graph already locally minimal under every unrestricted outgoing-row replacement also admits no strict balanced-exchange improvement. This run cannot be justified as escaping the preceding row minimum by larger blocks. Its rationale is to test whether retaining both degree sequences changes the constructive trajectory from a fresh graph. Larger blocks can change the selected step and trajectory; their actual use must be measured from the retained `m` values, with exactly `2*m` changed rows per accepted move.

## Initial construction

Use one `random.Random(20260913)` stream and no other randomness. Start with all outgoing rows empty. In each of seven rounds, the allowed bipartite root/head pairs exclude loops and every previously selected arc. Shuffle the list of roots first. Then, in root label order zero through 76, build each root's sorted list of allowed heads and shuffle that list using the same stream.

Run recursive Kuhn augmentation in the shuffled root order. Each root insertion gets a fresh visited-head set. A DFS scans that root's fixed priority list; a visited head is skipped, and an occupied head recursively attempts to move its owner before being reassigned. Priorities do not change during matching. Archive the root order, every priority list indexed by root, and the final matching indexed by root. Add the entire matching to the preceding adjacency only after it is complete and exact degree is checked.

After each completed round, every root and head has gained one incident arc. Before round \(j\), the bipartite complement is regular of degree \(77-j\), so Hall's condition guarantees a perfect matching. After seven rounds the graph is simple, loopless and seven-regular in both directions. This is a deterministic construction from archived randomized priorities, with no claim of uniform sampling among regular digraphs. Every completed matching round is retained; an interrupted round contributes only explicit phase and count metadata.

Regularity rules out a condensation with arcs between distinct strongly connected components: every cut has equal incoming and outgoing arc count, so a source component of the condensation has no outgoing arc either. No strong-connectivity test is imposed as an admission rule. The resulting components and return structure are observed properties.

## Exact exchange

The [separate mathematical derivation](direction_return_exchange.md) supplies the rank-one identity, signed recurrence, sorting proof and stationarity limitations. Fix \(K=11\) and retain the objective

\[
T(A)=\bigl(\operatorname{tr}(A^2),\ldots,\operatorname{tr}(A^{11})\bigr).
\]

For every target-column pair \(x<y\), form

\[
U_+=\{u:A_{ux}=1,\ A_{uy}=0,\ u\ne y\},
\qquad
U_-=\{v:A_{vy}=1,\ A_{vx}=0,\ v\ne x\}.
\]

For each \(0\le m\le\min(|U_+|,|U_-|)\), select \(m\) vertices \(P\subseteq U_+\) and \(m\) vertices \(M\subseteq U_-\). Replace \(u\to x\) by \(u\to y\) for \(u\in P\), and \(v\to y\) by \(v\to x\) for \(v\in M\). The membership tests exclude loops, repeated arcs and conflicting rows. Equal cardinality preserves both column sums; each affected row keeps its degree. Since both incoming degrees are seven, at most fourteen rows change.

Compute the complete integer powers \(A^0,\ldots,A^{11}\) once for each state, by sparse left multiplication. Set

\[
h(u)_k=(A^{k-1})_{y,u}-(A^{k-1})_{x,u},
\quad
f_k=\sum_{u\in P}h(u)_k-\sum_{v\in M}h(v)_k,
\quad 1\le k\le11.
\]

These are signed response coefficients, not first-return counts. For each fixed \(m\), choose the \(m\) lexicographically smallest profiles in \(U_+\) and the \(m\) lexicographically largest in \(U_-\). Equal profiles use ascending vertex labels in both sets. Output \(P,M\) in ascending label order. The signed trace contribution satisfies

\[
c_k=k f_k+\sum_{j=1}^{k-1}f_jc_{k-j},
\qquad c_k=\operatorname{tr}((A')^k)-\operatorname{tr}(A^k).
\]

The triangular identity makes lexicographic ordering of \(f\) equivalent to ordering the trace delta. Every candidate uses the same current complete \(A\). Compare all fixed-cardinality optima over all 2,926 column pairs, including \(m=0\), by the key \((f,x,y,m,P,M)\). Accept only a strict lexicographic decrease of \(T\); no equal-cost move is taken. Individual later coordinates may increase after an earlier coordinate decreases.

## Semantic control

One suite runs before initial construction under the same alarm. Enumerate all 162 loopless four-vertex graphs of exact outgoing degree one or two, without requiring incoming regularity. For each of their six target pairs, inspect every equal-cardinality subset choice, including the empty exchange. Direct integer matrix powers verify the signed recurrence through all eleven lengths. Exhaustive comparison within each fixed cardinality verifies the sorted optimum and its label tie rule. The fixed domain has 972 graph/pair combinations, 1,188 subset choices, 1,188 fixed-cardinality optimum checks and 13,068 recurrence-length comparisons. Its largest possible cardinality is one.

The fixed six-vertex graph `[[1,4],[2,4],[3,5],[0,5],[0,1],[2,3]]` receives the same exhaustive pair/subset checks. In particular, target columns four and five admit `P=[0,1]`, `M=[2,3]`, exercising a four-row exchange with \(m=2\). This graph is only a semantic control, never a parent for the target construction.

A fixed directed twelve-cycle of degree one has zero objective through eleven and no strict improving exchange. Its complete pair/cardinality scan, adjacency, traces and actual girth are retained. The controls record counts and canonical case-stream hashes. They make no construction-search claim.

## Complete scan and stopping rule

Retain the initial full graph and every accepted full graph with degree sequences, trace vector and actual BFS girth. Recompute all integer powers on each proposed changed graph. The resulting trace difference must equal the predicted signed recurrence, and the complete graph must still have exact incoming and outgoing degree seven. Only then commit the state and its completed scan together through one journal-snapshot assignment.

The first applicable outcome stops this invocation:

* `CH77_CANDIDATE`: a committed graph has zero trace vector and actual girth at least twelve. Separate independent acceptance is required before a counterexample claim.
* `EXCHANGE_LOCAL_MINIMUM`: one complete scan has no strictly improving candidate. By the sorting theorem, this covers every balanced exchange in the specified column-pair domain, equivalently absence of a strict two-edge-switch improvement. It does not imply arbitrary row or block optimality, nor global nonexistence.
* `MOVE_LIMIT`: 512 strict moves are committed without a candidate; no subsequent scan is started.
* `UNKNOWN_LIMIT`: the sole sixty-second `SIGALRM` interrupts controls, construction, a scan or proposed-state verification. Partial scans never certify stationarity.
* `ERROR`: a semantic, construction or verification check fails. Completed data remain available without a successful research conclusion.

No restart, alternate seed, alternate input, changed degree, equal-cost move, increased runtime or extra trajectory is permitted by this protocol. Regularity narrows the diagnostic domain and is not asserted without loss of generality for the mother conjecture.

## Artifact contract

The sole default report is `work/direction_return_exchange_run.json`, schema `ch77-return-exchange-v1`. The only CLI option is `--output` with a nonexistent output path. The `frozen` object binds source, protocol and theory SHA-256 values, Python/platform and executable-byte hash, seed, graph parameters, limits, zero solver calls, zero restarts and zero old-graph inputs. The theory hash is fixed as `6101891ab1395abe2a349adf32d366d45bbd5a606d41df69957633c3f4ab1591` and checked before launch. Public `traces` and `delta` arrays use `trace_lengths: [2,3,4,5,6,7,8,9,10,11]`; `f` uses `f_lengths: [1,2,3,4,5,6,7,8,9,10,11]`.

The `construction` object stores its status, seed, completed `rounds`, explicit `pending`, and `final_adjacency_sha256`. Each round stores its one-based `round`, `root_order`, `priorities` indexed by root, `matching` indexed by root, and complete adjacency hash after that round. Pending construction metadata is `{round, phase, roots_completed}`, with phase `priorities` or `matching`. No unfinished matching is presented as complete.

Each `target.states` entry contains `state_index`, `adjacency`, `adjacency_sha256`, `traces`, `girth`, `accepted_from_iteration`, `arc_count`, `outdegree` and `indegree`. State zero is the new matching-built graph. Each complete `target.iterations` entry records its one-based `iteration`, input/output state indices, `pair_count`, `candidate_count`, `candidate_sha256`, `chosen`, `decision` and wall time. `chosen` is null for a complete terminal minimum scan; otherwise it is the complete chosen candidate `{x,y,m,P,M,f,delta}`.

For every committed complete iteration, retain the hash of its canonical candidate stream in lexicographic pair order and ascending cardinality order. Serialize each candidate by `json.dumps(candidate, sort_keys=True, separators=(',',':')).encode() + b'\n'`. The generator's `ensure_ascii=False` yields the same bytes because these records contain only ASCII keys and integer values. Each pair contributes its empty exchange, so a target scan always has at least 2,926 candidates. The checksum binds the full optimized pair/cardinality scan without storing every vector. Root's independent acceptor reconstructs all those candidates and their order. It must not equate the optimized-stream count with the number of all raw subset choices covered by the sorting theorem.

Control cases use the same canonical serialization on `{graph_index, x,y,m,P,M,f,delta,direct_traces}`. The four-vertex stream orders degree one before degree two, then the product of lexicographically ordered row combinations, then pair, cardinality, plus-subset and minus-subset; graph indices start at zero. The six-vertex control uses its own stream and graph index zero. `direct_traces` uses lengths two through eleven. An interrupted suite saves only its name and counts of completed graphs, pairs, subset choices and fixed-cardinality optimum checks.

`target.pending` contains only `{iteration, phase, pairs_completed, candidates_completed}`. The initial phase is `initial_powers` with null iteration and zero counts; later phases are `pair_scan` and `checking_proposed_state`. A partial scan has no published checksum or retained partial candidate values. If interruption occurs during proposed-state verification after all pairs were scanned, that completed but uncommitted scan retains only phase and counts; its checksum and candidate are discarded, and no claim is made that they were independently verified. The last complete state and committed scan sequence remain intact.

## Time and execution

One standard-library process under pinned Python 3.13.2 performs the semantic suite, seven-match construction and target descent within one sixty-second alarm. Source/protocol/theory hashing and the exclusive output launch marker precede the alarm. Ready stdout records PID, monotonic start and limit for external supervision. The alarm covers all control and graph computations.

After normal completion, alarm expiry or a caught error, disable the alarm and serialize the finite journal: at most seven matching rounds, 513 full states and 512 complete scans. This final persistence stage performs no graph computation. Its wall time is emitted separately after the final atomic write and must be kept in the stdout log. The final file replaces its own exclusive launch marker once; existing output or partial files prevent any new invocation.

Root's sole invocation, after static review and freeze, is:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_return_exchange_run.py
```

Retain stdout and stderr in new files. The independent acceptor should reconstruct the matching construction, reproduce the complete scan hashes with independent arithmetic, verify every full graph and trace, check every selected transition, and report the actual selected-cardinality and changed-row histograms. No result exists for this selected diagnostic at protocol drafting time.
