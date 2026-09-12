# Local turn dynamics and its parameter gate

Two-symbol context dynamics gives an independently motivated source of complete digraphs: different histories merge at the same ordered pair, while a triple-dependent turn rule can forbid periodic words. The ordinary full-alphabet source is excluded below by a triangle/digon packing count and Shen's published theorem. For arbitrary retained pair states, an exact local covering decomposition excludes the mass-one and locally integral cases. No competitive source input, counterexample, graph-generation run, solver call, or parameter scan results from this assessment.

## Construction

Let \(B\) be a finite alphabet and let \(E\) be a nonempty set of ordered pairs of distinct symbols. For each retained state \(s=(u,v)\in E\), choose a nonempty set of permitted exits

\[
A_s\subseteq O_v:=\{(v,w)\in E\}.
\]

Define the complete turn digraph \(T\) on vertex set \(E\) by

\[
(u,v)\longrightarrow(v,w)
\quad\Longleftrightarrow\quad (v,w)\in A_{(u,v)}.
\]

These data specify every arc. The graph is simple, loopless, and has no sinks. The transition \((u,v)\to(v,u)\) is permitted unless explicitly excluded; both opposed transitions would form a digon.

A closed turn walk is exactly a cyclic symbol word whose adjacent symbol pairs belong to \(E\) and whose consecutive triples obey the permitted-exit rules. Thus its actual girth is the smallest period of an accepted nonempty cyclic word, equivalently the shortest permitted closed walk. This is a return mechanism, but no lower bound useful at the CH threshold follows merely from the presentation.

The initial construction perspective was constrained symbolic dynamics, before comparison with the existing [memory note](direction_memory.md). That note already excludes the full distinct-symbol window and every induced support of an unrestricted line digraph. Triple-dependent transition deletion lies outside its line-digraph identity. The exact results below address some of that additional scope. The [rectangle theory](direction_rectangle_theory.md) repeats the unrestricted line identity and does not state these local-turn conditions. No claim of novelty in the literature is made.

## Local covering decomposition

Write

\[
H=\{v:(u,v)\in E\text{ for some }u\},
\qquad I_v=\{(u,v)\in E\}.
\]

For every \(v\in H\), define the finite local optimum

\[
\tau_v=
\min\left\{
\sum_{e\in O_v}x_e:
x_e\ge0,\quad
\sum_{e\in A_s}x_e\ge1\quad(s\in I_v)
\right\}.
\]

Every such block has at least one demand and at least one exit, by the nonempty-turn hypothesis. All its feasible vectors have total mass at least one. The exit-coordinate blocks \(O_v\) are pairwise disjoint. Every turn-row demand belongs to exactly one block, and coordinates whose tail lies outside \(H\) occur in no demand and receive zero weight at an optimum. Consequently the full outgoing covering optimum satisfies

\[
\boxed{\tau(T)=\sum_{v\in H}\tau_v\ge |H|.}
\tag{1}
\]

There is no unmentioned demand for an inactive head. In particular, (1) must use the head set of the retained states, not the size of an earlier ambient alphabet. Empty retained state sets are excluded; if a permitted-exit set is empty, the covering problem is infeasible and the source cannot supply positive minimum outdegree.

## Equality and local integrality

For one active head \(v\), the equality \(\tau_v=1\) holds if and only if all its permitted-exit sets have a common member. One direction follows by assigning unit weight to that member. Conversely, in a feasible vector of total mass one, every demand forces

\[
\sum_{e\in O_v\setminus A_s}x_e=0.
\]

Its nonempty support therefore lies in \(\bigcap_{s\in I_v}A_s\).

Suppose \(\tau(T)=|H|\). Select a common permitted exit \(e_v=(v,f(v))\) at each active head. Since \(e_v\in E\), its head \(f(v)\) belongs to \(H\). A functional cycle of the map \(f:H\to H\) has length at most \(|H|\). Its selected edge states form a turn cycle: \(e_{f(v)}\) is allowed after every retained state ending at \(f(v)\), including \(e_v\). Hence

\[
\tau(T)=|H|\quad\Longrightarrow\quad g(T)\le |H|=\tau(T).
\tag{2}
\]

More generally, suppose each local covering problem admits an integral optimum. Combining these optima gives an integral global optimum \(x\). Its nonempty positive support \(S\) induces a sinkless turn graph, since every row belonging to \(S\) has a successor with positive weight. Therefore

\[
g(T)\le g(T[S])\le |S|\le\sum_e x_e=\tau(T).
\tag{3}
\]

One natural sufficient condition is that, for each head separately, every permitted-exit set is an interval in a linear ordering of that head's retained exits. To prove integrality directly, repeatedly select the right endpoint of an unhit interval with smallest right endpoint and discard every interval containing that point. The selected points hit every demand. The intervals triggering successive selections are pairwise disjoint: any interval surviving a selection begins strictly to the right of the selected point. If the procedure makes \(k\) selections, those \(k\) disjoint demands require fractional mass at least \(k\), while the selected points supply an integral cover of mass \(k\).

Thus arbitrary retained-state turn systems with locally linear-interval rules satisfy (3). Circular intervals are not covered by this argument. Arbitrary permitted-exit families need not be integral: the three demands on \(\{a,b\},\{b,c\},\{a,c\}\) have fractional optimum \(3/2\) and integral optimum two. Nonintegrality must occur in at least one local block before this source can have \(\tau(T)<g(T)\).

## Full-alphabet source

Now retain every distinct-symbol pair over an alphabet of size \(q\ge2\), so

\[
N=|E|=q(q-1).
\]

Keep arbitrary nonempty turn sets; no interval hypothesis is imposed. Put \(r=\delta^+(T)\ge1\). There are at most \(q-1\) exits from any state, so \(N/r\ge q\). If \(T\) has a digon, it already satisfies the CH bound. If it has a directed triangle, then \(q\ge3\), and again its girth is at most \(\lceil N/r\rceil\).

It remains to consider turn selections without directed cycles of lengths two or three. The ambient transitions split into two disjoint classes:

* The \(N(q-2)\) nonbacktracking transitions \((u,v)\to(v,w)\), with \(u,v,w\) distinct, partition into edge-disjoint directed triangles \((u,v)\to(v,w)\to(w,u)\to(u,v)\). Each transition belongs to exactly one such cyclic orbit. At most two transitions from each orbit may survive.
* The \(N\) backtracking transitions \((u,v)\to(v,u)\) partition into \(N/2\) edge-disjoint digons. At most one transition from each digon may survive.

Counting all retained transitions and comparing minimum with average outgoing degree gives

\[
r\le \frac{2(q-2)}3+\frac12
=\frac{4q-5}{6}<\frac{2q}{3}.
\tag{4}
\]

Thus \(q>3r/2\), and since \(t(t-1)\) is strictly increasing for \(t\ge1\),

\[
N=q(q-1)
>\frac94r^2-\frac32r
\ge 2r^2-3r+1.
\tag{5}
\]

The final inequality holds for every integer \(r\ge1\), because the difference is \(r^2/4+3r/2-1\ge3/4\).

Shen's theorem states that a finite digraph of order \(N\) and minimum outdegree at least \(r\) has girth at most

\[
\max\{\lceil N/r\rceil,2r-2\}.
\]

In particular it satisfies CH when \(N\ge2r^2-3r+1\). Combining this published theorem with (5) proves CH for the entire ordinary full-alphabet turn source, even with arbitrary triple-dependent transition deletion. The theorem statement was checked in the indexed primary publisher abstract of [Jian Shen, *On the girth of digraphs*, Discrete Mathematics 211 (2000), 167–181, DOI 10.1016/S0012-365X(99)00323-4](https://www.sciencedirect.com/science/article/pii/S0012365X99003234) on 2026-09-13. Its full proof was not inspected here; this is the same source limitation recorded in [structure.md](structure.md).

## Remaining scope

The full-alphabet count uses every pair state and its resulting order \(q(q-1)\). Deleting states changes that order and the ambient triangle packing; positive integer clone expansion introduces several vertices representing the same pair. Neither operation is excluded by (5). The local decomposition (1) still applies to arbitrary retained pair states, but (2) and (3) require their explicit additional hypotheses.

The remaining constructive input would need a retained-state pattern with nonintegral local covering, a certified long shortest permitted cyclic word, and quantitative outgoing covering mass at most one less than that actual girth. A presentation in terms of turns supplies none of these jointly. A single-face rotation rule controls only one deterministic successor at each state; adding branching turns requires a new return proof. No such input was produced, and no computation is selected from this source.

An independent subagent reviewed the decomposition, inactive-coordinate handling, equality-cycle lift, integral-support argument, and direct interval proof before this note was written. A separate follow-up audit passed the full-alphabet triangle/digon count, the short-cycle cases, and the parameter substitution, and independently rechecked Shen's statement in the primary publisher abstract. Only read-only repository and primary-source inspection was used; no source was executed or imported, and no graph was generated.
