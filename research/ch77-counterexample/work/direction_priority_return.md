# Coordinate priority and parity return assessment

This analytic assessment produced an obstruction to a source-dependent coordinate-priority construction, but no selected counterexample mechanism. The parity construction below is a specialization of the tensor identities already recorded in [the composition assessment](direction_composition.md#tensor-product), not a new composition method. No new graph generation, graph search, enumeration, LP or SAT solver run was performed for this note.

## Coordinate rule

Let \(q\ge4\), \(m\ge1\), and \(V=\mathbb Z_q^m\). At each vertex \(x\), choose a permutation \(\pi_x\) of the coordinates. For distinct \(x,y\), let \(i\) be the first coordinate in \(\pi_x\) for which \(x_i\ne y_i\), and put

\[
x\to y\quad\Longleftrightarrow\quad y_i=x_i+1\pmod q.
\]

Every outgoing row has exactly

\[
r=q^{m-1}+q^{m-2}+\cdots+1=\frac{q^m-1}{q-1}
\]

distinct neighbors: if the first difference occurs in position \(k\) of the order, the preceding coordinates agree, the selected coordinate is forced, and the remaining \(m-k\) coordinates are arbitrary. These suffix sets explain the outgoing-neighborhood sharing.

If the order is globally fixed, the girth is exactly \(q\). On any closed walk, take the first coordinate in that order that changes anywhere. It advances by \(+1\) whenever it changes, and hence must change at least \(q\) times. Conversely, advancing only one coordinate gives a \(q\)-cycle. Thus the fixed-order construction merely attains the critical equality

\[
|V|=q^m=(q-1)r+1.
\]

### Deleted-point obstruction

Deleting one vertex \(t\) would produce the formally qualifying order \((q-1)r\) if degree \(r\) and girth \(q\) could both be retained. Changing only the source priorities cannot retain that degree under the displayed fixed-increment rule.

Indeed, consider the \(2^m-1\) remaining vertices

\[
x\in\prod_{i=1}^m\{t_i,t_i-1\}\setminus\{t\}.
\]

Every coordinate where \(x\) differs from \(t\) advances by \(+1\) on going from \(x\) to \(t\). Therefore \(x\to t\) holds under every possible \(\pi_x\). Each such row has only \(r-1\) surviving heads after deletion, regardless of how its priority is changed. This excludes that deletion recipe; it does not exclude constructions that change the alphabet transition rule or add another kind of arc.

## Two-coordinate obstruction

For \(m=2\), write \(A\) for priority \((1,2)\) and \(B\) for priority \((2,1)\). Every nonconstant priority assignment creates a digon or triangle.

First, an \(A\)-vertex \(x=(a,b)\) and a \(B\)-vertex \(x+(1,-1)\) form the digon

\[
(a,b)_A\longrightarrow(a+1,b-1)_B\longrightarrow(a,b)_A.
\]

Consequently, absence of digons implies that an \(A\)-label propagates along the finite orbit of \((1,-1)\). Its orbits are exactly the diagonals \(a+b=s\pmod q\), so every diagonal has a constant label. Denote that label by \(f(s)\).

If \(f\) is nonconstant, some consecutive cyclic positions have \(f(s)=A\) and \(f(s+1)=B\). For any \(a+b=s\), the three distinct vertices

\[
(a,b)_A
\longrightarrow(a+1,b)_B
\longrightarrow(a-1,b+1)_A
\longrightarrow(a,b)_A
\]

form a triangle: the first and third arcs advance coordinate 1, and the middle arc advances coordinate 2. All arithmetic is modulo \(q\).

It follows that, for \(q\ge4\), girth at least 4 forces a globally constant priority when \(m=2\). The constant-priority graph has girth exactly \(q\), as proved above. This argument was independently checked analytically by a research subagent.

### Necessary face condition

In arbitrary dimension, fix every coordinate except \(i,j\). The induced graph on this face is precisely the two-coordinate construction, with priority determined by the relative position of \(i,j\) in \(\pi_x\). Therefore absence of digons and triangles forces

\[
\mathbf1\{i\text{ precedes }j\text{ in }\pi_x\}
\]

to be independent of \(x_i,x_j\) on every such face. The comparison may depend on coordinates outside \(\{i,j\}\). This is a necessary condition only; no sufficiency statement or global hierarchy theorem for \(m>2\) is established here.

## Parity specialization

For a finite loopless digraph \(B\) with no sink, write

\[
\tau(B)=\min\{\mathbf1^Tx:A_Bx\ge\mathbf1,\ x\ge0\}.
\]

The parity tensor product \(L=C_2\times B\) has vertices \((p,v)\), with \(p\in\mathbb Z_2\), and arcs

\[
(p,u)\to(1-p,v)\quad\Longleftrightarrow\quad u\to v\text{ in }B.
\]

Its two layer constraints are independently \(A_Bx_0\ge\mathbf1\) and \(A_Bx_1\ge\mathbf1\). Hence

\[
\tau(L)=2\tau(B).
\]

Suppose the actual girth of \(B\) is odd, say \(g\), and \(B\) has no even cycle shorter than \(2g\). Then \(g(L)=2g\). A closed walk in \(L\) projects to an even closed walk in \(B\). A closed walk of length less than \(2g\) decomposes into at most one cycle, because every cycle has length at least \(g\); an even one is therefore excluded by the hypothesis. Traversing a shortest odd cycle twice gives a lifted cycle of length \(2g\). This is the established girth-doubling argument in [Khan, arXiv:1610.05292v2, Section 3](https://arxiv.org/html/1610.05292), already discussed in the composition assessment.

Under these hypotheses the fractional counterexample threshold for the lift is exactly

\[
2\tau(B)\le2g-1,
\qquad\text{equivalently}\qquad
\tau(B)\le g-\frac12.
\]

A rational cover meeting that threshold gives an actual finite graph through the positive-support and integer-blowup procedure in [the composition assessment](direction_composition.md#fractional-objective-and-scope); its girth is at least \(2g\). The cycle-spectrum condition must be proved for the base and cannot be replaced by its odd girth alone.

For example, a hypothetical 31-vertex base with minimum outdegree 7, actual girth 5, and no 6- or 8-cycle would have a parity lift with \((n,r,g)=(62,7,10)\). Its uniform cover gives \(\tau(B)\le31/7<9/2\), and \(\lceil62/7\rceil=9<10\). No such base has been constructed or searched here. The missing ingredient is a concrete dense base rule with that cycle spectrum; this conditional parameter calculation alone does not justify renewing the paused lift or bipartite searches.
