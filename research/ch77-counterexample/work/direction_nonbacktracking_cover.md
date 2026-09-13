# Nonbacktracking edge dynamics and its covering obstruction

Nonbacktracking edge dynamics cannot supply a CH counterexample, even after arbitrary induced-state deletion and positive integer clone expansion. For every nonempty sinkless state graph in this family, its fractional outgoing covering optimum is at least its directed girth. Both the actual return length and the exact covering optimum have direct formulas below.

This construction was formed independently as finite nonbacktracking flow and then compared with the existing notes. Its states and legal updates are a special case of the [local turn construction](direction_independent_source.md), whose decomposition into disjoint exit blocks is reused here. The [memory note](direction_memory.md) already proves the exact covering obstruction for unrestricted line digraphs and every induced support of a line digraph. The present result handles the additional prohibition against immediate reversal, including nonintegral local cover optima and asymmetric retained supports. It is a restricted extension within the same edge-state presentation, not a new construction mechanism or a claim of priority in the literature.

## Complete state definition

Let \(D=(V,F)\) be a finite loopless simple digraph with \(F\ne\varnothing\). Opposite host arcs are allowed. Define its nonbacktracking edge graph \(B(D)\) to have vertex set \(F\), with every transition specified by

\[
(u,v)\longrightarrow(v,w)
\quad\Longleftrightarrow\quad
(u,v),(v,w)\in F,\qquad w\ne u.
\tag{1}
\]

There are no other transitions. Thus \(|V(B(D))|=|F|\). The state graph is simple and loopless. It also has no digon: a return transition from \((v,w)\) to \((u,v)\) would require \(w=u\), contradicting the first transition's nonbacktracking condition.

For each host vertex write

\[
I_v=N_D^-(v),\qquad O_v=N_D^+(v),\qquad
d_v=|O_v|,\qquad
H=\{v:I_v\ne\varnothing\}.
\]

The exact outgoing neighborhood of the state \((u,v)\) is

\[
N_{B(D)}^+((u,v))
=\{(v,w):w\in O_v\setminus\{u\}\},
\]

so its ordinary outdegree is \(d_v-\mathbf 1_{u\in O_v}\). Consequently, \(B(D)\) is sinkless if and only if

\[
O_v\setminus\{u\}\ne\varnothing
\qquad(v\in H,\ u\in I_v).
\tag{2}
\]

Equivalently, each \(v\in H\) either has \(d_v\ge2\), or has \(d_v=1\) with its unique outneighbor outside \(I_v\). In particular, an active head with no exit, or with a unique reciprocal exit, creates a zero-outdegree state. A host vertex outside \(H\) has no incoming arc and imposes no condition in (2), even if it has outgoing arcs.

The following results assume (2). A state graph failing (2) cannot meet any positive minimum-outdegree requirement.

## Actual return length

A closed state walk of length \(\ell\) is exactly a cyclic host sequence

\[
v_0,v_1,\ldots,v_{\ell-1},v_\ell=v_0
\]

whose consecutive pairs belong to \(F\) and which satisfies

\[
v_{i-1}\ne v_{i+1}
\qquad(i\bmod\ell).
\tag{3}
\]

The condition is cyclic: it includes the turn through \(v_0\) from the last host arc to the first.

Let \(\gamma_{\ge3}(D)\) be the minimum length of a directed simple host cycle having length at least three. Under (2), such a cycle exists and

\[
\boxed{g(B(D))=\gamma_{\ge3}(D)\le |H|.}
\tag{4}
\]

To prove existence and \(\gamma_{\ge3}(D)\le g(B(D))\), take a shortest directed cycle of the finite nonempty sinkless graph \(B(D)\). Project it to its closed host walk. Among the nonempty segments \(v_a,\ldots,v_b\) with \(v_a=v_b\), choose one with minimum length. Its internal vertices are pairwise distinct and differ from its endpoint. Length one would be a host loop. Length two would contain the immediate reversal \(v_a\to v_{a+1}\to v_a\), contrary to (3). The segment therefore gives a directed simple host cycle of length at least three, no longer than the original state cycle.

The extracted segment also satisfies the nonbacktracking condition at its closing turn. Its first and last internal vertices are distinct because it is a simple cycle of length at least three. Thus replacing the continuation of the original walk by the segment's first arc does not introduce a reversal at the identified endpoint. This checks the wraparound condition that a general triple-dependent turn rule would not automatically preserve.

Conversely, every directed simple host cycle of length at least three satisfies (3), including at its closing turn, and its distinct host arcs form a state cycle of the same length. This proves equality in (4). All vertices of that host cycle belong to \(H\), proving the remaining inequality.

Host digons are deliberately ignored by \(\gamma_{\ge3}(D)\): their two edge states have no transition to each other under (1). Thus (4) need not equal the ordinary directed girth of the host. For example, a bidirected triangle has host girth two, while its nonbacktracking edge graph consists of two directed three-cycles.

## Exact outgoing cover

For a finite digraph \(G\), define the outgoing fractional covering optimum by

\[
\tau(G)=\min\left\{\sum_{t\in V(G)}x_t:
x_t\ge0,\quad
\sum_{t\in N_G^+(s)}x_t\ge1
\text{ for every }s\in V(G)\right\}.
\tag{5}
\]

Every state-row demand is retained in (5), including a row whose own coordinate receives zero weight. The dual assigns nonnegative row weights \(y_s\), with each column constrained by \(\sum_{s:s\to t}y_s\le1\), and maximizes \(\sum_s y_s\).

For \(B(D)\), the variables split into disjoint exit blocks \(\{x_{(v,w)}:w\in O_v\}\), indexed by their host tail \(v\). The demands for one active head are exactly

\[
\sum_{w\in O_v\setminus\{u\}}x_{(v,w)}\ge1
\qquad(u\in I_v).
\tag{6}
\]

The corresponding dual column constraints are

\[
\sum_{u\in I_v\setminus\{w\}}y_{(u,v)}\le1
\qquad(w\in O_v).
\tag{7}
\]

These blocks have the following exact optima:

\[
c_v=
\begin{cases}
1,&O_v\setminus I_v\ne\varnothing,\\[2mm]
\dfrac{d_v}{d_v-1},&O_v\subseteq I_v,
\end{cases}
\qquad(v\in H).
\tag{8}
\]

In the first case, choose \(w_v\in O_v\setminus I_v\) and assign \(x_{(v,w_v)}=1\), with every other coordinate in the block zero. This exit is permitted after every incoming state, so every demand in (6) equals one. For a matching dual, choose any \(u_v\in I_v\), assign \(y_{(u_v,v)}=1\), and assign zero to all other incoming rows. Every column sum in (7) is zero or one. Both totals are one, proving the first case exactly.

In the second case, every exit is reciprocal. Condition (2) forces \(d_v\ge2\). There is one demand omitting each of the \(d_v\) exits; their sum gives

\[
(d_v-1)\sum_{w\in O_v}x_{(v,w)}\ge d_v.
\tag{9}
\]

An exact primal sets \(x_{(v,w)}=1/(d_v-1)\) for every \(w\in O_v\). A row indexed by \(u\in O_v\) has sum one; any remaining incoming row, indexed by \(u\in I_v\setminus O_v\), has sum \(d_v/(d_v-1)\). An exact dual sets

\[
y_{(u,v)}=
\begin{cases}
1/(d_v-1),&u\in O_v,\\
0,&u\in I_v\setminus O_v.
\end{cases}
\]

Every column in (7) has sum one, because it sees exactly \(d_v-1\) positive dual rows. Both objective totals are \(d_v/(d_v-1)\), proving the second case exactly. These local optima are nonintegral when \(d_v\ge3\), so the conclusion does not rely on the local-integrality condition of the general turn note.

For \(v\notin H\), no demand uses the block of arcs leaving \(v\). Assign every primal coordinate in that block zero. There is no incoming dual row for this head, and every dual column sum in its block is zero. Such outgoing arcs are still states of \(B(D)\); their own row demands are included in the blocks at their respective heads. Thus source vertices do not disappear from the state graph or from the demand system.

Combining these primal and dual assignments over the disjoint blocks proves

\[
\boxed{\tau(B(D))=\sum_{v\in H}c_v\ge |H|\ge g(B(D)).}
\tag{10}
\]

For the original undirected-host presentation, replace each edge by its two orientations. If the host has minimum degree at least two, every active head is in the second case, so the exact value is \(\sum_v d_v/(d_v-1)\), and the actual return length is the undirected host girth. The directed-host formulation above is needed to retain the conclusion after asymmetric state deletion.

## Every induced support

Let \(\varnothing\ne S\subseteq F\) be any retained set of edge states, and put \(D_S=(V,S)\). The transition rule gives the exact identity

\[
\boxed{B(D)[S]=B(D_S).}
\tag{11}
\]

Both sides retain the same edge states and permit a consecutive pair precisely when its two host arcs remain and are not reversals. This identity allows arbitrary asymmetric deletion; retaining \((u,v)\) does not require retaining \((v,u)\).

If the induced state graph has a sink, its outgoing-cover problem is infeasible and it cannot sustain positive minimum outdegree. Otherwise (4), (8), and (10) apply to \(D_S\). All host neighborhoods, degrees, active heads, and the shortest host cycle of length at least three must be recomputed from \(S\). In particular,

\[
\tau(B(D)[S])\ge g(B(D)[S])
\]

for every nonempty sinkless induced support. Empty support is not a counterexample and is not assigned a girth here.

## Positive clone expansion

Take any nonempty sinkless support graph \(G=B(D_S)\). For each state \(e\in S\), choose a positive integer multiplicity \(a_e\). Replace \(e\) by an independent class of \(a_e\) clones, and for each transition \(e\to f\) include every arc from its first clone class to its second. Include no other arcs. This specifies the complete expansion; it does not permit arbitrary deletion of arcs between retained clone classes.

The resulting finite digraph is simple and loopless. Its order and full outgoing demand at every clone of \((u,v)\) are

\[
N=\sum_{e\in S}a_e,
\qquad
d_a(u,v)=\sum_{w\in N_{D_S}^+(v)\setminus\{u\}}a_{(v,w)},
\qquad
\delta=\min_{(u,v)\in S}d_a(u,v)>0.
\tag{12}
\]

Its girth equals \(g(G)\). Every clone cycle projects to a closed state walk of the same length, which contains a state cycle of no greater length. Conversely, selecting one clone of every state on a shortest state cycle lifts that cycle without changing its length.

The coordinates \(x_e=a_e/\delta\) satisfy every outgoing demand in (5), by (12). Therefore the expanded graph has

\[
\boxed{g= g(G)\le\tau(G)\le\frac{N}{\delta}.}
\tag{13}
\]

It satisfies the CH conclusion, with a bound at least as strong as \(g\le\lceil N/\delta\rceil\). If a stated minimum-outdegree requirement is any integer \(1\le r\le\delta\), then \(g\le N/\delta\le N/r\) gives the corresponding conclusion as well. Thus arbitrary induced-state deletion followed by positive complete clone expansion cannot produce a mother-conjecture counterexample or a CH77 counterexample.

## Scope

The result relies on the exact prohibition in (1). A shortest projected return contains a simple host cycle whose closing turn is automatically legal for this prohibition. The argument does not establish that property for arbitrary triple-dependent turn rules, nor does (11) cover arbitrary transition deletion between retained states. Those more general turn systems are already distinguished in [the local turn note](direction_independent_source.md); no additional variant or computation is selected here.

All formulas and exclusions above follow from the complete finite-state rules and the displayed primal and dual certificates. The initial derivation received an independent proof audit. The work used direct derivation and read-only text inspection; no graph-generation program, solver, parameter scan, or mathematical source execution was run. This is a structural exclusion of the specified source family; the full conjecture remains unresolved.
