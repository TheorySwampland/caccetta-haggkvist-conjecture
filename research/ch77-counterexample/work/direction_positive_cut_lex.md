# Positive optimal mass with a deficient cut at every root

2026-09-12. The fixed construction below meets the intermediate target in the [current direction](direction.md#all-root-construction-checkpoint): girth four, strictly positive optimal outgoing-cover weights, total mass below four, and a cycle-hitting set of weight strictly below one at every root. A paired two-clone construction also makes both the optimal primal and optimal dual unique and strictly positive.

Neither graph is a CH counterexample. Their exact covering masses remain above the required girth-four threshold three. The outer composition preserves the integer slack, so iterating it would not create a first counterexample.

## Result

| Graph | Order \(n\) | Exact in/outdegree \(r\) | Girth | Exact cover \(n/r\) | Every root has a cut of mass at most | Integer slack \(n-3r\) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Regular parent \(F\) | 594 | 100 | 4 | \(297/50\) | \(99/100\) | 294 |
| Positive core \(G=C_4[F]\) | 2376 | 694 | 4 | \(1188/347\) | \(693/694\) | 294 |
| Unique positive core \(U\) | 4752 | 1387 | 4 | \(4752/1387\) | \(1386/1387\) | 591 |

For each graph the constant vectors \(x=y=\mathbf1/r\) are exact primal and dual certificates, since every outgoing and incoming row has size \(r\). Every coordinate is positive. The last graph has no alternative optimal support: its optimal primal and dual are uniquely these constant vectors. The cut values in the table are certified upper bounds on \(\lambda_v(x)\), not claims that every minimum cut attains the displayed bound.

The optima of \(F\) and \(G\) are not unique. Distinct vertices within one \(T_j\) have identical incoming and outgoing rows in \(F\), and these equalities survive the outer composition. Their coordinate difference is in both relevant kernels. A sufficiently small transfer of uniform weight between them preserves every equality, nonnegativity, and the total mass, for both the primal and dual. The final clone deletion removes this degeneracy.

The construction combines a noncompetitive graph with small rooted cuts, explicit degree completion, and an outer composition that makes the useful optimal mass less than four. The final uniqueness step prevents the selected optimum from disappearing onto the old four-cycle, which was the measured obstruction in the [completed fusion diagnostic](direction_cut_fusion.md).

## Literal attachment base

Let \(H=H_3(4)\) be the already defined [Thomassen-style attachment control](direction_thomassen_source.md). Start with the directed cycle on labels \(0,1,2,3\), and perform two attachment stages. At each stage, freeze every old outgoing row. For each old owner \(u\), add a disjoint directed four-cycle, add the arc from \(u\) to its entry, and give each new cycle vertex the frozen old outneighbors of \(u\).

The first-stage cycle at owner \(i\) has labels \(4+4i+j\), \(0\le j<4\). The second-stage cycle at owner \(u\in\{0,\ldots,19\}\) has labels \(20+4u+j\). Thus \(H\) has 100 vertices, exact outdegree three, and girth four.

The following cuts are retained through later attachments:

* An original vertex \(i\in\{0,1,2,3\}\) uses its original cycle predecessor \(\{i-1\bmod4\}\).
* A new entry vertex uses its owner and the last vertex of its private four-cycle.
* A new nonentry vertex uses its cycle predecessor.

Each set has size at most two. The attachment compression argument in the existing note shows that an old rooted cut remains valid after the next stage. The fixed diagnostic directly verifies all 100 resulting cuts.

The indegree classes are

| Class | Labels | Size | Indegree |
| --- | --- | ---: | ---: |
| \(A\) | \(a_i=i\), \(0\le i<4\) | 4 | 25 |
| \(B\) | \(b_i=4+4i\) | 4 | 10 |
| \(C\) | \(c_{i,t}=5+4i+t\), \(0\le t<3\) | 12 | 5 |
| \(P\) | \(p_{i,t}=20+4(5i+t)\), \(0\le t<5\) | 20 | 2 |
| \(Q\) | \(q_{i,t}=21+4\lfloor(15i+t)/3\rfloor+((15i+t)\bmod3)\), \(0\le t<15\) | 60 | 1 |

These classes partition the labels, and the indegree sum is 300.

## Explicit supplement

The [existing Mader regularization](direction_mader_source.md) requires a bipartite deleted-edge set \(J\subseteq V(H)\times V(H)\) whose row and column degrees both equal the corresponding indegrees of \(H\). Here it is supplied by a fixed formula, with no matching search or feasibility assumption.

Use the class labels above. Include both ordered pairs for each pair listed below; include a diagonal only once.

* \(a_i\) and \(q_{i,t}\), for every permitted \(i,t\).
* \(p_{i,t}\) and \(a_i\), and \(p_{i,t}\) and \(a_{(i+1)\bmod4}\).
* \(b_i\) and \(c_{j,t}\) whenever \(i\ne j\).
* The diagonal \((b_i,b_i)\).
* Consecutive vertices of the twelve-cycle on the ordered list \(c_{0,0},c_{0,1},c_{0,2},c_{1,0},\ldots,c_{3,2}\), including its last-to-first pair.

The set is symmetric. Each \(A\)-row has 15 neighbors in \(Q\) and ten in \(P\); each \(B\)-row has nine in \(C\) and its diagonal; each \(C\)-row has three in \(B\) and two on its twelve-cycle; each \(P\)-row has two in \(A\); and each \(Q\)-row has one in \(A\). Its row and column degrees are therefore exactly \(25,10,5,2,1\) on the five classes. There are exactly

\[
120+80+72+4+24=300
\]

ordered pairs. A diagonal in \(J\) refers to a potential arc between two disjoint graph copies, so it is not a loop in the constructed digraph.

## Regular parent

For \(j\in\{0,1\}\), take disjoint copies \(H'_j\) of the reverse of \(H\), copies \(H_j\) of \(H\), and independent sets \(T_j\) of size 97. The label rule is

\[
j\cdot297+
\begin{cases}
0,\ldots,99&\text{for }H'_j,\\
100,\ldots,199&\text{for }H_j,\\
200,\ldots,296&\text{for }T_j.
\end{cases}
\]

Keep all four internal copies. Add every arc \(u'\to v\) from \(H'_j\) to \(H_j\) except the 300 pairs in \(J\). Finally add all arcs

\[
T_j\longrightarrow H'_j,\qquad H_j\longrightarrow T_{(j+1)\bmod2}.
\]

These are all arcs of \(F\). The complement gives each \(H_j\)-vertex indegree \(d_H^-(v)+(100-d_H^-(v))=100\), and each \(H'_j\)-vertex outdegree 100. Their opposite degrees are \(3+97=100\), while every \(T_j\)-vertex has both degrees 100. Consequently

\[
|F|=2(100+100+97)=594,\qquad d_F^+=d_F^-=100.
\]

An internal cycle has length at least four. Any cycle using a link between the displayed parts must traverse both modules and has length at least six. An internal original four-cycle remains, so \(g(F)=4\).

For a root in \(H_j\), combine its internal \(H\)-cut with \(T_{j+1}\). For a root in \(H'_j\), use its reversed internal cut together with \(T_j\). A root in \(T_j\) uses the other \(T\)-set. These sets hit all rooted cycles, including cycles that travel outside the internal copy. Their sizes are at most 99, strictly below the degree 100.

Thus \(F\) already has a strictly positive optimal cover with every \(\lambda_v<1\), but its total mass \(297/50\) exceeds four. This is the supplied complete parent, not an assumption that arbitrary attachment graphs can be regularized.

## Outer composition

Let \(F\) be an \(n\)-vertex \(r\)-regular digraph with \(r>0\), girth at least four, and a cycle-hitting set of size at most \(r-1\) at every root. Replace each vertex of a directed four-cycle by one copy of \(F\), and add every arc from each copy to the next. The resulting \(C_4[F]\) has

\[
n'=4n,\qquad r'=n+r,\qquad
\tau'=\frac{4n}{n+r}
=\frac{4\tau}{1+\tau}<4.
\]

It has girth four: an internal cycle is no shorter, and a cycle moving between copies must traverse all four outer positions. For a root in one copy, combine an internal rooted cut of size at most \(r-1\) with all \(n\) vertices of the next copy. Every rooted cycle staying inside is hit internally. Every rooted cycle leaving the copy visits the next copy, even if it later returns through another vertex. Therefore the combined cut has size at most \(n+r-1\), so its uniform weight is strictly below one.

Applied to the supplied \(F\), this gives \(G\) with

\[
n_G=2376,\qquad r_G=694,\qquad
\tau(G)=\frac{1188}{347}<4,\qquad
\lambda_v(\mathbf1/694)\le\frac{693}{694}<1
\]

for every root. The minimum useful covering mass is distributed over a full positive optimal vector.

The limitation is exact:

\[
n'-3r'=4n-3(n+r)=n-3r.
\]

Repeated outer composition preserves the integer slack 294. Although its rational covering gap would tend to zero, it would remain positive. No iteration scan was run or selected.

## Unique positive paired control

The [independently reviewed matching-deletion proof](direction_positive_cut_unique.md) supplies the final fixed transformation. For \(u=(i,v)\in V(G)\), let \(P(u)=(i+1\bmod4,v)\), an arc-supported permutation. Replace each \(u\) by two clones. Keep every two-clone expansion arc except the same-bit arc from \((u,b)\) to \((P(u),b)\). The adjacency is

\[
A_U=A_G\otimes J_2-P\otimes I_2.
\]

It is a simple \(1387\)-regular graph on 4752 vertices. A projected cycle gives a closed walk in \(G\), so it cannot be shorter than four. Alternating bits around the outer \(P\)-cycle give a surviving four-cycle. Each cut of \(G\) lifts to both of its clones, of size at most \(2\cdot693=1386\).

On the clone-constant and clone-antisymmetric rational subspaces, the adjacency has blocks \(2A_G-P\) and \(-P\). The first has odd determinant modulo two and the second is invertible. Thus \(A_U\) is invertible. Its positive uniform dual forces every row equality for any optimal primal, and invertibility gives the uniquely uniform primal. The same argument gives the uniquely uniform dual. In particular, no optimal solution can discard vertices.

The final exact cover is \(4752/1387\), its gap above three is \(591/1387\), and its integer slack is 591. The uniqueness improvement costs some covering efficiency; it is not a CH benchmark improvement.

Uniqueness concerns the full outgoing-row system. The [induced comparison](direction_positive_cut_unique.md#induced-comparison) retains a 16-vertex \(C_4[C_4]\) inside \(U\), with the lower cover \(16/5\), but its rooted cut weights are all one. It does not meet the combined intermediate condition. Deleting vertices also deletes their row constraints, so this induced comparison does not contradict uniqueness of the full graph's optimum.

## Fixed verification and provenance

The finite domain was stated before execution: the single literal \(H_3(4)\), the explicit 300-edge supplement, one two-module regularization, one outer four-cycle composition, and the single paired clone deletion. No optimizer, parameter search, further fusion, or iteration was used.

The [executable record](direction_positive_cut_lex.py) ran once under a 60-second SIGALRM wall-clock deadline and completed in **9.252710 seconds**. It directly materialized bitset adjacencies for all three completed graphs. For each it checked exact incoming and outgoing degrees, absence of loops, digons, and triangles, an explicit four-cycle, strong connectivity, and every displayed root cut. There were \(594+2376+4752=7722\) rooted cut checks. Exact regularity supplies the rational primal and dual certificates without an LP solver.

The displayed cuts have the following verified cardinalities.

| Graph | Cut cardinality: number of roots |
| --- | --- |
| \(F\) | \(97:194,\ 98:304,\ 99:96\) |
| \(G\) | \(691:776,\ 692:1216,\ 693:384\) |
| \(U\) | \(1382:1552,\ 1384:2432,\ 1386:768\) |

The [lossless certificate](direction_positive_cut_lex.json) stores all 100 outgoing rows and cuts of \(H\), all 300 ordered pairs of \(J\), the complete module and clone rules, and the three adjacency hashes. It avoids dumping 1,648,944 or 6,591,024 expanded arcs. It records CPython **3.14.6**, the exact execution command and working directory, and generation-source SHA-256

~~~text
461988afe7d208be6fc1315ce0cdbf87f4a34f50b599ccd56bccb853796af49a
~~~

No source edit or second construction run occurred after generation. Reconstruction and direct certificate checks are available through

~~~sh
uv run python research/ch77-counterexample/work/direction_positive_cut_lex.py --check
~~~

The explicit supplement and root-cut argument received independent analytic review before the diagnostic, and the paired uniqueness proof received an additional independent review. The [independent acceptor](direction_positive_cut_accept.py) and [its result](direction_positive_cut_accept.json) then reconstructed all three complete graphs from the compact literals and rules without importing the generator. Its single run under CPython 3.13.2 took **11.986452 seconds**, with zero solver or optimizer calls. It confirmed all three adjacency hashes, degree and girth claims, strong connectivity, all 7,722 root cuts, exact uniform cover certificates, and unchanged source/input hashes.

The same fixed acceptance verified the prescribed 16-vertex induced comparison and its 16 exact rooted packing counts of five. It also counted the four-cycles through the two prescribed vertices 200 and 400 of \(U\): respectively **1,671,038,429** and **1,671,038,421**. Their inequality proves that this complete graph is not vertex-transitive and therefore is not a circulant. The [structural proof](direction_positive_cut_unique.md#structural-distinction) derives these counts independently.

This result completes the stated positive-core intermediate construction; the full CH counterexample remains unresolved.

## Independent replay

The acceptor's initial command refuses to overwrite its saved result. Recheck its independent construction and certificates without changing that result by running the following from the research unit:

~~~sh
uv run --python 3.13.2 python - <<'PY'
import json
import signal
import sys
from hashlib import sha256
from pathlib import Path
sys.path.insert(0, "work")
import direction_positive_cut_accept as accept
saved = json.loads(Path("work/direction_positive_cut_accept.json").read_text())
assert sha256(Path(accept.__file__).read_bytes()).hexdigest() == saved["source_sha256"]
assert sha256(accept.INPUT.read_bytes()).hexdigest() == saved["compact_input_sha256"]
assert sha256(accept.GENERATOR.read_bytes()).hexdigest() == saved["generator_source_sha256"]
actual = {}
signal.alarm(60)
accept.compute(json.loads(accept.INPUT.read_text()), actual)
signal.alarm(0)
assert all(saved[key] == value for key, value in actual.items())
print("Independent stored-object replay passed.")
PY
~~~

This replays the fixed mathematical checks and compares their results. It performs no solver, optimizer or search call, and does not replace the original execution timing or provenance.
