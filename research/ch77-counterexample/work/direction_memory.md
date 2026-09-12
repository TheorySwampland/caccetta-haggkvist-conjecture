# Memory cost in edge and word dynamics

The full-state sliding-window mechanism below delays returns but fails the counterexample parameter gate by a large margin. Pure edge memory has a stronger exact obstruction: its covering optimum is at least its girth, even after arbitrary induced-support deletion. These facts retire these two closely related memory presentations; they do not exclude finite-state constructions with different transition rules or state identifications.

For a digraph \(G\), write

\[
\tau(G)=\min\left\{\sum_v x_v:x_v\ge0,\quad
\sum_{v\in N^+(u)}x_v\ge1\text{ for every }u\right\}.
\]

A positive-weight expansion of girth \(g\) can contradict the mother conjecture only if its normalized total weight is at most \(g-1\). Thus \(\tau(G)>g-1\) excludes every weighting that retains all these row demands.

## A return-delaying window and its gate

Take an alphabet of size \(a\), and let each state be an ordered window of \(m\) distinct symbols, where \(1\le m<a\). A transition forgets the oldest symbol and appends a symbol absent from the entire old window:

\[
(x_1,\ldots,x_m)\longrightarrow(x_2,\ldots,x_m,y),
\qquad y\notin\{x_1,\ldots,x_m\}.
\]

The construction shares successor states among different histories. It has

\[
n=\frac{a!}{(a-m)!},\qquad
d^+=d^-=a-m,\qquad
\tau=\frac{n}{a-m}.
\tag{1}
\]

The degree counts are immediate from the appended or prepended symbol. Uniform primal and dual coordinates \(1/(a-m)\) prove the covering value exactly.

Its girth is exactly \(m+1\). Along a closed walk, the successive last symbols form a periodic sequence, and every \(m+1\) consecutive symbols must be distinct. A period of length at most \(m\) is impossible. Conversely, repeating \(m+1\) distinct symbols gives a simple cycle of that length in the window graph.

For \(m=1\), (1) gives \(\tau=a/(a-1)>1=g-1\). For \(m\ge2\), the product in the numerator satisfies

\[
\frac{a(a-1)\cdots(a-m+1)}{a-m}>a\ge m+1.
\]

Indeed, the product after its first factor contains \(a-m+1>a-m\), and all its other factors are at least one. Thus the complete-state construction always fails \(\tau\le g-1=m\). In particular, imposing girth twelve and exact outdegree seven requires \(m=11,a=18\), giving \(18!/7!\) states instead of a viable CH77-sized object. The arithmetic is stored without constructing that graph.

This window conclusion retains every state and row demand. Arbitrary support deletion or a change in the forbidden-transition rule is a different problem; no exclusion of those variations is inferred here.

## Exact covering transfer for edge memory

Let \(D\) be a finite loopless simple digraph with at least one arc. Its line digraph \(L(D)\) has one state for each arc \(u\to v\), and transitions

\[
(u,v)\longrightarrow(v,w)
\]

for every allowed consecutive pair of base arcs. Put

\[
H=\{v:d_D^-(v)>0\}.
\]

Assume every vertex in \(H\) has positive outdegree. This is exactly the condition that every state of \(L(D)\) has positive outdegree. Then

\[
\boxed{\tau(L(D))=|H|,\qquad g(L(D))=g(D)\le |H|.}
\tag{2}
\]

For each incoming arc ending at \(v\), the covering constraint is the same:

\[
\sum_{w:v\to w}x_{(v,w)}\ge1.
\]

There is exactly one distinct constraint for each \(v\in H\). These outgoing-arc groups are disjoint, so their total mass is at least \(|H|\). Assign mass \(1/d_D^+(v)\) to every arc leaving \(v\in H\), and zero to arcs leaving vertices outside \(H\). This attains the bound. An exact dual assigns

\[
y_{(u,v)}=\frac1{d_D^-(v)}.
\]

For a column \((v,w)\), the dual sum is one if \(v\in H\), and zero otherwise; the dual total is \(|H|\).

If every base vertex has positive indegree and outdegree, \(H=V(D)\), and both displayed primal and dual are strictly positive. Hence \(\tau(L(D))=|V(D)|\) under these exact hypotheses. Positivity of the optimum's coordinates is not asserted to make the optimum unique.

A line-digraph closed walk projects to a base closed walk of the same length, while a shortest base cycle lifts to a line-digraph cycle using its distinct arcs. This proves girth equality. The set \(H\) contains a directed cycle: every \(v\in H\) has an outgoing arc, and that arc's endpoint belongs to \(H\) by definition. Thus the base girth is at most \(|H|\), completing (2).

Repeated pure edge memory therefore cannot help. With positive base indegrees and outdegrees, \(\tau(L^k(D))=|V(L^{k-1}(D))|\), while every iteration retains the same girth. Memory records additional histories without delaying the accepted returns.

## Exact scope under support deletion

The original vertex count cannot simply be retained after deleting states. There is, however, an exact identity for line digraphs. If \(\varnothing\ne F\subseteq E(D)\) is the retained set of arc states and \(D_F=(V(D),F)\), then

\[
L(D)[F]=L(D_F).
\]

If the induced support graph has a zero-outdegree row, it cannot sustain any positive outdegree requirement or finite covering solution. Otherwise (2) applies with

\[
H_F=\{v:d_{D_F}^-(v)>0\},
\]

giving \(\tau(L(D)[F])=|H_F|\ge g(L(D)[F])\). Thus this particular obstruction survives every nonempty induced-support deletion, with its count recomputed correctly. Empty support is not a counterexample and is not assigned a girth here. The conclusion does not automatically survive deleting transitions between retained states or merging different states.

## One exact asymmetric control

Use the base adjacency

\[
0:\{1,2\},\quad1:\{2,3\},\quad2:\{3\},\quad3:\{0\}.
\]

Index its six arc states as \((01,02,12,13,23,30)\). The line digraph has adjacency

\[
0:\{2,3\},\quad1:\{4\},\quad2:\{4\},\quad
3:\{5\},\quad4:\{5\},\quad5:\{0,1\}.
\]

An exact primal is \((1/2,1/2,1/2,1/2,1,1)\), and an exact dual is \((1,1/2,1/2,1/2,1/2,1)\). Every primal row sum and dual column sum equals one, and both totals are four. Both base and line digraph have girth three; \(1\to4\to5\to1\) is a line-digraph cycle. This is a transfer-identity control, not a counterexample candidate.

The line graph is asymmetric. Vertex 5 is uniquely identified by indegree/outdegree \((2,2)\), and vertex 0 by \((1,2)\). An automorphism then fixes 1 as the other successor of 5, fixes 4 as the successor of 1, fixes 2 as the other predecessor of 4, and fixes the remaining vertex 3.

[direction_memory.py](direction_memory.py) and [direction_memory.json](direction_memory.json) retain this one complete graph and its certificates, plus the algebraic window parameter gate. No solver, parameter scan, or large memory graph was used.

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_memory.py --output /private/tmp/ch77-memory-replay.json
~~~

All claims above are proved directly from the transition definitions. These complete memory presentations are excluded; no automatic neighboring search is proposed.
