# Induced support in a Cayley ambient graph

Arbitrary induced support in a finite abelian Cayley digraph is already a universal representation for finite digraphs with a prescribed lower bound on directed girth. The theorem below identifies why the unweighted Cayley theorem does not automatically transfer to a support obtained by discarding vertices and their row constraints. It supplies a scope correction, not a counterexample or a new construction mechanism. The root agent derived the abelian construction and the weighted-transfer agent independently validated it; no mathematical novelty claim is made.

## Embedding theorem

Fix an integer \(h\ge3\). Let \(D\) be a finite simple loopless digraph on \(k\) vertices, with at least one arc and no directed cycle of length less than \(h\). There is a finite abelian Cayley digraph \(C\), of order \(h^{k-1}\) and directed girth exactly \(h\), containing \(D\) as an induced subgraph. The hypothesis permits an acyclic \(D\); its induced copy then remains acyclic even though the ambient graph has finite girth.

Label the vertices of \(D\) by \(0,\ldots,k-1\), and let \(e_i\) be the standard basis vectors of \((\mathbb Z_h)^k\). Define

\[
H=\left\{z\in(\mathbb Z_h)^k:\sum_i z_i=0\right\},\qquad
p_i=e_i-e_0,\qquad
B=\{e_j-e_i:i\to j\text{ in }D\}.
\tag{1}
\]

Take \(C=\operatorname{Cay}(H,B)\), with an arc \(z\to z+b\) for every \(b\in B\). The coordinate sum map onto \(\mathbb Z_h\) has a kernel of size \(h^{k-1}\), even when \(h\) is composite. Every generator belongs to this kernel and is nonzero. Distinct generators produce distinct outgoing neighbors, so \(C\) is simple and loopless.

For distinct indices \(i,j\), the vector \(e_j-e_i\) has its unique \(+1\) coordinate at \(j\) and its unique \(-1\) coordinate at \(i\). These two nonzero residues are distinct because \(h\ge3\). Thus these vectors distinguish every ordered pair of distinct indices. The \(p_i\) are distinct, and

\[
p_i\to p_j\text{ in }C
\quad\Longleftrightarrow\quad
e_j-e_i\in B
\quad\Longleftrightarrow\quad
i\to j\text{ in }D.
\tag{2}
\]

Consequently \(C[\{p_0,\ldots,p_{k-1}\}]\) is exactly \(D\), including all absent arcs.

Suppose a directed closed walk in \(C\) has length \(\ell<h\). Its generators correspond to a nonempty multiset of \(\ell\) directed arcs of \(D\). Their sum vanishes modulo \(h\). Regard the same vectors as integer vectors: each coordinate of the sum lies in \([-\ell,\ell]\), so divisibility by \(h\) forces that coordinate to be zero. The selected directed multigraph therefore has equal indegree and outdegree at every vertex. Every nonempty finite directed multigraph with this balance contains a directed cycle: start with any edge and continue from each reached vertex, where positive indegree ensures positive outdegree; a repeated vertex supplies a cycle. That cycle uses at most the selected \(\ell\) edges. It would be a cycle of \(D\) shorter than \(h\), a contradiction.

Hence \(g(C)\ge h\). Each generator \(e_j-e_i\) has additive order exactly \(h\). Following this same generator \(h\) times visits \(h\) distinct vertices before returning, giving an \(h\)-cycle. Therefore \(g(C)=h\). The assumption that \(D\) has at least one arc is needed for this last attainment statement. Ambient connectivity is not required.

## Covering consequence

For a finite digraph \(Q\) with no empty outgoing row, define its ordinary cover by

\[
\tau(Q)=\min\{\mathbf1^{\mathsf T}x:A_Qx\ge\mathbf1,\ x\ge0\}.
\tag{3}
\]

Every original row remains a constraint in (3), including the row of a zero-weight vertex. Passing to \(Q[S]\) and discarding the rows outside \(S\) defines a separate covering problem.

Taking \(h=g(D)\) in the theorem shows that every finite digraph relevant to a CH counterexample is an induced subgraph of an abelian Cayley graph having the same girth. Thus an assertion that every nonempty induced support \(S\) with no empty outgoing row, in every finite abelian Cayley graph, satisfies

\[
\tau(C[S])>g(C[S])-1
\tag{4}
\]

is equivalent to the full ordinary-cover formulation of CH. One implication is immediate because an induced graph is a graph. For the other, embed an arbitrary graph \(D\) of finite girth at least three and no empty outgoing row using (1). Girth two never permits a CH counterexample, so it causes no gap in this equivalence.

For completeness, a rational cover \(x\) of total at most \(g(D)-1\) gives a CH counterexample after restriction to its positive support and multiplication by a common denominator \(q\). Replace each retained vertex by an independent fiber of size \(qx_i\) and each retained arc by all arcs between the two fibers. The expanded graph has order \(q\sum_i x_i\), minimum outdegree at least \(q\), and girth at least \(g(D)\). A rational optimum exists for (3), since capping its coordinates at one preserves feasibility and gives a nonempty compact rational polytope. Conversely, a CH counterexample with minimum outdegree \(r\) has the feasible cover \(x_i=1/r\) of total at most its girth minus one.

Formula (1) uses the complete adjacency relation of \(D\) to define the generators. It has therefore encoded the unknown graph rather than supplied it. The ambient order also grows exponentially in the number of vertices being encoded. Ambient abelianness, nonabelianness, or vertex transitivity alone gives no construction advantage after arbitrary induced restriction. A useful further proposal would have to specify a restrictive support and generator rule that independently explains both the weighted row demands and the delayed directed return.

## What the transitive theorem does transfer

A finite vertex-transitive digraph with order \(n\), positive outdegree \(d\), and girth \(g\) has indegree \(d\) as well. Summing the constraints in (3) gives \(d\sum_i x_i\ge n\), while the uniform vector \(x_i=1/d\) attains equality. Thus

\[
\tau(C)=\frac nd.
\tag{5}
\]

Hamidoune's Corollary 6 states \(n\ge1+d(g-1)\) for a finite loopless vertex-transitive digraph. Therefore \(n/d>g-1\). This is the primary theorem used here; its statement and displayed derivation from the preceding growth corollary were read on PDF page 5. The earlier connectivity results underlying that growth theorem have not been independently reproved in this record. [Hamidoune, *On the size of spheres of relations with a transitive group of automorphisms*, arXiv:math/0603504v1, Corollary 6](https://arxiv.org/pdf/math/0603504v1).

For a complete blow-up with every original fiber positive, the girth remains exactly the ambient girth: every cycle projects to a closed walk, and every ambient shortest cycle lifts. Summing the weighted rows therefore excludes a counterexample from the complete blow-up itself. This statement does not exclude arbitrary arc deletion afterward. Thinning can increase girth, so an argument using preservation of the ambient shortest cycle no longer applies to the thinned graph. No exclusion of arbitrary arc deletion is claimed.

A valid support restriction is available when the induced support itself is vertex-transitive: apply (5) and Hamidoune directly to that induced graph. In a right Cayley graph of a possibly nonabelian group, a left coset \(aK\) of a subgroup induces a copy of \(\operatorname{Cay}(K,B\cap K)\). This restriction is excluded whenever its outgoing degree is positive. An arbitrary union or subset of cosets does not inherit this conclusion merely from its ambient group.

There is also a stronger equation for an optimal ordinary cover on the complete ambient graph. If \(x\ge0\), \(A_Cx\ge\mathbf1\), and \(\sum_i x_i=n/d\), then

\[
\sum_v (A_Cx)_v=d\sum_i x_i=n,
\]

so every one of the \(n\) lower bounds must be an equality:

\[
A_Cx=\mathbf1.
\tag{6}
\]

For \(C=\operatorname{Cay}(G,B)\), this is the constant convolution equation

\[
\sum_{b\in B}x(ab)=1\qquad\text{for every }a\in G.
\tag{7}
\]

It remains required at vertices outside the positive support. Cover feasibility on an arbitrarily selected induced support requires these inequalities only on the support, so it is a substantially different condition. Even when (7) holds, the induced positive support can have greater girth than the ambient graph. Equations (5)--(7) by themselves do not compare the cover total to that larger girth minus one.

## Character condition for an inherited optimum

There is a concrete distinction between arbitrary support and the positive support of an optimal ambient cover. Suppose the finite group \(G\) is abelian, written additively. Its complex characters form a basis of the functions on \(G\), and each character is an adjacency eigenvector:

\[
A_C\chi(a)=\sum_{b\in B}\chi(a+b)
=\chi(a)\lambda_\chi,\qquad
\lambda_\chi=\sum_{b\in B}\chi(b).
\tag{8}
\]

The trivial character has eigenvalue \(d>0\). If every nontrivial character also has \(\lambda_\chi\ne0\), the adjacency matrix is nonsingular. Equation (6) then forces the uniform vector \(x=\mathbf1/d\) to be the unique optimal cover. In particular, no proper positive support can be inherited from an optimum in this case.

Conversely, if a nontrivial character has \(\lambda_\chi=0\), a nonzero real or imaginary part gives a nonzero real vector \(f\) with \(A_Cf=0\). Summing its coordinates through the regular adjacency matrix gives \(\sum_a f(a)=0\), so \(f\) has both signs. Starting from \(\mathbf1/d\), increase \(t>0\) in \(\mathbf1/d+tf\) until a first coordinate reaches zero. The resulting vector is nonnegative, still satisfies (6), and still has total \(n/d\). Thus a vanishing nontrivial character sum is both necessary and sufficient for the existence of a nonuniform optimum, and also for an optimum with proper positive support. It does not imply that this support has greater girth or reaches its own counterexample threshold. This elementary character calculation is a discriminating condition for an inherited optimal support, not a condition on arbitrary induced support and not a novelty claim.

## Fixed control

Exactly three controls are frozen for the accompanying program. They check the theorem and its scope; they are not a candidate family search, an optimization, or a benchmark improvement.

| Control | Ambient order | Ambient degree | Ambient girth | Ambient exact cover | Retained order | Retained girth | Supplied retained mass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Embed the directed \(C_4\) using \(h=4\) | 64 | 4 | 4 | 16 | 4 | 4 | 4 |
| Embed the directed \(C_5\) using \(h=4\) | 256 | 5 | 4 | \(256/5\) | 5 | 5 | 5 |
| \(\operatorname{Cay}(\mathbb Z_{12},\{1,4\})\) with the fixed optimal support below | 12 | 2 | 3 | 6 | 6 | 6 | 6 |

For the first two controls, the retained graph is the specified directed cycle, with weight one on every retained vertex. The full ambient cover and matching dual are uniform \(1/d\). The retained vectors are not asserted to satisfy all ambient row demands. The second control demonstrates why the theorem guarantees the ambient girth \(h\), while the induced girth can be larger.

For the third control, put weight one on

\[
S=\{0,1,2,6,7,8\}
\]

and zero elsewhere. In the repeating pattern \((1,1,1,0,0,0)\), the coordinates \(i+1\) and \(i+4\) always have opposite weights, so \(x_{i+1}+x_{i+4}=1\) in every ambient row. The total is six, matching (5), and the uniform dual coordinate \(1/2\) certifies optimality. The ambient graph has a three-cycle from step four and has no loop or digon. The support induces exactly the six-cycle

\[
0\to1\to2\to6\to7\to8\to0.
\]

Its inherited cover has mass six and its own girth is six. This is an optimal ambient cover satisfying the complete constant convolution equation whose support has strictly larger girth. It reaches neither the ambient threshold two nor the actual support threshold five.

For the same fixed control, let \(\zeta=\exp(2\pi i/12)\). The frequency-\(j\) character has eigenvalue

\[
\zeta^j+\zeta^{4j}=\zeta^j(1+\zeta^{3j}),
\]

which vanishes exactly when \(3j\equiv6\pmod{12}\), namely at frequencies \(2,6,10\). This gives nullity three without numerical complex arithmetic. Equivalently, all optimal covers obey \(x_j+x_{j+3}=1\); the three residue classes modulo three independently alternate between \(a\) and \(1-a\). The optimal cover set is therefore parametrized by \((a_0,a_1,a_2)\in[0,1]^3\). The supplied support uses \((1,1,1)\). The control program checks only these exact identities for the already specified graph.

## Record and replay

[The control program](direction_cayley_support.py) reconstructs only the three frozen controls. It records their complete adjacency lists, canonical adjacency hashes, graph orders, exact covers and duals, all supplied support weights, and all ambient and retained row masses. The existing [independent verifier](verify.py) checks each complete graph and each retained graph using both breadth-first search and Boolean matrix powers. The program requires agreement with the exact girths above and rejects any reported counterexample. No LP, solver, support search, graph catalogue, or parameter change is used.

[The result](direction_cayley_support.json) binds this note, the program, the existing verifier, and the earlier [structural source record](structure.md) by SHA-256. Its generation mode reserves a new output file before constructing or checking any graph. The entire fixed computation has a five-second target; a runtime excess or failed assertion is recorded as failure rather than a passing control. Replay is read-only and compares all recorded mathematical data and source hashes, allowing only elapsed runtime to differ:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_cayley_support.py --check
```

To write a separate replay, replace `--check` with `--output <new-path>`. The new output path must not already exist. These checks corroborate the displayed finite controls; the arbitrary-order embedding theorem rests on its proof above. The primary source was accessed on 2026-09-12 at the explicit version URL. This note draws no inference about the current status of unrestricted CH from source searches and claims no new first construction.
