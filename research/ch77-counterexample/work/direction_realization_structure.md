# A five-transversal branching inequality

## Result and scope

An exact averaging inequality excludes 33 of the 81 complete two-weight row domains retained in [direction_spectrum_combined.json](direction_spectrum_combined.json). The other 48 domains pass this necessary test; no graph realization is asserted. All twelve remaining spectra whose covering value lies strictly between \(3\) and \(10/3\) pass this particular gate.

The catalogue concerns a minimum-order unrestricted threshold core of order at most ten, girth at least four, and exactly two distinct positive optimal weights with sum below \(10/3\). That scope and its earlier exclusions remain unchanged. For a rejected individual domain, the argument below is stronger than a test of matrix nonsingularity: it excludes every girth-four assignment of its available rows, without using a positive dual, distinct selected rows, or invertibility. It does not exclude arbitrary weight patterns or prove the Caccetta–Häggkvist conjecture.

Only a row-type minimum is computed. There is no enumeration of row-count tables or target adjacency assignments and no target solver call. The five small graphs in the checker are fixed premise controls for the local lemma, not construction seeds.

## A local five-vertex lemma

Let \(T\) be a five-vertex transversal of all available outgoing rows. Any chosen graph therefore has positive minimum outdegree in \(G[T]\). Suppose its directed girth is at least four. For \(u\in T\), put

\[
d_T(u)=|N^+(u)\cap T|.
\]

The sorted internal outdegree profile is one of

\[
(1,1,1,1,1),\quad
(2,1,1,1,1),\quad
(3,1,1,1,1),\quad
(2,2,1,1,1),\quad
(4,1,1,1,1).
\]

To prove this, take a shortest cycle in \(G[T]\). If it has length five, every other arc would be a chord giving a shorter cycle, so \(G[T]\) is the directed five-cycle. Otherwise it is a directed four-cycle \(C\), whose four internal arcs are its only internal arcs. Let \(z\) be the remaining vertex, let \(I\) be its predecessors on \(C\), and let \(B\) be its outgoing heads on \(C\). Positive outdegree gives \(B\ne\varnothing\).

Number the four-cycle modulo four. For each \(i\in I\), absence of a digon or triangle requires

\[
B\subseteq\{i+1,i+2\}.
\]

Hence \(|I|\le2\). If \(|I|=2\), then \(|B|=1\); if \(|I|=1\), then \(|B|\le2\); and if \(I=\varnothing\), then \(1\le|B|\le4\). The cycle owners have outdegree one, with one extra arc for each member of \(I\), while \(z\) has outdegree \(|B|\). These cases give exactly the displayed list.

Define \(f(d)=\min(d-1,2)\) for \(1\le d\le4\). Every listed profile satisfies

\[
\sum_{u\in T}f(d_T(u))\le2.
\tag{1}
\]

Equivalently, if \(N_j\) counts the vertices of internal outdegree \(j\),

\[
N_2+2N_3+2N_4\le2.
\]

The inequality records more than an arc bound: at most two owners can have multiple internal heads, and an owner with at least three internal heads forces the other four internal outdegrees to equal one. The maximum of eight internal arcs occurs only for a four-cycle together with a source pointing to all four cycle vertices.

## Averaging over a complete weight composition

Let the low and high classes have sizes \(a,b\). An available row has a type \((u,v)\), meaning \(u\) low heads and \(v\) high heads. In the frozen domain these types satisfy

\[
pu+qv=D,\qquad 1\le u+v\le a+b-3.
\]

A composition \((s,t)\), \(s+t=5\), is a universal transversal composition precisely when every available type satisfies

\[
u>a-s\quad\text{or}\quad v>b-t.
\tag{2}
\]

Indeed, a disjoint row exists precisely when its type fits inside the complementary class capacities. Thus every five-set with composition \((s,t)\) is a transversal, and (1) holds for every one of them simultaneously.

Fix a low owner and one of its possible row types \((u,v)\). Its loopless domain requires \(u\le a-1\). Choose \(T\) uniformly among the sets of composition \((s,t)\). The owner belongs to \(T\) with probability \(s/a\). Conditional on this event, the other low members form a uniformly chosen \((s-1)\)-subset of \(a-1\) vertices and the high members form a uniformly chosen \(t\)-subset of \(b\) vertices.

With the convention that an out-of-range binomial coefficient is zero, define the unconditional expected contribution

\[
F_L(u,v;s,t)=
\frac{s}{a}
\sum_{i=0}^{s-1}\sum_{j=0}^{t}
\frac{\binom ui\binom{a-1-u}{s-1-i}}
     {\binom{a-1}{s-1}}
\frac{\binom vj\binom{b-v}{t-j}}
     {\binom bt}
f(i+j).
\tag{3}
\]

Set \(F_L=0\) when \(s=0\). A term with \(i+j=0\) has probability zero by (2), so it may be omitted rather than evaluating \(f(0)\). No assumption about independence of different owners is used.

For a high owner, the corresponding coefficient is

\[
F_H(u,v;s,t)=
\frac{t}{b}
\sum_{i=0}^{s}\sum_{j=0}^{t-1}
\frac{\binom ui\binom{a-u}{s-i}}
     {\binom as}
\frac{\binom vj\binom{b-1-v}{t-1-j}}
     {\binom{b-1}{t-1}}
f(i+j),
\tag{4}
\]

with \(F_H=0\) when \(t=0\), and its loopless domain requires \(v\le b-1\).

Let \(m_L(s,t)\) and \(m_H(s,t)\) be the minima of these coefficients over all available row types for the corresponding owner class. Linearity of expectation applied to (1) gives the necessary inequality

\[
a\,m_L(s,t)+b\,m_H(s,t)\le2.
\tag{5}
\]

This is a relaxation: different owners are allowed to attain their minima independently, even if no simultaneous row assignment could do so. That direction is safe for exclusion. Failure of (5) proves impossibility, while passing it supplies no construction.

## An explicit rejected domain

Frozen spectrum 15 has five low vertices of weight \(1/3\), two high vertices of weight \(2/3\), and row types \((1,1)\) and \((3,0)\). Every set with three low and both high vertices is a transversal.

For a low owner, either type has expected contribution \(3/10\). For a high owner, types \((1,1)\) and \((3,0)\) have contributions \(3/5\) and \(4/5\), respectively. Thus

\[
5\cdot\frac3{10}+2\cdot\frac35
=\frac{27}{10}>2.
\]

This rejects every girth-four graph selecting rows from that domain. It does not depend on choosing a four-cycle, a row-count histogram, a fixed seed, or any labeling inside either class.

## Exact certificate

The [checker](direction_realization_structure.py) reads the unchanged 81 indices from the combined result and verifies their source bindings. For each composition satisfying (2), it stores every exact rational coefficient in (3) and (4), the minimizing types, the resulting lower bound, and any strict violation of (5). A second calculation explicitly sums over the five-subsets for each fixed canonical row to check every hypergeometric coefficient. It enumerates subsets of columns, not graph assignments.

The 33 rejected frozen indices are

    15, 21, 53, 56, 63, 65, 70, 75, 85, 124, 134,
    138, 150, 153, 156, 163, 170, 175, 183, 190, 200,
    206, 239, 263, 268, 285, 298, 302, 307, 320, 324,
    328, 331

The [result](direction_realization_structure.json) preserves all 81 records and the exact 48 passing indices. Of those 48, 25 have minimum transversal six or seven and therefore have no universal five-set; they receive no inequality from this lemma. The other 23 have universal five-sets but satisfy every tested inequality. None of these 48 is certified realizable.

Run from the research unit:

    UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_realization_structure.py

The independent Boolean diagnostic may retain the original 81 domains as a broader fixed test. This separate necessary exclusion does not change its original input, solver status, or acceptance conditions.
