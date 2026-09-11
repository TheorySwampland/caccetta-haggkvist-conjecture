# Greedy excess obstruction for the sixth-power backbone

For 77 vertices, retaining the six steps \(1,\ldots,6\) and choosing any seventh distinct outgoing step at every vertex always creates a directed cycle of length at most 11. For 78 vertices, the only choice with girth at least 12 is the constant seventh step 7. The proof below uses the maximum step and a first crossing of an accumulated-excess threshold; it does not assume that the largest-step map is monotone.

This excludes the entire stated family, including extra steps beyond the initially proposed ranges \(7,\ldots,16\) and \(7,\ldots,17\). It does not exclude general CH77 graphs. The 78-vertex conclusion uses the separately reviewed [seven/eight rigidity theorem](seven_eight_rigidity.md) for its final binary case. An independently derived proof using a different closing-budget induction is recorded in [step_extension_structure.md](step_extension_structure.md).

## Family

Let \(n\in\{77,78\}\), and let

\[
s:\mathbb Z/n\mathbb Z\longrightarrow\{7,\ldots,n-1\}.
\]

At vertex \(u\), include precisely the outgoing steps \(1,\ldots,6,s(u)\), modulo \(n\). These are seven distinct outgoing arcs with no loops. Extend \(s\) periodically to the integers. Every lifted arc advances by its positive step, so a lifted path advancing exactly \(n\) gives a simple directed cycle: all intermediate vertices lie strictly between its endpoints and have distinct residues modulo \(n\).

For any integer \(d\ge0\), the six fixed steps can realize a forward advance of \(d\) in exactly \(\lceil d/6\rceil\) steps, with zero steps when \(d=0\). For \(d>0\), use steps 6 followed by a final step between 1 and 6.

## Immediate upper bound on an extra step

If \(s(u)\ge n-60\), follow that extra arc and then return forward to \(u+n\) using fixed steps. The remaining advance is between 1 and 60, so at most ten more arcs are needed. This is a simple cycle of length at most 11.

Consequently a putative graph of girth at least 12 must satisfy

\[
7\le s(u)\le n-61.
\]

Thus the largest remaining step

\[
m=\max_u s(u)
\]

lies in \(7,\ldots,16\) when \(n=77\), or \(7,\ldots,17\) when \(n=78\). The bound on the proposed search family follows directly from one extra arc and fixed return steps.

## First crossing of the excess threshold

Choose a vertex \(u\) with \(s(u)=m\). Starting there in the integer lift, repeatedly follow the extra arc. Write \(S_k\) for the total advance after \(k\) such arcs, and set

\[
H_k=S_k-6k,
\qquad
B=n-66.
\]

The first increment has excess \(H_1=m-6\). Every later increment of \(H\) is between 1 and \(m-6\), because every extra step lies between 7 and \(m\). No monotonicity of \(v\mapsto v+s(v)\) is used.

Take the first \(k\) such that \(H_k\ge B\). Since \(m\le n-61=B+5\), the initial value satisfies \(H_1\le B-1\). Thus this crossing occurs after the first step. Since each subsequent excess increment is at least one,

\[
k\le 1+\bigl(B-(m-6)\bigr)=B-m+7.
\tag{1}
\]

Immediately before the crossing, the integer value of the excess is at most \(B-1\). The next increment is at most \(m-6\), so

\[
H_k\le B+m-7,
\qquad
S_k\le6k+B+m-7.
\tag{2}
\]

If

\[
k\le11
\quad\text{and}\quad
6k+m\le73,
\tag{3}
\]

then (2) gives \(S_k\le66+B=n\). The threshold inequality gives the complementary bound

\[
n-S_k
=66+B-6k-H_k
\le6(11-k).
\tag{4}
\]

The remaining advance is nonnegative, so it can be completed using at most \(11-k\) fixed steps. The extra-arc prefix followed by these fixed steps advances exactly \(n\), and therefore gives a simple directed cycle of length at most 11.

## The 77-vertex conclusion

Here \(B=11\). For every possible \(m\ge7\), (1) yields

\[
k\le18-m\le11,
\qquad
6k+m\le108-5m\le73.
\]

Thus (3) always holds, and the closing construction produces a forbidden cycle. There is no 77-vertex graph of girth at least 12 in this family.

The boundary \(m=7\) causes no exception: all extra steps are then 7, the first crossing occurs at \(k=11\), and \(S_{11}=77\) is already an 11-cycle.

## The 78-vertex conclusion

Here \(B=12\). If \(m\ge9\), then (1) gives

\[
k\le19-m\le10,
\qquad
6k+m\le114-5m\le69<73.
\]

The same closing construction again produces a forbidden cycle. Hence every graph in this family with girth at least 12 must have \(m\le8\).

If \(m=8\), the extra step is either 7 or 8 at every vertex, with a nonempty set of 8 choices. The independently reviewed [seven/eight rigidity proof](seven_eight_rigidity.md) shows that every such choice creates a simple directed 11-cycle.

The sole remaining possibility is \(m=7\), so every extra step is 7. This is \(C_{78}(1,\ldots,7)\), whose girth is 12.

The threshold argument alone does not settle \(m=8\). For example, the possible extra-step word consisting of an 8, nine 7s, and an 8 first crosses \(B=12\) at step 11, with total advance 79. Its overshoot explains exactly why the separate binary rigidity argument is needed. This word is not asserted to give a graph of large girth.

## Scope with additional arcs

The 77-vertex exclusion also applies to a graph of minimum outdegree at least 7 that contains all six cyclic steps \(1,\ldots,6\). Choose one additional outgoing arc at each vertex and apply the theorem to the resulting subgraph. A short cycle in that subgraph is also a short cycle in the original graph.

For 78 vertices, a graph of minimum outdegree at least 7, girth at least 12, and containing all six cyclic steps must be exactly \(C_{78}(1,\ldots,7)\). Every selection of one additional arc at each vertex must choose step 7 everywhere by the theorem. If any other additional arc existed, selecting it at its tail would contradict that conclusion. This consequence is invariant under relabeling, but it still requires the entire sixth power of a directed Hamiltonian cycle as a subgraph.

A successful CH77 search, or a 78-vertex seed with different structure, therefore has to leave this backbone family. In the fixed cyclic labeling, at least one of the six retained short-step arcs must be absent. This is a restriction on a representation; it is not an exclusion of arbitrary degree-seven digraphs.

## Exact arithmetic check

[step_extension_lift.py](step_extension_lift.py) independently checks all finite extra-step words relevant to the threshold argument through a small state recurrence. For each allowed pair \((n,m)\), it starts at \((k,H)=(1,m-6)\), extends every nonterminal state by every step in \(7,\ldots,m\), and stops a word exactly when \(H\ge B\). States with the same \((k,H)\) are merged while their exact integer multiplicities are added. Thus the recurrence covers all such step words, including words that may not arise from a consistent periodic graph; this larger scope makes the arithmetic check sufficient for every graph trace used in the proof.

At every terminal state the program checks \(S=6k+H\le n\) and \(k+\lceil(n-S)/6\rceil\le11\). It also records the explicit \(m=8\) overshoot word, so that this exceptional case is not accidentally folded into the threshold conclusion.

The preserved [result](step_extension_lift_result.json) covers 19 parameter pairs, 632 visited states, and 394 terminal states. All checks passed in under one millisecond. This is a finite-state arithmetic check of the proof, not an exhaustive enumeration of labeled digraphs; the unrestricted family conclusions follow from the argument above.

From the research-unit directory, with the cache exports in [README.md](../README.md):

~~~sh
uv run work/step_extension_lift.py --output work/step_extension_lift_recheck.json
~~~

The script uses the unit's Python 3.13.2 and only the standard library. The result binds the script by SHA-256. No SAT solver or external mathematical theorem is used by this check.
