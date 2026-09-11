# Incidence expansion excludes the frozen 50-column ownership target

Every row ownership of the frozen 50-by-50 incidence matrix has a directed cycle of length at most **10**. In particular, this exact incidence system cannot realize the girth-twelve construction proposed in [direction_duality.md](direction_duality.md). The proof combines exact unions of at most four rows or columns with a rational bound on a complementary singular norm. It requires no ownership search.

The conclusion is specific to the incidence matrix with SHA-256

~~~text
e2c15191e2e9758b73255a5bc1bc7fde798169d081dc39e2cb40dab6bf4388ec
~~~

It does not exclude other incidence systems or settle the previous girth-six pilot. The earlier solver's UNKNOWN status remains an UNKNOWN status; the present analytic certificate independently excludes every ownership of girth at least eleven.

## Ownership-invariant neighborhood size

Let \(B\) be the frozen incidence matrix, with row neighborhoods \(H_0,\ldots,H_{49}\). Under an arbitrary bijection \(\pi\) assigning rows to owners,

\[
N^+_{G_\pi}(u)=H_{\pi(u)}.
\]

For any set \(S\) of owners,

\[
N^+_{G_\pi}(S)=\bigcup_{i\in\pi(S)}H_i.
\]

Thus a lower bound for the union of every \(k\) incidence rows gives a lower bound for outgoing neighborhoods of every \(k\)-vertex set under every ownership.

Similarly, let \(C_v=\{i:v\in H_i\}\) be the incidence column neighborhood. Then

\[
N^-_{G_\pi}(S)=\pi^{-1}\!\left(\bigcup_{v\in S}C_v\right).
\]

A lower bound for every \(k\)-column union is therefore an ownership-independent incoming-neighborhood bound. No similarity between \(B\) and its row permutations is assumed. The two-class decomposition used below is applied to the original incidence matrix; it is not assumed to remain a vertex-class decomposition of the owned graph.

## Exact small-set expansion

Complete enumeration gives the following minimum union sizes. Both indices and union elements are in the fixed incidence labeling.

| Number of sets | Minimum row union | Row-index witness | Minimum column union | Column-index witness |
| ---: | ---: | --- | ---: | --- |
| 1 | 4 | \([0]\) | 4 | \([0]\) |
| 2 | 6 | \([1,13]\) | 6 | \([0,22]\) |
| 3 | 8 | \([2,6,11]\) | 8 | \([3,10,11]\) |
| 4 | 10 | \([2,3,6,11]\) | 10 | \([0,10,22,34]\) |

Each direction enumerates

\[
\binom{50}{1}+\binom{50}{2}+\binom{50}{3}+\binom{50}{4}
=251175
\]

subsets, for 502350 exact checks in total. These are complete finite minima, not samples. In particular, every union of at least four rows, or at least four columns, has size at least 10 by taking a four-set subset.

## A rational complementary norm bound

Partition the rows and columns into their two fixed classes of size 25. Each block has constant row and column degree, with quotient

\[
K=
\begin{pmatrix}
1&3\\
3&2
\end{pmatrix},
\qquad
K^2=
\begin{pmatrix}
10&9\\
9&13
\end{pmatrix}.
\]

The checker re-establishes every block row and column degree directly from the frozen matrix.

Let \(U\subset\mathbb R^{50}\) be the subspace of vectors whose coordinate sum is zero separately in each class. Both \(B\) and \(B^T\) preserve \(U\), and also preserve its two-dimensional orthogonal complement of class-constant vectors. Block regularity proves these assertions directly: the sum in any output class depends only on the input class sums.

The exact certificate proves

\[
\boxed{\ \|Bz\|_2^2\le\frac{27}{2}\|z\|_2^2
\quad\text{for every }z\in U.\ }
\]

The same bound holds for \(B^T\) on \(U\). Indeed, the restrictions to \(U\) are adjoints, so for \(u\in U\),

\[
\|B^Tu\|_2
=\sup_{\substack{z\in U\\\|z\|_2=1}}|\langle u,Bz\rangle|
\le\sqrt{27/2}\,\|u\|_2.
\]

### Exact matrix certificate

Take the following basis of \(U\), as the columns of a \(50\times48\) matrix \(V\):

\[
e_i-e_{24}\quad(0\le i<24),\qquad
e_i-e_{49}\quad(25\le i<49).
\]

Define integer matrices

\[
G=V^TV,\qquad C=V^TB^TBV,\qquad M=27G-2C.
\]

For \(z=V\alpha\),

\[
\alpha^TM\alpha
=27\|z\|_2^2-2\|Bz\|_2^2.
\]

All 48 leading principal minors of the symmetric integer matrix \(M\) are positive. Their first five values are

\[
38,\quad1155,\quad31752,\quad750141,\quad17124030,
\]

and the last is

~~~text
2433458236700370347313335371434984796484984966532998959770625.
~~~

The [result file](ownership_expansion_result.json) preserves the entire matrix and all 48 minors. Fraction-free elimination computes them with exact divisions and no row swaps. A separate rational Schur-complement calculation independently checks that its successive positive pivots equal the ratios of consecutive recorded minors. Eliminating a positive pivot expresses the quadratic form as a positive square plus its Schur complement, so these 48 positive pivots certify positive definiteness directly. The displayed norm inequality follows. No floating-point eigenvalue estimate is part of the certificate.

## Expansion for arbitrary set size

Let \(I\) be a set of \(k=a+b\) row indices, with \(a\) from the first class and \(b\) from the second. Write its indicator as \(z=z_0+z_\perp\), where \(z_0\) is constant in each class and \(z_\perp\in U\). Then

\[
\|z_\perp\|_2^2=k-\frac{a^2+b^2}{25}.
\]

Since the two invariant subspaces remain orthogonal after applying \(B^T\),

\[
\|B^Tz\|_2^2
\le
\frac{10a^2+18ab+13b^2}{25}
+\frac{27}{2}\left(k-\frac{a^2+b^2}{25}\right).
\tag{1}
\]

The nonnegative vector \(B^Tz\) is supported precisely on the union of those row neighborhoods. Its coordinate sum is \(4a+5b\), because rows in the two classes have cardinalities four and five. Cauchy–Schwarz therefore gives

\[
\left|\bigcup_{i\in I}H_i\right|
\ge
\left\lceil
\frac{50(4a+5b)^2}
{2(10a^2+18ab+13b^2)+27(25k-a^2-b^2)}
\right\rceil.
\tag{2}
\]

Exactly the same formula holds for a set of columns, because the quotient \(K\) is symmetric, the column class degrees are also four and five, and the complementary bound applies to \(B\) as well as \(B^T\).

For each \(k\), minimize the integer bound in (2) over all feasible class counts

\[
\max(0,k-25)\le a\le\min(25,k),\qquad b=k-a.
\]

Call the resulting lower bound \(h(k)\). The result preserves every exact numerator, denominator and ceiling for every class-count case; no continuous relaxation or sampled class counts are used.

Combine this with the small-set minima and take a monotone lower envelope:

\[
F(0)=0,\qquad
F(k)=\max\left(
F(k-1),h(k),
\begin{cases}
2k+2,&1\le k\le4,\\
0,&k>4.
\end{cases}
\right).
\tag{3}
\]

This prefix maximum is valid because a union over \(k\) sets contains the union over any chosen smaller subset. It gives a certified lower bound for both incoming and outgoing neighborhoods of every set with at least \(k\) vertices, under every ownership.

The values needed below are

| Set size \(k\) | Spectral bound \(h(k)\) | Combined bound \(F(k)\) |
| ---: | ---: | ---: |
| 1 | 2 | 4 |
| 5 | 7 | 10 |
| 11 | 15 | 15 |
| 16 | 20 | 20 |
| 21 | 26 | 26 |

The inherited four-set bound is essential at size five: using \(h(5)=7\) alone would miss the stronger lower bound 10.

## Positive balls force a short cycle

Suppose, for contradiction, that some owned graph has no directed cycle of length at most 10. Fix an arbitrary root \(v\). Let \(P_r^+(v)\) be the set of vertices reachable from \(v\) by a walk with length between 1 and \(r\), and define \(P_r^-(v)\) by walks to \(v\). Set \(P_0^\pm(v)=\varnothing\).

For \(r\le10\), neither positive ball contains \(v\), since a positive closed walk of length at most 10 would contain a forbidden simple cycle. Consequently the corresponding closed ball \(\{v\}\cup P_r^\pm(v)\) has one more vertex than the positive ball.

There is the exact recurrence of sets

\[
N^+\bigl(\{v\}\cup P_r^+(v)\bigr)=P_{r+1}^+(v),
\qquad
N^-\bigl(\{v\}\cup P_r^-(v)\bigr)=P_{r+1}^-(v).
\]

Each walk of length at most \(r+1\) is obtained by extending a walk of length at most \(r\), including the zero-length root walk; the converse is immediate.

Thus certified positive-ball sizes satisfy

\[
s_0=0,\qquad s_{r+1}=F(s_r+1).
\]

This use of the closed-ball size is important. The resulting exact bounds, in both directions, are

| Radius \(r\) | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| \(|P_r^\pm(v)|\) is at least | 0 | 4 | 10 | 15 | 20 | 26 |

The sets \(P_5^+(v)\) and \(P_5^-(v)\) both lie among the 49 nonroot vertices, but their cardinalities sum to at least 52. They therefore intersect. For an intersection vertex \(u\ne v\), concatenate a \(v\)-to-\(u\) walk of length at most five with a \(u\)-to-\(v\) walk of length at most five. This gives a positive closed walk of length at most ten and hence a simple directed cycle of length at most ten, the required contradiction.

Therefore

\[
\boxed{\quad g(G_\pi)\le10\quad\text{for every ownership }\pi.\quad}
\]

Assignments containing loops already satisfy the bound trivially; in particular the theorem covers every loopless ownership relevant to the counterexample task.

## Scope and reusable test

The incidence's full-positive optimum \(75/7\) and the proposed positive expansion to 75 vertices of exact outdegree seven remain valid numerical facts. The present obstruction shows that their required girth twelve is unattainable for this fixed matrix. Padding such an expanded graph cannot remove an existing short cycle.

More generally, any square incidence system with certified monotone outgoing and incoming union lower bounds admits the same test. Iterate each bound at one plus the previous positive-ball lower bound. If the two resulting bounds at radii \(a,b\) sum to more than \(n-1\), every row ownership has a directed cycle of length at most \(a+b\). This can reject an incidence matrix before an ownership solver is used.

The current bounds do not reject the girth-six pilot: at positive radii summing to five their largest certified sum is only 25. This is a limit of the stated diagnostic, not a witness that a girth-six ownership exists. Other incidence matrices, changed hyperedges and the separate positive-support injection system are outside the theorem's scope. Arbitrary zero-weight support deletion can remove the guaranteed cycle and is not excluded by this full-graph girth bound without a separate argument.

## Reproduction and certificate boundary

The [standard-library generator and checker](ownership_expansion.py) reads the frozen [incidence data](direction_duality_result.json), checks its canonical hash and all block degrees, enumerates the 502350 small-set unions, constructs the exact 48-dimensional matrix, verifies positive definiteness by two different elimination routines, evaluates every integer class-count case, and verifies the ball collision. The [source-bound result](ownership_expansion_result.json) includes the exact incidence rows, full matrix, principal minors, all cardinality cases and the resulting envelopes.

The final recorded run took about 0.132 seconds. The preliminary small-set and numerical screen plus the first exact matrix check used about 0.19 seconds. Total measured computation remained far below the ten-second allocation. There was no SAT call, graph search, outer incidence scan or new dependency.

From the research unit:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run work/ownership_expansion.py --output /private/tmp/ch77-ownership-expansion-replay.json
~~~

All mathematical fields and the input/source hashes should match; elapsed time may differ. The certificate verifies the finite incidence inequalities. The ownership invariance and positive-ball argument above supply the universal quantifier over assignments. This derivation uses only the frozen block structure and elementary exact linear algebra; no new external result is assumed.
