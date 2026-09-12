# Geometry obstruction

Every Eulerian orientation of the full \(W(3,q)\) collinearity graph that has no directed triangle contains a directed four-cycle. Thus every balanced incidence coloring in [the geometry construction](direction_geometry.md) has directed girth exactly four, for every prime-power \(q\ge2\). No perfect matching factorization is required for this conclusion.

The successful order-four diagnostic removed all short returns confined to one incidence-color pair, but the obstruction forces short returns involving several colors. A further search for mixed-return avoidance within the same balanced host family cannot improve its directed girth.

## Hypothesis

Let \(H\) be the undirected collinearity graph of the symplectic generalized quadrangle \(W(3,q)\). Write

\[
n=(q+1)(q^2+1),\qquad k=q(q+1).
\]

The host \(H\) has \(n\) vertices and degree \(k\). Adjacent vertices have \(q-1\) common neighbors, and nonadjacent vertices have \(q+1\) common neighbors. Indeed, the adjacent common neighbors are precisely the remaining points on the joining line. For a nonadjacent pair, each of the \(q+1\) lines through one point contains a unique point collinear with the other.

Let \(D\) orient every edge of \(H\) exactly once. Assume:

* \(D\) is Eulerian at every vertex: \(d^+(v)=d^-(v)\).
* \(D\) has no directed triangle.

Since the host degree is \(k\), the first condition implies \(d^+(v)=d^-(v)=k/2\). An orientation has no loop or directed digon by definition. These assumptions are weaker than requiring a proper incidence coloring: balanced line orders with repeated local ranks at a point are also covered.

Let \(A\) be the adjacency matrix of \(D\), and put

\[
B=A+A^{\mathsf T},\qquad K=A-A^{\mathsf T}.
\]

Then \(B\) is the symmetric adjacency matrix of \(H\), \(K\) is skew-symmetric, \(2A=B+K\), and Eulerian balance gives \(K\mathbf1=0\). The host parameters imply

\[
B^2=(q^2-1)I-2B+(q+1)J,
\tag{1}
\]

where \(J=\mathbf1\mathbf1^{\mathsf T}\).

## Trace

There are \(nk\) nonzero entries in \(K\), each equal to \(1\) or \(-1\), so

\[
\operatorname{tr}(K^2)=-nk.
\tag{2}
\]

The host has \(\operatorname{tr}(B^3)=nk(q-1)\). In the cubic expansion, cyclicity of trace combines the terms with two copies of \(K\), while the terms with an odd number of skew-symmetric factors vanish:

\[
8\operatorname{tr}(A^3)
=\operatorname{tr}(B^3)+3\operatorname{tr}(BK^2).
\]

The directed-triangle assumption gives \(\operatorname{tr}(A^3)=0\). Consequently,

\[
\operatorname{tr}(BK^2)=-\frac{nk(q-1)}3.
\tag{3}
\]

Since \(K\mathbf1=0\), we have \(\operatorname{tr}(JK^2)=0\). Multiplying (1) by \(K^2\), taking the trace, and substituting (2) and (3) gives

\[
\begin{aligned}
\operatorname{tr}(B^2K^2)
&=-nk(q^2-1)+\frac{2nk(q-1)}3\\
&=-\frac{nk(3q^2-2q-1)}3.
\end{aligned}
\tag{4}
\]

The entries of \(B^2\) are \(k\) on the diagonal, \(q-1\) on adjacent pairs, and \(q+1\) on nonadjacent pairs. There are \(n-1-k=q^3\) nonneighbors of each vertex. Because \(B^2\) is symmetric,

\[
\begin{aligned}
\operatorname{tr}(B^4)
&=n\bigl[k^2+k(q-1)^2+q^3(q+1)^2\bigr]\\
&=nk(q^3+3q^2-q+1).
\end{aligned}
\tag{5}
\]

## Positive identity

In the fourth-power expansion, all terms with an odd number of \(K\) factors have trace zero. The remaining terms give

\[
16\operatorname{tr}(A^4)
=\operatorname{tr}(B^4)
+4\operatorname{tr}(B^2K^2)
+2\operatorname{tr}(BKBK)
+\operatorname{tr}(K^4).
\tag{6}
\]

The commutator \(C=BK-KB\) is symmetric, since \(B^{\mathsf T}=B\) and \(K^{\mathsf T}=-K\). Therefore

\[
\begin{aligned}
\lVert C\rVert_F^2
&=\operatorname{tr}(C^2)\\
&=2\operatorname{tr}(BKBK)-2\operatorname{tr}(B^2K^2).
\end{aligned}
\tag{7}
\]

Substitution into (6), followed by (4) and (5), yields the exact identity

\[
\boxed{
16\operatorname{tr}(A^4)
=nk\bigl((q-1)^3+4\bigr)
+\operatorname{tr}(K^4)
+\lVert BK-KB\rVert_F^2.
}
\tag{8}
\]

The constant term is strictly positive. Also \(K^2\) is symmetric, so

\[
\operatorname{tr}(K^4)
=\operatorname{tr}\bigl((K^2)^{\mathsf T}K^2\bigr)
=\lVert K^2\rVert_F^2\ge0.
\]

The final term of (8) is a squared Frobenius norm and is nonnegative. It follows that \(\operatorname{tr}(A^4)>0\). Thus \(D\) has a closed directed walk of length four. Such a walk must be a simple directed four-cycle: a repeated vertex would produce a loop or a directed digon, both forbidden in an orientation. Together with the triangle-free hypothesis, this proves that the directed girth is exactly four.

## Diagnostic check

For \(q=4\), \(n=85\), \(k=20\), and the constant term in (8) is

\[
85\cdot20\cdot(3^3+4)=52700.
\]

Independent read-only arithmetic on [the saved candidate adjacency](direction_geometry.search.graph.json) gives

| Quantity | Exact value |
| --- | ---: |
| \(\operatorname{tr}(K^2)\) | \(-1700\) |
| \(\operatorname{tr}(BK^2)\) | \(-1700\) |
| \(\operatorname{tr}(B^2K^2)\) | \(-22100\) |
| \(\operatorname{tr}(B^4)\) | \(185300\) |
| \(\operatorname{tr}(K^4)\) | \(72260\) |
| \(\lVert BK-KB\rVert_F^2\) | \(43360\) |
| \(\operatorname{tr}(A^4)\) | \(10520\) |

Thus both sides of (8) equal

\[
168320=52700+72260+43360.
\]

Every simple directed four-cycle contributes four choices of starting vertex to \(\operatorname{tr}(A^4)\). The candidate therefore contains exactly \(10520/4=2630\) directed four-cycles. Because every return using a single fixed incidence-color pair has length at least ten in this candidate, all 2630 four-cycles involve more than two incidence colors.

The independently checked witness

\[
0\longrightarrow21\longrightarrow25\longrightarrow6\longrightarrow0
\]

uses joining lines \(1,6,25,0\), and channels \((0,2),(0,2),(0,2),(1,4)\). It illustrates the obstruction but is not needed for the universal proof. The saved graph hash is `cb1da7d953071b826f966ab83f6b4fdb183fcad591becc5a86de7938b0e5764a`, using the existing verifier's canonical adjacency convention.

The separate [exact arithmetic checker](direction_geometry_trace.py) and [record](direction_geometry_trace.json) make this post-test calculation reproducible. They read both saved graphs, verify all matrix identities over integers, and independently enumerate each directed four-cycle once by its smallest vertex. The initial and retained graphs have respectively 2631 and 2630 four-cycles. The stored check took 0.037255 seconds. Two reviewers also checked the candidate matrix arithmetic directly before this record was prepared. None of these checks generated a new candidate or invoked search.

## Scope

The proof excludes any attempt to improve full directed girth by changing the matching factorization, line order, Kempe trajectory, or \(q\), while retaining the full \(W(3,q)\) host, Eulerian balance, and triangle avoidance.

For a full orientation of this \(k\)-regular host, minimum outdegree at least \(k/2\) already forces balance: the average outdegree is \(k/2\), so every outdegree equals that average and every indegree does too. This natural minimum-degree subclass is therefore covered as well.

In the balanced full graph, the uniform primal and dual give ordinary cover \(n/(k/2)=2q+2/q>3\). At the full graph's girth four, no full-row feasible cover has mass at most three. Full positive independent-vertex blowups preserve this girth and ordinary cover. This does not settle supports whose actual girth increases after row deletion.

The proof does not exclude arbitrary induced supports, vertex deletion, arc deletion, a different host, or an unbalanced orientation. In those situations the strongly regular identity or the balance identity can fail. In particular, a restricted adjacency matrix need not satisfy (1), and the full-graph cover equality does not determine the best cover of an induced support.

The role of balance can be seen directly: for a general triangle-free orientation of the same full host,

\[
\operatorname{tr}(JK^2)=-\lVert K\mathbf1\rVert^2.
\]

The right-hand side of (8) then acquires the additional term \(-6(q+1)\lVert K\mathbf1\rVert^2\). Thus omitting the Eulerian assumption would invalidate the positivity argument.

No target rerun or construction/checker source modification was used in this review. The exact arithmetic checks only read the already saved adjacency. The two-color gate success remains a valid constructive result, but it cannot translate into greater full directed girth within this balanced geometry family.
