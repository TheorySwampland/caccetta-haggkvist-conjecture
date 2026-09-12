# Exact descent of global short-return traces

Status: frozen protocol before execution, 2026-09-13. No control, graph descent, code import or build has been executed for this proposal at freeze. Root records the source and protocol hashes before its sole invocation. The mother-conjecture counterexample remains the goal.

## Question and input

Can exact minimization of every complete outgoing row reduce all short-return counts of an independently generated 77-vertex graph sufficiently to reach the CH77 condition?

The sole input is corrected diagnostic [model 32](direction_incremental_complete_artifact/target/model-0032.json.gz). It has 77 vertices, exact outdegree seven, no loop, and actual girth four. Its gzip SHA-256 is `910300dcbf106309780477af8f7915cecab437de7dbefbf97f737e94b3e2c0b9`; its complete adjacency SHA-256 is `1395b46b52e88a970b8c042432c73a6002dea60982d84a448c0b12337f54d36c`. The preceding [independent acceptance](direction_incremental_complete_accept.json), SHA-256 `83c154475f5b616868c98cf730deac6945323d5a3110cd4c282942960e882117`, binds and accepts that model. These exact bytes are checked before computation. The input is selected by its predeclared final position, with no retrospective search over the earlier graph bank.

The earlier complete-coverage correction eliminated every reported old witness but left actual girth four. This diagnostic changes the search objective and transition rule: it evaluates all short closed walks globally and exactly minimizes a whole outgoing row. It does not append another class of witness clauses, extend the preceding iteration budget, or restart a SAT instance. The complete graph came from unplanted adjacency generation; no circulant parent or desired child is supplied.

## Global objective

Fix \(K=11\). For adjacency \(A\), use the lexicographically ordered integer vector

\[
T(A)=\bigl(\operatorname{tr}(A^2),\operatorname{tr}(A^3),\ldots,\operatorname{tr}(A^{11})\bigr).
\]

Every coordinate counts all directed closed walks of its stated length, including repeated-vertex walks and multiplicity from different starting vertices. These are not counts of distinct simple cycles. For a loopless graph, \(T(A)=0\) precisely when there is no directed cycle of length two through eleven: a cycle gives a positive diagonal entry at its length, while a positive closed walk contains a simple directed cycle no longer than itself.

All states remain loopless simple graphs with exactly seven distinct outgoing neighbors in every row. Cycles are permitted in search states. No indegree, connectivity, cycle-anchor, symmetry, fixed-arc, or source-free restriction is imposed. Strict lexicographic decrease can increase later coordinates after an earlier coordinate decreases; every coordinate and actual girth remain explicitly recorded. Because the initial graph has no digon or triangle, accepted lexicographic descent preserves those zero early coordinates automatically.

## Exact row minimization

For a root \(u\), let \(B\) be the current adjacency with row \(u\) replaced by zero. For \(t=0,\ldots,K-1\), compute

\[
q_t=B^t e_u.
\]

Sparse integer matrix-vector multiplication computes these vectors without enumerating replacement subsets. Every permissible destination \(v\ne u\) receives the profile \((q_0[v],\ldots,q_{K-1}[v])\). Select the seven lexicographically smallest profiles, breaking equal-profile ties by vertex label. Store the resulting row in ascending label order.

For any selected row \(R\), define

\[
f_k(R)=\sum_{v\in R}q_{k-1}[v],\qquad 1\le k\le K.
\]

The zero row at \(u\) makes these first-return counts. The exact trace contribution of the restored row satisfies

\[
c_k(R)=k f_k(R)+\sum_{i=1}^{k-1}f_i(R)c_{k-i}(R),
\qquad c_k(R)=\operatorname{tr}(A_R^k)-\operatorname{tr}(B^k).
\]

One derivation writes the first-return generating series as \(F(z)=\sum_{k\ge1}f_k z^k\). The rank-one determinant identity gives \(\det(I-zA_R)=\det(I-zB)(1-F(z))\). Taking logarithmic derivatives gives the displayed triangular recurrence. Only coefficients through eleven are required, and all computations use Python integers.

The separate [row-return proof](direction_return_row.md) supplies the full derivation and exact scope of the row-minimization certificate.

Sorting the individual profiles minimizes their sum lexicographically among every seven-element destination subset. An exchange of a selected larger profile with an unselected smaller one would strictly decrease that sum. Equal-profile ties are resolved by the smallest labels. The recurrence is triangular: the first coordinate at which two \(f\)-vectors differ gives the same first differing coordinate of their \(c\)-vectors, multiplied by the positive integer \(k\). Since loops are forbidden, \(f_1=0\) for every permitted row. Thus the sorted profile row exactly minimizes \(T(A_R)\) over the full row domain, not merely a sampled neighborhood.

Compute the chosen and current row's \(c\)-vectors and subtract them to obtain the exact global trace delta. The current row is one permitted choice, so the minimum delta cannot be lexicographically positive. A zero delta permits no accepted move in this diagnostic.

## Frozen transition rule

At each iteration evaluate this exact row optimum for all 77 roots against the same complete input state. Select the lexicographically smallest delta, then the smallest root label, then the lexicographically smallest sorted new row. Accept the selected row only if its delta is strictly lexicographically negative. Replace that entire row atomically; all other rows remain unchanged.

After a proposed accepted change, recompute every trace through length eleven using direct sparse integer matrix powers, independently of the row-profile recurrence. The observed difference must equal the predicted delta. Check exact adjacency and degree, compute actual girth by BFS, and compare the shortest positive trace against that girth when it is at most eleven. Only after these checks commit the complete iteration and new graph together.

The possible terminal outcomes are:

* `CH77_CANDIDATE`: a committed state has zero trace vector, exact outdegree seven and independently computed actual girth at least twelve. Root's separate full acceptance is still required before declaring a counterexample.
* `ROW_LOCAL_MINIMUM`: one complete iteration evaluates all 77 row optima and every best delta is zero, since each incumbent row belongs to its full subset domain. This certifies no improvement by any single exact-seven-row replacement at that state. Canonical rows can differ at zero cost; this diagnostic deliberately leaves those moves unexplored. The certificate does not assert a global minimum or exclude coordinated multirow improvement.
* `MOVE_LIMIT`: 128 strictly improving moves have been committed, without a candidate. No next row scan is started.
* `UNKNOWN_LIMIT`: the sole sixty-second alarm interrupts controls, a row scan or the verification of a proposed state. An incomplete iteration is never treated as a row-local minimum.
* `ERROR`: a semantic, recurrence, input, graph or persistence prerequisite fails. No successful conclusion is inferred from its incomplete work.

No equal-cost move, restart, alternate input, randomized tie break, changed degree, modified girth bound or additional pass is allowed. Finite strict descent does not establish that a local minimum has zero cost or give a useful general convergence bound.

## Semantic control

Before touching the target descent, enumerate every loopless four-vertex graph of exact outdegree \(r\), for \(r=1,2\). Each row has three choices, so there are \(2\cdot3^4=162\) graphs. For each graph inspect all four roots and all three permissible replacement rows, giving exactly \(162\cdot4\cdot3=1,944\) row replacements, including unchanged rows.

For each replacement, direct integer matrix powers check the renewal contribution through all eleven lengths against the corresponding row-zero graph. For every graph/root pair, exhaustive comparison of the three complete replacement graphs checks both trace optimality and the sorted-profile tie rule. There are 648 such row-optimum comparisons. The record includes the exact domain, counts and a digest of the ordered recurrence cases.

A separate fixed directed twelve-cycle of degree one has zero objective through length eleven and no strict improving row move. Its complete adjacency, trace vector, girth and all twelve row proposals are recorded. This graph is a semantic control, never a construction parent or a replacement target input. The controls make no counterexample or graph-discovery claim.

## Time and persistence

Use the research unit's pinned Python 3.13.2 through `uv`, with the standard library only. No dependency download, solver process, accelerator or external optimizer is required. One process performs the semantic controls and target descent under a single `SIGALRM` wall limit of sixty seconds. It emits a ready message containing its PID, monotonic start and limit so root can supervise externally. Source and input hashing plus the exclusive launch marker precede the alarm; the alarm covers every semantic-control and descent computation.

The in-memory journal replaces an entire committed snapshot through one assignment. A snapshot contains only completed iterations, their 77 complete row-proposal summaries, and the initial plus accepted full graphs. A pending record contains only the incomplete iteration number, phase and number of rows completed; partial row scans are not promoted to evidence of local optimality. If interruption arrives during candidate trace verification, the preceding complete state remains the last accepted state.

On normal termination, alarm expiry or a caught error, disable the alarm and serialize the last complete snapshot with explicit pending metadata. This finite persistence stage can contain at most 129 full graphs and 128 complete iterations; its write time is printed separately after the atomic final write and must be retained in root's execution log. It performs no further graph computation or search. A launch marker is written exclusively to the output before computation; finalization atomically replaces that marker once. Any existing output or partial file prevents a new invocation, and completed reports are never overwritten.

## Artifact contract

The default report is `work/direction_return_descent.json`, with schema `ch77-return-descent-v1`. The only optional command-line value is a different nonexistent output path.

The `frozen` object records source/protocol hashes, exact input and predecessor-acceptance hashes, Python/platform, fixed limits, selection rules, and `trace_lengths: [2,3,4,5,6,7,8,9,10,11]`. Every public `traces` and `delta` array uses exactly that coordinate order. No coordinate for length zero or one is stored in those public arrays.

`controls` records the completed semantic results or an explicit incomplete control progress record. `target.states` contains `state_index`, full `adjacency`, its hash, complete trace vector, actual `girth`, degree sequences, and `accepted_from_iteration`. State zero is the unchanged frozen input. `target.iterations` contains `iteration`, `input_state_index`, all 77 `rows` records with `root`, `new_row`, and exact `delta`, plus `chosen`, `decision`, and `output_state_index`. A complete row-local-minimum iteration has `chosen: null` and retains its input state. An accepted iteration stores the entire chosen proposal.

The target also records `accepted_moves`, `complete_iteration_count`, `status` and `pending`. Top-level timing and resource fields distinguish the alarm-covered computation from later persistence. Root's independent acceptor should reconstruct the trace calculations by an independent method, check every complete row choice and global selection, reconstruct each graph transition, and verify that a claimed local minimum covers every row domain via the sorting proof. It must not restart the descent or infer global nonexistence from a local outcome.

## Execution after review

From the research-unit directory, root's sole invocation is:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_return_descent.py
```

An optional `--output <new-report.json>` changes only the report destination. This proposal has no execution result yet. The relevant result will be the complete retained graph sequence, actual girth and precisely scoped stopping reason, rather than a count of successful semantic checks.
