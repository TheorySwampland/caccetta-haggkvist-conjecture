# Acyclic first-return suppression

Deleting an acyclic set and replacing every path through it by one arc generalizes [independent-set suppression](direction_suppression.md). The ordinary covering transfer remains valid, and actual girth is exactly the minimum number of surviving vertices on an original directed cycle. The explicit serial construction below shows a strict capability beyond one independent deletion: its best induced-support covering gap is exactly one after every single independent suppression, whereas a specified acyclic deletion gives gap two-thirds.

The daughter is the already known five-vertex graph used in [the composition assessment](direction_composition.md). Constructing its parent by inverse serial expansion makes this a causal control of the operator, not a new benchmark or a reason to launch another search. The final section also extends the existing one-branch-cycle obstruction to arbitrary acyclic deletion, so the previously frozen suppression parent is not reopened by this generalization.

## Operator

Let \(D\) be a nonempty finite loopless simple digraph with every outgoing row nonempty. Let \(S\subseteq V(D)\) induce an acyclic digraph, and put \(R=V(D)\setminus S\). Define the first-return graph \(H\) on \(R\) by

\[
u\longrightarrow v\text{ in }H
\quad\Longleftrightarrow\quad
\text{there is a positive-length directed path from }u\text{ to }v\text{ in }D
\text{ whose internal vertices all lie in }S.
\]

For \(u=v\), the witness is a positive closed walk with all internal vertices in \(S\); its resulting loop is retained. Multiple path witnesses give one binary arc. Old arcs within \(R\) are included as paths with no internal vertex. Thus this is the complete first-return relation, rather than a selection of paths or merely a two-step closure.

In block form, write the adjacency of \(D\), with rows and columns ordered as \(R,S\), as

\[
A_D=
\begin{pmatrix}
 A&B\\
 C&F
\end{pmatrix}.
\]

All operations in the following identity are Boolean:

\[
A_H=A\lor B F^* C,
\qquad
F^*=I\lor F\lor\cdots\lor F^{|S|-1}.
\]

For \(S=\varnothing\), take \(H=D\) directly. Acyclicity makes \(F\) nilpotent, so the displayed finite expression includes every path through \(S\). If \(S\) is independent, \(F=0\), and this is exactly the previously studied operator \(A\lor BC\). More generally, eliminating acyclic vertices one at a time also computes this full relation; the comparison below concerns one simultaneous independent deletion, not all possible sequences of independent deletions.

Because every finite digraph without an empty outgoing row contains a cycle, acyclicity of \(S\) ensures \(R\ne\varnothing\). Every row of \(H\) is nonempty: a path entering \(S\) can be continued until it leaves \(S\), since it cannot remain forever in a finite acyclic subgraph.

## Cover and degree

For a finite digraph \(G\) without empty outgoing rows, including a graph with retained loops, use the ordinary covering program

\[
\tau(G)=\min\left\{\sum_v x_v:x_v\ge0,\quad
\sum_{w\in N_G^+(v)}x_w\ge1\text{ for every }v\right\}.
\]

**Cover transfer.** For every feasible cover \(x\) of \(D\), its restriction \(x_R\) covers \(H\). Consequently,

\[
\tau(H)\le\sum_{v\in R}x_v.
\]

To prove this, fix \(u\in R\). If \(N_D^+(u)\cap S=\varnothing\), its complete old outgoing row is retained, and its old covering constraint suffices. Otherwise, consider the vertices of \(S\) reachable from \(u\) with every intermediate vertex in \(S\). This nonempty acyclic subgraph has a sink \(s\). Every outgoing neighbor of \(s\) in \(D\) lies in \(R\): an outgoing neighbor in \(S\) would belong to the same reachable set and contradict sinkhood. All of \(N_D^+(s)\) is therefore contained in \(N_H^+(u)\). Its old covering constraint supplies at least unit mass in \(x_R\), as required.

In particular, for any optimal parent cover,

\[
\tau(H)\le\tau(D)-x(S).
\]

This argument needs neither positivity of an optimum nor equality in every covering row. Every original row demand is present when obtaining \(x\); rows in \(S\) are removed only by the stated graph operation. Ordinary reoptimization of \(H\) may improve the displayed upper bound further.

If \(\delta^+(D)\ge r\), the same proof gives

\[
|V(H)|=|V(D)|-|S|,
\qquad
\delta^+(H)\ge r,
\]

where a retained loop counts as one distinct destination for this relation. Either an old row of at least \(r\) destinations survives, or the complete old row of a reachable sink in \(S\) supplies that many destinations. This does not guarantee a strict degree gain. A CH candidate must independently have no loop and meet the required actual-girth threshold.

## Actual return

**Girth identity.** With the minimum over all directed simple cycles of \(D\),

\[
\boxed{g(H)=\min_C |V(C)\cap R|.}
\]

Every original cycle meets \(R\), because \(D[S]\) is acyclic. List its retained vertices in cyclic order. The intervening segments are first-return paths, so these distinct retained vertices form a cycle in \(H\). A single retained vertex gives a loop. This proves

\[
g(H)\le\min_C |V(C)\cap R|.
\]

Conversely, lift each edge of a shortest cycle of \(H\) using any witnessing first-return path. This gives a positive closed walk of \(D\); repetitions can occur among vertices of \(S\). Decompose the walk into directed simple cycles. Each constituent cycle meets \(R\), and each uses at most the \(g(H)\) retained vertices of the lifted walk. At least one original cycle therefore has at most \(g(H)\) retained vertices, proving the reverse inequality. Keeping loops is essential to both directions.

For an optional coarse bound, let \(p\) be the largest number of vertices on a directed path in \(D[S]\), counting trivial one-vertex paths and taking \(p=0\) when \(S\) is empty. Thus a nonempty independent set has \(p=1\). Every first-return witness has at most \(p+1\) edges, and hence

\[
\left\lceil\frac{g(D)}{p+1}\right\rceil\le g(H)\le g(D).
\]

The exact identity, rather than this lower bound, determines the comparison. Writing

\[
\Delta(G)=\tau(G)-(g(G)-1),
\]

an optimal parent cover gives

\[
\Delta(H)\le\Delta(D)+g(D)-g(H)-x(S).
\]

The removed covering mass must therefore be compared with actual return shortening. Zero-weight deletion, component changes, and ordinary reoptimization can change that comparison and must not be hidden by a full-graph calculation.

## Serial calibration

Use the five-vertex graph \(Q\) specified by the complete rows

~~~text
0: 1,4
1: 2,4
2: 0,4
3: 0,1,2
4: 3
~~~

It has no loop or digon, and \(0\to1\to2\to0\) proves \(g(Q)=3\). Exact primal and dual certificates are

\[
x_Q=\frac13(1,1,1,3,2),
\qquad
y_Q=\frac13(1,1,1,2,3).
\]

Every outgoing primal sum and incoming dual sum is one. Thus

\[
\tau(Q)=\frac83,
\qquad
\Delta(Q)=\frac23.
\]

These statements are checked directly from the displayed adjacency; the graph and certificates are already recorded in the composition assessment.

Define \(D\) on the fifteen vertices \((v,i)\), where \(v\in\{0,1,2,3,4\}\) and \(i\in\{0,1,2\}\), by the complete rule

\[
(v,0)\to(v,1)\to(v,2),
\qquad
(v,2)\to(w,0)\ \Longleftrightarrow\ v\to w\text{ in }Q.
\]

There are no other arcs. Every directed cycle follows complete chains, so

\[
|V(D)|=15,
\qquad
\delta^+(D)=1,
\qquad
g(D)=9.
\]

A primal gives weight \(x_Q(v)\) to \((v,0)\) and weight one to \((v,1),(v,2)\). A dual gives weight one to rows \((v,0),(v,1)\) and weight \(y_Q(v)\) to row \((v,2)\). Every constraint in both programs is tight, and their common total is

\[
\tau(D)=10+\frac83=\frac{38}{3}.
\]

Now delete

\[
S_{\mathrm{dag}}=\{(v,1),(v,2):v=0,1,2,3,4\}.
\]

Its induced subgraph consists of the five disjoint arcs \((v,1)\to(v,2)\), and is acyclic. Its full first-return graph on \(\{(v,0):v=0,1,2,3,4\}\) is exactly \(Q\). This deletes ten units of the displayed parent covering mass and changes actual girth from nine to three. The child cover is exact, rather than just an inherited upper certificate.

The full-parent gap changes from \(14/3\) to \(2/3\). That numerical comparison overstates the causal gain because the parent already contains induced directed nine-cycles with gap one. The next section proves the sharper comparison against every single independent deletion and every viable induced support of its result.

## Independent deletion envelope

For a general serial expansion of \(Q\), replace vertex \(v\) by a chain with \(\ell_v\ge1\) retained vertices and preserve the same cross-chain rule at its last and first vertices. Put \(L=\sum_v\ell_v\). Each internal chain row forces unit weight on its unique next vertex, giving \(L-5\) forced units. The last rows are exactly the covering constraints of \(Q\) on the five first vertices. Therefore

\[
\tau= L-5+\tau(Q)=L-\frac73,
\qquad
g=\min_{C\text{ a cycle of }Q}\sum_{v\in V(C)}\ell_v.
\]

The cover formula also holds when some \(\ell_v=1\), and it does not require the first-vertex weights to be positive.

Let \(S\) be any independent set of the fifteen-vertex parent \(D\), and let \(H_S\) be its simultaneous shortcut graph. No chain can be deleted completely. The result remains a serial expansion of \(Q\), with

\[
\ell_v\in\{1,2,3\}.
\]

Deleting an internal vertex joins its two chain neighbors. Deleting a first or last vertex moves the corresponding chain entrance or exit; independence prevents both endpoints of any cross-chain arc from being deleted. These observations account for every original arc and every allowed two-edge shortcut, so no additional transition is omitted or introduced by this serial description.

Length one requires deleting both \((v,0)\) and \((v,2)\), leaving \((v,1)\). Consequently \(\ell_3=\ell_4=1\) is impossible: the original arc \((4,2)\to(3,0)\) would join two deleted vertices. It follows that

\[
\ell_3+\ell_4\ge3.
\]

The retained expansion of the core triangle \(0\to1\to2\to0\) gives

\[
g(H_S)\le\ell_0+\ell_1+\ell_2\le L-3,
\qquad
\tau(H_S)=L-\frac73\ge g(H_S)+\frac23.
\]

Thus the whole shortcut cannot explain the better daughter gap. To exclude a hidden improvement from dropping other row demands, the induced-support comparison must also be made explicitly.

### Proper cyclic support

Write \(K=\{0,1,2\}\) for the core triangle and call \(3,4\) the two gates. The proper vertex sets \(T\) for which \(Q[T]\) is cyclic and strongly connected have exactly the following forms:

* \(T=K\).
* Both gates and one core vertex, giving a directed triangle.
* Both gates and two core vertices, giving a four-vertex graph.

Indeed, without both gates the only possible cycle is the complete core triangle, and an extra lone gate cannot belong to that cyclic strongly connected component. With both gates, at least one core vertex is needed for a return. Including all three core vertices gives the full graph \(Q\), leaving precisely the two proper cases listed above.

A serial triangle is an induced directed cycle, so its cover equals its actual girth. In the four-vertex case, write the two core vertices as \(a,b\) with their unique core arc \(a\to b\). The complete base rows are

\[
a:\{b,4\},\qquad b:\{4\},\qquad
3:\{a,b\},\qquad4:\{3\}.
\]

The singleton rows force \(x_4\ge1\) and \(x_3\ge1\), while row \(3\) forces \(x_a+x_b\ge1\). These inequalities give base cover at least three and are simultaneously attained. Thus, with \(L_T=\ell_a+\ell_b+\ell_3+\ell_4\), its serial expansion has

\[
\tau=L_T-4+3=L_T-1.
\]

Its cycles are the two gate triangles and the four-cycle using \(a\to b\). Since all lengths are positive, the four-cycle cannot be shortest, and

\[
g=\ell_3+\ell_4+\min(\ell_a,\ell_b),
\qquad
\tau-g=\max(\ell_a,\ell_b)-1\ge0.
\]

### Terminal component

Let \(W\) be any nonempty induced support of \(H_S\) whose every outgoing row remains nonempty. Choose a terminal strongly connected component \(C\) of \(H_S[W]\). It is cyclic because every row in the support is nonempty and no arc from \(C\) leaves the component.

Every vertex of a cyclic component lies on a cycle. In a serial graph, a cycle containing any vertex of a chain must contain that entire chain: following the unique internal successors reaches the last vertex, and the only entrance from another chain is at its first vertex. Consequently \(C\) consists of complete retained chains over an induced cyclic strongly connected base \(Q[T]\). Partial chains may occur elsewhere in \(W\) as transient suffixes, but cannot alter this description of \(C\). A proper prefix would end at an internal chain vertex whose unique successor is missing, contrary to viability.

The full-base case satisfies \(\tau(C)\ge g(C)+2/3\), and the proper cases above satisfy \(\tau(C)\ge g(C)\). Since the component is terminal, its covering constraints cannot use any weight outside it. Hence

\[
\tau(H_S[W])\ge\tau(C)\ge g(C)\ge g(H_S[W]).
\]

Terminality is essential: the analogous lower bound from an arbitrary cyclic component can fail when its rows can use outgoing mass elsewhere.

It follows that every viable induced support of every single independent suppression has gap at least one. For every \(S\), retaining exactly the three core chains gives an induced directed cycle, which attains gap one. Therefore

\[
\boxed{
\min_{\substack{\varnothing\ne W\subseteq V(H_S)\\
                 H_S[W]\text{ has no empty outgoing row}}}
\Delta(H_S[W])=1
\quad\text{for every independent }S\subseteq V(D).
}
\]

Taking \(S=\varnothing\) includes the original parent. The specified acyclic deletion instead gives \(\Delta(Q)=2/3\), a strict gain of \(1/3\) against this entire comparison envelope. The calculation does not compare against arbitrary iterated independent suppressions: two sequential independent deletions can implement the displayed acyclic deletion.

## One-branch-cycle obstruction

The [one-branch-cycle obstruction](direction_cycle_branch.md) survives the broader operator. Suppose a digraph \(D\) without empty outgoing rows contains a directed simple cycle \(C\) on which every vertex has its full outgoing row equal to its cycle successor, with at most one exceptional owner \(q\). The exceptional row contains its cycle successor and may contain arbitrary other destinations. This is a condition on complete rows in \(D\), not merely on its induced cycle.

For completeness, this condition implies \(\tau(D)\ge g(D)\). On a cycle of length \(k\ge2\), the \(k-1\) nonexceptional rows are distinct singleton rows and give a dual packing of value \(k-1\). If the exceptional row contains another cycle vertex besides its successor, its additional arc followed by the cycle back to \(q\) gives a cycle of length at most \(k-1\), including a possible loop. Otherwise all \(k\) cycle rows are pairwise disjoint, giving a dual packing of value \(k\). Both cases prove the inequality. For a retained loop, \(g=1\), and any covering row already requires total mass at least one.

Now let \(S\) induce an arbitrary acyclic subgraph. The cycle has at least one retained vertex, and its retained vertices form a compressed cycle in the first-return graph. If \(q\) survives, every other retained cycle owner follows singleton rows until the next retained cycle vertex, where the first-return path must stop. Such an owner therefore still has exactly one outgoing neighbor in the shortcut. Only \(q\) can branch.

If \(q\) is deleted, let \(p\) be the retained cycle vertex immediately preceding \(q\) in cyclic order after ignoring deleted vertices. The first-return path starting from \(p\) can reach \(q\) and then use any of its branches, including paths through deleted exterior vertices. Every other retained cycle owner reaches its next retained cycle vertex before it can encounter \(q\), and all rows along that intervening path are singleton rows. Hence only \(p\) can be exceptional. This also covers a compressed loop when there is only one retained cycle vertex.

The first-return graph therefore retains the same one-branch-cycle condition, and its full cover satisfies

\[
\tau(H)\ge g(H).
\]

In particular, record 1 of [the frozen graph bank](new_fractional_result.json), with cycle \(12,13,\ldots,23\) and sole exceptional row \(N_D^+(13)=\{14,5\}\), remains subject to this obstruction after every acyclic suppression. This full-row argument does not classify arbitrary induced supports that destroy the forcing cycle, and no such support exclusion is asserted here.

## Scope and verification

The new result is a reviewed analytic separation between one independent deletion and a general acyclic first-return deletion, including exact actual-girth and ordinary-cover accounting and the complete induced-support comparison for the stated fifteen-vertex control. It requires no regularity, indegree balance, fixed period, source-free normalization, or positive-optimum assumption.

The daughter \(Q\) is known and is not a CH counterexample. Its positive integer expansion uses weights \((1,1,1,3,2)\), giving order eight, exact outgoing degree three and girth three; the CH threshold is also three. The serial construction therefore establishes no new competitive benchmark, and the extra expressive scope alone does not select a new parent, a parameter change, or a solver run.

The serial calibration and induced-support argument received an independent analytic review, including the need to use a terminal component. This note records proofs and exact definitions only. No graph generation, enumeration, LP optimization, solver execution, or computational exclusion was performed in preparing it; any separately recorded fixed verification has its own scope.

The subsequent [fixed verification](direction_state_calibration_result.md) checks the literal parent and child, all independent deletion masks, and the component/length cases used above. It retains the analytical terminal-component step instead of claiming individual enumeration of arbitrary induced supports.
