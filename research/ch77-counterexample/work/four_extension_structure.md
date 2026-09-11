# Local restrictions with four extra steps

For the exact-outdegree-seven family with fixed cyclic steps \(1,2,3\), a vertex's incoming extra arcs give a compact necessary test on its outgoing row. All restrictions from these incoming arcs can be represented by at most three of them. If they leave fewer than four permissible extra targets, some pair or triple of incoming arcs already witnesses that failure.

At order 77 there are exactly 74 minimal incoming pair patterns and 264 minimal triple patterns. At order 78 the counts are 70 and 312. Translating the patterns to every vertex gives 26,026 and 29,796 safe clauses, respectively. These tests characterize local feasibility under the consecutive-extra return restriction; they do not characterize girth at least twelve or exclude either complete family.

## Family and return restriction

Let \(n\in\{77,78\}\), and let every row of a simple loopless graph on \(\mathbb Z_n\) contain the three fixed steps \(1,2,3\) and exactly four other distinct steps. Suppose that the graph has no directed cycle of length at most eleven.

Every extra step \(s\) satisfies

\[
4\le s\le U:=n-31.
\tag{1}
\]

Indeed, if \(s\ge n-30\), its positive remaining distance \(n-s\) can be filled with at most ten fixed steps, producing a cycle of length at most eleven. All steps in this lifted cycle are positive and their sum is exactly \(n\), so the cycle is simple.

Now suppose an extra arc of step \(s\) enters \(v\), and an extra arc of step \(t\) leaves \(v\). If

\[
n-27\le s+t\le n,
\tag{2}
\]

then these two arcs can be followed by at most nine fixed steps to complete a simple cycle of length at most eleven. Consequently (2) is forbidden.

This is the exact obstruction for these two consecutive extra arcs followed by only fixed steps. Their total advance is at most \(2U\), and nine fixed steps add at most 27. For both orders,

\[
2U+27<2n.
\]

Thus any such closed walk of at most eleven edges could have total advance only \(n\). No additional two-wrap obstruction is being omitted here. Cycles involving more extra arcs can wind further and are outside this local test.

Let \(D=\{4,\ldots,U\}\). For an incoming extra step \(s\), the permitted outgoing extra domain is therefore

\[
\begin{aligned}
A_s
&=\{t\in D:s+t\notin[n-27,n]\}\\
&=\bigl([4,U+3-s]\cup[U+32-s,U]\bigr)\cap\mathbb Z.
\end{aligned}
\tag{3}
\]

An interval whose lower endpoint exceeds its upper endpoint is empty. For \(4\le s\le U\), the two intervals are disjoint and

\[
|A_s|=U-s+\max(0,s-31).
\tag{4}
\]

In particular, an incoming step at least 32 leaves exactly \(U-31=n-62\) possible extra steps at its target: fifteen at order 77 and sixteen at order 78.

If \(q\) is the number of the target row's four extras chosen in the upper interval of (3), its capacities give

\[
\max(0,s-n+35)\le q\le\min\{4,\max(0,s-31)\}.
\tag{5}
\]

Thus an incoming step \(s\ge n-34\) forces at least one outgoing extra \(t\) with \(s+t\ge n+1\). The four largest possible incoming steps force at least one, two, three and four such extras, respectively. This is a local requirement to overshoot one full turn, not a bound that rules out large steps.

## Three incoming arcs suffice for the local domain

For any set \(I\subseteq D\) of selected incoming extra step lengths at a vertex, define

\[
A(I)=\bigcap_{s\in I}A_s,
\qquad A(\varnothing)=D.
\tag{6}
\]

The row can select four distinct outgoing extras satisfying all these consecutive-extra return restrictions if and only if \(|A(I)|\ge4\). This statement concerns these restrictions alone; other paths or previously restricted target domains may impose additional conditions.

**Representative claim.** Form \(R(I)\) by retaining, when present,

* the largest member of \(I\cap[4,31]\);
* the smallest member of \(I\cap[32,U]\);
* the largest member of \(I\cap[32,U]\).

Remove any duplicate. Then \(|R(I)|\le3\) and

\[
A(I)=A(R(I)).
\tag{7}
\]

For incoming steps at most 31, (3) is a single initial interval, and these intervals shrink as \(s\) increases. Only the largest such \(s\) can matter.

For \(32\le s\le U\), the forbidden outgoing interval is

\[
F_s=D\setminus A_s=[U+4-s,U+31-s]_{\mathbb Z},
\tag{8}
\]

an interval of 28 integers fully inside \(D\). The range of all these possible incoming values has diameter \(U-32\le15\). Hence the intervals for the smallest and largest selected high incoming values overlap, and their union contains the interval for every intermediate selected value. Those two extrema determine the entire union of high-step forbidden intervals. Combining this with the low-step observation proves (7).

Every singleton leaves at least fifteen targets by (4). Therefore every failure of \(|A(I)|\ge4\) contains an inclusion-minimal witness of size two or three. Conversely, if no minimal incoming pair or triple obstruction is contained in \(I\), then (7) shows that \(|A(I)|\ge4\). This proves completeness of the following finite local obstruction lists for arbitrary incoming sets; the enumeration does not assume that a vertex has only three incoming extras.

## Complete minimal pair list

For \(4\le s<t\le U\), intersecting the intervals in (3) gives

\[
|A_s\cap A_t|
=U-t+\max(0,s-31)+\max(0,t-s-28).
\tag{9}
\]

The first term counts the common lower interval, the second the common upper interval, and the last a possible interval between the two forbidden bands. All three pieces are disjoint.

If \(s\le31\), equation (9) is

\[
\max\{U-t,U-s-28\}.
\]

It is below four exactly when \(s\ge U-31\) and \(t\ge U-3\). If \(s\ge32\), then \(t-s\le U-32<28\), and (9) is below four exactly when \(t-s\ge U-34\).

Thus the complete minimal pair list is

\[
\begin{array}{ll}
U-31\le s\le31,&U-3\le t\le U,\\[2pt]
32\le s\le34,&s+U-34\le t\le U.
\end{array}
\tag{10}
\]

The two ranges are disjoint. Their counts are \(4(63-U)+6\): 74 at order 77 and 70 at order 78. For example, at order 77, no vertex can receive both an extra of step twenty and an extra of step forty-six. Together they forbid every possible outgoing extra.

## Complete minimal triple list

A minimal obstructing triple must consist of one low value \(a\le31\) and two high values \(32\le b<c\). Two low values would have a redundant smaller one; three high values would have a redundant middle one, by the representative claim.

For this mixed triple,

\[
|A_a\cap A_b\cap A_c|
=U-c+\max(0,b-a-28).
\tag{11}
\]

For this to be below four requires \(c\ge U-3\). The pair \((a,c)\) remains feasible exactly when \(a\le U-32\); under that condition the pair \((a,b)\) is also feasible. Feasibility of the pair \((b,c)\) gives \(b\ge c-U+35\). Finally, with \(c\ge U-3\), failure of (11) is equivalent to \(b\le a+c-U+31\).

Therefore the complete minimal triple list is

\[
\boxed{
4\le a\le U-32,\qquad
U-3\le c\le U,\qquad
c-U+35\le b\le a+c-U+31.
}
\tag{12}
\]

These bounds automatically ensure \(a\le31< b<c\). For each \(a\) and each of the four choices of \(c\), there are \(a-3\) choices of \(b\). The count is

\[
4\sum_{a=4}^{U-32}(a-3)=2(U-35)(U-34),
\]

which is 264 at order 77 and 312 at order 78.

At order 77, the triple \((14,35,46)\) illustrates why pairs alone are insufficient. Each pair leaves at least four possible outgoing extras, but the three incoming steps together leave none.

## Use in an exact search

Let \(E_{u,s}\) indicate the extra arc \(u\to u+s\pmod n\). For every vertex \(v\), forbid each incoming pattern from (10) or (12) with the clause

\[
\bigvee_{s\text{ in the pattern}}\neg E_{v-s,s}.
\tag{13}
\]

There are no auxiliary variables in these clauses. They are consequences of the four distinct outgoing choices and the return restriction (2), so adding them cannot remove a graph with directed girth at least twelve. The total clause counts are

| Order | Pair pattern | Triple pattern | Translated clause |
| --- | --- | --- | --- |
| 77 | 74 | 264 | 26,026 |
| 78 | 70 | 312 | 29,796 |

Satisfying all of (13) means precisely that every incoming set passes the local test \(|A(I)|\ge4\). It does not ensure that the actual chosen outgoing extras belong to \(A(I)\); the direct two-edge restrictions must still be imposed or follow from the graph's full girth encoding. Nor does it impose the other short-cycle restrictions.

The [companion Python file](four_extension_structure.py) supplies `obstruction_formula(n)` to generate both pattern lists directly. The [stored result](four_extension_structure_result.json) contains every pattern explicitly.

## Two separated extra arcs

There is also a direct translation-invariant criterion for all short cycles containing exactly two extra arcs, allowing fixed-step paths between them. Take extra arcs of steps \(s,t\), whose tails differ by \(\delta\in\{0,\ldots,n-1\}\). Starting at the first tail, the shortest fixed-step gaps have forward distances

\[
\alpha=(\delta-s)\bmod n,\qquad
\beta=(-\delta-t)\bmod n.
\]

The two arcs force a cycle of length at most eleven using only these arcs and fixed steps exactly when

\[
\left\lceil\frac{\alpha}{3}\right\rceil+
\left\lceil\frac{\beta}{3}\right\rceil\le9.
\tag{14}
\]

The total advance of the resulting closed walk is less than \(2n\), by the same bound used above, so it must be exactly \(n\). Thus every cycle identified here is simple. In particular, write \(R=n-s-t\). Condition (14) is equivalent to

\[
0\le\delta-s\le R\le27
\tag{15}
\]

together with the following endpoint condition:

* if \(R\le25\), there is no additional condition;
* if \(R=26\), require \(\delta-s\not\equiv1\pmod3\);
* if \(R=27\), require \(\delta-s\equiv0\pmod3\).

To verify the last three cases, substitute \(\beta=R-\alpha\) in (14). For \(R\le25\), the sum of ceilings is always at most nine. At 26 it is ten only when both gaps are one modulo three; at 27 it is nine exactly when both gaps are divisible by three.

This supplies binary clauses \(\neg E_{u,s}\lor\neg E_{u+\delta,t}\). It covers every short cycle containing exactly two extra arcs. Cycles with zero extras are too long, and cycles with one extra have already been removed by (1). Any remaining short cycle therefore contains at least three extra arcs; it need not have only one winding around the cyclic labels.

## Check and scope

The companion checker independently intersects the step domains, enumerates every pair and triple, and compares them with (10) and (12). It checks every possible representative configuration against its maximal containing incoming set, which verifies the compression for all subsets with those extrema. It also checks (15) against independently computed fixed-backbone distances for every normalized pair of extra arcs.

The relabeled standard circulants from [the cyclic-label note](cyclic_label_rigidity.md) pass the local test. In particular, the order-78 control still has extra steps near forty. The order-77 control also passes this test despite its known eleven-cycles, illustrating the limited scope directly.

From the research-unit directory, reproduce the exact report with

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/four_extension_structure.py --output work/four_extension_structure_result.json
```

The result is a collection of safe necessary constraints and a complete local row test. It makes no low-maximum assumption, does not certify a candidate construction, and leaves cycles with three or more extras for the full search or additional theory.
