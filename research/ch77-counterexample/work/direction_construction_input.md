# Conservative resource transfer

An independently conceived finite complete source from conservative particle dynamics has exact directed girth but excessive outgoing-cover mass. The full construction and its natural rotation quotient are excluded below by analytic certificates. No graph was generated or imported, and no mathematical program, solver, benchmark, or verification script was executed. No viable trial or parameter variation is selected. No mathematical novelty claim is made.

The construction was developed after reading [ENTRY.md](../ENTRY.md), from conservative particle dynamics rather than a prescribed child graph. After the derivation, a targeted terminology search found no existing Markdown note describing this resource-transfer source; that observation is not a literature-priority claim.

## Construction

Fix integers \(k\ge3\) and \(h\ge1\). The vertices of \(D_{k,h}\) are the weak compositions

\[
V=\left\{a=(a_0,\ldots,a_{k-1})\in\mathbb Z_{\ge0}^k:\sum_i a_i=h\right\}.
\]

Indices are taken modulo \(k\), and \(e_i\) denotes the \(i\)-th standard basis vector. Include every arc

\[
a\longrightarrow a-m e_i+m e_{i-1},
\qquad 1\le m\le a_i.
\tag{1}
\]

Thus a move transfers any positive amount of the conserved resource from one box to its predecessor. The state set and rule (1) specify the entire finite graph, with no unspecified adjacency choices.

The graph is simple and loopless. Its order is

\[
N=\binom{h+k-1}{k-1}.
\tag{2}
\]

Distinct outgoing transfers have distinct difference vectors: the negative coordinate identifies \(i\), and its magnitude identifies \(m\). Consequently every vertex has outdegree \(\sum_i a_i=h\). The predecessors of \(a\) have the form

\[
a+m e_i-m e_{i-1},\qquad 1\le m\le a_{i-1}.
\]

These are distinct for the same reason, so every indegree is also \(h\).

## Girth

Consider a nonempty directed closed walk, and let \(T_i\) be the total resource transferred across the link \(i\to i-1\). Balance at coordinate \(i\) gives

\[
T_i=T_{i+1}.
\]

All \(T_i\) therefore have the same value. At least one transfer occurs, so that value is positive and every one of the \(k\) links is used. Each arc uses exactly one link, proving that every nonempty closed walk has at least \(k\) arcs.

Conversely, choose any positive coordinate of any state and transfer one unit from it around all \(k\) links. Every move is legal: the unit just received is available for the next transfer. The intermediate states are distinct because the moving unit occupies a different coordinate at each step; after \(k\) steps the starting state returns. Hence

\[
g(D_{k,h})=k.
\tag{3}
\]

In particular there are no digons.

## Cover

For the full graph, retain every row demand and define

\[
\tau(D)=\min\left\{\sum_{v\in V}x_v:x_v\ge0,\ \sum_{u\in N^+(v)}x_u\ge1\text{ for every }v\in V\right\}.
\]

Uniform primal weights \(x_v=1/h\) give a feasible cover of total \(N/h\). Uniform dual weights \(y_v=1/h\) are feasible because every column has \(h\) incoming arcs. Equal primal and dual objectives certify

\[
\tau(D_{k,h})=\frac1h\binom{h+k-1}{k-1}.
\tag{4}
\]

There is also a direct obstruction that does not use regularity. Take the \(k\) pure states \(p_i=h e_i\). Their outgoing neighborhoods are pairwise disjoint. A successor obtained by transferring all \(h\) units is the pure state \(h e_{i-1}\), and those successors are distinct. Every other successor has positive support exactly \(\{i,i-1\}\); for \(k\ge3\), that adjacent coordinate pair identifies the source pure state uniquely. Summing the \(k\) corresponding cover constraints therefore gives

\[
\tau(D_{k,h})\ge k=g(D_{k,h}).
\tag{5}
\]

For completeness, equality in (5) occurs precisely when \(h=1\), or when \((k,h)=(3,2)\). Indeed, for

\[
F_k(h)=\frac1h\binom{h+k-1}{k-1},
\]

one has \(F_k(1)=k\) and

\[
\frac{F_k(h+1)}{F_k(h)}
=\frac{h(h+k)}{(h+1)^2}
=1+\frac{h(k-2)-1}{(h+1)^2}.
\]

For the stated domain, this ratio is at least one, with equality only at \((k,h)=(3,1)\). All other increments are strict.

The counterexample gate at actual girth \(k\) would require a feasible outgoing cover of total at most \(k-1\). Equation (5) rules this out for the full graph, including every strictly positive rational vertex expansion. It does not settle arbitrary state deletion, which also removes row demands and can change the actual girth. No such deletion is proposed or searched here.

## Rotation quotient

Rotating all coordinates is an automorphism. In the full orbit quotient, include an arc between two rotation orbits whenever rule (1) gives an arc between representatives. All pure states belong to one orbit \(P\). The whole-pile move

\[
h e_i\longrightarrow h e_{i-1}
\]

therefore gives a loop at \(P\), so this quotient does not preserve the girth certificate.

Deleting quotient loops does not repair the loss. If \(h\ge2\), choose \(1\le m<h\) and let \(B\) be the orbit of the two-coordinate state \((h-m)e_i+m e_{i-1}\). Then \(B\ne P\), and the legal path

\[
h e_i\longrightarrow (h-m)e_i+m e_{i-1}
\longrightarrow h e_{i-1}
\]

induces the digon \(P\to B\to P\). The loop-deleted quotient thus has girth two. If \(h=1\), the quotient consists of the single pure-state orbit; deleting its loops leaves a sink and no feasible outgoing cover. The full rotation quotient supplies no useful girth-preserving compression in either case.

## Review and status

The independent reviewer `/root/new_construction_lane/resource_transfer_review` checked the order, both degree counts, the exact girth argument, primal and dual certificates, disjoint pure-state neighborhoods, and the equality cases in (5). That reviewer also independently confirmed the quotient loop and digon obstructions, with a separate rotation subreview. The reviewer subsequently read this note and accepted its mathematics and scope without correction.

This is a distinct construction examined analytically, with a complete negative diagnosis for the full source and its full rotation quotient. It supplies no mother-conjecture counterexample, improved covering benchmark, or selected computational trial. No change of parameter, capacity rule, retained state set, or transition rule is selected.
