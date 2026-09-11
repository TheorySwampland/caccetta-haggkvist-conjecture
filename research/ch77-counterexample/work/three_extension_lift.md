# Three-extra-step lift reduction

Consider 77 or 78 cyclically labeled vertices, with fixed outgoing steps \(1,\ldots,4\) and three further distinct outgoing steps at every vertex. If the girth is at least 12, the following necessary conditions hold:

* At 77 vertices, every extra step is at most 9, and the global maximum extra step is either 8 or 9.
* At 78 vertices, every extra step is at most 16, and the global maximum belongs to \(\{7,8,9,10,12,13,16\}\).
* In the 78-vertex maximum-16 case, a rotation fixes 48 rows completely: six rows have extras \(\{14,15,16\}\), and 42 rows have extras \(\{5,6,7\}\). Only 30 rows remain variable.

These are structural reductions, **not exclusions of the remaining families**. The proof uses a greedy excess threshold and all three available choices at the last extra-arc tail. It assumes no monotonicity of the maximum-step map.

## Family and first crossing

At each vertex \(u\), let the three extras be

\[
5\le a(u)<b(u)<h(u)\le n-1.
\]

The seven outgoing steps are \(1,\ldots,4,a(u),b(u),h(u)\). Extend the step functions periodically to the integers. A lifted path with positive increments and total advance exactly \(n\) gives a simple directed cycle, because its intermediate vertices lie strictly between its endpoints and have distinct residues modulo \(n\).

An extra step at least \(n-40\) immediately gives a cycle of length at most 11: follow it, then complete the remaining advance of at most 40 with at most ten fixed steps. Thus girth at least 12 requires every extra to be at most \(n-41\).

Set

\[
m=\max_u h(u),\qquad B=n-44.
\]

There are three distinct extras at least 5, so every \(h(u)\ge7\). The preceding upper bound gives

\[
7\le m\le n-41=B+3.
\tag{1}
\]

Start at a vertex whose maximum step is \(m\), and repeatedly follow the maximum extra step. Let \(S_k\) be the total lifted advance after \(k\) arcs and let

\[
H_k=S_k-4k.
\]

The initial excess is \(H_1=m-4\). Every subsequent excess increment is at least 3 and at most \(m-4\). Since \(m\le B+3\), the initial value is at most \(B-1\).

Let \(k\) be the first index with \(H_k\ge B\). It exists, is at least 2, and satisfies

\[
k\le K_n(m)
:=
1+\left\lceil\frac{B-m+4}{3}\right\rceil.
\tag{2}
\]

The ceiling argument is positive throughout (1). The usual overshoot estimate is \(H_k\le B+m-5\); using only the last maximum step would close a cycle when \(k\le11\) and \(4k+m\le49\). The next argument improves 49 to 51 by considering all three extras.

## Three choices at the last tail

Suppose the first crossing has \(k\le11\), and put

\[
P=S_{k-1},\qquad q=11-k.
\]

Because \(H_{k-1}\le B-1\),

\[
P\le4(k-1)+B-1=n-4q-5.
\tag{3}
\]

An extra step \(e\) at this tail can be followed by at most \(q\) fixed steps to complete one lap exactly when

\[
e\in I=[L,U]_{\mathbb Z},
\qquad
L=n-4q-P,\quad U=n-P.
\tag{4}
\]

Equation (3) gives \(L\ge5\). The maximum extra \(h\) used by the crossing satisfies \(P+h-4k\ge B\), hence \(h\ge L\).

If \(U\ge m\), the maximum extra itself belongs to \(I\), so it closes a short cycle. Otherwise \(U<m\). Since \(L\ge5\) and \(L\le h\le m\), the interval \(I\) lies inside the allowed step universe \(\{5,\ldots,m\}\). Its complement in that universe has

\[
(m-4)-(4q+1)
=m-4q-5
=m+4k-49
\tag{5}
\]

elements.

If \(4k+m\le51\), this complement has at most two elements. Three distinct extras cannot all lie outside \(I\), so at least one extra closes a cycle. The greedy prefix of \(k-1\) arcs, that chosen extra, and at most \(q\) fixed steps have total length at most 11 and total advance \(n\). They therefore give a simple directed cycle.

We have proved the strengthened closing criterion

\[
k\le11,\qquad 4k+m\le51.
\tag{6}
\]

The chosen final extra can differ from the greedy maximum. No claim that the original crossing endpoint is at most \(n\) is needed.

## Maximum classes excluded by the threshold

It suffices to apply (6) with the upper bound \(K_n(m)\). The recurrence

\[
K_n(m+3)=K_n(m)-1
\]

implies

\[
4K_n(m+3)+(m+3)=4K_n(m)+m-1.
\tag{7}
\]

Thus the closing bound improves along each residue class modulo 3. The first passing maximum in each class is:

| \(n\) | First passing \(m\) | \(K_n(m)\) | \(4K_n(m)+m\) |
| ---: | ---: | ---: | ---: |
| 77 | 7 | 11 | 51 |
| 77 | 11 | 10 | 51 |
| 77 | 15 | 9 | 51 |
| 78 | 11 | 10 | 51 |
| 78 | 15 | 9 | 51 |
| 78 | 19 | 8 | 51 |

Together with the few smaller values in each residue class and the cap (1), this leaves only

\[
\begin{array}{ll}
n=77:&m\in\{8,9,12\},\\
n=78:&m\in\{7,8,9,10,12,13,16\}.
\end{array}
\tag{8}
\]

At \(n=78,m=7\), the bound in (2) is 12, so it must not be used to claim a cycle of length at most 11. In fact this case is the usual \(C_{78}(1,\ldots,7)\) of girth 12.

The exclusions in (8) concern the **global maximum**. For example, they do not forbid an individual extra step of 14 in a graph whose global maximum is 16.

## Eliminating maximum 12 at 77 vertices

Suppose \(n=77,m=12\), and assume there is no cycle of length at most 11. Choose any vertex \(u\) with \(h(u)=12\), and use its maximum-step path. Equation (2) gives \(k\le10\). If \(k\le9\), criterion (6) holds, so necessarily \(k=10\).

The first nine extra arcs begin with 12 and each subsequent maximum is at least 7. Therefore

\[
P=S_9\ge12+8\cdot7=68.
\]

The pre-crossing bound (3) gives the reverse inequality \(P\le68\). Hence \(P=68\), and all eight maximum steps after the initial 12 are exactly 7. In particular,

\[
h(u+12+7j)=7\qquad(0\le j\le7).
\tag{9}
\]

At the next tail \(u+68\), the closing interval is \([5,9]_{\mathbb Z}\), since \(q=1\). To avoid a short cycle, all three extras must lie outside it. With global maximum 12, the only choice is

\[
\{a(u+68),b(u+68),h(u+68)\}=\{10,11,12\}.
\tag{10}
\]

Let \(A\) be the nonempty set of vertices with maximum step 12. Equation (10) gives \(A+68\subseteq A\). Translation is a bijection on a finite set, so \(A+68=A\). Since \(\gcd(68,77)=1\), this forces \(A=\mathbb Z/77\mathbb Z\), contradicting the maximum-7 vertices in (9).

Thus \(m=12\) is impossible. Combining this with (8), every 77-vertex candidate has

\[
m\in\{8,9\}.
\]

In particular, its three extras are selected from \(\{5,6,7,8,9\}\), giving ten possible row choices before any further constraints.

## Structure of maximum 16 at 78 vertices

Suppose \(n=78,m=16\) and there is no short cycle. Choose any \(u\) with \(h(u)=16\). The crossing bound gives \(k\le9\); criterion (6) rules out \(k\le8\), so \(k=9\).

The preceding eight extra arcs satisfy

\[
P=S_8\ge16+7\cdot7=65,
\]

while (3) gives \(P\le65\). Thus \(P=65\), with all seven maximum steps after the initial 16 equal to 7:

\[
h(u+16+7j)=7\qquad(0\le j\le6).
\tag{11}
\]

At \(u+65\), the closing interval is \([5,13]_{\mathbb Z}\), since \(q=2\). The only way for all three extras to avoid this interval is

\[
\{a(u+65),b(u+65),h(u+65)\}=\{14,15,16\}.
\tag{12}
\]

Let \(A\) be the nonempty set of maximum-16 vertices. As before, \(A+65=A\). Since \(\gcd(65,78)=13\), the set \(A\) is a union of full residue classes modulo 13, each containing six vertices. Equation (12) applies to every vertex of \(A\), because translation by 65 permutes \(A\).

For each residue class in \(A\), equation (11) forces maximum step 7 on all the residue classes at relative offsets

\[
S=\{16+7j\bmod13:0\le j\le6\}
=\{3,4,5,6,10,11,12\}.
\]

The set \(S\cup(-S)\) contains every nonzero residue modulo 13. If \(A\) contained two distinct residue classes, their difference or its negative would belong to \(S\). One class would then force maximum 7 on the other, a contradiction. Consequently \(A\) is exactly one residue class modulo 13.

Translate a maximum-16 row to label 0. The following rows are then fixed:

* The six vertices \(u\equiv0\pmod{13}\) have extras \(\{14,15,16\}\).
* The 42 vertices with \(u\bmod13\in\{3,4,5,6,10,11,12\}\) have maximum 7, hence extras exactly \(\{5,6,7\}\).

The remaining 30 vertices have residues \(\{1,2,7,8,9\}\) modulo 13. Their maximum is at most 15, but the proof does not determine their rows or require them to repeat with period 13. This is a restricted remaining search case, not a contradiction.

## Check and scope

[three_extension_lift.py](three_extension_lift.py) and its preserved [result](three_extension_lift_result.json) check all 61 permitted pairs \((n,m)\) against the ceiling and closing criteria. They also enumerate every three-element last-step choice under integer bounds on the preceding advance in the two exceptional cases. Those prefix bounds include all valid graph traces and may include traces inconsistent with a periodic graph, so this check does not assume hidden graph structure.

The only exceptional terminal configurations are:

| Parameter | Crossing index \(k\) | Preceding advance \(P\) | Extras avoiding the closing interval |
| --- | ---: | ---: | --- |
| \(n=77,m=12\) | 10 | 68 | \(\{10,11,12\}\) |
| \(n=78,m=16\) | 9 | 65 | \(\{14,15,16\}\) |

The script also checks the two greatest common divisors and \(S\cup(-S)=\{1,\ldots,12\}\). All checks passed in approximately four milliseconds using Python 3.13.2 and only the standard library. They corroborate the arithmetic and terminal cases; the proofs above establish the graph implications.

From the research-unit directory, with the cache exports in [README.md](../README.md):

~~~sh
uv run work/three_extension_lift.py --output work/three_extension_lift_recheck.json
~~~

The result binds the script through SHA-256. No SAT solve or labeled-graph enumeration was performed for this note. The reduction applies only to graphs retaining every cyclic step \(1,\ldots,4\). It neither supplies a counterexample nor excludes the remaining families or general CH77 graphs.
