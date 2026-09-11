# Cycle anchor

## Scope

This note gives an exact reduction of the CH77 existence question to a fixed directed 12-cycle and its 65 external vertices. It does not produce a counterexample or establish infeasibility. The published Shen bound, as recorded with its source boundary in [structure.md](structure.md), implies that every CH77 counterexample has girth exactly 12. The deductions below are elementary once that shortest cycle exists.

Label a shortest cycle by \(C=(c_0,c_1,\ldots,c_{11})\), with subscripts modulo 12, and let \(X=V\setminus C\). A change of labels may set \(c_j=j\) and \(X=\{12,\ldots,76\}\). No assumption of strong connectivity, equal indegree, or graph symmetry is needed.

## Fixed arc and degree

The only arcs within \(C\) are its 12 successor arcs. Indeed, another nonloop arc \(c_i\to c_j\) closes with the cycle segment from \(c_j\) back to \(c_i\) to give a cycle of length at most 11. Thus all 120 other ordered nonloop pairs within \(C\) are absent.

Write \(A_{jx}\) for \(c_j\to x\), \(B_{xy}\) for \(x\to y\) within \(X\), and \(T_{xi}\) for \(x\to c_i\). The unknown graph has 780 variables of each attachment direction and 4160 external ordered nonloop arc variables: 5720 unknown arc positions altogether. Its exact outdegree equations are

\[
\sum_{x\in X}A_{jx}=6\quad(j\in\mathbb Z_{12}),\qquad
\sum_{y\in X\setminus\{x\}}B_{xy}+\sum_{i\in\mathbb Z_{12}}T_{xi}=7\quad(x\in X).
\]

In particular, \(C\to X\) has exactly 72 arcs. If \(q=\sum_{x,i}T_{xi}\), then \(X\to X\) has \(455-q\) arcs, and the total is \(12+72+q+(455-q)=539\). These equations alone do not control short cycles.

## Local attachment

For \(x\in X\), define

\[
I_x=\{j:A_{jx}=1\},\qquad O_x=\{i:T_{xi}=1\}.
\]

Every \(j\in I_x,i\in O_x\) gives a closed walk \(c_j\to x\to c_i\leadsto c_j\), with length

\[
2+((j-i)\bmod12).
\]

It is a simple cycle, including a digon when \(i=j\). Thus avoiding cycles of length at most 11 is equivalent, for cycles with \(x\) as their only external vertex, to

\[
(i-j)\bmod12\in\{1,2\}\qquad(j\in I_x,\ i\in O_x).
\]

When both sets are nonempty, this condition gives exactly the following four types, with 12 rotations each:

| Type | \(I_x\) | \(O_x\) |
| --- | --- | --- |
| One to next | \(\{a\}\) | \(\{a+1\}\) |
| One to second | \(\{a\}\) | \(\{a+2\}\) |
| One to two | \(\{a\}\) | \(\{a+1,a+2\}\) |
| Two to one | \(\{a,a+1\}\) | \(\{a+2\}\) |

For the proof, each \(j\in I_x\) requires \(O_x\subseteq\{j+1,j+2\}\). A singleton \(I_x\) permits exactly three nonempty subsets. Two distinct such two-element sets have a nonempty intersection only when their indices are consecutive; their intersection is then a singleton. Three distinct indices have empty intersection. This proves both completeness and uniqueness of the 48 listed patterns.

The pure cases must remain available: if \(I_x=\varnothing\), any \(O_x\subseteq C\) of size at most 7 satisfies this local condition; if \(O_x=\varnothing\), any \(I_x\subseteq C\) satisfies it. Counting the empty pair once gives

\[
\sum_{k=0}^{7}\binom{12}{k}+(2^{12}-1)+48=3302+4095+48=7445
\]

locally permitted attachment pairs. This count includes possibilities that cannot be extended to a whole CH77 graph. Restricting every external vertex to the 48 mixed patterns would discard valid possibilities and is not an exact reduction. For a vertex already known to be mixed, its attachment pattern can be described by a rotation and one of four types; whether that representation is efficient in a SAT solver depends on its decoding cost.

Some useful consequences are:

* Every vertex receiving at least one arc from \(C\) has at most two outgoing arcs into \(C\), hence at least five outgoing arcs within \(X\).
* A vertex receiving from at least three cycle positions, or from two nonconsecutive cycle positions, has no outgoing arc into \(C\); all seven outgoing arcs stay in \(X\).
* Since 72 cycle-to-external arcs enter only 65 vertices, some external vertex receives at least two of them. This does not force seven distinct vertices to have this property.
* If \(a\) external vertices receive from \(C\) but do not send to \(C\), and \(b\) external vertices are mixed, then \(12a+2b\ge72\). In the special case \(a=0\), one has \(36\le b\le65\), and exactly \(72-b\ge7\) vertices have two incoming cycle arcs; their incoming positions must be consecutive.

## External excursion

An excursion is a walk \(c_j\to x\leadsto y\to c_i\) whose internal vertices all lie in \(X\). If its internal part has \(t\le9\) arcs, its length is \(t+2\le11\). Closing it along \(C\) gives a closed walk of length

\[
t+2+((j-i)\bmod12).
\]

A digraph with no directed cycle of length at most 11 has no positive closed walk of length at most 11, because every positive closed walk contains a simple cycle of no greater length. Consequently every such excursion must satisfy

\[
1\le(i-j)\bmod12\le t+2.\tag{1}
\]

This applies to walks as well as paths. The case \(t=0,x=y\) is precisely the local attachment condition.

**Exact decomposition.** A graph with the fixed chordless cycle \(C\) has girth at least 12 if and only if its induced graph on \(X\) has no cycle of length at most 11 and all excursions with \(t\le9\) satisfy (1).

Necessity follows from the preceding closed-walk argument. For sufficiency, suppose a simple cycle of length at most 11 exists. A cycle wholly inside \(X\) is already forbidden. Otherwise split the cycle at its visits to \(C\). Each segment is either a successor arc of \(C\), with cyclic advance 1, or an excursion. A segment of length \(L\) has, by (1), a strictly positive cyclic advance at most \(L\). These advances sum to a positive integer divisible by 12, because the cycle returns to its initial position on \(C\). Their sum is also at most the total cycle length, at most 11, which is impossible. This proves sufficiency even for cycles making several separate excursions.

## Exact Boolean formulation

Let \(D_h(x,y)\) mean that \(X\) contains a directed walk from \(x\) to \(y\) of length at most \(h\). The zero-length convention is essential:

\[
D_0(x,y)=[x=y],\qquad
D_{h+1}(x,y)=D_h(x,y)\lor\bigvee_{z\in X}\bigl(B_{xz}\land D_h(z,y)\bigr).
\]

Only levels through \(D_{10}\) are needed. Absence of cycles of length at most 11 within \(X\) is exactly

\[
\neg B_{xy}\lor\neg D_{10}(y,x)\qquad(x,y\in X),
\]

with all self-loops fixed absent. For the excursion constraints, set \(s=(i-j)\bmod12\). The complete necessary and sufficient attachment clauses are

\[
\neg A_{jx}\lor\neg D_9(x,y)\lor\neg T_{yj}
\]

for \(s=0\), and

\[
\neg A_{jx}\lor\neg D_{s-3}(x,y)\lor\neg T_{y,j+s},\qquad s=3,\ldots,11.
\]

No excursion clause is needed for \(s=1,2\). To derive the horizons, a forbidden closed walk requires \(t+2\le11\) when \(s=0\), giving \(t\le9\). For \(s>0\), it requires \(t+2+12-s\le11\), giving \(t\le s-3\). This derivation also checks both boundary values \(s=3\) and \(s=11\).

Together with the degree equations, fixed cycle, and reachability recurrence, these clauses are an exact SAT formulation of anchored CH77. They move reachability to the 65 external vertices; they do not eliminate its computational cost. \(D_1\) can be represented by the external adjacency off the diagonal and truth on the diagonal, leaving at most \(9\cdot65^2=38025\) additional reachability variables for levels 2 through 10. A direct unoptimized Horn propagation implementation still has millions of clauses.

For satisfiability, it is also sufficient to encode only the forward implications that force every actual walk into the appropriate \(D_h\), rather than the full equivalence recurrence. Such auxiliary relations may overestimate reachability. They cannot hide a forbidden walk, and a graph satisfying the exact condition always extends to a model by assigning the actual reachability relations. Omitting a propagation layer would invalidate this argument.

The same proof works for a fixed chordless cycle of length \(k\ge3\): exclude cycles shorter than \(k\) in \(X\) using \(D_{k-2}\); use \(D_{k-3}\) for zero cyclic advance; and \(D_{s-3}\) for advances \(s=3,\ldots,k-1\). The two exceptional small advances remain 1 and 2.

## Prefix alternative

The attachment constraints can use a smaller family of relations, while the induced-\(X\) cycle exclusion remains separate. Define

\[
P_t(j,y)=\bigvee_{x\in X}\bigl(A_{jx}\land D_t(x,y)\bigr).
\]

Thus \(P_t(j,y)\) means that a walk takes one arc from \(c_j\) into \(X\) and then at most \(t\) further arcs inside \(X\), ending at \(y\). Its recurrence is

\[
P_0(j,y)=A_{jy},\qquad
P_{t+1}(j,y)=P_t(j,y)\lor
\bigvee_{z\in X}\bigl(P_t(j,z)\land B_{zy}\bigr).
\]

The excursion clauses become

\[
\neg P_9(j,y)\lor\neg T_{yj}
\]

and

\[
\neg P_{s-3}(j,y)\lor\neg T_{y,j+s},
\qquad s=3,\ldots,11.
\]

This existentially absorbs the starting external vertex into the prefix relation and is exactly equivalent to the attachment clauses above. Levels 1 through 9 use \(12\cdot65\cdot9=7020\) variables, with level zero aliased to \(A\). Forward persistence and one-edge propagation again suffice for satisfiability, provided every layer is present. A separate exact encoding must still exclude short cycles wholly inside \(X\); prefix clauses alone do not do so. This alternative was proposed for implementation by the exact-search agent and independently checked against the excursion formulation.

## Optional anchor normalization

Among all directed 12-cycles in a candidate graph, choose \(C\) to maximize the sum of the vertices' full-graph indegrees. This choice is possible in every finite candidate, and it only further selects the cycle being labeled. Whenever \(c_a\to x\to c_{a+2}\), replacing \(c_{a+1}\) by \(x\in X\) gives another simple directed 12-cycle. Maximality implies

\[
d^-(x)\le d^-(c_{a+1}),
\]

or, in the external variables,

\[
|I_x|+\sum_{y\in X\setminus\{x\}}B_{yx}
\le1+\sum_{y\in X}T_{y,a+1}.
\]

This inequality is conditional on both bypass arcs and on this maximum-sum choice of anchor. The one-to-next pattern alone gives no comparison. More generally, an equally long simple external bypass of a cycle segment gives the corresponding inequality between sums of full indegrees of the replaced internal vertices. These comparisons are sound optional restrictions; their practical SAT benefit has not been established.

## Audit

[cycle_anchor.py](cycle_anchor.py) independently checks the 48-pattern table against all locally admissible masks, verifies all 7445 locally permitted single-vertex attachment graphs with the separate BFS implementation in [verify.py](verify.py), and checks the exact excursion reduction on a smaller exhaustive model. The smaller model consists of a fixed chordless 5-cycle, two external vertices, all 83 locally allowed attachment choices for each, and all four directed graphs on the external pair. All \(83^2\cdot4=27556\) cases agree with the full-graph BFS condition. This finite test exercises cycles that can make more than one excursion; it supplements the proof and is not a CH77 enumeration.

The [result](cycle_anchor.json) records the source hash, interpreter version, pattern list, and exact audit counts. Reproduce from the unit directory with:

```sh
mkdir -p .aux
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/cycle_anchor.py --output .aux/cycle_anchor_replay.json
cmp work/cycle_anchor.json .aux/cycle_anchor_replay.json
```

Independent agent review checked the attachment classification, excursion equivalence, zero-length convention, reachability horizons, and indegree normalization. The remaining objective is an actual satisfying graph or a rigorously bounded exclusion with an independently checked certificate; the reduction itself supplies neither.
