# Reset support bound

The [reset-age construction](direction_reset_age.md) retains twelve modular age registers to control every mixed return. The bounds below apply even after adding every possible target-tag action and then deleting arbitrary vertices and arcs. An elementary count excludes degree-seven graphs of order 77 or 78. Combining another elementary lemma with Shen's published girth bound shows that every ordinary subgraph in the expanded family satisfies the Caccetta–Häggkvist bound. The weighted conclusion remains narrower: positive supports of actual girth twelve through 23 are excluded, while arbitrary higher-girth weighted supports remain unsettled. No graph generation or solver run was needed.

## Family

Let

\[
V=\{(t,x):t\in\mathbb Z_{12},\ x\in\mathbb Z_{13}^{12},\ x_t=0\}.
\]

For each target tag \(j\in\mathbb Z_{12}\), give \((t,x)\) the possible destination \((j,y)\), where

\[
y_j=0,\qquad y_h=x_h+1\pmod {13}\quad(h\ne j).
\tag{1}
\]

The original seven-action graph uses only targets \(j=t+i\), for \(0\le i\le6\). Here all twelve targets are allowed. Let \(D\) be any nonempty subgraph of this expanded graph, with arbitrary vertex and arc deletions. Write \(N_D^+(v)\) for its outgoing neighborhood and \(X_j\) for its retained vertices with tag \(j\).

Two facts survive every such deletion. First, a vertex has at most one outgoing neighbor in any fixed tag class. Second, along an arc whose destination tag is not \(j\), age coordinate \(j\) advances by one modulo thirteen. Every word of length less than twelve omits some reset coordinate, so the original mixed-return proof still gives girth at least twelve whenever a directed cycle exists.

## Tag deletion

Suppose \(D\) has minimum outdegree at least \(r\ge2\), and put \(n=|V(D)|\). For every tag \(j\), deleting \(X_j\) removes at most one outgoing neighbor from each remaining vertex. The remaining graph is nonempty: otherwise all vertices would lie in one tag class and every outdegree would be at most one. Its minimum outdegree is at least \(r-1>0\).

Partition the remaining vertices according to their age coordinate \(x_j\in\mathbb Z_{13}\). Every remaining arc goes from phase \(a\) to phase \(a+1\). Starting with any nonempty phase, a vertex in that phase has at least \(r-1\) distinct destinations in the next phase. Repeating this around the thirteen phases shows that all thirteen phases occur and each contains at least \(r-1\) vertices. Thus

\[
n-|X_j|\ge13(r-1).
\tag{2}
\]

Summing (2) over the twelve tags counts each retained vertex eleven times, giving

\[
11n\ge156(r-1),\qquad
n\ge\left\lceil\frac{156(r-1)}{11}\right\rceil.
\tag{3}
\]

For \(r=7\), this yields \(n\ge86\). Consequently neither a CH77 graph nor a degree-seven graph improving the order-78 reference can occur in any vertex-and-arc subgraph of the expanded reset family. This conclusion does not assume strong connectivity, a full set of outgoing actions, or any particular actual girth beyond that already certified by the rule.

## Shared destination

Suppose two distinct vertices \(u=(s,x)\) and \(v=(t,z)\) share an outgoing destination with tag \(j\). Equation (1) forces

\[
x_h=z_h\quad\text{for every }h\ne j.
\tag{4}
\]

There cannot be a directed path from \(u\) to \(v\) of length \(1\le\ell\le10\). Such a path resets at most \(\ell\) coordinates, leaving at least two coordinates unreset. Choose an unreset coordinate \(h\ne j\). Along the whole path it advances by \(\ell\) modulo thirteen, so

\[
z_h=x_h+\ell\not\equiv x_h\pmod {13},
\]

contradicting (4). Therefore vertices connected in either direction by a path of length at most ten have disjoint outgoing neighborhoods.

Let \(C\) be a directed cycle of length \(k\le21\). For every pair of distinct vertices of \(C\), one direction around \(C\) has length at most \(\lfloor k/2\rfloor\le10\). The outgoing neighborhoods of all \(k\) cycle vertices are consequently pairwise disjoint. If the minimum outdegree is at least \(r\), this also gives

\[
n\ge kr.
\tag{5}
\]

## Positive cover

Suppose \(D\) admits weights \(w_v\ge0\) satisfying every retained outgoing-cover constraint

\[
\sum_{z\in N_D^+(v)}w_z\ge1.
\tag{6}
\]

If \(D\) contains a cycle \(C\) of length \(k\le21\), the disjointness just proved lets us sum (6) over its vertices without counting any destination twice. Hence

\[
\sum_{z\in V(D)}w_z
\ge\sum_{v\in V(C)}\sum_{z\in N_D^+(v)}w_z
\ge k.
\tag{7}
\]

In particular, if the actual girth is \(12\le g(D)\le21\), then the ordinary outgoing-cover optimum satisfies \(\tau(D)\ge g(D)\). It cannot reach the fractional counterexample threshold \(g(D)-1\).

For the fixed parameters here, a shortest-cycle refinement extends this conclusion to actual girths 22 and 23. Suppose two vertices \(u,v\) on such a shortest cycle have a common outgoing target \(z\), of tag \(j\). Their non-\(j\) ages agree by (4). The separation lemma already excludes pairs joined by at most ten cycle edges. In either remaining case, choose the direction \(u\leadsto v\) of length eleven.

Every non-\(j\) coordinate must be reset on that eleven-edge segment: otherwise its age would gain eleven modulo thirteen despite the equal endpoint ages. Thus all eleven non-\(j\) coordinates are reset exactly once, coordinate \(j\) is never reset, and their equal endpoint ages are precisely \(0,\ldots,10\), in some order.

If the shortest cycle has length 22, its other eleven-edge segment obeys the same rule. The whole cycle omits reset \(j\), so its age gains \(22\not\equiv0\pmod {13}\), a contradiction.

If its length is 23, consider the twelve-edge segment \(v\leadsto u\). Again every non-\(j\) coordinate must be reset, since an unreset coordinate would gain twelve modulo thirteen. After its last reset, an age lies between zero and eleven, so there is no modular ambiguity. A final age \(a\in\{0,\ldots,10\}\) forces that last reset to occur at position \(12-a\). Hence positions \(2,\ldots,12\) are occupied by the eleven distinct non-\(j\) last resets. Only the first step can reset \(j\). If it does not, the whole cycle omits \(j\), contradicting \(23\not\equiv0\pmod {13}\). If it does, its destination is \(z=T_j(v)=T_j(u)\). The retained arc \(u\to z\), followed by the remaining eleven edges of the cycle from \(z\) to \(u\), is a simple directed twelve-cycle, contradicting shortest girth 23.

Therefore the outgoing neighborhoods on a shortest cycle are pairwise disjoint throughout \(12\le g(D)\le23\), and summing its row constraints gives \(\tau(D)\ge g(D)\). At length 23, the refinement requires a **shortest** cycle; it does not assert disjoint neighborhoods on every 23-cycle in a graph containing a shorter cycle.

This statement includes a support obtained from zero-weight deletion: retain only positive-weight vertices and their mutual arcs, whose row constraints remain satisfied, and then use that support's actual girth. It also includes subsequent arc deletion whenever the retained cover constraints hold. Positive supports of actual girth at least 24 and unrelated state compressions remain outside this weighted exclusion.

## Ordinary subgraph

Shen's published theorem gives

\[
g(D)\le\max\left\{\left\lceil\frac{n}{r}\right\rceil,\,2r-2\right\}
\tag{8}
\]

for a finite digraph of order \(n\) and minimum outdegree \(r>0\). This is an external theorem: its statement was independently rechecked on 2026-09-12 in the indexed primary publisher abstract of [Jian Shen, *On the girth of digraphs*, Discrete Mathematics 211 (2000), 167–181](https://www.sciencedirect.com/science/article/pii/S0012365X99003234). Direct page opening failed and the full proof was not inspected; this is the same source limitation recorded in [structure.md](structure.md).

Every nonempty ordinary subgraph \(D\) of the expanded reset graph with positive minimum outdegree satisfies

\[
g(D)\le\left\lceil\frac{|V(D)|}{\delta^+(D)}\right\rceil.
\tag{9}
\]

To prove this, put \(r=\delta^+(D)\). The case \(r=1\) follows by taking any directed cycle, whose length is at most \(n\). If \(2\le r\le11\) and (9) failed, (8) would force \(g(D)\le2r-2\le20\). The ambient return certificate gives \(g(D)\ge12\). Applying (5) to a shortest cycle therefore gives \(n\ge g(D)r\), contradicting the assumed failure of (9).

It remains to consider \(r=12\), since larger outdegree is impossible. Each ambient vertex has exactly twelve distinct destinations. A subgraph of minimum outdegree twelve must retain all of them at every retained vertex, so its vertex set is closed under every ambient action. The expanded graph contains the original seven-action graph, which is strongly connected by the explicit routing proof in [direction_reset_age.md](direction_reset_age.md). A nonempty successor-closed subset must consequently be the whole vertex set, and all twelve actions must be retained. This full graph has order \(12\cdot13^{11}\) and girth twelve, so (9) holds.

This corollary concerns ordinary subgraphs before any weighted clone expansion. Such an expansion need not have outdegree at most twelve or at most one outgoing neighbor per original tag. Thus (8) and the degree case split do not extend the weighted bound to supports of girth at least 24.

## Removing wraparound

A simpler proposed correction would replace modular ages by a bounded certificate forcing every cycle to visit all twelve tag classes. Any nonempty finite graph with that property and a feasible outgoing cover has total cover mass at least twelve, without requiring at most one destination per tag.

Indeed, feasibility forces every vertex to have an outgoing neighbor and hence forces a cycle. That cycle meets every tag class, so all twelve classes are nonempty. After deleting \(X_j\), the remaining graph is a nonempty directed acyclic graph and has a sink \(v\). Every outgoing neighbor of \(v\) in the original graph lies in \(X_j\). Its cover constraint gives \(\sum_{z\in X_j}w_z\ge1\). Summing over the twelve classes proves total mass at least twelve.

This last observation concerns a proposed stronger tagged return certificate. The actual modular-age graph has thirteen-cycles omitting tag classes, so that extra hypothesis does not hold there. A correction that simply forces all tags to appear on every return therefore cannot attain mass eleven at girth twelve; returns omitting tags or a different representation must remain possible.

## General parameter

The ordinary-subgraph exclusion holds symbolically for every number of tags \(d\ge3\) and modulus \(p\ge d\). Use

\[
V_{d,p}=\{(t,x):t\in\mathbb Z_d,\ x\in\mathbb Z_p^d,\ x_t=0\},
\]

with all \(d\) target-tag actions, each resetting its destination coordinate to zero and incrementing every other coordinate by one modulo \(p\). For any nonempty vertex-and-arc subgraph with minimum outdegree \(r\ge2\), the tag-deletion proof gives

\[
n\ge\left\lceil\frac{dp(r-1)}{d-1}\right\rceil.
\tag{10}
\]

Indeed, deleting one tag leaves minimum outdegree at least \(r-1\) and a unit advance through all \(p\) phases; summing the \(d\) inequalities counts each vertex \(d-1\) times.

Two vertices with a common outgoing destination cannot be connected by a path of length \(1\le\ell\le d-2\): at least two coordinates remain unreset, one different from the common destination tag, and its increment \(\ell\) is nonzero modulo \(p\). Consequently a cycle of length \(k\le2d-3\) has pairwise disjoint outgoing neighborhoods. A feasible cover on a support of actual girth

\[
d\le g\le2d-3
\]

therefore has total mass at least \(g\), exactly as in (7).

For an ordinary counterexample with actual minimum outdegree \(2\le r\le d-1\), Shen's bound would give \(g\le2r-2\le2d-4\), contradicting this disjointness bound together with \(g\ge d\). Minimum outdegree one is elementary. Minimum outdegree \(d\) forces successor closure. The full ambient graph is strongly connected: use target advances by one to visit all tags, with same-tag waits setting the gaps between final resets to any prescribed positive representatives modulo \(p\), as in the original routing proof. Hence such a subgraph is the full graph. Its order is \(dp^{d-1}\), its girth is exactly \(d\) by the reset omission argument and the round-robin age assignment \(0,\ldots,d-1\), and it satisfies CH since \(p^{d-1}\ge d\). Larger outdegree is impossible.

Thus no ordinary vertex-and-arc subgraph of any \(V_{d,p}\) in this range is a counterexample. This is a parameter-uniform deduction from the same mechanism, not a parameter search. Its general weighted exception remains explicit: actual girth at least \(2d-2\) is outside this general cover bound. The separate shortest-cycle argument above sharpens the fixed \((d,p)=(12,13)\) case through girth 23; no corresponding extension for all parameters is asserted.

## Decision

The original memory cost cannot be repaired into any ordinary counterexample merely by selecting a smaller recurrent support and dropping actions, even with all twelve target tags available. The direct count already rejects the 77- and 78-vertex degree-seven targets. The disjoint-neighborhood argument and shortest-cycle refinement also close weighted positive supports of actual girth twelve through 23. No graph search is justified for those excluded targets. A different update rule, a compression that changes these adjacency constraints, or a higher-girth weighted support outside the stated bound would require its own complete rule and reviewed diagnostic.

In the remaining fixed-parameter weighted branch, a qualifying rational cover would have actual support girth at least 24 and least common denominator at least thirteen, by the [existing denominator boundary](denominator.md). This follows from the same published Shen bound after positive expansion and thinning; it is a necessary condition, not evidence for a new target run or for existence of such a support.
