# Coupled sink requirements for row ownership

A necessary condition stronger than the integral-transversal test is to require the sinks of several small vertex sets to be compatible with one common row assignment. This condition has a five-row example that passes the transversal test but permits no loopless ownership of girth three.

For the frozen fifty-row incidence system, however, the disjoint-set version cannot reject ownership at target girth twelve. Every finite collection of pairwise disjoint nonempty vertex sets of size below twelve satisfies its avoided-row Hall inequality. This conclusion uses the independently checked absence of a transversal of size at most twelve, the matrix's block structure, and 2,561 small exact union checks. It establishes a limitation of this particular necessary condition; it does not establish a target-girth ownership.

## One ownership must supply all the sinks

Let \(H_0,\ldots,H_{m-1}\) be nonempty indexed subsets of a vertex set \(V\), with \(|V|=m\). An ownership is a bijection \(\pi:V\to\{0,\ldots,m-1\}\), defining

\[
N^+(u)=H_{\pi(u)}.
\]

For \(S\subseteq V\), write

\[
U(S)=\{i:H_i\cap S=\varnothing\}.
\tag{1}
\]

Suppose the owned graph has directed girth at least \(g\). Every nonempty \(S\) with \(|S|<g\) induces an acyclic graph and therefore has a sink. A sink \(u\in S\) must own a row in \(U(S)\). Hence

\[
\pi(S)\cap U(S)\ne\varnothing.
\tag{2}
\]

The earlier transversal test is precisely the special obstruction \(U(S)=\varnothing\): if \(S\) meets every row and \(|S|<g\), no sink can exist.

Equation (2) contains additional ownership information even when \(U(S)\) is nonempty. For example, if \(U(S)=\{r\}\), then the unique owner of row \(r\) must lie in \(S\). For several such sets, that owner must lie in their intersection. An empty intersection rules out every ownership, even though none of the individual sets is a transversal.

In matching variables \(M_{ui}=[\pi(u)=i]\), each verified small set gives the necessary clause

\[
\bigvee_{u\in S,\ i\in U(S)}M_{ui}.
\tag{3}
\]

This clause is derived from the incidence system before any complete ownership is chosen. It is not a claim that one particular directed cycle has already been found.

## Disjoint sets give a Hall condition

Let \(S_1,\ldots,S_k\) be pairwise disjoint nonempty subsets, each smaller than \(g\). Each needs a sink, and those sinks are distinct vertices. They must therefore own distinct rows. In particular,

\[
\left|\bigcup_{j=1}^k U(S_j)\right|\ge k.
\tag{4}
\]

The same inequality applies to every subfamily. Any failure is an explicit certificate that no target-girth ownership exists. Its verification needs only the sets \(S_j\), the incidence rows, and the cardinalities in (4). It does not require solving a graph feasibility problem.

This is only a necessary condition. Satisfying (4) does not make the chosen sink rows compatible with all other subsets or eliminate shorter cycles among the remaining owners.

## A strictness control

On five vertices, take the indexed rows

\[
H_0=\{4\},\quad
H_1=\{0,2\},\quad
H_2=\{0,3\},\quad
H_3=\{1,2\},\quad
H_4=\{1,3\}.
\tag{5}
\]

The minimum transversal size is three. Vertex four is mandatory because of \(H_0\); the remaining four rows need at least two further vertices, and \(\{0,1,4\}\) is a transversal. Thus the ordinary transversal test does not reject target girth three.

But \(S_1=\{0,1\}\) and \(S_2=\{2,3\}\) are disjoint, each has size two, and

\[
U(S_1)=U(S_2)=\{0\}.
\]

Their sinks would both have to own row zero, contradicting bijectivity. Consequently every loopless ownership contains a directed two-cycle. The companion checker independently enumerates all \(5!\) ownerships and all vertex subsets, confirming both claims.

This control proves strictness for general incidence systems. It is not claimed to have the frozen fifty-row system's nonsingular, unique full-support LP geometry.

## Why an isolated small-submatrix test adds nothing

There is a useful limitation that prevents another unproductive family of local checks.

**Claim.** If a system of nonempty rows has no transversal of size at most \(h\), then every fixed vertex subset \(S\) of size at most \(h\) admits an injective assignment of distinct rows to its vertices making the induced graph on \(S\) acyclic.

To construct such an assignment, repeatedly choose an unused row avoiding the remaining vertices of \(S\), assign it to any remaining vertex, and remove that vertex. Suppose \(k\) rows have been used and no unused row avoids the remaining set \(S'\). Then \(S'\) meets every unused row. Add one arbitrary vertex from each of the \(k\) used nonempty rows. The resulting set meets every row and has size at most

\[
|S'|+k=|S|\le h,
\]

contradicting the assumed transversal bound. The process can therefore continue to completion. Every assigned row points inside the original \(S\) only to previously removed vertices, so the induced graph is acyclic.

Conversely, a transversal of size at most \(h\) has no possible sink, so it admits no such acyclic assignment. Thus testing all isolated subsets of size at most \(h\), while allowing each test to choose its own rows freely, gives exactly the existing transversal obstruction and no stronger condition.

The claim is about partial ownership on \(S\). It does not require its arbitrary extension to the other vertices to avoid loops or cycles. The missing information is consistency between subsets, which (2)–(4) begin to retain. In the five-row control, all ten two-vertex subsets admit an isolated acyclic assignment, while the two specified subsets cannot coexist under one ownership.

## What the frozen fifty-row system allows

Use the exact matrix in [direction_duality_result.json](direction_duality_result.json). Its first twenty-five rows have four neighbors, its last twenty-five have five. Its row dual weights are

\[
y_i=\begin{cases}1/7,&0\le i<25,\\2/7,&25\le i<50,\end{cases}
\qquad B^{\mathsf T}y=\boldsymbol1,
\qquad\sum_i y_i=75/7.
\tag{6}
\]

The earlier [checked transversal certificate](ownership_transversal50.json) excludes every transversal of size at most eleven. The following intermediate bounds use only that premise. A separate checked bound through size twelve is introduced in the next section; neither solver run is repeated here.

Suppose (4) fails, and put \(R=\bigcup_jU(S_j)\), with \(|R|\le k-1\). Every row outside \(R\) must meet every one of the disjoint sets. If \(k\ge6\), no row can do so because all row sizes are at most five, forcing \(R\) to contain all fifty rows, a contradiction. If \(k=5\), all twenty-five rows of size four must belong to \(R\), again a contradiction. The case \(k=1\) is excluded by the existing transversal certificate. It remains to consider \(k=2,3,4\).

For every constituent \(S_j\), (6) gives the exact useful estimate

\[
\begin{aligned}
|S_j|
&=\sum_i y_i|H_i\cap S_j|\\
&\ge\sum_{i\notin R}y_i\\
&\ge\frac{75-2(k-1)}7.
\end{aligned}
\tag{7}
\]

For \(k=2\) or three, the integral size must therefore be at least eleven. These cases cannot arise for target girth at most eleven. At target girth twelve, all constituent sets must have size exactly eleven.

For \(k=4\), let \(R_A\) denote the first-class rows in \(R\), and put \(r=|R_A|\le3\). Every first-class row outside \(R_A\) has exactly four neighbors and must meet four disjoint sets. Hence it has no neighbor outside their union. Every column outside the union has all its first-class row neighbors inside \(R_A\).

The first-class-row/light-column block is a permutation matrix, so at most \(r\) light columns have this property. The first-class-row/heavy-column block is three-regular in both directions, so at most \(r\) heavy columns can have all their neighbors inside \(R_A\): their incoming three-edge totals would otherwise exceed the \(3r\) edges available from those rows. At most \(2r\le6\) columns can lie outside the union.

If every \(|S_j|\le10\), at least ten columns lie outside the union, a contradiction. This proves that the disjoint-set Hall condition cannot fail for any target girth at most eleven, including the earlier unresolved girth-six pilot. It supplies no certificate for extending or rejecting that pilot.

For target girth twelve, the four sets cover at most 44 vertices, leaving at least six outside. Equality in the preceding bound would require three heavy columns whose three-regular neighborhood lies entirely in three first-class rows, consuming all nine edges of those rows. Those six bipartite nodes would form an isolated component. But the relevant three-regular block of the frozen matrix is connected, as checked directly. In fact at most \(2r-1\le5\) outside columns are possible when \(r>0\). The \(k=4\) case is therefore also impossible.

Consequently a minimal disjoint-set Hall failure for this matrix at target girth twelve must have one of two forms:

* Two disjoint eleven-vertex sets collectively avoiding exactly one row.
* Three disjoint eleven-vertex sets collectively avoiding exactly two rows, with no already failing pair.

Each constituent set must meet at least 48 of the fifty rows. These intermediate bounds narrow the possible witnesses. The stronger premise and finite checks below eliminate the remaining forms.

## The stronger transversal premise closes the remaining case

The separate [critical_transversal_seed.json](critical_transversal_seed.json) records an independently proof-checked exclusion of every transversal of size at most twelve, on all fifty columns of this same matrix. The companion checker binds the report to the exact incidence rows and source hash, and checks the hashes of its recorded CNF and proof archives. It reuses that established result; it does not rerun the solver or proof checker.

An eleven-set cannot avoid exactly one row: adding any vertex of that nonempty row would give a transversal of size at most twelve. It cannot avoid no row either. This eliminates the two-set case above. In a remaining three-set case, each eleven-set must therefore avoid exactly the same pair of rows, say

\[
U(S_1)=U(S_2)=U(S_3)=\{r,s\}.
\tag{8}
\]

Moreover, \(H_r\cap H_s=\varnothing\). Otherwise adding a vertex in their intersection to any \(S_j\) again gives a transversal of size twelve. Thus it suffices to check disjoint row pairs.

Fix such a pair, and define

\[
A=V\setminus(H_r\cup H_s),
\qquad E_i=H_i\cap A\quad(i\notin\{r,s\}).
\tag{9}
\]

All three sets in (8) lie in \(A\) and meet every \(E_i\). Their disjointness requires

\[
|E_i|\ge3\qquad(i\notin\{r,s\}).
\tag{10}
\]

Of the 1,225 unordered row pairs, 363 intersect and are already excluded. Among the 862 disjoint pairs, 844 fail (10). The result stores an explicit deficient outside row and its remaining vertices for each rejected pair. Their minimum residual sizes are zero for ten pairs, one for 213, and two for 621.

For the remaining eighteen pairs, put

\[
F=\bigcup_{i:\,|E_i|=3}E_i,
\qquad Z=S_1\cup S_2\cup S_3.
\tag{11}
\]

Every residual three-set must supply one distinct vertex to each \(S_j\), so all three of its vertices belong to \(Z\). Consequently

\[
F\subseteq Z\subseteq A,
\qquad |Z|=33,
\qquad |E_i\cap Z|\ge3\quad(i\notin\{r,s\}).
\tag{12}
\]

This is a necessary condition on the union only. No assignment of three colors or graph ownership is used. Four pairs have \(|F|>33\) and fail immediately. For each other pair, enumerate all \(Z=F\cup T\) with \(T\subseteq A\setminus F\) and \(|T|=33-|F|\). Every enumerated union has an outside row with fewer than three selected vertices, so (12) fails in all cases.

| Row pair | Forced vertices \(|F|\) | Candidate unions checked |
| --- | ---: | ---: |
| 0, 9 | 31 | 55 |
| 4, 5 | 32 | 10 |
| 5, 20 | 32 | 10 |
| 5, 45 | 36 | 0 |
| 7, 16 | 33 | 1 |
| 7, 17 | 32 | 10 |
| 9, 16 | 35 | 0 |
| 9, 19 | 33 | 1 |
| 9, 22 | 32 | 10 |
| 10, 18 | 30 | 220 |
| 10, 20 | 34 | 0 |
| 10, 24 | 32 | 10 |
| 10, 47 | 33 | 1 |
| 12, 17 | 33 | 1 |
| 15, 16 | 35 | 0 |
| 15, 22 | 32 | 10 |
| 18, 22 | 28 | 2,002 |
| 19, 20 | 30 | 220 |

The total is 2,561 union checks. The result records every residual three-row index, every forced vertex, and for every candidate union its added vertices and an explicit deficient-row witness. The enumeration order is deterministic and the checker reconstructs the complete candidate list directly from the incidence matrix.

Combining these finite checks with the preceding block argument proves that every finite collection of pairwise disjoint nonempty sets with \(|S_j|<12\) satisfies (4) for the frozen matrix. All subfamilies satisfy it as well, since they are collections of the same kind. There is therefore no ownership-independent disjoint-sink Hall obstruction for this matrix at target girth twelve or below. This does not settle consistency for overlapping sets, partial assignments with existing paths, or the existence of an ownership avoiding all short cycles.

## Bounded diagnostic and its limit

The earlier companion experiment performed 3,000 deterministic set-coverage starts, each restricted to eleven vertices avoiding one selected row, followed by at most eight exchanges. The best set found met 47 rows, and no set missing only one row was found. The exact best set and its three avoided rows are preserved in [ownership_obstruction_result.json](ownership_obstruction_result.json), and reproduced by the script. This heuristic experiment is not needed for the later exhaustive pair and union argument.

This is a bounded heuristic observation, not an assertion that all eleven-vertex sets miss at least three rows. It yields no new owner exclusion, no new transversal bound, and no conclusion about the earlier UNKNOWN result. The exact structural checks also verify the connected block and count columns whose first-class neighbors are confined to each of the 2,626 row subsets of size at most three.

## A distinct use after some owners are fixed

Even though the incidence-only disjoint-set test cannot help at target girth six for this matrix, fixed owners create a different Hall test. This could be considered if ownership search is resumed for an independent reason.

Given a partial ownership with no already forbidden cycle, let \(P(u)\) contain \(u\) itself and every vertex having a directed path of length at most \(g-2\) to an unowned vertex \(u\), using only currently assigned outgoing rows. An unused row \(i\) can be assigned to \(u\) only if

\[
H_i\cap P(u)=\varnothing.
\tag{13}
\]

An intersection supplies a loop or an explicit return path closing with a new arc from \(u\), of length at most \(g-1\). Conversely, any new simple forbidden cycle created by assigning just this one row uses exactly one outgoing arc of \(u\), so (13) is the exact single-row safety test relative to the current partial graph.

The remaining vertices and unused rows must have a perfect matching through these allowed pairs. If some set of remaining vertices has fewer collectively available rows than vertices, the partial ownership has no completion. A verifiable certificate consists of this deficient set together with the short return paths forbidding its other pairs. This couples row usage and existing paths, whereas testing candidate rows separately does not.

Passing this matching test is still only necessary: cycles using two or more newly assigned rows remain possible. No such partial-ownership computation or additional graph search was performed in this batch.

## Reproduction and scope

Run the exact small control, frozen-matrix checks, exhaustive pair and union gates, and preserved bounded coverage diagnostic from the research-unit directory with

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/ownership_obstruction.py --output work/ownership_obstruction_result.json
```

All incidence rows remain indexed and available; no row demand or zero-weight column is dropped. The original fifty-row positive primal/dual certificate is used only through exact identities such as (6). No new LP optimum is inferred after deleting constraints. The result is a stronger general necessary condition, a strictness control, and a proved limitation of isolated tests, with no new exclusion of the frozen fifty-row ownership problem.
