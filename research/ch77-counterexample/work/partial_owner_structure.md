# Path and matching pruning for partial ownership

Short return paths give an exact test for adding one outgoing row to a partial ownership. A perfect-matching test on the resulting safe row domains gives an additional necessary condition for completion. It can reject an acyclic branch even when every remaining vertex has a safe row and the same incidence system has a valid full ownership.

The strongest control below has six vertices: every remaining owner has at least two safe rows, and every unused row has at least two safe owners, yet no matching exists. A four-vertex control supplies a simpler illustration and exhaustive partial-state checks. These are finite semantic controls, not searches on the frozen fifty-row matrix.

## Indexed rows and the partial graph

Let \(V\) have \(m\) vertices, and let \(H_0,\ldots,H_{m-1}\) be indexed nonempty subsets of \(V\). Distinct row indices may have the same neighbor set. An ownership is a bijection \(\pi:V\to\{0,\ldots,m-1\}\), with outgoing neighborhood \(H_{\pi(u)}\) at vertex \(u\).

Fix an integer target girth \(g\ge2\). A partial ownership is an injective map \(f:A\to\{0,\ldots,m-1\}\), where \(A\subseteq V\). Write

\[
U=V\setminus A,
\qquad J=\{0,\ldots,m-1\}\setminus f(A).
\tag{1}
\]

The current partial graph \(G_f\) has all arcs \(a\to x\) with \(a\in A\) and \(x\in H_{f(a)}\), and no arcs with tail in \(U\). The missing tails represent assignments still to be made; their row demands have not been deleted. A valid completion uses every vertex and every indexed row exactly once.

If \(G_f\) already has a directed cycle of length below \(g\), reject the branch. Otherwise, for each \(u\in U\), let

\[
P_f(u)=\{x\in V:\text{a directed path from }x\text{ to }u
\text{ in }G_f\text{ has length at most }g-2\}.
\tag{2}
\]

The length-zero path is included, so \(u\in P_f(u)\). Reverse breadth-first search from \(u\), stopped after \(g-2\) arcs, computes this set together with a concrete shortest return path for each member.

## Exact safety of one row assignment

For an unused row \(i\in J\), assigning \(f(u)=i\) preserves the absence of cycles shorter than \(g\) if and only if

\[
H_i\cap P_f(u)=\varnothing.
\tag{3}
\]

For necessity, an intersection vertex \(x\) gives the newly added arc \(u\to x\) and an existing path \(x\leadsto u\) of length at most \(g-2\). If \(x=u\), the new arc is a loop. Otherwise choose the existing path simple, ending at its first visit to \(u\); together with the new arc it is a simple directed cycle of length at most \(g-1\).

For sufficiency, any newly created simple forbidden cycle must use a new arc. Every new arc has the same tail \(u\), so a simple cycle uses exactly one of them. Deleting that arc leaves an existing path of length at most \(g-2\) from its head back to \(u\), contradicting (3). Existing cycles were excluded before the step.

Define the safe domain

\[
L_f(u)=\{i\in J:H_i\cap P_f(u)=\varnothing\}.
\tag{4}
\]

This is exact for one new assigned tail. It does not assert that several individually safe choices can be made together. For a still-unassigned vertex, return paths can only increase when further rows are assigned, and available row indices can only decrease. Thus an unsafe pair cannot become safe deeper in the same branch.

## A matching requirement and a checkable failure witness

Every valid completion maps the vertices of \(U\) bijectively to \(J\), using only pairs \((u,i)\) with \(i\in L_f(u)\). Therefore the bipartite graph of safe pairs must have a perfect matching. In particular,

\[
\left|\bigcup_{u\in W}L_f(u)\right|\ge |W|
\qquad(W\subseteq U).
\tag{5}
\]

A certificate of branch failure consists of a nonempty \(W\subseteq U\), a set \(T\subseteq J\) with \(|T|<|W|\), and, for every pair \((u,i)\in W\times(J\setminus T)\), an explicit path in \(G_f\) of length at most \(g-2\) from some vertex of \(H_i\) to \(u\). These paths prove \(L_f(u)\subseteq T\) for all \(u\in W\), contradicting injectivity of any proposed completion. It is unnecessary to prove that all rows in \(T\) are safe; containment is enough.

Each path certificate is checked by its endpoints, length and constituent current arcs. A one-vertex path \([u]\) certifies a forbidden loop. The checker also verifies that the proposed owners are unassigned, the proposed rows are unused, the lists have no duplicates, and every required forbidden pair has a witness. The certificate is conditional on the partial ownership that supplies the path arcs.

An ordinary augmenting-path algorithm can find either a perfect matching or such a deficient set. After obtaining a maximum matching, begin alternating reachability from all unmatched left vertices. Let \(W\) and \(T\) be the reached left and right vertices. Every safe neighbor of \(W\) lies in \(T\). Every vertex of \(T\) is matched, since otherwise there would be an augmenting path; its matched owner lies in \(W\). At least one reached owner is unmatched, so \(|T|<|W|\). Short return paths stored when the other pairs were rejected then supply the certificate above.

The matching test remains only necessary. A perfect matching may contain several row assignments that together create a new short cycle. When extending one owner at a time, recompute or update the path information and safe domains after each assignment. Rejecting a branch requires either an actual forbidden cycle, an empty domain, or a valid matching failure certificate; a search timeout supplies none of these conclusions for unexplored branches.

## A four-vertex control with a valid alternative ownership

Take target girth three and rows

\[
H_0=\{1,3\},\qquad H_1=H_2=\{0\},\qquad H_3=\{2\}.
\tag{6}
\]

The complete ownership \([3,1,0,2]\), listing the row owned by each vertex, gives arcs

\[
0\to2,\quad 1\to0,\quad 2\to\{1,3\},\quad 3\to0.
\]

It has directed girth three. The incidence system is therefore feasible at the target girth.

Now fix the different partial ownership

\[
f(0)=0,\qquad f(2)=1.
\tag{7}
\]

Its graph is the directed tree \(2\to0\to\{1,3\}\), hence acyclic. The remaining owners are \(U=\{1,3\}\), and the unused rows are \(J=\{2,3\}\). Both rows avoid both remaining owners, so a loop-only domain check admits every pair and a perfect matching. For example, \([0,2,1,3]\) is a loopless full extension of (7).

However, the existing return paths

\[
0\to1,\qquad 0\to3
\tag{8}
\]

forbid row two, whose neighbor set is \(\{0\}\), at both owners. Each choice would close a directed two-cycle. Row three remains safe at either owner: its only neighbor is two, whose shortest return to either owner has length two, so the newly closed cycles have length three, which is allowed. Exactly

\[
L_f(1)=L_f(3)=\{3\}.
\tag{9}
\]

Every domain is nonempty, but the two owners cannot both own row three. The Hall witness is \(W=\{1,3\}\), \(T=\{3\}\), with the two explicit paths in (8). Hence no target-girth ownership extends (7), despite the valid alternative ownership above.

This example also passes every isolated incidence test on fewer than three vertices. Its minimum transversal size is three: a transversal must contain zero to hit \(H_1,H_2\), two to hit \(H_3\), and one of one or three to hit \(H_0\). The isolated-set peeling argument in [ownership_obstruction.md](ownership_obstruction.md) therefore applies. The companion checker separately finds an acyclic injective row assignment for all four one-vertex subsets and all six two-vertex subsets. Those assignments may differ between subsets, as an isolated test allows.

## A control with no empty or singleton domain on either side

For the stronger six-vertex control at target girth three, take

\[
H_0=\{1,2,3\},\qquad
H_1=H_2=\{4\},\qquad
H_3=H_4=H_5=\{0\}.
\tag{10}
\]

Fix only \(f(0)=0\). The partial graph is the acyclic star \(0\to\{1,2,3\}\). Its safe domains and the reverse safe domains are exactly

| Unassigned owner | Safe rows |
| --- | --- |
| 1, 2 or 3 | 1, 2 |
| 4 | 3, 4, 5 |
| 5 | 1, 2, 3, 4, 5 |

| Unused row | Safe owners |
| --- | --- |
| 1 or 2 | 1, 2, 3, 5 |
| 3, 4 or 5 | 4, 5 |

Every domain on both sides has size at least two. Consequently neither empty-domain rejection nor propagation of a unique possible row or owner detects a contradiction. Nevertheless,

\[
W=\{1,2,3\},\qquad T=\{1,2\}
\tag{11}
\]

is a deficient Hall pair. For every \(u\in W\) and \(i\in\{3,4,5\}\), the existing path \(0\to u\) witnesses the exclusion of assigning row \(i\), whose sole neighbor is zero. The result stores all nine required path certificates. This failure depends on matching several owners simultaneously.

The same incidence system admits the ownership \([1,3,4,5,0,2]\). Its arcs are \(0\to4\), \(4\to\{1,2,3\}\), each of \(1,2,3\) pointing to zero, and \(5\to4\). Its girth is three. Identity ownership is a loopless full extension of the rejected prefix, but has girth two. Thus the loop-only matching test also passes within the rejected branch.

The minimum transversal size is three: the singleton rows require zero and four, and \(H_0\) requires one of one, two or three. All 21 nonempty vertex subsets of size at most two have isolated acyclic injective row assignments, which the checker stores explicitly. Neither that incidence-only test nor the individual safe domains settle this branch.

The duplicate row sets in both controls remain distinct indexed rows, each used exactly once. These examples concern general incidence systems; they are not claimed to have the nonsingular, unique positive LP optimum of the frozen fifty-row matrix. No LP constraint, positive-support condition or weight has been altered or inferred.

## Fixing an incumbent prefix changes the scope

Permanently fixing a prefix of a previously found low-girth assignment restricts the incidence ownership problem to completions of that prefix. A matching failure, exhaustive failure, or checked UNSAT result in that branch excludes only those completions. The four-vertex example proves this is a material distinction even when the fixed prefix is acyclic, every safe domain is nonempty, all isolated small-set tests pass, and the prefix has a loopless complete extension.

For a full-family exclusion, the search must cover all relevant prefix choices, or prove that the chosen restriction is a valid normalization. One sufficient normalization argument uses incidence automorphisms: permutations \(\sigma\) of vertices and \(\rho\) of indexed rows satisfying

\[
\sigma(H_i)=H_{\rho(i)}\qquad\text{for every }i.
\tag{12}
\]

They transform an ownership by \(\pi'(\sigma(u))=\rho(\pi(u))\), preserving its graph up to relabeling and hence its girth. A proposed fixed prefix is without loss of generality only if every relevant ownership orbit has a representative obeying it, or another complete coverage argument is supplied. Arbitrarily choosing a prefix of a low-girth incumbent does not prove this.

Using the incumbent merely to order choices in an otherwise complete backtracking search does not restrict the family. Under a bounded run, however, the unvisited alternatives still remain unresolved. A path or Hall certificate must retain its prefix assumptions when reported or reused.

## Reproduction and scope

Run from the research-unit directory:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/partial_owner_structure.py --output work/partial_owner_structure_result.json
```

The checker uses reverse BFS for safe domains, augmenting paths for matching and Hall witnesses, and a separate direct enumeration of simple cycles as the graph oracle. It enumerates all 24 and 720 full indexed ownerships of the two controls. On the four-vertex system it also checks all 209 partial ownerships at each target girth from two through five, comparing every eligible single-row decision with the cycle oracle and every matching decision with exhaustive assignments of the remaining rows. Stored fixtures include the rejected prefixes, explicit return-path certificates, valid alternative ownerships, loopless rejected-prefix extensions, transversal witnesses, and isolated acyclic assignments. The six-vertex fixture additionally checks every forward and reverse domain and their minimum size of two.

No target SAT run, frozen-fifty-row search, or full-family exclusion is performed. The conclusion is a precise sound branch-pruning mechanism, strict finite controls, and the scope required when a search fixes an incumbent prefix.
