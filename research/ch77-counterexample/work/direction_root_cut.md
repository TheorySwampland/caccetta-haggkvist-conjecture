# Constructing all local return cuts together

The next unrestricted construction test uses a necessary property of a counterexample to guide adjacency selection. Every root must have a small set hitting all cycles through that root. This excludes the highly connected critical circulant returned by the preceding diagnostic for a mathematical reason, while leaving all counterexamples in the target domain available. It prescribes neither a common gate nor a cyclic order.

## Necessary condition

For a finite loopless digraph \(D\), let \(c_v(D)\) be the maximum number of directed cycles whose only common vertex is \(v\) and whose other vertices are pairwise disjoint. Equivalently, by splitting vertices and applying integral maximum flow, \(c_v(D)\) is the minimum cardinality of a set

\[
S_v\subseteq V(D)\setminus\{v\}
\]

that hits every directed cycle through \(v\). To see the flow correspondence, use a source copy and a sink copy of \(v\); split every other vertex into an incoming and an outgoing copy with capacity one between them. Original arcs have capacity greater than the number of vertices. Integral source-to-sink paths are precisely internally disjoint rooted cycles after unnecessary repeated segments are removed. A finite minimum cut therefore uses the unit vertex edges and gives the required hitting set. An acyclic root has value zero.

If \(D\) has order \(n\) and girth at least \(g\), the disjoint cycle interiors give, for every root,

\[
1+(g-1)c_v(D)\le n,\qquad
c_v(D)\le\left\lfloor\frac{n-1}{g-1}\right\rfloor.
\tag{1}
\]

A CH counterexample of minimum outdegree \(r\) has \(n\le r(g-1)\). Consequently

\[
c_v(D)\le r-1\qquad\text{for every }v.
\tag{2}
\]

No minimum indegree, regularity, strong connectivity or invertibility assumption is used. The earlier [weighted local Menger interface](direction_balance_transfer.md) gives the analogous strict mass bound for positive weighted cores. A small cut at only one root does not meet (2).

## Exact partition certificate

For a fixed root \(v\), partition the other vertices into \(S_v,R_v,T_v\). The following are equivalent to the existence of a rooted hitting set of size at most \(b\):

\[
\begin{aligned}
|S_v|&\le b,\\
N^+(v)\setminus S_v&\subseteq R_v,\\
N^-(v)\setminus S_v&\subseteq T_v,\\
E(R_v,T_v)&=\varnothing.
\end{aligned}
\tag{3}
\]

For sufficiency, any cycle through \(v\) avoiding \(S_v\) must leave \(v\) into \(R_v\) and return from \(T_v\), so it must cross a forbidden \(R_v\)-to-\(T_v\) arc. Conversely, after deleting a valid \(S_v\), let \(R_v\) consist of all other vertices reachable from \(v\), and let \(T_v\) be the rest. No vertex of \(R_v\) points to \(v\), since that would complete a rooted cycle. Reachability also forbids \(R_v\)-to-\(T_v\) arcs. Thus (3) is exact. Either side may be empty; requiring both nonempty would be an unjustified extra restriction.

Use two Boolean variables \(s_{vu},q_{vu}\) for every \(u\ne v\): membership in \(S_v\) and \(R_v\). Forbid \(s_{vu}\wedge q_{vu}\), and represent membership in \(T_v\) by \(\neg s_{vu}\wedge\neg q_{vu}\). With arc variables \(a_{uw}\), the remaining clauses are

\[
\begin{aligned}
&\neg a_{vu}\lor s_{vu}\lor q_{vu},\\
&\neg a_{uv}\lor s_{vu}\lor\neg q_{vu},\\
&\neg a_{uw}\lor\neg q_{vu}\lor s_{vw}\lor q_{vw}
\qquad(u,w\ne v,\ u\ne w),
\end{aligned}
\tag{4}
\]

plus \(\sum_{u\ne v}s_{vu}\le b\). The last line permits an arc into a cut vertex, and otherwise makes the claimed reachable side closed. The variables need not describe the *smallest* reachable side; any closed superset satisfying the incoming condition is a valid certificate. Loops must be excluded separately. A digon neighbor of the root is forced into its cut.

All roots get their own partitions. They may cross, overlap and use different cut vertices. There is no assertion that the union of their cuts is a small global feedback set. Adjacency is chosen jointly with all partitions.

## Target and control

The selected target is a loopless 21-vertex graph of exact outdegree seven and girth at least four. Such a graph would be a complete mother-conjecture counterexample because \(\lceil21/7\rceil=3\). Equation (1) forces all 21 rooted cut sizes to be at most six, so adding their certificates does not narrow this counterexample domain.

Exact outdegree loses no graph with minimum outdegree at least seven: deleting excess outgoing arcs preserves girth and every valid cut. As the sole label normalization, the root-zero cut may be fixed to \(\{1,\ldots,6\}\). Any cut of at most six can first be enlarged to six without losing validity; a simultaneous relabeling fixing root zero then gives that set. No adjacency, incoming-degree, Hamiltonian-cycle or parent-graph restriction is imposed.

This is renewed work on a previously UNKNOWN unrestricted parameter point, justified by the new simultaneous cut certificate. It is not merely an extension of the historical solver timeout. The earlier result remains UNKNOWN irrespective of what this new formula does.

The fixed control is \(C_{22}(1,\ldots,7)\). For every root \(v\), the seven cycles

\[
v\to v+i\to v+i+7\to v+i+14\to v
\qquad(1\le i\le7)
\tag{5}
\]

use disjoint sets of three nonroot vertices and valid steps modulo 22. Hence no rooted cut of size six exists. With cut cap seven, the outgoing neighborhood of each root is an explicit certificate. The two fixed-adjacency formulas must therefore be UNSAT and SAT, respectively. This distinguishes the target's necessary condition from an automatic condition at order 22: that order is one vertex above the CH threshold for degree seven and girth four.

## Execution and correction

The original protocol authorized one 300-second target call on a single worker, after the exact encoding and fixed controls had been checked. Execution used Python 3.13.2, ephemeral python-sat 1.9.dev15 and its CaDiCaL 1.9.5 backend. The [target formula](direction_root_cut_search.cnf) has 6,846 variables and 23,470 clauses, occupies 399,738 bytes and has SHA-256 bacc824c6871c5e82e19155f2c4c7a38ff484067c57094a56acf2c62e4786966. The [source](direction_root_cut_search.py) records every clause category; no target arcs are fixed.

Both fixed controls passed. Cap seven returned SAT in 0.000832 seconds, with complete adjacency and all 22 cuts checked. Cap six returned UNSAT in 0.000211 seconds; the 12,288-byte binary DRAT trace passed independent drat-trim verification. This negative control is deliberately easy: fixing the root-zero cut to \(\{1,\ldots,6\}\) leaves \(0\to7\to14\to21\to0\), and input unit propagation already yields a contradiction with an eleven-clause core. It checks the plumbing; the explicit seven-cycle packing (5), separately checked at every root, establishes the stronger obstruction for arbitrary six-vertex cuts of the fixed graph.

The [first target call](direction_root_cut_search.json) ended **UNKNOWN** after 66.136644 seconds when its partial proof reached the 256 MiB soft storage limit. Polling overshot to 271,375,142 bytes. The incomplete trace was hashed and removed, with retention marked false; its recorded hash does not make it an available or checked proof. Maximum worker resident memory was 273,825,792 bytes. No satisfiability conclusion followed.

Root then explicitly amended the operational protocol for **one additional 300-second call** with proof logging disabled. The [separate wrapper](direction_root_cut_probe.py) reads exactly the same saved CNF, retains the same backend, clause order and labels, and sets no new seed. Independent wrapper review preceded execution. This correction addressed the observed recording bottleneck; the original source and all ten original artifacts remain byte-for-byte preserved. Across the batch there were **two target calls and two fixed-control calls**.

The [correction result](direction_root_cut_probe.json) is also **UNKNOWN**, at the 300-second wall limit; the parent observed 300.007267 seconds including process termination and reaping. Worker user CPU was 292.027 seconds, system CPU 1.818729 seconds, and maximum resident memory 332,185,600 bytes. It wrote no proof. No further extension was launched. Had it returned UNSAT, that would have remained solver-reported only until a separate proof was checked. Neither target call excludes a graph or parameter range, and neither measures the relative strength of this formula against a matched baseline.

The independent [acceptance script](direction_root_cut_accept.py) and [record](direction_root_cut_accept.json) check saved formula and source bindings, the fixed graph by BFS and Boolean matrix powers, all 22 packing/cut pairs, and the negative control by a separate unit-propagation implementation. They also independently reconstruct the fusion diagnostic described below. No SAT or numerical optimizer is called:

~~~sh
uv run python work/direction_root_cut_accept.py
~~~

Run this command from the research unit. Source resolution for the [batch audit](../output/root-cut-check.json) is the immutable commit introducing that audit, so later documentation changes do not alter the recorded execution.

## Review scope

The independent model reviewer checked (1)–(4), the cut-padding normalization, and the absence of an indegree assumption before execution. Root reviewed the final source before launch. The independent review of its last storage-only edit was completed after the first call; this timing is not described as a pre-run independent review of that edit. The proof-disabled wrapper received its own independent review before launch.

The separate [fusion diagnostic](direction_cut_fusion.md) completed seven contractions of a 100-vertex parent while preserving girth four, minimum outdegree three and cut size at most two at every root. All eight retained graphs nevertheless have exact cover four supported on the same original four-cycle. Thirteen rejected proposals exhibit three internally disjoint cycles at the newly merged root. This supplies a constructive compatibility interface and a specific failure mode, without restricting this target's adjacency or providing a graph to its solver.

The next useful constructive question is whether a positive optimal core of girth at least four can have cover below four and a rooted hitting set of weight strictly below one at every vertex. This asks for efficient covering and restricted returns together, without prescribing a parent or a circulant exclusion. Such an intermediate object need not be a counterexample: at actual girth four the counterexample threshold is cover at most three. No new finite search domain or continuation of this fixed fusion chain is selected here.

No outcome is inferred here from a program name, a necessary-condition filter or a fixed critical control. The full mother-conjecture objective remains active until an exact counterexample is constructed and independently verified.
