# Cover optimization can hide a useful induced graph

The renewed direction review identifies a concrete selection limitation: even a **unique** optimal outgoing cover can discard an induced graph with a better actual-girth–mass tradeoff. This is a limitation of using that reduction as the sole discovery outcome, not an error in the covering LP or its certificates. An exact planted control below demonstrates the limitation and tests one corrective operation.

## Exact construction

Let \(B\) be any nonempty loopless oriented graph. Add six vertices \(a_0,a_1,a_2,d_0,d_1,d_2\), using indices modulo three. Retain all arcs of \(B\), and add exactly

\[
a_i\to a_{i+1},\qquad a_i\to d_{i+1},\qquad d_i\to a_i,
\qquad a_0\to b,\qquad b\to a_1\quad(b\in B).
\]

Call the resulting graph \(W(B)\). It is oriented and strongly connected: every vertex of \(B\) reaches \(a_1\to a_2\to a_0\), every vertex of \(B\) is reachable from \(a_0\), and each \(d_i\) is reachable through \(a_{i-1}\) and returns to \(a_i\). Strong connectivity of \(B\) is unnecessary. The triangle on the three \(a_i\) gives actual girth three.

Assign primal weight one to each \(a_i\), and zero elsewhere. Every outgoing row receives weight at least one. Assign dual row weight one to each \(d_i\), and zero elsewhere. Each \(a_i\) column receives exactly one, and every other column receives zero. These matching certificates give

\[
\tau(W(B))=3.
\]

Moreover, the rows \(d_i\to a_i\) force every feasible cover to have \(x_{a_i}\ge1\). Consequently the displayed optimum is unique, and its positive support is exactly the triangle on \(A=\{a_0,a_1,a_2\}\).

The induced graph \(W(B)[B]\) is nevertheless exactly \(B\), with no restriction on its topology. Its covering problem discards the rows of omitted vertices. It is **not** a feasible support of the full-row covering LP on \(W(B)\): a vector supported on \(B\) cannot cover the \(d_i\) rows. This distinction is the point of the example.

Thus retaining only full-row LP optima can discard an arbitrary induced graph, even if every optimum has been classified. Sampling alternative optima cannot repair this example. For construction, the objects compared must include independently selected induced graphs with their own row demands and actual girths.

## Fixed regression control

Take the existing [64-vertex noncirculant extremal control](direction_extremal.md) for \(B\). Its recorded adjacency has both degrees 21, girth four and exact cover \(64/21\). This is an already verified literature control, not a new graph family or benchmark.

| Retained object | Order | Actual girth | Exact cover | Cover minus \(g-1\) |
| --- | ---: | ---: | ---: | ---: |
| Full wrapper \(W(B)\) | 70 | 3 | 3 | 1 |
| Unique LP positive support \(A\) | 3 | 3 | 3 | 1 |
| Independently retained induced graph \(B\) | 64 | 4 | \(64/21\) | \(1/21\) |

The last two objects give different girth–mass tradeoffs: \(B\) costs slightly more cover but has greater girth and a smaller threshold gap. Both give primitive integer slack one; there is no integer-slack improvement or counterexample.

The complete wrapper and the literal recovered core are saved in [the exact record](direction_support_selection.json). The [checker](direction_support_selection.py) verifies rational primal and dual inequalities, all three graph objects, strong connectivity, and actual girth by the existing independent BFS and Boolean-power algorithms.

## A target-girth correction

For a graph \(G\) and an intended lower girth \(h\), a relevant induced-graph problem is

\[
\Psi_h(G)=\min\{\tau(G[S]):\varnothing\ne S\subseteq V(G),\
\delta^+(G[S])\ge1,\ g(G[S])\ge h\}.
\]

This quantity is not in general obtained by minimizing the full-row cover of \(G\) and taking its positive support. It is only a discovery formulation; no general tractability is asserted.

One elementary bounded operation branches on the vertices of one directed cycle shorter than \(h\). Every induced graph of girth at least \(h\) omits at least one vertex of that cycle. After a deletion, repeatedly remove sinks; such a sink cannot belong to any remaining induced graph with positive minimum outdegree. Then retain sink strongly connected components as complete candidates. Passing to a sink component preserves a lower girth bound and cannot increase a given feasible covering mass. This operation need not enumerate every component or support to be useful, and does not solve \(\Psi_h\) in general.

For the fixed wrapper and \(h=4\), the BFS shortest cycle is precisely \(A\). The checker executes all three single-vertex deletion branches, peels sinks and finds the terminal strong components by mutual reachability. Each branch has the original 64-vertex \(B\) as its unique sink component; its adjacency is compared entry for entry with the stored source. Thus a girth-directed operation recovers the planted control that every optimal full-row cover discards.

This is a three-branch calibration, with zero optimizer calls, no parameter scan, no all-support enumeration, and no claim that the same operation will improve arbitrary research candidates. The control is deliberately easy. Its purpose is to establish that the discovery pipeline can retain this tradeoff before a harder construction is evaluated.

## Research consequence

Keep the weighted formulation and exact verification. Change the retention policy: a selected LP support is one complete result, while its progenitor graph and independently generated higher-girth induced graphs may remain useful candidates. Do not promote every support exception into a search; a bounded support operation needs a named target and cost. Do not infer that earlier majority or triangle-complex experiments contained a missed counterexample.

The general wrapper proof was independently reviewed by the portfolio reviewer, which checked orientation, strong connectivity, uniqueness, and the distinction between full-row LP support and a separately evaluated induced graph. The finite checker then verified the fixed 70-vertex wrapper, triangle, original core and all three prescribed branches. This supplies a concrete correction to candidate selection, without extending a local circulant construction.

Run from the research unit:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_support_selection.py
~~~
