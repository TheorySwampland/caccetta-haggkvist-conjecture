# A seventh neighbor beyond six fixed steps

On 77 vertices, no graph containing all forward steps \(1,\ldots,6\) can have minimum outdegree at least seven and directed girth at least twelve. On 78 vertices, the unique graph with those properties is \(C_{78}(1,\ldots,7)\).

The proof below first treats exact outdegree seven, allowing an arbitrary seventh neighbor independently in every row. It then extends the conclusion to minimum outdegree at least seven by deleting extra arcs. This excludes a restricted family containing a prescribed six-step circulant backbone. It does not exclude unrestricted CH77 graphs or resolve the mother conjecture.

## Exact family

Let \(n\in\{77,78\}\). For every \(u\in\mathbb Z_n\), choose an integer

\[
h(u)\in\{7,8,\ldots,n-1\},
\]

independently of the choices in the other rows. Define \(D_h\) by

\[
N_{D_h}^+(u)=\{u+1,\ldots,u+6,u+h(u)\}\pmod n.
\]

The graph is finite, simple and loopless, with exactly seven outgoing neighbors per vertex. Conversely, every exact-outdegree-seven graph containing the stated six fixed arcs at every vertex has this form.

**Claim.** If \(D_h\) has no directed cycle of length at most eleven, then \(n=78\) and \(h(u)=7\) for every vertex \(u\).

Extend \(h\) periodically to the integers. A lifted edge advances by one of the positive integer steps \(1,\ldots,6,h(u)\). The map \(u\mapsto u+h(u)\) need not be nondecreasing. No monotonicity assumption is used in this proof.

## Completing a lifted path

Suppose a lifted directed path starts at \(u\), uses \(k\le11\) steps, and has total advance \(S\) with

\[
n-6(11-k)\le S\le n.
\tag{1}
\]

If \(S=n\), it already closes modulo \(n\). If \(S<n\), the remaining positive distance \(n-S\) can be traversed using

\[
\left\lceil\frac{n-S}{6}\right\rceil\le11-k
\]

of the fixed steps \(1,\ldots,6\). For example, use steps of size six and, if needed, one final step in \(\{1,\ldots,5\}\). Thus (1) produces a directed cycle of length at most eleven.

The cycle is simple. Every lifted step is positive and the total advance after completing the path is exactly \(n\). The vertices before its final endpoint therefore lie in \([u,u+n-1]_{\mathbb Z}\), are strictly increasing, and have distinct residues modulo \(n\).

Consequently, under the claim's no-short-cycle hypothesis, any lifted \(k\)-step path whose advance \(S\) is at most \(n\) must satisfy

\[
S\le n-67+6k.
\tag{2}
\]

This implication is only used when \(S\le n\) has first been established. A path that overshoots \(n\) is not covered by the completion argument.

## Nine extra steps bound every row

Applying (2) to one extra edge first gives

\[
7\le h(u)\le n-61\qquad\text{for every }u.
\tag{3}
\]

Indeed, the defining range already gives \(h(u)<n\). Every extra step at least \(n-60\) could be closed with at most ten fixed steps, so is forbidden.

Starting at an arbitrary integer \(u\), repeatedly follow the extra edge. Define

\[
v_0=u,\qquad v_{i+1}=v_i+h(v_i),\qquad S_k(u)=v_k-u.
\]

These are actual lifted paths, whether or not the extra-edge map is monotone. We prove for every starting vertex \(u\) that

\[
S_k(u)\le n-67+6k\qquad(1\le k\le9).
\tag{4}
\]

The case \(k=1\) is (3). Suppose (4) holds at \(k-1\), with \(2\le k\le9\). The global bound (3) gives

\[
\begin{aligned}
S_k(u)
&=S_{k-1}(u)+h(v_{k-1})\\
&\le n-67+6(k-1)+n-61\\
&=2n-134+6k\\
&\le2n-80<n.
\end{aligned}
\]

The last strict inequality holds for both \(n=77\) and \(n=78\). The advance is therefore below \(n\), so (2) applies and proves (4).

At \(k=9\), this gives \(S_9(u)\le n-13\). The other eight extra steps each advance at least seven, hence

\[
h(u)+8\cdot7\le S_9(u)\le n-13.
\]

Because the starting vertex was arbitrary, every row now satisfies the sharper bound

\[
h(u)\le n-69.
\tag{5}
\]

This is \(h(u)\le8\) at order 77 and \(h(u)\le9\) at order 78.

## A tenth extra step gives the final bound

Use (4) at \(k=9\) and the new global bound (5). For every \(u\),

\[
S_{10}(u)=S_9(u)+h(v_9)
\le(n-13)+(n-69)
=2n-82<n.
\]

Again (2) applies, now giving

\[
S_{10}(u)\le n-7.
\]

The other nine extra steps advance at least \(9\cdot7=63\), so

\[
h(u)+63\le S_{10}(u)\le n-7,
\qquad
h(u)\le n-70.
\tag{6}
\]

For \(n=77\), equations (3) and (6) force \(h(u)=7\) in every row. The \(+7\) arcs form seven directed eleven-cycles, one in each residue class modulo seven. This contradicts the no-short-cycle hypothesis, proving exclusion of the entire order-77 family.

For \(n=78\), the same equations force \(h(u)\in\{7,8\}\). The [seven-eight rigidity theorem](seven_eight_rigidity.md) proves that every nonempty set of rows using step eight creates a simple eleven-cycle. Hence every row must instead have \(h(u)=7\). The resulting \(C_{78}(1,\ldots,7)\) has girth twelve, so it is indeed the unique admissible graph in this exact-degree family. This completes the proof of the claim.

## Minimum-degree consequence

Now let \(D\) be any finite simple loopless graph on these labeled vertices containing all six fixed arcs and having minimum outdegree at least seven. Choose exactly one additional outgoing arc in every row and delete all other additional arcs. The resulting graph is some \(D_h\), and deleting arcs cannot create a directed cycle.

At order 77, the claim makes girth at least twelve impossible even after this deletion, so it is impossible for \(D\).

At order 78, suppose \(D\) has girth at least twelve. If it contained any additional arc whose forward step were different from seven, choose that arc in its row and choose arbitrary additional arcs in the other rows. The resulting \(D_h\) would contradict the claim. Thus every additional arc of \(D\) has step seven. The minimum-degree condition requires that arc in every row, and \(D=C_{78}(1,\ldots,7)\).

## Independent argument and scope

The independently derived [maximum-step argument](step_extension_lift.md) proves the same restricted-family conclusion by following the accumulated excess over steps of size six. The present argument instead bounds all nine-step extra-edge paths, derives a global row bound, and applies the completion inequality once more to ten-step paths. Both arguments use the earlier seven-eight theorem for the final order-78 case.

The conclusion covers arbitrary seventh-neighbor choices, including choices outside the ranges \(7,\ldots,16\) and \(7,\ldots,17\): those larger choices are already excluded by the one-edge completion in (3). It does not require equal indegrees, prescribed extra-edge periodicity, or a monotone extra-edge map.

The fixed six-step backbone is essential to the scope. Neither proof excludes general graphs that omit some of those prescribed arcs or use a different cyclic backbone. The order-78 circulant remains a graph satisfying the mother conjecture, not a counterexample.
