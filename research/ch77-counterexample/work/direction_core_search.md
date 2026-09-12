# An exact two-weight core catalogue

The finite gate compresses the weight choice to 336 exact spectra, but leaves more than \(10^{21}\) independent labeled row assignments. It does not establish an exact bounded-order minimum or produce a new graph. No graph enumeration, MILP or SAT call was made. The useful conclusion is that two optimal weight values admit a complete finite parameter bound without an arbitrary denominator cutoff; eliminating continuous weights alone does not make the remaining adjacency search small.

## The bounded-order objective and precise branch

For \(m\ge g\ge3\), define

\[
\mu(m,g)=\min_{G}\tau(G),\qquad
\tau(G)=\min\{\mathbf1^{\mathsf T}x:A_Gx\ge\mathbf1,\ x\ge0\},
\]

where the outer minimum ranges over loopless simple digraphs of order at most \(m\), girth at least \(g\), and no empty outgoing row. This is a finite exact objective. The [previous joint pilot](direction_separation.md) supplied no improved upper bound or certified lower bound on \(\mu(10,4)\); its independently certified benchmark remains \(10/3\).

If a graph with \(\tau<T\) exists, choose one of minimum order among **all** graphs meeting that strict threshold and girth bound. Every optimal cover on it is positive: deleting the zero support of any optimum would retain a smaller feasible graph at objective at most the same value. A positive optimal extreme point has all its \(k\) row inequalities tight and independent, so its adjacency is nonsingular and its optimum is \(x=A^{-1}\mathbf1\). The [tight-row normalization proof](direction_joint_tight.md) also gives a unique positive dual \(y=A^{-\mathsf T}\mathbf1\): a zero dual coordinate would give a nonzero objective-preserving feasible direction from \(x\), reaching a zero primal coordinate and a smaller threshold graph.

This catalogue concerns the branch in which that unrestricted minimum-order threshold graph's unique optimum has **exactly two distinct values**. It does not cover every graph admitting a two-valued feasible cover, and does not assert that minimization within a restricted two-weight family preserves two weights under support reduction. One-valued optima and optima with three or more values remain separate branches.

Such a minimum-order graph is strongly connected. Otherwise a proper sink component retains all its outgoing rows and a feasible cover restricted from \(x>0\), with strictly smaller total mass and order. For each vertex \(u\), take a shortest directed cycle through \(u\), of length \(\ell\ge g\). An arc from \(u\) to another vertex of that cycle besides its successor would give a shorter cycle through \(u\). Therefore

\[
d^+(u)\le1+(k-\ell)\le k-g+1.
\]

This fixed-girth row-size bound is used below. No private-edge contraction or minimum-degree-two assumption is used: those change the girth parameter and do not preserve this benchmark problem in place.

## A complete parameter bound

Let the smaller value occur \(a\) times and the larger value \(b\) times, with \(a+b=k\). Write the primitive ratio as

\[
x_{\rm low}=p/D<x_{\rm high}=q/D,\qquad
\gcd(p,q)=1.
\]

Initially \(D\) could be rational. A tight row containing \(u\) low and \(v\) high vertices gives \(D=pu+qv\), so \(D\) is an integer. Coordinates can be clipped to one in the covering problem, and uniqueness implies \(q\le D\).

At least two distinct row-composition types \((u,v)\) occur. If all rows had one type, a nonzero vector constant on each weight class and orthogonal to that type would lie in \(\ker A\). For two distinct tight types,

\[
p\Delta u+q\Delta v=0,
\]

so their difference is a nonzero integer multiple of \((q,-p)\). Consequently

\[
1\le p<q\le a,\qquad p\le b,\qquad
q\le D\le ap+bq\le2ab.
\]

There is no chosen denominator cap. These bounds enumerate every possible spectrum in the stated branch. The objective is exactly \(\tau=(ap+bq)/D\).

For a spectrum, the available row types satisfy

\[
pu+qv=D,\quad0\le u\le a,\quad0\le v\le b,
\quad1\le u+v\le k-g+1.
\]

Positive duality gives a useful necessary check. Summing the dual column equations separately over the two classes yields

\[
\sum_i y_i(u_i,v_i)=(a,b),\qquad\sum_i y_i=\tau.
\]

Thus \((a/\tau,b/\tau)\) is a positive convex combination of the selected row types. At least two selected types differ, so its first coordinate lies **strictly** between the extreme first coordinates of all available types. A single available type is rejected before this test; no endpoint is silently included.

## The remaining graph representation

Label the low-weight vertices first and the high-weight vertices second. For each owner, retain every column subset of an available tight type that omits that owner. No adjacency, cycle, seed incidence or row identity is fixed. A complete choice of one subset per owner defines the full directed graph and has the declared positive cover with all row sums exactly one.

Two additional necessary filters precede any graph search:

* The union of all available row vectors must span \(\mathbb Q^k\).
* The owners must admit a matching to \(k\) distinct available row subsets, since a nonsingular adjacency has no repeated rows.

These are not sufficient tests for a simultaneous full-rank, positive-dual, girth-four graph. The stored row-choice products still include repeated rows, failed rank or duality, digons and triangles. A complete next-stage test would choose rows, reject all those failures, and independently certify the resulting graph and exact cover. It could also retain a valid improving graph even if its reoptimized cover leaves the two-weight branch; no such test is executed here.

The labels normalize only the weight classes. Permutations within either class, and multiple graphs with the same spectrum, remain. This is not an isomorphism-free enumeration of extreme bases.

## Recorded gate

The [standard-library checker](direction_core_search.py) and [exact result](direction_core_search.json) use \(4\le k\le10\), \(g=4\), and the strict objective bound \(\tau<10/3\). They inspect 173 primitive ratio/multiplicity cases, 2,760 denominator cases allowed by the proved bounds, and 2,330 cases below the objective ceiling. The gates reject 1,856 cases with fewer than two available types, 35 by the strict dual barycenter, and 103 by the row-span condition. The owner-domain and distinct-row matching checks reject no further case in this batch.

| Order | Surviving spectra |
| --- | ---: |
| 4 | 0 |
| 5 | 1 |
| 6 | 4 |
| 7 | 21 |
| 8 | 44 |
| 9 | 91 |
| 10 | 175 |
| Total | 336 |

The full remaining labeled row-choice products sum to

\[
1{,}047{,}637{,}957{,}449{,}347{,}225{,}101,
\]

and the largest single product is \(349{,}407{,}923{,}438{,}723{,}530{,}752\). These are exact sizes of unpruned next-stage domains, not counts of realizable graphs or lower bounds on the work of a clever search. Of the 336 spectra, 314 have \(\tau\le3\), while 22 have \(3<\tau<10/3\); the latter domains alone sum to \(8{,}336{,}102{,}275{,}048{,}768{,}452\) row assignments. The minimum surviving spectral objective is \(13/9\), illustrating how much girth information these necessary gates omit. None is a witnessed covering optimum of a girth-four graph.

The positive control on eight vertices has bipartite adjacency blocks \(I\) and \(J-I\), each of size four. Its exact primal is \(((1/3)^4,1^4)\), its dual is \((1^4,(1/3)^4)\), its rank is eight, its girth is four, and its objective is \(16/3\). Its spectrum passes every parameter and structural gate but fails the deliberately stricter benchmark. Four outgoing rows are singletons, explicitly checking that the fixed-girth representation retains them. The regular \(C_{10}(1,2,3)\) control has full rank and matching positive certificates of value \(10/3\); it calibrates the benchmark and lies outside the exactly-two-value branch. A separate one-type incidence control has rank four on five columns, checking the class-kernel obstruction.

## Complexity assessment and recommendation

General extreme-base enumeration is finite but not presently a feasible replacement for graph search. A naive unordered basis selection already has \(\binom{2^k-1}{k}\) possible sets of nonempty binary rows before invertibility, positivity, ownership or girth tests. At \(k=10\) that is \(331{,}001{,}552{,}386{,}330{,}913{,}728{,}641\). This is a raw upper search space, not a claim that all these bases survive or are inequivalent.

Nonsingularity does yield a complete Hamiltonian anchor when \(k<2g\): every permutation term in the determinant is a directed cycle cover, and two cycles would require at least \(2g\) vertices. Relabel one such Hamiltonian cycle. An added chord can only have forward distance at most \(k-g+1\), leaving \(k(k-g)\) optional arc bits. This represents \(2^{85}\) raw masks already at \((k,g)=(17,12)\). It fixes one spanning cycle by relabeling, rather than retaining a multi-step circulant, but does not by itself justify reopening the previous weighted order-17 run. The independently derived Hamiltonian-count controls also prevent assuming that every such determinant has magnitude at most two.

The present gate differs from the [fixed-incidence ownership route](direction_duality.md): every tight subset is still available, so both incidence and owner change. It also differs from the [composition mechanisms](direction_composition.md), whose tensors, substitutions and permutation lifts inherit substantial structure from selected seeds. Those routes do not exhaust these free two-weight domains. Conversely, this catalogue is not a new composition mechanism or a proof that nonuniform spectra are promising.

The result supports a finite exact weight list for this branch, but **does not support brute-force enumeration or another automatic bounded solver run**. A new admission gate would need to extract substantial directed-cycle consequences across the complete row domains or justify a specific spectrum for constructive reasons. The current evidence is the exact reduction and its measured remaining size. The unrestricted value of \(\mu(10,4)\), the other optimal-weight branches, and the mother counterexample objective remain open here.

## Reproduction

From the research-unit directory:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_core_search.py
~~~

The output binds this note, the checker, and the frozen local source notes by SHA-256. All arithmetic and domain digests are exact; elapsed time may vary. The parameter proof was independently reviewed before the gate was run. No target solver was invoked.
