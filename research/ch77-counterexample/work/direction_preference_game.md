# Two-player preference graph

Every full finite strict two-player preference graph with positive minimum outdegree satisfies the stronger, unrounded inequality

\[
\delta^+(G)\,g(G)\le |V(G)|.
\]

Thus this complete source cannot supply an ordinary Caccetta–Häggkvist counterexample at any finite parameters. The result below is an independent elementary derivation, with no graph generation, solver call or parameter scan selected.

## Source and overlap

The construction is motivated by unilateral improvement dynamics in finite games. The primary source is Oliver Biggar and Iman Shames, [*The graph structure of two-player games*](https://www.nature.com/articles/s41598-023-28627-8), *Scientific Reports* **13**, article 1833, published 1 February 2023, DOI `10.1038/s41598-023-28627-8`. The published article's “Preliminaries” defines the response graph on strategy profiles and its strict, or generic, case. This published version was consulted on 13 September 2026. The source supplies the model and its game-theoretic motivation; the degree–girth proof here does not rely on a source theorem.

The [earlier independent construction screen](direction_return_result.md#independent-construction-screen) already considered the same seven-by-eleven preference board and excluded minimum outdegree seven by a row maximum with at most six exits. The present source therefore overlaps that screen. Its additional result is a reduction proving the inequality for every full finite two-player board, rather than another nearby parameter test.

## Definition

Let the vertices be all cells of an \(m\times k\) board. Give each row and each column an arbitrary strict total preference order. Include an arc from a cell to every preferred cell in its row or its column, and include no other arcs. All cells and all such improvement arcs are retained. This defines a loopless simple digraph \(G\) with \(mk\) vertices; preferences may depend arbitrarily on the fixed strategy of the other player, so neither regularity nor symmetry is assumed.

Write \(r=\delta^+(G)\). If \(r=0\), the graph does not meet the positive minimum-outdegree hypothesis of the counterexample problem. Henceforth assume \(r>0\). A finite digraph of positive minimum outdegree has a directed cycle, so \(g(G)\) is finite.

## Reduction

Interchange the players if necessary to arrange \(m\le k\). For each row \(i\), let \(x_i\) be its unique maximum. This cell has no outgoing row arc, and it has at most \(m-1\) outgoing column arcs. Therefore

\[
1\le r\le m-1,
\]

in particular \(m\ge2\).

Define a loopless simple auxiliary digraph \(H\) on the \(m\) row labels. Include \(i\to h\) precisely when \(x_i\) has an outgoing column arc to the cell \(y\) in row \(h\). Each such column contains at most one cell of any given row, so distinct outgoing destinations of \(x_i\) give distinct auxiliary neighbors. Since every outgoing arc of \(x_i\) is a column arc,

\[
\delta^+(H)\ge r.
\]

Each auxiliary arc \(i\to h\) lifts to a directed path in \(G\) from \(x_i\) to \(x_h\) of length at most two: first take \(x_i\to y\); if \(y\ne x_h\), then take \(y\to x_h\), which exists because \(x_h\) is the strict row maximum. This is the step that uses the complete improvement-arc rule.

Consequently a directed cycle of length \(t\) in \(H\) gives a nonempty directed closed walk of length at most \(2t\) in \(G\). Repeated vertices cause no difficulty: every nonempty directed closed walk contains a directed cycle. As \(H\) has positive minimum outdegree and \(m\) vertices, it follows that

\[
g(G)\le 2g(H)\le 2m.
\]

## Degree–girth inequality

If \(r\le m/2\), then

\[
g(G)\le 2m\le 2k\le \frac{mk}{r}.
\]

If \(r>m/2\), then \(H\) has at least \(mr>m(m-1)/2\) arcs. A loopless simple digraph on \(m\) vertices with no reciprocal pair has at most \(m(m-1)/2\) arcs, so \(H\) contains a directed two-cycle. Lifting that cycle gives \(g(G)\le4\). On the other hand,

\[
\frac{mk}{r}\ge \frac{m^2}{m-1}\ge4,
\]

where the first inequality uses \(k\ge m\) and \(r\le m-1\), and the second is equivalent to \((m-2)^2\ge0\). Thus \(g(G)\le mk/r\) also in this case. Together the two cases prove \(r\,g(G)\le mk\), and hence the ordinary CH bound \(g(G)\le\lceil mk/r\rceil\).

## Scope

This theorem concerns complete finite strict two-player preference graphs and their ordinary minimum outdegree. Arbitrary state deletion, arbitrary arc deletion and nonuniform weighted expansion are outside the result. Removing entire strategy choices leaves a smaller full rectangular subgame, to which the theorem applies when its minimum outdegree is positive; arbitrary retained sets need not have that form. The argument supplies no covering-cost inequality for a weighted graph and no exclusion for unrestricted CH77 graphs or the mother conjecture.

This source assessment is complete without a new computation. It does not select a neighboring game family, support search or transition-deletion experiment.
