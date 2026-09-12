# A single unit-weight coordinate

Seven spectra left by the [universal-transversal screen](direction_spectrum_gate.md) have exactly one high coordinate, of value one. None can be an invertible positive tight girth-four core of order at most ten with covering optimum below \(10/3\). This excludes their complete row domains within the catalogue's stated core branch; it does not impose the general across-girth contraction rule on an arbitrary fixed-girth search.

## Suppression to a uniform graph

Suppose the core has \(a\) coordinates of value \(p/D<1\) and one coordinate \(H\) of value \(q/D=1\), where \(\gcd(p,q)=1\). Its adjacency \(A\) is invertible, and its strictly positive optimal cover makes every row tight.

Every row containing \(H\) must be the singleton \(\{H\}\). Invertibility forbids duplicate rows, and its nonzero column guarantees exactly one such predecessor \(u\). Thus \(u\to H\) is a private edge. Apply the exact [contraction](direction_core_contraction.md): delete \(H\) and give \(u\) the old outgoing row of \(H\). The resulting graph \(B\) has \(a\) vertices and girth at least three, since its cycles lift by adding at most one edge. In particular it is loopless and oriented.

All remaining primal coordinates equal \(p/D\), and their outgoing sums are one. Hence every row of \(B\) has size \(D/p\), an integer. Since \(q=D\) and \(\gcd(p,q)=1\), this forces \(p=1\). Thus \(B\) is out-regular of degree \(D\), with

\[
\tau(G)=1+\frac aD<\frac{10}{3},\qquad
D>\frac{3a}{7}.
\]

Orientedness bounds its arc count by \(a(a-1)/2\), so

\[
D\le\left\lfloor\frac{a-1}{2}\right\rfloor.
\]

For \(3\le a\le9\), these two integer inequalities permit only \((a,D)=(9,4)\). The exact arithmetic checker retains this finite interval calculation.

## The remaining tournament is impossible

At \((a,D)=(9,4)\), the oriented graph \(B\) has exactly 36 arcs, so every pair is adjacent and \(B\) is a tournament. The graph \(B-u\) contains no directed triangle: such a triangle would avoid the contracted row and already occur in \(G\).

A triangle-free tournament is transitive. Indeed, if \(v\to w\) and \(w\to z\), then \(z\to v\) would form a triangle, so \(v\to z\); its complete edge relation is a strict total order. Therefore the eight-vertex tournament \(B-u\) has a vertex with seven outgoing neighbors inside that set, contradicting outdegree four in \(B\).

This contradiction closes the final arithmetic possibility. It uses the extra information about cycles avoiding the contracted owner; the weaker girth-three conclusion by itself would not suffice.

## Catalogue correspondence

The [result](direction_spectrum_unit.json) checks the unchanged catalogue and transversal data. Exactly these seven spectra have universal transversal number at least five and \(q=D\); they all have \(b=1,p=1\).

| Frozen index | Low multiplicity \(a\) | Demand \(D\) | Covering value | Transversal number | Rejection |
| --- | ---: | ---: | ---: | ---: | --- |
| 23 | 6 | 3 | 3 | 5 | Oriented arc count |
| 67 | 7 | 4 | 11/4 | 5 | Oriented arc count |
| 155 | 8 | 4 | 3 | 6 | Oriented arc count |
| 158 | 8 | 5 | 13/5 | 5 | Oriented arc count |
| 326 | 9 | 4 | 13/4 | 7 | Triangle-free tournament deletion |
| 330 | 9 | 5 | 14/5 | 6 | Oriented arc count |
| 333 | 9 | 6 | 5/2 | 5 | Oriented arc count |

The six density failures have cover at most three. Index 326 is a potential benchmark improvement strictly between three and \(10/3\), so the final tournament argument matters beyond merely excluding the counterexample threshold. Other multiplicities or nonunit high coordinates are outside this proof.

As a positive premise control, subdivide the outgoing row of vertex zero in \(C_7(1,2)\) through one new vertex. The resulting eight-vertex digraph has girth four, determinant \(-2\), primal \(((1/2)^7,1)\), a matching strictly positive dual, and exact optimum \(9/2\). It has the required unit coordinate but fails the strict benchmark premise. Suppression returns \(C_7(1,2)\). This verifies that the proof does not discard every such fixed-girth graph indiscriminately.

The [checker](direction_spectrum_unit.py) retains that full adjacency and its certificates, the seven exact catalogue bindings and the finite integer gate. No target graph enumeration, optimization solver or adjacent construction search ran.
