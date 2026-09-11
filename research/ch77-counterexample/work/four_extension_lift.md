# Four-extra-step local obstruction and winding boundary

For the family retaining cyclic steps \(1,2,3\) and choosing four additional distinct steps per row, the preceding first-crossing method no longer yields a useful universal small-step cap. There are instead exact binary constraints covering every short cycle that uses at most two extra arcs, together with a conditional low/high restriction on the row reached by each extra arc.

These constraints do **not** characterize girth at least 12. A concrete 77-vertex graph passes all of them but contains an 11-cycle winding six times around the cyclic labels. The known 78-vertex copy of \(C_{78}(1,\ldots,7)\), which has extra steps up to 43 and girth 12, also passes them. No graph search or new graph construction was performed for this note.

## Family and immediate cap

Let \(n\in\{77,78\}\). Every vertex \(u\in\mathbb Z/n\mathbb Z\) has the three fixed outgoing steps \(1,2,3\), and four distinct extra steps

\[
E(u)\subseteq\{4,\ldots,n-1\},\qquad |E(u)|=4.
\]

An extra step at least \(n-30\) gives a cycle of length at most 11: follow that arc, then cover the remaining advance of at most 30 with at most ten fixed steps. Consequently girth at least 12 requires

\[
E(u)\subseteq D_n:=\{4,\ldots,M\},
\qquad M=n-31.
\tag{1}
\]

Thus the full extra domain is \(4,\ldots,46\) at order 77 and \(4,\ldots,47\) at order 78.

## Boundary of the maximum-step argument

Let \(h(u)=\max E(u)\) and \(m=\max_u h(u)\). Four distinct extras at least 4 imply \(h(u)\ge7\). Start at a maximum row, follow maximum extra arcs in the integer lift, and write \(S_k\) for their accumulated advance. With

\[
B=n-33,\qquad H_k=S_k-3k,
\]

the initial excess is \(m-3\), and subsequent excess increments lie between 4 and \(m-3\). The cap \(m\le n-31=B+2\) ensures the initial excess is at most \(B-1\). Its first crossing of \(B\) therefore occurs at an index

\[
2\le k\le K_n(m)
:=
1+\left\lceil\frac{B-m+3}{4}\right\rceil.
\tag{2}
\]

For \(k\le11\), let \(P=S_{k-1}\). An extra at that tail closes a cycle after at most \(11-k\) fixed arcs if it belongs to

\[
[n-3(11-k)-P,\ n-P]_{\mathbb Z}.
\]

The lower endpoint is at least 4 by the pre-crossing bound, and the maximum extra reaches or exceeds that lower endpoint. If the upper endpoint is at least \(m\), the maximum extra closes immediately. Otherwise the interval's complement in \(\{4,\ldots,m\}\) has \(m+3k-37\) elements. Four distinct extras cannot all avoid it when

\[
3k+m\le40.
\tag{3}
\]

This is the direct four-choice analogue of the earlier closing argument. However,

\[
K_n(m+4)=K_n(m)-1,
\qquad
3K_n(m+4)+(m+4)=3K_n(m)+m+1.
\]

The bound now becomes worse as the maximum increases along a residue class. Direct evaluation at the first four maxima gives:

| \(n\) | \(m\) | \(K_n(m)\) | \(3K_n(m)+m\) |
| ---: | ---: | ---: | ---: |
| 77 | 7 | 11 | 40 |
| 77 | 8 | 11 | 41 |
| 77 | 9 | 11 | 42 |
| 77 | 10 | 11 | 43 |
| 78 | 7 | 12 | 43 |
| 78 | 8 | 11 | 41 |
| 78 | 9 | 11 | 42 |
| 78 | 10 | 11 | 43 |

Hence the criterion excludes only \(m=7\) at order 77, which is already the labeled \(C_{77}(1,\ldots,7)\) of girth 11. It excludes no maximum at order 78. This is a limitation of this sufficient criterion, not evidence that every remaining maximum can occur.

## Exact two-extra-arc condition

Consider two extra arcs, with distinct tails and labels translated so that they are

\[
0\longrightarrow s,\qquad d\longrightarrow d+t,
\]

where \(1\le d\le n-1\) and \(s,t\in D_n\).

After (1), a short cycle using zero or one extra arc is impossible: its total positive advance is less than \(n\). A cycle of length at most 11 using exactly two extra arcs advances by at most

\[
2M+9\cdot3=2n-35<2n.
\]

It must therefore wind exactly once around the labels. The two extra arcs appear without overlap in the positive cyclic order precisely when

\[
s\le d\le n-t.
\tag{4}
\]

The remaining gaps have lengths \(d-s\) and \(n-d-t\). Their minimum fixed-step costs are their ceilings after division by 3. Thus these two arcs force a short cycle exactly when

\[
s\le d\le n-t,
\qquad
2+\left\lceil\frac{d-s}{3}\right\rceil
+\left\lceil\frac{n-d-t}{3}\right\rceil
\le11.
\tag{5}
\]

Necessity follows from the one-winding representation. Conversely, choose shortest fixed-step paths across the two gaps; together with the extra arcs they advance exactly \(n\), so they form a simple cycle of length at most 11.

If \(x_{u,s}\) denotes the choice of extra step \(s\) at \(u\), every triple \((d,s,t)\) satisfying (5) gives the necessary binary clause

\[
\neg x_{u,s}\ \lor\ \neg x_{u+d,t}.
\]

These clauses are exact for cycles using at most two extra arcs. They are only necessary constraints for the full girth condition.

## Residue form of the pair constraint

Under (4), put \(R=n-s-t\) and \(x=d-s\), so the fixed gaps are \(x\) and \(R-x\). Formula (5) has the following complete classification:

| Sum of extra steps | Condition on the first fixed gap \(x\) |
| --- | --- |
| \(s+t<n-27\) | Never forbidden by a two-extra cycle |
| \(s+t=n-27\) | Forbidden exactly when \(x\equiv0\pmod3\) |
| \(s+t=n-26\) | Forbidden exactly when \(x\not\equiv1\pmod3\) |
| \(n-25\le s+t\le n\) | Every separation satisfying (4) is forbidden |
| \(s+t>n\) | No one-winding two-extra cycle |

For the last nontrivial row, \(R\le25\) implies

\[
\left\lceil x/3\right\rceil+\left\lceil(R-x)/3\right\rceil
\le\left\lfloor(R+4)/3\right\rfloor\le9.
\]

The two boundary residues follow by writing the gaps modulo 3.

## Low/high restriction at an arc head

Take consecutive extra arcs: after an extra step \(s\) from \(u\), choose any extra \(t\in E(u+s)\). Here \(d=s\), so (5) forbids precisely

\[
n-27\le s+t\le n.
\]

Consequently every extra arc imposes

\[
E(u+s)\subseteq
[4,n-28-s]_{\mathbb Z}
\ \cup\
[n+1-s,M]_{\mathbb Z},
\tag{6}
\]

with an interval understood as empty when its upper endpoint is below its lower endpoint.

This is a conditional split into small and large steps at the reached row. In particular:

* If \(s=M=n-31\), the first interval is empty and all four extras at \(u+s\) are at least 32.
* If the global maximum \(m\) is below \(n+1-s\), the upper interval is unavailable, and \(h(u+s)\le n-28-s\).
* If \(m\le\lfloor n/2\rfloor\), the upper interval is unavailable for every extra arc. Every consecutive extra pair then satisfies \(s+t\le n-28\).

These statements remain conditional. They do not justify deleting the high interval in the unrestricted family.

## Winding control

For a short cycle with \(j\) extra arcs and at most \(11-j\) fixed arcs, the total advance is at most

\[
jM+3(11-j)=33+j(M-3).
\]

For both orders, the resulting winding upper bounds at \(j=0,\ldots,11\) are

\[
0,\ 0,\ 1,\ 2,\ 2,\ 3,\ 3,\ 4,\ 4,\ 5,\ 6,\ 6.
\]

Thus two windings already become possible at three extra arcs, and six windings cannot be dropped from a complete encoding.

The explicit order-77 control in [cyclic_label_rigidity.md](cyclic_label_rigidity.md) has fixed steps \(1,2,3\) and extra steps \(\{39,40,41,42\}\) at every row. It is a relabeling of \(C_{77}(1,\ldots,7)\), and the sequence

\[
0,42,7,49,14,56,21,63,28,70,35,0
\]

is an 11-cycle consisting entirely of step-42 arcs. Its total lifted advance is \(11\cdot42=462=6\cdot77\). Every pair of its extra steps sums to more than 77, so the entire graph passes all the pair constraints above despite having girth 11.

The explicit order-78 control in the same note has extras \(\{40,41,42,43\}\) on even rows and \(\{39,40,41,42\}\) on odd rows. It has girth 12 and is isomorphic to \(C_{78}(1,\ldots,7)\). It also passes all pair constraints. Its maximum 43 demonstrates why the earlier small-domain conclusions cannot simply be extrapolated to three retained short steps.

Neither control is a counterexample to the mother conjecture. A graph different from the labeled baseline can still be a copy of that baseline in this family.

## Arithmetic audit

[four_extension_lift.py](four_extension_lift.py) independently compares the residue classification against fixed-step directed BFS distances for every relative arc pair in the capped domains. It also reconstructs both explicit controls from their permutations, verifies their girths using Boolean relation powers, checks all their actual extra-arc pairs, and verifies the six-winding order-77 cycle.

The preserved [result](four_extension_lift_result.json) records:

| Order | Relative arc-pair tests | Forbidden ordered relative pairs | Distinct binary clauses after all translations |
| ---: | ---: | ---: | ---: |
| 77 | 142,373 | 12,652 | 487,102 |
| 78 | 151,008 | 13,031 | 508,209 |

The last column is \(n\) times the preceding column divided by two, because exchanging the two distinct tails gives the same binary clause. The checker verifies closure under that exchange. Both controls have zero pair violations, with independently computed girths 11 and 12. All arithmetic and control checks passed in approximately 0.068 seconds.

From the research-unit directory, with the cache exports in [README.md](../README.md):

~~~sh
uv run work/four_extension_lift.py --output work/four_extension_lift_recheck.json
~~~

The script uses Python 3.13.2 and only the standard library. The result binds its source through SHA-256. No full graph search was run. A complete search must retain the full modular girth condition; the local clauses and regime restrictions can supplement it but cannot replace it.
