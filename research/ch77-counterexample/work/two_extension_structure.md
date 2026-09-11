# Two-extra-step reduction

Suppose a graph on \(n=77\) or \(78\) cyclically labeled vertices retains steps \(1,\ldots,5\) at every vertex and has exactly two additional distinct outgoing steps per row. If its girth is at least 12, both extra steps lie in \(\{6,7,8\}\) when \(n=77\), or in \(\{6,7,8,9\}\) when \(n=78\).

Thus the full family reduces to three row choices at 77 vertices and six at 78 vertices. This is a necessary structural reduction, **not an exclusion of either reduced family**. No SAT result is used or asserted here. The method extends the first-crossing argument in [step_extension_lift.md](step_extension_lift.md), and does not assume monotonicity of a largest-step map.

## Family and single-step bound

Let the extra steps at \(u\in\mathbb Z/n\mathbb Z\) be

\[
6\le a(u)<b(u)\le n-1.
\]

Together with \(1,\ldots,5\), these give exact outdegree 7 and no loops. Extend the step functions periodically to the integers. A lifted path with positive increments and total advance exactly \(n\) gives a simple directed cycle, since all intermediate vertices lie strictly between the starting point and its translate by \(n\).

The five fixed steps can realize any nonnegative advance \(d\) in \(\lceil d/5\rceil\) steps. If an extra step were at least \(n-50\), one could follow it and then use at most ten fixed steps to complete one lap. This would give a directed cycle of length at most 11.

Consequently girth at least 12 requires

\[
6\le a(u)<b(u)\le n-51.
\tag{1}
\]

In particular, the initial ranges are \(6,\ldots,26\) at \(n=77\), and \(6,\ldots,27\) at \(n=78\).

## Greedy excess

Set

\[
h(u)=b(u),\qquad m=\max_u h(u),\qquad B=n-55.
\]

Because each row has two distinct extras at least 6, \(h(u)\ge7\). By (1),

\[
7\le m\le n-51=B+4.
\tag{2}
\]

Start at a vertex whose larger extra step is \(m\), and repeatedly follow the larger extra step in the integer lift. Let \(S_k\) be the total advance after \(k\) arcs, and define

\[
H_k=S_k-5k.
\]

The initial excess is \(H_1=m-5\), and every subsequent excess increment lies between 2 and \(m-5\). This uses only the bounds on the chosen steps; the positions of their tails and any downward changes in \(h\) do not matter.

Let \(k\) be the first index with \(H_k\ge B\). Equation (2) gives

\[
H_1=m-5\le B-1,
\]

so \(k\ge2\). Since the excess increases by at least two per arc, the first crossing exists and satisfies

\[
k\le K_n(m)
:=
1+\left\lceil\frac{B-m+5}{2}\right\rceil.
\tag{3}
\]

The ceiling argument is positive throughout the permitted range, because \(m\le B+4\). Immediately before the crossing \(H_{k-1}\le B-1\); the next increment is at most \(m-5\). Therefore

\[
H_k\le B+m-6,
\qquad
S_k\le5k+B+m-6.
\tag{4}
\]

If

\[
k\le11
\quad\text{and}\quad
5k+m\le61,
\tag{5}
\]

then (4) gives \(S_k\le55+B=n\). Moreover, \(H_k\ge B\) gives

\[
0\le n-S_k
=55+B-5k-H_k
\le5(11-k).
\tag{6}
\]

The remaining advance can consequently be completed with at most \(11-k\) fixed steps. The resulting path advances exactly one lap and is a simple directed cycle of length at most 11.

## Excluded maximum

To verify (5), it suffices to use the upper bound \(K_n(m)\). The first two values in each relevant range are:

| \(n\) | \(m\) | \(B\) | \(K_n(m)\) | \(5K_n(m)+m\) |
| ---: | ---: | ---: | ---: | ---: |
| 77 | 9 | 22 | 10 | 59 |
| 77 | 10 | 22 | 10 | 60 |
| 78 | 10 | 23 | 10 | 60 |
| 78 | 11 | 23 | 10 | 61 |

For either value of \(n\),

\[
K_n(m+2)=K_n(m)-1,
\]

and hence

\[
5K_n(m+2)+(m+2)
=5K_n(m)+m-3.
\]

Thus the required bound decreases along each parity class. The four rows of the table prove (5) for every \(9\le m\le26\) when \(n=77\), and every \(10\le m\le27\) when \(n=78\). In these ranges \(2\le K_n(m)\le10\), so the length bound in (5) also holds.

Every such maximum would create a forbidden cycle by the closing construction. Therefore a graph of girth at least 12 must satisfy

\[
\begin{array}{ll}
n=77:&m\le8,\\
n=78:&m\le9.
\end{array}
\]

Both extra steps are at most \(h(u)\le m\), which proves the claimed reduction:

* At 77 vertices, each row chooses one of \(\{6,7\}\), \(\{6,8\}\), and \(\{7,8\}\).
* At 78 vertices, each row chooses one of the six unordered pairs from \(\{6,7,8,9\}\).

The estimates do not exclude \(m=8\) at 77 vertices or \(m=9\) at 78 vertices: the corresponding values \(5K_n(m)+m\) are 63 and 64. This failure of the estimate is not evidence that either reduced family contains a graph of girth at least 12.

## Safe search anchor

The independently reviewed [sixth-power backbone theorem](step_extension_lift.md) gives an additional reduction.

At 77 vertices, any surviving graph must omit step 6 in at least one row. Otherwise every row contains steps \(1,\ldots,6\), contradicting that theorem. Within the reduced family, a row omits 6 exactly when its extra pair is \(\{7,8\}\). Translation of all labels preserves the family and girth, so one may fix the extra pair at row 0 to be \(\{7,8\}\) without losing any candidate.

At 78 vertices, if every row contains step 6, the same theorem forces exactly the baseline \(C_{78}(1,\ldots,7)\). Thus any other graph of girth at least 12 in the reduced family has a row omitting 6. Such a row has pair \(\{7,8\}\), \(\{7,9\}\), or \(\{8,9\}\). A search for a graph different from the baseline may therefore rotate a row omitting 6 to row 0. Fixing one particular pair among these three is not justified by rotation alone.

These anchors use the prior backbone theorem and the present upper bounds together. They do not settle whether the reduced families contain any remaining candidate.

## Arithmetic check and scope

A small standard-library Python calculation through uv checked all 36 excluded pairs \((n,m)\) in the ranges above. For each pair it checked \(m-5\le B-1\), \(2\le K_n(m)\le10\), and \(5K_n(m)+m\le61\). All passed. This corroborates the ceiling arithmetic; the parity argument proves the bounds without computation.

The following reproduces that arithmetic check from the research-unit directory, with the cache exports in [README.md](../README.md):

~~~sh
uv run python - <<'PY'
count = 0
for n, lower in ((77, 9), (78, 10)):
    for m in range(lower, n - 50):
        B = n - 55
        K = 1 + (B - m + 6) // 2
        assert m - 5 <= B - 1
        assert 2 <= K <= 10
        assert 5 * K + m <= 61
        count += 1
assert count == 36
print("All 36 excluded parameter pairs pass.")
PY
~~~

No labeled graphs were enumerated and no SAT solve was run for this note. The result applies only to graphs retaining all five fixed cyclic steps. It does not exclude general CH77 graphs or prove the mother conjecture.
