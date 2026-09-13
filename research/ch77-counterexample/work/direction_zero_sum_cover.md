# Zero-sum preference cover

Every full finite two-player preference graph with strict row and column orders and no sink has outgoing-cover cost at least \(15/4\). Every zero-sum member of this class has directed girth four. Together these statements exclude all full positive rational vertex expansions of the zero-sum source as Caccetta–Häggkvist counterexamples.

This is a weighted addition to the existing [two-player preference theorem](direction_preference_game.md), not a fresh construction source. Independent conception from zero-sum improvement dynamics was followed by direct comparison with that note and the [earlier preference-grid screen](direction_return_result.md#independent-construction-screen) before development. The complete states and updates coincide with a subclass of the already considered preference mechanism. No mathematical novelty or literature-priority claim is made. No graph, solver, optimizer, parameter scan, or verification program was run, and no neighboring construction is selected.

## Complete source

The states are all cells of a finite \(m\times k\) board, with \(m,k\ge1\). Give each row and each column a strict total preference order. Include an arc from a cell to every preferred cell in its row or column, and include no other arcs. All cells and all permitted improvement arcs are retained. Write \(D\) for the resulting graph.

Two distinct cells sharing a row or column are joined in exactly one direction. Cells differing in both coordinates are nonadjacent. Thus \(D\) is finite, simple and loopless, with no digons. A cell that is best in both its row and its column is a sink, and these are exactly the sinks.

For nonnegative weights on all cells, define the outgoing-cover optimum

\[
\tau(D)=\min\left\{\sum_{v\in V(D)}x_v:x_v\ge0,\quad
\sum_{u\in N^+(v)}x_u\ge1\text{ for every }v\in V(D)\right\}.
\tag{1}
\]

A sink makes (1) infeasible. Conversely, if there is no sink, assigning weight one to every cell is feasible. The finite-cover case is therefore exactly the sinkless case.

A nonnegative row assignment \(y_v\) is a feasible dual certificate when

\[
\sum_{v:\,v\to u}y_v\le1\quad\text{for every target cell }u.
\tag{2}
\]

Indeed, multiplying the cover constraints by \(y_v\), summing, and using (2) gives

\[
\sum_v y_v
\le\sum_u x_u\sum_{v:\,v\to u}y_v
\le\sum_u x_u.
\tag{3}
\]

The cover proof below supplies explicit certificates; no linear program is solved.

## Best-response cycle

For each row label \(i\), let \(\rho(i)\) be the column of its unique best cell. For each column label \(j\), let \(\kappa(j)\) be the row of its unique best cell. Make a finite auxiliary directed graph on the disjoint union of row and column labels, with exactly the arcs

\[
i\longrightarrow\rho(i),
\qquad
j\longrightarrow\kappa(j).
\tag{4}
\]

Every auxiliary vertex has one outgoing edge. Following edges until the first repetition produces a directed cycle. It alternates between rows and columns, so it can be written

\[
i_0\to j_0\to i_1\to j_1\to\cdots
\to i_{q-1}\to j_{q-1}\to i_0.
\tag{5}
\]

The row labels \(i_s\) are distinct and the column labels \(j_s\) are distinct, because (5) is a cycle with distinct auxiliary vertices. A cycle with \(q=1\) would give \(\rho(i_0)=j_0\) and \(\kappa(j_0)=i_0\), making the cell \((i_0,j_0)\) a sink. Hence a sinkless board has \(q\ge2\).

Indices below are taken modulo \(q\). Define

\[
R_s=(i_s,j_s),
\qquad
C_s=(i_{s+1},j_s).
\tag{6}
\]

Each \(R_s\) is the best cell in its row, and each \(C_s\) is the best cell in its column. The \(2q\) cells are distinct: the distinct selected columns separate different indices, while \(i_s\ne i_{s+1}\) separates \(R_s\) from \(C_s\). Their outgoing neighborhoods satisfy

\[
N^+(R_s)\subseteq\{(i,j_s):1\le i\le m\},
\qquad
N^+(C_s)\subseteq\{(i_{s+1},j):1\le j\le k\}.
\tag{7}
\]

They also form the directed cycle \(R_s\to C_s\to R_{s+1}\): the first step goes to the distinct column best cell, and the second to the distinct row best cell. The cover argument uses the stronger neighborhood locations (7), rather than only this cycle's existence.

## Cover certificate

Assume that \(D\) has no sink, and choose (5).

### At least four selected rows

If \(q\ge4\), assign dual weight one to each \(R_s\) and zero elsewhere. The selected columns are distinct, and every outgoing neighborhood of \(R_s\) is contained in its selected column. Thus a target belongs to at most one such neighborhood, so the assignment is feasible in (2). Its mass is \(q\ge4\).

### Two selected rows

If \(q=2\), the four cells in (6) occupy the entire selected two-by-two board. Their outgoing neighborhoods are pairwise disjoint.

The two \(R\)-neighborhoods lie in distinct columns, and the two \(C\)-neighborhoods lie in distinct rows. An intersection of an \(R\)-neighborhood with a \(C\)-neighborhood could contain only the cell at their selected column and selected row. Because there are only two selected rows and columns, that cell is either the \(R\) source itself or the \(C\) source itself. The corresponding outgoing neighborhood excludes it because there is no loop. Hence no intersection occurs. Assigning dual weight one to these four cells is feasible and has mass four.

### Three selected rows

If \(q=3\), let \(B\) be the full board on the three selected rows and columns. Six cells of \(B\) are the extrema \(R_s,C_s\). The three remaining cells are

\[
M_s=(i_{s+2},j_s),\qquad s=0,1,2.
\tag{8}
\]

They occupy different rows and different columns. In particular, no two distinct \(M_s\) are adjacent. Assign

\[
y_v=
\begin{cases}
\tfrac12,&v\in\{R_0,R_1,R_2,C_0,C_1,C_2\},\\
\tfrac14,&v\in\{M_0,M_1,M_2\},\\
0,&v\notin B.
\end{cases}
\tag{9}
\]

To verify every target constraint (2), separate three exhaustive cases.

If the target is one of the \(M_s\), at most one selected row-best source can reach it, through its column, and at most one selected column-best source can reach it, through its row. Other \(M\)-sources share neither coordinate with it, and the target cannot point to itself. Incoming dual mass is therefore at most \(2(1/2)=1\).

If the target is an extremal cell, consider first a target \(R_s\). The only selected row-best source in its column is itself, so no selected row-best source reaches it. At most one selected column-best source lies in its row and can reach it. At most two \(M\)-sources share a coordinate with it, one in its row and one in its column. Incoming dual mass is consequently at most

\[
\frac12+2\cdot\frac14=1.
\]

For a target \(C_s\), interchange row and column in this argument: its only selected column-best source in its row is itself, and at most one selected row-best source can reach it. The same bound holds.

Finally, a target outside \(B\) can share at most one selected row or selected column; sharing both would put it in \(B\). If it shares a selected row only, it receives no selected row-best contribution, at most one selected column-best contribution, and at most one \(M\)-contribution. If it shares a selected column only, reverse the two extremal types. If it shares neither, its incoming dual mass is zero. The bound in either nonzero case is \(1/2+1/4=3/4\).

Thus (9) is feasible at every target and has total mass

\[
6\cdot\frac12+3\cdot\frac14=\frac{15}{4}.
\]

The three cases for \(q\), together with (3), prove

\[
\boxed{\tau(D)\ge\frac{15}{4}>3}
\tag{10}
\]

for every sinkless full strict two-player preference graph. No zero-sum hypothesis was used in this cover theorem. This bound alone does not exclude a preference graph whose actual girth exceeds four.

## Zero-sum return

Let \(A\) be a finite real \(m\times k\) payoff table. The row player receives \(A_{ij}\), and the column player receives \(-A_{ij}\). Assume values in each individual row are distinct and values in each individual column are distinct. Entries in unrelated cells may be equal.

The states are all strategy pairs \((i,j)\). All strict unilateral improvement moves are

\[
(i,j)\longrightarrow(h,j)\quad\text{when }A_{hj}>A_{ij},
\]

\[
(i,j)\longrightarrow(i,\ell)\quad\text{when }A_{i\ell}<A_{ij}.
\tag{11}
\]

These are exactly a full preference graph of the previous section: the best cell in a row minimizes \(A\), while the best cell in a column maximizes \(A\). A sink is precisely a pure saddle point, a cell that is simultaneously a row minimum and a column maximum.

Suppose there is no sink. Choose a row \(i\) whose minimum value is largest among all row minima. Let its unique minimizing column be \(j\), and put \(\alpha=A_{ij}\). Since this cell is a row minimum but is not a sink, there is another row \(h\) with

\[
\beta=A_{hj}>\alpha.
\]

Let \(\ell\) minimize row \(h\), and put \(\gamma=A_{h\ell}\). The maximin choice of row \(i\) gives \(\gamma\le\alpha\). Thus \(\ell\ne j\), because \(A_{hj}=\beta>\alpha\ge\gamma\). The unique minimum in row \(i\) now gives

\[
\delta=A_{i\ell}>\alpha\ge\gamma.
\]

Consequently all four following arcs are strict legal improvements:

\[
(i,j)\longrightarrow(h,j)\longrightarrow(h,\ell)
\longrightarrow(i,\ell)\longrightarrow(i,j).
\tag{12}
\]

The two rows and two columns are distinct, so these are four different states.

There are no directed triangles. Any triangle in the underlying row/column adjacency graph must lie entirely in one row or one column: if two consecutive edges use different coordinates, their other endpoints differ in both coordinates and are nonadjacent. Inside a single row or column, the preference order is strict and transitive. Together with looplessness and the absence of digons, (12) therefore proves

\[
g(D)=4
\tag{13}
\]

for every sinkless full zero-sum table under the stated within-fiber strictness assumption.

## Expansion consequence

Replace each base cell \(v\) by a positive integer number \(b_v\) of independent clones, and replace each base arc by all directed edges between its corresponding clone classes. Retain every base cell and every such edge bundle. The expanded graph has

\[
n'=\sum_v b_v,
\qquad
r'=\min_v\sum_{u\in N^+(v)}b_u.
\]

If the base graph has a sink, the expansion also has minimum outdegree zero. Otherwise \(r'>0\), and \(x_v=b_v/r'\) is a full feasible cover, giving

\[
\frac{n'}{r'}\ge\tau(D)\ge\frac{15}{4}>3.
\tag{14}
\]

A full positive expansion preserves directed girth. A base cycle lifts by choosing one clone for each of its distinct vertices. Conversely, projecting any expanded cycle gives a nonempty base closed walk, which contains a base directed cycle of no greater length. Hence the zero-sum expansions still have girth four, and (14) implies

\[
g(D')=4\le\left\lceil\frac{n'}{r'}\right\rceil.
\]

Positive rational clone weights give the same conclusion after clearing denominators. This proves exclusion of the stated full positive expansions at every finite board size. It is a rounded CH conclusion; the cover bound \(15/4\) does not establish the stronger unrounded inequality \(r'g(D')\le n'\).

## Scope and review

The existing [preference-graph theorem](direction_preference_game.md) already proves \(\delta^+(D)g(D)\le|V(D)|\) for all full strict two-player boards. Its scope explicitly leaves weighted expansion open. The increment here is the universal cover certificate (10), paired with the zero-sum return theorem (13), which closes that weighted question for the full zero-sum subclass. The earlier seven-by-eleven screen and the preference source retain their credit; no new independent state/update mechanism is asserted.

The independent reviewer `/root/fresh_transition_source/weighted_chip_firing` checked the best-response cycle reduction, the two-row disjointness argument, all three target classes of the \(15/4\) certificate, and the maximin return argument before this note was written. The same reviewer subsequently read the complete written note and accepted all quantified cases, target bounds, the within-fiber strictness assumptions, girth preservation, the rounded expansion inequality, and the stated scope without mathematical correction.

Arbitrary state restrictions, zero-weight support deletion, and arbitrary improvement-arc deletion are outside the result. Such changes can remove the selected extrema, invalidate the complete-board dual argument, or increase actual girth. Removing whole strategies leaves a smaller full rectangular zero-sum table, so the stated theorem still applies there when its within-row and within-column orders remain strict. No retained-support search or transition-deletion experiment is selected, and no mother-conjecture counterexample is produced.
