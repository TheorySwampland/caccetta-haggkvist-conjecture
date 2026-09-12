# Two-step destination sharing

This is a frozen proposal for one global parent-graph diagnostic, recorded before execution. It seeks a measured gain in distinct outgoing destinations when all one- and two-step paths become arcs. The parent adjacency is free. No circulant repair, cycle order, indegree balance or predetermined support is imposed on the target.

## Exact closure and cost

For a finite digraph \(D\), define its two-step closure \(H\) by the Boolean adjacency

\[
A_H=A_D\lor A_D^2.
\]

An arc means that its destination is reachable in one or two steps; path multiplicities are discarded. Any loop produced by a closed walk must be retained. For finite positive girth,

\[
g(H)=\left\lceil\frac{g(D)}2\right\rceil.
\]

A child cycle of length \(h\) lifts to an old closed walk of length at most \(2h\), hence \(g(D)\le2h\). Conversely, partition a shortest old cycle into one- and two-edge segments. The segment endpoints are distinct and give a child cycle of length \(\lceil g(D)/2\rceil\). These prove equality, including the odd-girth case.

Thus absence of child loops, digons and triangles is equivalent to parent girth at least seven. In the binary model below parent loops are absent by definition, and child digon constraints already rule out parent digons and hence possible diagonal entries of \(A_D^2\).

The new row at \(u\) is \(N_D^+(u)\cup N_D^{++}(u)\), where the second set here means all two-step destinations before taking the union. Every feasible old cover remains feasible, since old arcs are retained. A cheaper new cover is possible only through the new shared destinations; it is not a consequence of path counting alone.

For an exact-outdegree-three parent of girth at least four, every child row already has at least six destinations. The three-vertex induced outneighborhood of \(u\) is acyclic. Choose a sink \(v\) within it. All three outneighbors of \(v\) lie outside \(N_D^+(u)\), so the one-step and this two-step set are disjoint. Requiring seven at every row therefore asks for one additional distinct destination beyond this automatic six.

Each owner has exactly twelve one- or two-step path incidences: three single arcs and nine two-edge paths. The collision count \(12-d_H^+(u)\) measures how many of these incidences merge after their endpoints are identified. The control has collision count six everywhere; the target requires at most five everywhere. This count concerns distinct destinations, not twelve distinct vertices or independent paths.

## Matched control and target

The fixed control parent has 22 labels and arcs \(u\to u+1,u+2,u+3\pmod{22}\). Its girth is eight: at most seven positive increments cannot sum to 22, while \(3+3+3+3+3+3+3+1=22\). Its closure has precisely steps one through six, girth four, and incoming and outgoing degree six. Uniform primal and dual \(1/6\) certify exact cover \(11/3\).

The target uses the same order 22 and exact parental outgoing degree three, but chooses every parent arc freely. It requires no child digon or triangle and at least seven child outneighbors at every vertex. A solution supplies

\[
\tau(H)\le\frac{22}{7}<\frac{11}{3},
\qquad
\frac{11}{3}-\frac{22}{7}=\frac{11}{21}.
\]

This is an actual full-row covering improvement against the matched closure control. It only matches an already known \(22/7\) benchmark unless exact evaluation does better. The known [Shen bound](https://www.sciencedirect.com/science/article/pii/S0012365X99003234), also recorded in [the core reduction](direction_core_contraction.md), gives parental girth at most eight here. Therefore an admissible parent has girth seven or eight and the child has actual girth four. The opportunity is to trade eight for seven in the parent while preserving four in the child and gaining a distinct destination at each row.

The corresponding CH77 construction question is a 77-vertex exact-outdegree-three parent of girth at least 23 whose two-step closure has minimum outdegree at least seven. Such a child has girth at least twelve; thinning to seven outgoing arcs preserves the required absence of short cycles. No graph meeting those parent conditions has been found, and that larger domain is not selected for this diagnostic. The low parental degree is a chosen construction class, not a complete normalization of all possible CH77 parents.

## Exact Boolean model

For distinct labels choose parent variables \(a_{uv}\) and child variables \(h_{uv}\). For each triple of distinct labels introduce

\[
t_{uwv}\longleftrightarrow(a_{uw}\wedge a_{wv}),
\qquad
h_{uv}\longleftrightarrow
\left(a_{uv}\vee\bigvee_{w\notin\{u,v\}}t_{uwv}\right).
\]

Both implications are required; unconstrained extra child arcs would give a false witness. Impose exact parent row cardinality three, child row cardinality at least seven, every child no-digon inequality, and both cyclic triangle inequalities on each unordered triple. Parent directed cycles of length at most six then cannot occur by the closure identity. There is no fixed four-cycle, rooted cut, connectivity condition, indegree requirement, weight positivity condition or additional pattern anchor.

## Finite execution and acceptance

* Use the fixed control parent twice, with child minimum degree six and seven respectively. The first is SAT and the second UNSAT by its exact closure. Each control has a five-second external solver bound. Controls alone pin parent adjacency.
* After source review and both controls pass, make exactly one unplanted target call with a 120-second external wall limit and one worker. Use proof-disabled constructive discovery to avoid the earlier proof-volume bottleneck. A reported UNSAT without an independent proof is not an exclusion; UNKNOWN is not UNSAT.
* Record the exact formula and source hashes, versions, sizes, limits, terminal status and timing. On SAT, export every parent and child row and verify all original clauses before accepting the decoded object. On timeout, terminate and reap that worker; do not restart or enlarge the target automatically.
* Independently reconstruct the Boolean closure, check all literal graph conditions and actual girths, and retain the complete parent and child. If a feasible exact cover at the actual threshold is found, perform full rational support/expansion/final-graph acceptance against [ENTRY](../ENTRY.md).
* A uniform feasible child cover is an upper certificate, not automatically an optimum. On SAT, seek exact ordinary primal/dual certificates for both full graphs and prescribed positive-support chains, with at most forty paired LP evaluations and a separate sixty-second limit. Retain any cyclic strong-component comparisons needed for a terminal disconnected support. Explicit matching certificates can replace an unnecessary optimizer.

The first diagnostic can fail without closing the operation. Renewal nevertheless requires a specific measured collision or return bottleneck and a falsifiable correction; a new size, another UNKNOWN or another necessary property alone is insufficient.
