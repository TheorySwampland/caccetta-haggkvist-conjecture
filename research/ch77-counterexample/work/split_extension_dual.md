# Exact covering value for every single-split completion

Every girth-at-least-twelve supergraph of a proper single-vertex split of \(C_{78}(1,\ldots,7)\), retaining all seed arcs, has fractional covering optimum either \(67/6\) or \(78/7\). The value is \(78/7\) exactly when at least one split copy receives all seven original incoming tails; otherwise it is \(67/6\).

This is a universal statement about the specified split-seed family and all its girth-preserving arc additions, including completions that are not maximal and completions that omit the previously forced arc \(78\to8\). It follows from explicit primal and dual vectors, without enumerating completions or solving an LP for each graph.

## Family and objective

The ordinary vertices are \(O=\{1,\ldots,77\}\), and the two copies of the original vertex zero are \(c_0=0\) and \(c_1=78\). Each copy initially has outgoing neighbors \(1,\ldots,7\). The original seven incoming tails

\[
P=\{71,\ldots,77\}
\]

are partitioned into two nonempty parts, one entering each copy. All other arcs of \(C_{78}(1,\ldots,7)\) remain fixed. Let \(D\) be any simple loopless supergraph of this seed with no directed cycle of length at most eleven.

Define

\[
I_c=\{u\in P:u\to c\text{ is an arc of }D\}.
\]

A copy \(c\) is **full** when \(I_c=P\). This definition counts only the seven original tails, and does not count an incoming arc from the other copy. Arc additions may cause a tail to enter both copies.

The fractional covering optimum is

\[
\tau(D)=\min\left\{\sum_v x_v:x_v\ge0,
\quad\sum_{v\in N_D^+(u)}x_v\ge1\text{ for every }u\right\}.
\]

For the matching dual certificate, use nonnegative row weights \(y_u\) satisfying

\[
\sum_{u:u\to v}y_u\le1\qquad\text{for every }v.
\]

Equal objectives of feasible primal and dual vectors prove the optimum by weak duality.

## Where additional arcs can occur

Every new arc either has a copy as its tail or is an additional arc from \(P\) to a copy. There are no new arcs between ordinary vertices, and no new arc from \(\{1,\ldots,70\}\) to a copy.

For the first assertion, suppose a missing arc \(u\to v\) between ordinary vertices were added. Its positive forward step in the original cyclic labeling is \(d\ge8\). In the original circulant, a return from \(v\) to \(u\) advances \(78-d\le70\) and uses at most ten steps of size at most seven. Lift this path to the split seed. Whenever it enters original zero, use the copy assigned to that incoming tail, and continue with the identical fixed outgoing row of that copy. Its endpoints are ordinary, so it remains a return of at most ten edges. The added arc would create a closed directed walk of at most eleven edges and hence a directed cycle of at most eleven edges, a contradiction.

For the second assertion, from either copy to an ordinary vertex \(u\le70\), advance along the fixed steps in the increasing interval from zero to \(u\). This takes at most \(\lceil u/7\rceil\le10\) edges and uses no incoming arc to a copy. An added reverse arc \(u\to c\) is therefore forbidden.

Both arguments use paths already present in the seed. They remain valid after any number of additions. They prove the stated location restriction directly; a detailed classification of which copy-tail additions are individually safe is not needed for the dual argument.

## Neither copy is full

Let

\[
Z=\{0,7,14,\ldots,70,78\},\qquad
T=\{0,1,\ldots,78\}\setminus Z.
\]

Then \(|T|=67\). Assign both primal and dual weight \(1/6\) on \(T\), and zero on \(Z\).

This primal vector is feasible for every seed. Among seven consecutive old vertices, at most one is in \(\{0,7,\ldots,70\}\), so each original outgoing row contains at least six members of \(T\). Redirecting its old target zero to the clone does not change this count, because both copies have zero weight. The clone's fixed outgoing row also contains six members of \(T\). Adding arcs can only increase the primal row sums.

For an ordinary target, its original incoming block of seven old tails contains at least one member of \(\{0,7,\ldots,70\}\). The only seven-tail cyclic block avoiding this set is \(P=\{71,\ldots,77\}\), whose old target was zero. A clone contributes zero dual weight, as does any new arc with a copy as its tail. The arc-location result excludes all other additions into ordinary targets. Thus every ordinary target receives dual weight at most one.

At a copy \(c\), the only positive-weight incoming tails are those in \(I_c\subseteq P\). If neither copy is full, then \(|I_c|\le6\) for both copies. An arc between the copies has zero weight at its tail. Hence both copy columns also have dual sum at most one.

The two feasible vectors have the same objective, so

\[
\boxed{\tau(D)=67/6\quad\text{if neither copy is full}.}
\tag{1}
\]

## At least one copy is full

Suppose \(a\) is full, and let \(b\) be the other copy. The induced subgraph on

\[
H=O\cup\{a\}
\]

contains the entire standard \(C_{78}(1,\ldots,7)\), with \(a\) occupying cyclic label zero. In fact, it equals that circulant. Any additional arc inside this induced subgraph would have forward step at least eight and would close with a standard return of at most ten edges, contradicting the girth hypothesis. In particular, a full copy has no outgoing ordinary target outside \(\{1,\ldots,7\}\).

Assign primal weight \(1/7\) to every vertex of \(H\), and zero to \(b\). Every row in \(H\) has its seven standard neighbors in \(H\); row \(b\) has the fixed neighbors \(1,\ldots,7\) in \(H\). Thus this is a feasible primal vector of objective \(78/7\).

Use the same vector for the dual. Every target in \(H\) receives exactly seven weighted incoming arcs from \(H\), since \(D[H]\) is the standard circulant. By the arc-location result, the weighted incoming arcs at the remaining target \(b\) number exactly

\[
|I_b|+\mathbf 1_{\{a\to b\}}.
\tag{2}
\]

If \(b\) is not full, this number is at most \(6+1=7\), so the dual is feasible.

If both copies are full, choose \(a\) so that \(a\to b\) is absent. Such a choice exists: both directions between the copies cannot be present, because that would be a directed two-cycle. If one direction is present, take its head as \(a\); if neither is present, either choice works. With this choice, (2) is exactly seven.

Thus there is always a feasible dual matching the primal, including the both-full corner case. It follows that

\[
\boxed{\tau(D)=78/7\quad\text{if at least one copy is full}.}
\tag{3}
\]

The positive support in this case induces an actual standard circulant. The dual calculation includes the remaining zero-weight vertex's column; it is not merely an optimum calculation after deleting that vertex.

## Consequence and scope

Since

\[
\frac{67}{6}=\frac{78}{7}+\frac1{42},
\]

every girth-preserving completion in this family satisfies \(\tau(D)\ge78/7\). No arbitrary choice of additional arcs within this family can improve on the benchmark.

Every such completion has girth exactly twelve, because the fixed ordinary subgraph already contains the twelve-cycle

\[
1,8,15,22,29,36,43,50,57,64,71,77,1.
\]

Its ten initial steps of size seven, followed by steps six and two, are all fixed and avoid both copies. Hence the covering values above exceed the girth-twelve threshold eleven. This excludes the weighted counterexample route based on these particular completed single-split seeds, not other vertex modifications or unrestricted graphs. The conclusion retains all 79 original covering row demands; deleting vertices and discarding their row demands is outside this theorem.

## Direct certificate check

The [companion checker](split_extension_dual.py) constructs the indicated equal primal and dual vectors directly from the complete adjacency and verifies every row and column with integer support counts. It performs no LP optimization and no completion search.

The check covers all 63 canonical proper seeds, all fourteen stored split-seed or completed records in [the earlier result](vertex_split_result.json), and three both-full controls: no cross arc, \(0\to78\), and \(78\to0\). It also confirms that the control with both cross arcs has girth two and cannot pass the both-full choice rule. Girth is checked independently for these concrete fixtures. The universal coverage of all completions comes from the proof above, not from these examples.

The constructor distinguishes a full copy by its original-tail set \(I_c\), retains the zero-weight column when checking the dual, and binds the stored examples to their exact graph hashes. The [check result](split_extension_dual_result.json) records the source hashes, selected supports and exact objectives.

From the research-unit directory, reproduce the check with

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/split_extension_dual.py --output work/split_extension_dual_result.json
```
