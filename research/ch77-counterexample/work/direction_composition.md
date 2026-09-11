# Composition direction assessment

The mother counterexample objective in [ENTRY.md](../ENTRY.md) allows changing the vertex count, degree and representation. The useful new mechanism from this assessment is a heterogeneous substitution followed by an arbitrary permutation lift. An explicit seven-vertex asymmetric base below has fractional covering optimum \(22/9\). A five-sheet lift of girth 14, or a six-sheet lift of girth 16, would produce a complete mother-conjecture counterexample after a positive integer blowup. Neither lift has been constructed or searched here. These are sharply constrained, untested targets that pass the parameter gates proved in this note.

Several tempting compositions can already be discarded. Independent-fiber blowups preserve both the fractional optimum and girth. Uniform lifts of the current circulant and proper-split seeds cannot be fractional counterexamples, regardless of transitivity, because their exact covering denominators put them in Shen's proved range. Homogeneous substitution of the published five-vertex example approaches the triangle threshold without crossing it. The point of the proposed heterogeneous base is that it changes this denominator obstruction.

## Fractional objective and scope

For a finite loopless digraph \(G\) with no empty outgoing row, write \(A_G\) for its adjacency matrix and

\[
\tau(G)=\min\{\mathbf1^Tx:A_Gx\ge\mathbf1,\ x\ge0\}
       =\max\{\mathbf1^Ty:A_G^Ty\le\mathbf1,\ y\ge0\}.
\]

All original row demands remain present even when a primal coordinate is zero. Deleting zero-weight vertices and their row demands before optimizing is a different operation. The sufficient fractional target is

\[
\tau(G)\le g(G)-1.
\]

For a rational feasible \(x\), choose an integer \(d>0\) with \(dx\) integral, retain its positive support, and replace each supported vertex \(v\) by \(dx_v\) independent copies. Put all arcs between the corresponding fibers whenever \(G\) has the original arc. Every surviving row has outgoing weight at least \(d\), the order is \(d\mathbf1^Tx\), and the girth does not decrease. Thus the displayed target gives an actual mother-conjecture counterexample. This is the fractional formulation and blowup mechanism of St-Louis, Gendron and Hertz; here the primal and dual certificates are checked directly. Their Figure 2 supplies the five-vertex example used below. [Author PDF, December 2, 2009, Section 2, Theorem 6 and Figure 2](https://www.gerad.ca/~alainh/Caccetta.pdf).

## Tensor product

The directed tensor product has vertex set \(V(G)\times V(H)\), with

\[
(u,i)\to(v,j)\quad\Longleftrightarrow\quad u\to v\text{ in }G,\ i\to j\text{ in }H.
\]

Its adjacency matrix is \(A_G\otimes A_H\), and its fractional optimum satisfies the exact identity

\[
\tau(G\times H)=\tau(G)\tau(H).
\]

Indeed, tensor products of optimal nonnegative primal vectors are feasible, since

\[
(A_G\otimes A_H)(x_G\otimes x_H)
  =(A_Gx_G)\otimes(A_Hx_H)\ge\mathbf1.
\]

The tensor product of optimal dual vectors is also feasible and has the same objective, proving equality.

Let \(\mathcal W(G)\) be the set of lengths of positive closed directed walks. Synchronizing the two coordinates gives

\[
g(G\times H)=\min\bigl(\mathcal W(G)\cap\mathcal W(H)\bigr).
\]

This concerns closed walks, not only simple cycles. Every shortest positive closed walk is a simple cycle, so the equality is exact. Repeating shortest cycles in the two factors gives

\[
g(G\times H)\le\operatorname{lcm}(g(G),g(H))\le g(G)g(H).
\]

Consequently, if both factors satisfy \(\tau\ge g\), their tensor product also satisfies \(\tau\ge g\) and cannot meet the fractional counterexample target. This hypothesis must be checked: the critical 78-vertex circulant has \(78/7<12\), so the hypothesis does not apply to it.

For a directed cycle \(C_q\), the product has optimum \(q\tau(G)\), while its girth is the smallest length in \(\mathcal W(G)\) divisible by \(q\). This can be much smaller than \(qg(G)\). For the five-vertex \(Q\) below, \(g(Q\times C_4)=4\) and \(\tau(Q\times C_4)=32/3\), because \(Q\) already has a four-cycle. The checker also verifies \(g(C_2\times C_3)=\tau(C_2\times C_3)=6\).

Directed tensor products and their cycle-spectrum restrictions have already been used in work on CH. Khan's 2016 draft defines this product and uses products with directed cycles together with Shen's bound. The exact covering identity and the elementary spectrum proof above suffice here; no new theorem from that draft is assumed. [Khan, arXiv:1610.05292v2, Sections 2–3](https://arxiv.org/pdf/1610.05292).

## Arbitrary permutation lift

A \(q\)-sheet permutation lift \(L\) of \(Q\) replaces every vertex by \(q\) copies. Each base arc \(u\to v\) is replaced by the matching

\[
(u,i)\to(v,\sigma_{uv}(i)),
\]

where \(\sigma_{uv}\) is any permutation of the \(q\) labels. Different arc permutations need not commute. No deck-group transitivity or vertex transitivity is assumed.

There are two exact or universal controls:

\[
\tau(L)=q\tau(Q),\qquad g(Q)\le g(L)\le qg(Q).
\]

For the covering identity, copy an optimal base primal \(x_v\) onto every vertex of its fiber. Each lifted outgoing row sees one copy of each base neighbor, so it is feasible. Copy an optimal base dual \(y_u\) onto every vertex of its fiber. Each lifted column receives exactly one predecessor from each corresponding base incoming arc, so it too is feasible. Both objectives are \(q\tau(Q)\).

A lifted closed walk projects to a closed walk in \(Q\), giving the lower girth bound. Following a shortest base cycle induces a permutation of a fiber. An orbit of that permutation has length at most \(q\); traversing the base cycle along that orbit gives a lifted cycle of length at most \(qg(Q)\). In particular, a base with \(\tau(Q)\ge g(Q)\) cannot yield a fractional counterexample through any uniform permutation lift.

### Denominator gate

Let \(t=\tau(Q)\), and let \(x\) be an optimal rational primal with \(dx\) integral. Apply its constant-on-fiber lift and the positive-support blowup described above. The resulting graph has order \(qdt\), minimum outdegree at least \(d\), and girth at least \(g(L)\).

Shen proved the universal bound

\[
g(D)\le\max\{\lceil |V(D)|/r\rceil,\ 2r-2\}
\]

for minimum outdegree at least \(r\). [Shen, “On the girth of digraphs,” Discrete Mathematics 211 (2000), 167–181, publisher abstract](https://www.sciencedirect.com/science/article/pii/S0012365X99003234). Applying it to the blowup gives

\[
g(L)\le\max\{\lceil qt\rceil,\ 2d-2\}.
\]

A fractional counterexample lift would require \(g(L)\ge\lceil qt\rceil+1\). It therefore necessarily satisfies

\[
qt\le2d-3.
\]

Combining this with \(g(L)\le qg(Q)\) gives the necessary sheet interval

\[
\boxed{\quad
\left\lceil\frac1{g(Q)-t}\right\rceil
\le q\le
\left\lfloor\frac{2d-3}{t}\right\rfloor
\quad}
\]

when \(t<g(Q)\). A convenient exact denominator suffices; a smaller available denominator can strengthen the exclusion. We do not infer that a chosen denominator is minimal.

| Base | Girth | Exact \(t\) | Certificate denominator \(d\) | Lower sheet bound | Upper sheet bound |
| --- | ---: | ---: | ---: | ---: | ---: |
| \(C_{78}(1,\ldots,7)\) | 12 | \(78/7\) | 7 | 2 | 0 |
| Proper single-vertex split seed | 12 | \(67/6\) | 6 | 2 | 0 |
| Published five-vertex \(Q\) | 3 | \(8/3\) | 3 | 3 | 1 |
| Seven-vertex \(B\) below | 3 | \(22/9\) | 9 | 2 | 6 |

The first two certificates are established in the [weighted note](weighted.md) and [split completion classification](split_extension_dual.md). Their uniform lifts are excluded even when the lift loses every apparent symmetry. For example, a two-sheet lift of the degree-7 circulant has 156 vertices and degree 7; Shen already gives girth at most 23, excluding the required 24. More generally, minimum-outdegree-7 graphs with at least 78 vertices are in Shen's CH range. A lift is not made promising merely by being nontransitive.

## Substitution

Replacing every base vertex by a nonempty independent fiber, with complete inter-fiber arcs along base edges, preserves both \(\tau\) and girth. Aggregate the mass in each fiber to obtain the base primal; conversely distribute any base mass within its fiber. A base cycle lifts by choosing one vertex in each fiber, and every lifted closed walk projects to one in the base.

A heterogeneous substitution can behave differently. Replace vertex \(u\) by an internal graph \(H_u\), and put all inter-fiber arcs prescribed by the base \(Q\). For finite \(t_u=\tau(H_u)\), write \(z_u\) for the total mass placed in that fiber. The exact reduced optimization is

\[
\tau(\operatorname{Sub}(Q;(H_u)))
 =
\min\left\{\sum_u z_u:
 A_Qz+\operatorname{diag}(1/t_u)z\ge\mathbf1,\ z\ge0\right\}.
\]

To prove necessity, the external contribution to every row in fiber \(u\) is \(E_u=\sum_{u\to v}z_v\). If \(E_u<1\), its internal weights must cover every internal row to demand \(1-E_u\), requiring \(z_u\ge t_u(1-E_u)\). If \(E_u\ge1\), the reduced inequality holds automatically. For sufficiency, scale an optimal internal primal by \(z_u/t_u\). Its internal contribution is at least that scale, so every row is covered. A singleton with no internal arcs contributes a zero diagonal term and requires \(E_u\ge1\); it is handled directly rather than assigned a finite \(t_u\).

The girth is

\[
\min\left(g(Q),\min_u g(H_u)\right),
\]

omitting acyclic internal graphs from the inner minimum. A cycle using inter-fiber arcs projects, after suppressing internal segments, to a positive closed walk in \(Q\). This proves the lower bound; the internal cycles and a lifted base cycle give equality.

As a control, take the five-vertex \(Q\) below and substitute a common graph of optimum \(t>2\) into every vertex. The reduced system has optimal primal \((a,a,a,b,c)\) and dual \((a,a,a,c,b)\), where

\[
c=\frac{t(2t^2+1)}{3t^3+t+1},\qquad
b=1-\frac ct,\qquad
a=\frac{1-b/t}{3}.
\]

Direct substitution makes every primal and dual constraint tight and gives

\[
f(t)=2+
\frac{(t-2)(2t^2-t+1)}{3t^3+t+1}.
\]

For \(t>2\), the multiplier of \(t-2\) lies strictly between zero and one: the denominator minus its numerator is \(t(3t^2-2t+2)>0\). Repeated homogeneous substitution starting at \(8/3\) therefore decreases to 2 but remains strictly above 2 at every finite stage. Its girth remains 3. This is a precise near-miss, not a counterexample mechanism by itself.

## A seven-vertex asymmetric base

The published graph \(Q\) has the following adjacency, with the paper's labels \(a,b,c,d,e\) renamed \(0,1,2,3,4\):

~~~text
0: 1,4
1: 2,4
2: 0,4
3: 0,1,2
4: 3
~~~

Its girth is 3 and its minimum outdegree is **1**, because row 4 has only neighbor 3. Exact primal and dual certificates are

\[
x_Q=\frac13(1,1,1,3,2),\qquad
y_Q=\frac13(1,1,1,2,3),\qquad
\tau(Q)=\frac83.
\]

Both satisfy equality in every constraint. This adjacency and the primal values are displayed in the cited paper's Figure 2; the dual is checked here.

Replace vertex 4 by a directed triangle, retaining complete incoming and outgoing arcs to the other fibers. The resulting graph \(B\) is

~~~text
0: 1,4,5,6
1: 2,4,5,6
2: 0,4,5,6
3: 0,1,2
4: 3,5
5: 3,6
6: 3,4
~~~

It has seven vertices, 21 arcs and girth 3. Its differing outdegrees show that it is not vertex-transitive. Exact certificates are

\[
x_B=\frac19(3,3,3,7,2,2,2),\qquad
y_B=\frac19(2,2,2,7,3,3,3).
\]

Every outgoing primal sum and every incoming dual sum is exactly 1. Thus

\[
\boxed{\tau(B)=22/9.}
\]

In particular the positive integer weights

\[
w=(3,3,3,7,2,2,2)
\]

sum to 22, and every outgoing neighbor-weight sum is exactly 9. On a \(q\)-sheet lift, use the same weight \(w_v\) at each of the \(q\) copies of vertex \(v\). Expanding these weights produces a simple loopless graph with exactly \(22q\) vertices and exact outdegree 9. Its girth is exactly that of the lift, because all weights are positive and independent-fiber blowup preserves girth.

### Exclusion of two through four sheets

For each \(j\in\{4,5,6\}\), the subgraph of \(B\) induced by \(0,1,2,3,j\) is \(Q\). Restricting a permutation lift to these five fibers is a permutation lift of \(Q\). We now prove

\[
g(L_2(Q))\le4,\qquad
g(L_3(Q))\le7,\qquad
g(L_4(Q))\le9.
\]

Relabel the sheets independently in each fiber so that the permutations on the four arcs \(0\to4,1\to4,2\to4,4\to3\) become identity. These arcs form a spanning tree in the underlying undirected graph, so the relabelings can be chosen successively along the tree; no commutativity is needed.

Let \(a_i\) be the remaining permutation on \(i\to i+1\pmod3\), and let \(b_i\) be the permutation on \(3\to i\), for \(i=0,1,2\). Composition is written right-to-left. The rooted base three-cycle

\[
i\to4\to3\to i
\]

has monodromy \(b_i\), while the rooted base four-cycle

\[
i\to i+1\to4\to3\to i
\]

has monodromy \(c_i=b_i a_i\). Traversing the three-cycle and then the four-cycle gives a length-7 closed walk with monodromy \(c_i b_i\). A fixed point of a monodromy gives a lifted closed walk of that length, hence a simple cycle of no greater length.

* For \(q=2\), suppose the lift had girth at least 5. Both \(b_i\) and \(c_i\) must be the unique fixed-point-free permutation in \(S_2\), so \(c_i=b_i\), forcing \(a_i\) to be identity.
* For \(q=3\), suppose the lift had girth at least 8. Both \(b_i\) and \(c_i\) must be 3-cycles. Among two 3-cycles \(b,c\), the product \(cb\) is fixed-point-free exactly when \(c=b\). Absence of length-7 lifted closed walks therefore forces \(c_i=b_i\), hence \(a_i\) identity.
* For \(q=4\), suppose the lift had girth at least 10. A 1-, 2- or 3-orbit of \(b_i\) would give a closed walk of length 3, 6 or 9, so \(b_i\) is a 4-cycle. A 1- or 2-orbit of \(c_i\) would give length 4 or 8; a permutation on four points with neither such orbit must be a 4-cycle. For two 4-cycles \(b,c\), the product \(cb\) is fixed-point-free exactly when \(c=b\). Again, the length-7 condition forces \(a_i\) identity.

In every case, all three \(a_i\) are identity, so the core triangle \(0\to1\to2\to0\) lifts to a three-cycle, a contradiction. The \(S_3\) and \(S_4\) product facts are finite statements about respectively 4 and 36 ordered pairs of full cycles; the checker exhausts those sets independently of any graph search. For \(S_3\), the two distinct cycles are inverses. For \(S_4\), equality gives a double transposition; inverse cycles give identity; each remaining ordered pair gives a 3-cycle with a fixed point.

### Surviving parameters and exact target

The denominator gate leaves only \(q=2,\ldots,6\) for \(B\). Its inherited core bounds exclude \(q=2,3,4\): their required girths are respectively 6, 9 and 11, larger than 4, 7 and 9.

For the remaining sheets, the denominator-3 primal on \(Q\) and Shen give

\[
g(L_q(Q))\le\max\{\lceil8q/3\rceil,4\}.
\]

Thus the candidate \(B\) lift must meet its inherited upper bound exactly:

| Sheets | Lift optimum | Required and maximum possible girth | Expanded order | Exact outdegree | CH bound |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | \(110/9\) | 14 | 110 | 9 | 13 |
| 6 | \(44/3\) | 16 | 132 | 9 | 15 |

Either complete lift would therefore give a mother-conjecture counterexample. These targets are **not** CH77 instances, which is permitted by the full task. They pass only the obstructions established here; we have not shown that a suitable lift exists or that every other theorem permits these parameters.

The first proposed bounded screen is the necessary five-vertex core: can a five-sheet permutation lift of \(Q\) have girth 14? After the spanning-tree normalization there are only six independent arc permutations, each in \(S_5\). An exclusion would discard the \(q=5\) target before testing \(B\). A successful core would not itself be a fractional counterexample, since \(40/3>14-1\); it would only pass a necessary prerequisite. The corresponding full \(B\) problem has 15 independent arc permutations after fixing a spanning tree.

Every base closed walk shorter than the target must have fixed-point-free monodromy. Restricting constraints to simple base cycles is insufficient: a simple lifted cycle can project to a base walk with repeated vertices. Arbitrary, potentially noncommuting permutations are the intended variables. The covering identities do not require these lifts to be transitive, and transitivity-based exclusions cannot be applied without separately establishing their hypotheses.

## Verification and source scope

The [standard-library checker](direction_composition.py) and [stored result](direction_composition_result.json) preserve both exact base adjacencies and rational primal/dual certificates. They check BFS girths, the three induced copies of \(Q\), all weighted outgoing sums, two tensor controls, one explicit noncommuting lift control, all relevant \(S_3/S_4\) permutation products, three homogeneous-substitution recurrence steps, and the sheet/target arithmetic. No LP solver, SAT solver, lift enumeration or graph search was run. The recorded runtime is about 0.001 seconds.

From the research unit, using the README's writable cache settings:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run work/direction_composition.py --output /private/tmp/ch77-direction-composition-replay.json
~~~

The stored result binds the generator's SHA-256. Regenerated mathematical fields must agree; elapsed time may differ. The checker controls finite arithmetic claims and certificates. The general tensor, lift, substitution and denominator arguments are mathematical proofs in this note and require independent reading.

Primary material read for this assessment: the St-Louis–Gendron–Hertz author PDF, including the fractional definitions, Theorems 5–6 and Figure 2; Shen's publisher abstract with the displayed universal bound; and Khan's version-2 preprint through the tensor-product argument in Section 3. No claim here relies on a secondary account of those results. The proposed seven-vertex substitution and the low-sheet exclusions are derived here; no novelty claim is made.
