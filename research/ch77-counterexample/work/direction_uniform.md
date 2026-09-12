# The uniform optimal-core branch

No minimum-order girth-at-least-four core on at most ten vertices with covering optimum below \(10/3\) can have a one-valued optimum. The proof below is elementary. Together with the separate two-weight realization branch, this identifies the precise remaining weight diversity; it does not resolve cores with three or more optimal values.

## Uniform tight weights

The [minimum-order threshold reduction](direction_core.md) gives a positive optimal cover \(x\) with every row tight. If every coordinate equals \(c>0\), then every outgoing row has the same integer size

\[
r=\frac1c,\qquad \tau=\frac{k}{r}.
\]

Here \(k\) is the core order. Since girth is at least four and every row is nonempty, \(4\le k\le10\). Orientedness bounds the arc count by \(k(k-1)/2\), so \(r\le\lfloor(k-1)/2\rfloor\le4\).

There is no integer ratio in the interval

\[
3<\frac{k}{r}<\frac{10}{3}
\]

with \(k\le10\). Indeed, the lower inequality gives \(k\ge3r+1\), while the upper gives \(3k<10r\). Combining them forces \(r>3\), hence \(k\ge13\). Therefore a strict improvement would have \(k\le3r\).

Uniform optimality on a minimum core is the branch hypothesis. An arbitrary graph with a uniform feasible cover need not have its optimum there. No private-edge contraction or minimum-degree-two assumption is used.

## A direct short-cycle argument

Choose a vertex \(v\) with indegree at least \(r\), which exists because average indegree equals the common outdegree \(r\). Put

\[
A=N^+(v),\qquad B=N^-(v),\qquad
R=V(G)\setminus(\{v\}\cup A\cup B).
\]

The sets are disjoint because the graph is oriented, \(|A|=r\), and

\[
|R|\le k-1-2r.
\]

There is no arc from \(A\) to \(B\), since \(v\to a\to b\to v\) would be a directed triangle. There is no arc from \(A\) to \(v\), since that would be a digon. Thus each vertex of \(A\) sends all its \(r\) arcs into \(A\cup R\), and

\[
\delta^+(G[A])\ge r-|R|\ge3r-k+1.
\]

If \(r\le3\), then \(k\le3r\) makes this internal minimum degree positive. Following outgoing arcs inside the nonempty set \(A\) gives a directed cycle of length at most \(|A|\le3\), a contradiction.

If \(r=4\), then \(k\le10\) forces internal minimum outdegree at least three on four vertices. This would give at least twelve arcs in \(G[A]\), whereas an oriented graph on four vertices has at most six. This is also a contradiction.

These cases exhaust the possible degrees. In fact the argument only needs a positive uniform tight cover, orientedness and the specified order, girth and objective bounds; the rest of the minimum-core structure is not used after tightness.

## Exact arithmetic and boundary control

The [checker](direction_uniform.py) tests all 42 integer pairs \(4\le k\le10\), \(1\le r<k\). Applying only the strict objective and oriented arc-count bounds leaves

\[
(k,r)\in\{(5,2),(6,2),(7,3),(8,3),(9,3),(9,4),(10,4)\}.
\]

Every pair is rejected by the displayed neighborhood argument. This is an integer-domain check, not target graph enumeration.

The existing boundary graph \(C_{10}(1,2,3)\) is retained as one fixed control. Its complete adjacency, uniform primal and dual \(1/3\), exact optimum \(10/3\), and girth four are recorded in [direction_uniform.json](direction_uniform.json). The cycle \(0\to1\to4\to7\to0\) verifies attainment of the girth. This control confirms why the objective inequality must be strict; it is not a newly selected seed.

For primary context, [Hamidoune's publisher abstract](https://www.sciencedirect.com/science/article/pii/0095895687900098) states the CH case \(r=3\), and [Hoàng–Reed's publisher abstract](https://www.sciencedirect.com/science/article/pii/0012365X87901221) states the cases \(r=4,5\). Their indexed primary abstracts were inspected; direct full-text retrieval was unsuccessful. Those published results would also supply the needed small-degree implication, but the present proof has no external theorem dependency.

## Completeness implication

If an improving graph of order at most ten exists, take one of minimum order among all such graphs at girth at least four. Its unique positive optimum cannot be uniform. If its optimum has exactly two values, it belongs to the separately proved complete two-weight catalogue; the realization work on that branch must retain all its still-allowed domains. If every domain in that branch is eventually excluded, any remaining improvement on at most ten vertices must have at least three distinct optimal values.

This is a conditional completeness statement, not an exclusion of the higher-value branch or a claim that any such graph exists. It does not constrain graphs of greater order, and nothing here establishes the unrestricted lower bound \(\mu(10,4)\ge10/3\).

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_uniform.py --output /private/tmp/ch77-uniform-replay.json
~~~
