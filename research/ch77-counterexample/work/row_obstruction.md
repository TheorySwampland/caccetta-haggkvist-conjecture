# Outgoing-row repair obstruction

These are proved exclusions of restricted modifications of the circulant \(C_{77}(1,\ldots,7)\), not exclusions of all CH77 graphs. The baseline has vertices \(\mathbb Z_{77}\) and arcs \(u\to u+s\pmod{77}\) for \(1\le s\le7\). Let \(S\) be a set of **free rows**: outgoing arcs from vertices in \(S\) may be replaced arbitrarily, while every outgoing row outside \(S\) remains equal to the baseline row. The replacement graph must remain loopless and simple, have minimum outdegree at least seven, and have no directed cycle of length at most eleven. Exact outdegree seven is therefore covered.

## Arbitrary set of seven rows

**Claim.** No valid replacement exists when \(|S|\le7\).

The baseline's \(+7\) arcs form seven vertex-disjoint directed cycles of length eleven, one on each residue class modulo seven. Every such cycle must lose an arc, so \(S\) must contain a vertex from every residue class. This already excludes \(|S|<7\). If \(|S|=7\), it contains exactly one vertex from each residue class.

Fix \(u\in S\), and let \(y\notin S\) satisfy

\[
1\le\delta=(u-y)\bmod77\le70.
\]

Write \(\delta=7(t-1)+s\), where \(1\le s\le7\) and \(1\le t\le10\). Starting at \(y\), take a step of size \(s\), followed by \(t-1\) steps of size seven. This reaches \(u\) in at most ten edges. Every internal vertex is congruent to \(u\) modulo seven and differs from \(u\), so every internal vertex is outside \(S\). The initial vertex \(y\) is outside \(S\) by assumption. All edges of this path therefore belong to unchanged rows.

Adding \(u\to y\) would close a directed cycle of length at most eleven. Consequently, a free vertex can have outside outneighbors only among

\[
u+1,u+2,\ldots,u+6\pmod{77}.
\]

There are at most six such vertices. The subgraph induced by \(S\) is acyclic: it has seven vertices, and every directed cycle on it would be forbidden. It has a sink \(u\), whose outneighbors must all be outside \(S\). This gives \(d^+(u)\le6\), a contradiction.

The proof allows arbitrary changes to the seven rows simultaneously and arbitrarily many arc replacements within each row. It is stronger than an exclusion of seven single-edge swaps.

## Consecutive interval of thirteen rows

**Claim.** No valid replacement exists when \(S\) is a cyclic interval of at most thirteen vertices.

By rotation, write \(S=\{0,\ldots,m-1\}\). The previous claim handles \(m\le7\), so it suffices to consider \(7\le m\le13\). Set \(A=\{0,\ldots,6\}\), and consider a vertex \(u\in A\). For any fixed vertex \(y\in\{m,\ldots,76\}\), the shortest return path using only fixed tails has length

\[
d_F(y,u)=\left\lceil\frac{77+u-y}{7}\right\rceil.
\]

For the upper bound, use the same first-small-step, then \(+7\)-step construction. Before the final vertex \(u\), its lifted coordinates increase from \(y\) to at most \(77+u-7\le76\); thus all its tails lie in the fixed interval. For the lower bound, every baseline edge advances by at most seven in a lift to the integers; a path from \(y\) to \(u\) must advance at least \(77+u-y\).

An arc \(u\to y\) is possible only if \(d_F(y,u)\ge11\). Equivalently, \(y\le u+6\), so the number of eligible fixed vertices is

\[
c_u=\max(0,u+7-m).
\]

The subgraph induced by \(A\) is acyclic because it has only seven vertices. Choose a sink \(u\) in that subgraph. Its outneighbors can only be in \(S\setminus A\), of size \(m-7\), or among the \(c_u\) eligible fixed vertices. Therefore

\[
d^+(u)
\le m-7+\max(0,u+7-m)
\le m-7+13-m
=6,
\]

where the second inequality uses \(u\le6\) and \(m\le13\). This contradicts the required minimum outdegree.

The distance formula and outside-capacity bound apply to \(u\in A\), not to every free vertex. For example, when \(m=8\), no fixed-tail path enters the later free vertex \(u=7\); every one of the 69 fixed vertices is individually eligible as its target under this return-path test. The proof uses a sink in the first seven vertices, not a sink in the entire free interval. This distinction is essential.

## General form

The same arguments work for \(C_{rk}(1,\ldots,r)\) when \(k\ge2\) and \(r\le k\), seeking minimum outdegree \(r\) and no directed cycle of length at most \(k\). Replacing at most \(r\) arbitrary outgoing rows, or at most \(2r-1\) consecutive outgoing rows, cannot succeed. The \(+r\) arcs partition the baseline into \(r\) cycles of length \(k\); the arbitrary-row proof leaves at most \(r-1\) possible fixed targets at a sink. For a consecutive interval of size \(m\in[r,2r-1]\), a sink among its first \(r\) vertices has outdegree at most

\[
m-r+\max(0,u+r-m)\le r-1.
\]

The condition \(r\le k\) ensures that the induced subgraph on the chosen \(r\) vertices is acyclic. No conclusion here is asserted for \(r>k\).

## Deleted-circulant suffix equivalence

Consider \(C_{78}(1,\ldots,7)-\{0\}\), with its remaining labels \(1,\ldots,77\) relabeled by \(x\mapsto x-1\). Suppose the final \(m\) outgoing rows, now labeled \(77-m,\ldots,76\), are free. If \(m\ge7\), every fixed row has label \(u\le76-m\le69\). Its targets are exactly \(u+1,\ldots,u+7\), with no wrap or deleted target. These are also exactly the fixed rows of \(C_{77}(1,\ldots,7)\) with the same free suffix.

The two repair families are therefore identical for every \(7\le m\le77\): their free rows are wholly arbitrary, and their fixed rows agree. Rotating the free suffix into the initial interval gives the consecutive-row theorem above. In particular, no repair of this deleted-circulant baseline exists with at most thirteen final rows free. For \(m<7\), at least one of the seven deficient rows, now labeled \(70,\ldots,76\), remains fixed with outdegree six, so exclusion is immediate.

The proof-checked SAT exclusions for [seven](sat_repair7.json) and [eight](sat_repair8.json) free final rows certify subcases of this same structural theorem; they do not exclude separate families. The equivalence requires the stated suffix and the relabeling. It does not identify arbitrary free-row patterns in the two baselines.

## Verification and consequence

[row_obstruction.py](row_obstruction.py) constructs all 5,390 endpoint path witnesses needed by the arbitrary-seven-row argument and checks their lengths, step sizes, simplicity, and residue property. It independently computes fixed-tail BFS distances for every required ordered pair in all interval sizes seven through thirteen. It also checks the \(m=8,u=7\) boundary example, the deleted-circulant fixed-row equivalence for every suffix size seven through 77, and the remaining deficient fixed rows for every suffix size zero through six. The machine-readable record is [row_obstruction.json](row_obstruction.json).

From the unit directory, configure the cache variables as in [README.md](../README.md), then run:

```sh
uv run work/row_obstruction.py --output work/row_obstruction.json
```

A repair search based on \(C_{77}(1,\ldots,7)\) therefore needs at least eight free rows, meeting every residue class modulo seven. If it frees just one consecutive interval, it needs at least fourteen rows. A search based on the deleted-circulant final-row family also needs at least fourteen free rows. These necessary conditions do not establish that any larger search family contains a counterexample.
