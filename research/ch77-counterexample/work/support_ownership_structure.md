# Structure after positive-support ownership

The 29 positive columns of the frozen incidence system contain a square, full-positive tight subsystem with the same exact fractional optimum \(1105/147\), incidence rank 29 and transversal number exactly 9. Consequently, the proposed ownership-independent exclusion “every selected set of 29 rows has an eight-column transversal” is false for this instance. A complete finite no-transversal proof is saved below.

This is a useful contained family and control, not a replacement for the broader injection target. The target still allows any 29 distinct original rows among all 48. No girth-nine ownership has been found, and the results here do not exclude all supported graphs.

## Projection and surviving ownership condition

Let \(S_0,\ldots,S_{47}\) be the frozen row sets in [direction_constructive_result.json](direction_constructive_result.json), and let \(x\) be its stored optimal primal. Define

\[
P=\{v:x_v>0\},\qquad R_i=S_i\cap P.
\]

The supported graph has the 29 labeled vertices \(P\), and an injection

\[
f:P\hookrightarrow\{0,\ldots,47\}
\]

defines its outgoing neighborhoods by

\[
N^+(u)=R_{f(u)}.
\]

Every projected row has positive weight at least 1, so none is empty. The inherited cover on \(P\) is feasible for every injection, but its optimum need not remain \(1105/147\) after unused rows are removed. Only the upper bound by that value is automatic.

The exact constraints that survive are row injectivity and the graph conditions on these 29 owners. Looplessness requires \(u\notin R_{f(u)}\). Short-cycle constraints concern only edges between vertices of \(P\). Any injection extends to a permutation of all 48 original rows by assigning the remaining 19 rows arbitrarily to the 19 zero-weight owners. That extension need not be loopless or have large girth: its zero-weight vertices are deleted and are not part of the exported graph.

The original column counts no longer remain fixed when choosing only 29 rows. For a supported vertex \(v\),

\[
d^-(v)=|\{i\in f(P):v\in R_i\}|,
\]

which depends on the chosen row set, though not on which selected row each owner receives. In particular, no positive original indegree lower bound can be imported from the full incidence matrix.

All 48 projected rows remain distinct. Their size distribution is

| Projected row size | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Number of rows | 1 | 14 | 14 | 14 | 5 |

Thus original-row injectivity also prohibits repeating a projected neighborhood in this particular instance. There is no projection multiplicity to quotient out.

The only proper row inclusions are

\[
R_6\subset R_{42},\qquad
R_{14}\subset R_{41},\qquad
R_{29}\subset R_1.
\]

These are not unconditional ownership exclusions. If a larger row is used and its smaller row is unused, replacing it by the smaller row preserves injectivity, preserves the feasible weighted demand and deletes arcs, so cannot decrease girth. If the smaller row already belongs to another owner, that replacement is unavailable; swapping ownership may add arcs elsewhere and is not justified. Dropping all larger rows would therefore change the injection search unless this issue were separately handled.

## Looplessness places no restriction on row selection

Every choice of 29 distinct projected rows admits a loopless assignment to the 29 positive owners.

To prove this, form a bipartite graph between the selected rows and the owners, joining row \(i\) to owner \(u\) when \(u\notin R_i\). Each row has at least \(29-6=23\) available owners. Every owner belongs to at most 10 of all 48 projected rows.

For a nonempty set \(J\) of selected rows:

* If \(|J|\le23\), its union of available owners has size at least 23, hence at least \(|J|\).
* If \(|J|\ge24\), every owner is available to at least one row of \(J\), since no owner belongs to all these rows. The union therefore has all 29 owners.

These inequalities imply a complete matching. One can see this directly from the usual alternating-path argument: if a maximum matching missed a row, the rows and owners reachable from it by alternating paths would give a set of rows with fewer neighboring owners, contradicting the inequalities just proved.

This statement is only about loops. It gives no guarantee of avoiding digons or longer cycles. The saved loopless assignment of the tight subsystem below has girth 2 and is explicitly a data-interface control.

## Full-positive tight subsystem

Use increasing original labels for the positive columns and tight rows. The column map from local labels \(0,\ldots,28\) is

~~~text
[0,2,3,7,8,10,11,12,13,16,17,18,19,20,21,24,28,29,30,31,32,33,35,38,42,44,45,46,47]
~~~

The corresponding local row map is

~~~text
[4,5,6,8,9,10,11,12,15,16,17,18,19,20,22,23,26,28,29,30,31,32,34,35,36,37,39,40,45]
~~~

These are exactly the 29 rows satisfying \(R_i x=1\), and exactly the rows whose coordinates in the stored dual are positive. Let \(A\) be their \(29\times29\) incidence matrix, using the displayed maps. All its row sets are explicitly preserved in [support_ownership_structure_result.json](support_ownership_structure_result.json).

In local column order, the positive primal is \(x'=w/441\), where

~~~text
w = [61,23,86,35,118,59,75,144,121,98,323,21,102,220,176,100,102,144,92,16,68,2,127,155,107,211,181,186,162].
~~~

In local row order, the positive dual is \(y'=z/147\), where

~~~text
z = [12,42,94,93,15,8,28,53,67,50,56,54,56,17,53,11,68,16,6,17,55,35,23,49,28,4,63,10,22].
~~~

Direct rational checks give

\[
Ax'=\mathbf1,\qquad A^Ty'=\mathbf1,\qquad
\mathbf1^Tx'=\mathbf1^Ty'=\frac{1105}{147},
\qquad x',y'>0.
\]

Therefore this square subsystem has the same exact covering optimum as the full matrix. Its rank is 29 by exact rational elimination. Any other optimal primal must make every row constraint tight, because every coordinate of \(y'\) is positive. Invertibility then makes the primal unique. Similarly, positivity of \(x'\) and invertibility show that the dual is unique.

The positive weights also prohibit proper inclusions between distinct tight projected rows: a proper inclusion would give a strictly larger row weight, whereas both row weights equal 1. Thus the tight subsystem is an antichain of 29 distinct row sets.

Its row-size distribution is \(\{2:1,3:10,4:9,5:7,6:2\}\); its column-count distribution is \(\{2:2,3:6,4:13,5:7,6:1\}\). Both are nonconstant.

For any permutation assigning these 29 rows to the 29 owners, the fractional optimum remains exactly \(1105/147\), with the primal unchanged and the dual permuted by ownership. If such an assignment were loopless and had girth at least 9, its positive integer expansion would have

\[
N=\sum_v w_v=3315,\qquad
r=441,\qquad
\left\lceil\frac Nr\right\rceil=8.
\]

Every expanded vertex has exactly 441 outgoing neighbors because \(Aw=441\mathbf1\). This would be a complete mother-conjecture counterexample. No such ownership is provided here. The broad injection target includes this square permutation family, while also allowing selected slack rows and a potentially smaller optimum after row deletion.

## Transversal and packing limits

A set \(T\subseteq P\) hitting every selected projected row forces a directed cycle of length at most \(|T|\) under every ownership of those rows: each owner in \(T\) has an outgoing neighbor in \(T\), so the induced graph on \(T\) has positive minimum outdegree.

The tight subsystem has transversal number exactly 9. The original-label witness

\[
T=\{10,12,17,20,21,38,44,45,47\}
\]

hits every projected row, including all tight rows. Nonexistence of a transversal with at most eight vertices is certified by the complete branching tree in the result file. Therefore selecting exactly these 29 tight rows disproves the universal eight-transversal condition that would have retired the entire injection target.

There is nevertheless a useful boundary constraint. This same \(T\) is a critical transversal of size exactly 9 for the target girth 9. Every candidate supported ownership must induce exactly one spanning directed 9-cycle on \(T\), by the [critical-transversal lemma](critical_transversal.md). Indeed, the induced graph has a cycle because every row hits \(T\); girth at least 9 forces it to span \(T\), and any additional arc within \(T\) closes a cycle of length at most 8 along the spanning cycle.

Consequently the nine owners in \(T\) must receive rows meeting \(T\) in exactly one vertex, and these nine singleton heads must form one cyclic successor permutation. For the full 48-row choice set, the intersection-size distribution is \(\{1:29,2:15,3:4\}\). The singleton-head counts, with original column labels, are

| Head | 10 | 12 | 17 | 20 | 21 | 38 | 44 | 45 | 47 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Available singleton rows | 4 | 3 | 5 | 3 | 3 | 4 | 2 | 3 | 2 |

Every required head is present, so there is no immediate missing-head obstruction. Rows meeting \(T\) twice or three times may still belong to owners outside \(T\); they cannot be deleted globally on this argument. The constraint applies directly to the supported injection because \(T\subseteq P\) meets all 48 available rows. It does not require any condition on deleted zero-weight owners, nor any hypothesis from the separate 50-column experiment. The exact head-to-row lists are saved in the result.

The finite no-transversal proof uses only the following steps. At a node, let \(U\) be the remaining unhit rows and let \(k\) be the remaining budget.

* If \(U\ne\varnothing\) and \(k=0\), no transversal is possible.
* Let \(M=\max_v|\{i\in U:v\in R_i\}|\). If \(|U|>kM\), no \(k\) selected columns can cover all remaining rows.
* Otherwise choose one remaining row \(i\). Every possible hitting set must contain some \(v\in R_i\), so branch on every such column, replace \(U\) by the rows it does not hit, and decrease \(k\) by one.

No feasible leaf occurs. The saved tree has 813 nodes: 255 complete branching nodes and 558 coverage-bound leaves. It does not use SAT, numerical optimization, a heuristic stopping rule or an unrecorded partial search. A separate routine verifies the saved tree using direct sets, checking every branch, state transition and leaf inequality without rerunning the branching search.

The maximum number of pairwise disjoint projected rows is exactly 7 for the full 48-row system. One witness uses original rows

\[
[8,10,11,20,26,38,46].
\]

The feasible positive cover proves an upper bound of 7: each disjoint row has weight at least 1, while the total column weight is \(1105/147<8\).

For the tight subsystem the maximum is exactly 6. A witness uses original rows

\[
[4,6,10,11,20,26].
\]

A complete compatibility-clique enumeration checks its upper bound, using 1,170 recursive calls. The same enumerator also checks the full-system value, using 3,673 calls. It considers each disjoint-row set once in increasing row order and prunes only when even including every remaining compatible row cannot improve the incumbent.

These packing counts do not force a short cycle, nor do they exclude girth 9. They show that the disjoint-neighborhood obstruction seen in earlier construction families is not available here at the target threshold.

## Result and reproduction

The [standard-library checker](support_ownership_structure.py) binds the frozen incidence input by SHA-256, independently checks the original rational certificate, reconstructs the support and tight maps, verifies the positive square certificates and rank, produces and verifies the complete transversal proof, computes both packing numbers and the critical-transversal incidence counts, and exports one loopless control graph. Its final recorded run took about 0.021 seconds. The earlier bounded exploratory checks used well below one second in total.

From the research unit:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run work/support_ownership_structure.py --output /private/tmp/ch77-support-ownership-replay.json
~~~

The mathematical fields and input/source hashes must agree with the stored result; elapsed time may differ. No ownership SAT, full graph search or outer incidence search was performed. The finite incidence properties and contained full-positive subsystem are established; existence of a supported girth-nine ownership remains unresolved.
