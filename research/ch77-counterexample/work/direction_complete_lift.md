# Complete-base permutation lift

## Result

Every directed complete-base permutation lift defined below satisfies the Caccetta–Häggkvist bound. In particular, the family with seven vertices in each of eight fibers has a directed cycle of length at most eight. It cannot supply the proposed \(n=56,r=7,g\ge9\) counterexample.

This is a structural exclusion of the whole family, with arbitrary independent permutations for opposite directions. It does not depend on a numerical search or on the correctness of the unverified degree-six manuscript. It does not exclude arbitrary regular digraphs or the full CH77 problem.

The theorem concerns the full equal-fiber graph with exactly one complete perfect matching for every ordered pair of distinct fibers. Arbitrary vertex deletion or selection of a weighted support can destroy these conditions; those resulting graphs are not automatically excluded. The concrete proposal assessed here was the full uniform graph with \((n,r)=(56,7)\), without a prescribed optimal-support extraction test. No LP or support experiment is selected.

## Definition

Let \(p\ge1\) and \(q\ge2\) be integers. Partition the vertex set into \(q\) fibers \(F_1,\ldots,F_q\), each of size \(p\). For every ordered pair of distinct fibers \(F_b,F_c\), choose a bijection

\[
\sigma_{bc}:F_b\longrightarrow F_c.
\]

The arcs from \(F_b\) to \(F_c\) are exactly \(x\to\sigma_{bc}(x)\). There are no arcs within a fiber. The bijections \(\sigma_{bc}\) and \(\sigma_{cb}\) are independent; neither an inverse relation nor a common group action is assumed.

The resulting digraph is loopless and has no multiple arcs. Opposite arcs are permitted in the definition. Every vertex has indegree and outdegree

\[
r=q-1,
\qquad n=pq.
\]

Write \(g\) for its directed girth. Since every vertex has positive outdegree, \(g\) exists. Strong vertex connectivity \(\kappa(D)\) uses the convention that \(D\) is strongly \(h\)-connected when \(n\ge h+1\) and deleting any set of fewer than \(h\) vertices leaves a strongly connected digraph.

The omitted case \(q=1\) has degree zero and lies outside the counterexample objective.

## Pair lemma

**Lemma.** If \(g>p\), the subdigraph induced by any two fibers is a single directed cycle of length \(2p\).

**Proof.** Fix distinct fibers \(F_b,F_c\). Their induced subdigraph has indegree and outdegree one at every vertex, so it is a disjoint union of alternating directed cycles. Equivalently, a cycle of length \(\ell\) in the permutation \(\sigma_{cb}\circ\sigma_{bc}\) gives a directed cycle of length \(2\ell\).

These directed cycles together contain \(2p\) vertices. If there were at least two of them, one would have length at most \(p\), contradicting \(g>p\). Thus there is one cycle. ∎

Because the pair cycles have even length, the lemma also holds under the slightly weaker hypothesis \(g>2\lfloor p/2\rfloor\). For \(p=7\), girth at least seven already implies the lemma.

## Connectivity lemma

**Lemma.** If \(g>p\), then \(D\) is strongly \((q-1)\)-connected.

**Proof.** Delete an arbitrary vertex set \(S\) of size at most \(q-2\). At most \(q-2\) fibers meet \(S\), so there are two whole fibers disjoint from \(S\). By the pair lemma, their union is strongly connected.

Every surviving vertex \(x\) in any other fiber has an outgoing arc to, and an incoming arc from, either one of these intact fibers. Both arc endpoints survive. Consequently, \(x\) belongs to the same strongly connected component as the intact pair. This covers every vertex of \(D-S\).

The size requirement also holds: \(n=pq\ge q=(q-1)+1\). Hence \(\kappa(D)\ge q-1\). ∎

For \(p,q\ge2\), equality follows from the degree upper bound. More explicitly, deleting the \(q-1\) outneighbors of a vertex leaves that vertex and at least one other vertex, and the former has no outgoing arc, so the remainder is not strongly connected. Thus \(\kappa(D)=r=q-1\).

## Return-cycle lemma

**Lemma.** Let \(H\) be a loopless simple digraph of order \(n\ge r+1\) that is strongly \(r\)-connected, where \(r\ge1\). Through every specified vertex \(v\), there are \(r\) directed cycles that are pairwise disjoint outside \(v\). Consequently,

\[
n\ge1+r(g(H)-1),
\qquad
g(H)\le\left\lceil\frac nr\right\rceil.
\]

**Proof.** The following split-vertex network supplies the relevant form of directed Menger's theorem. Replace \(v\) by a source \(s\) and a sink \(t\). For each \(x\ne v\), create vertices \(x^-\) and \(x^+\), with an arc \(x^-\to x^+\) of capacity one. Replace every original arc as follows, assigning each replacement arc capacity \(r\):

* \(v\to x\) becomes \(s\to x^-\).
* \(x\to v\) becomes \(x^+\to t\).
* \(x\to y\), where \(x,y\ne v\), becomes \(x^+\to y^-\).

There are no incoming arcs at \(s\) and no outgoing arcs at \(t\).

Suppose that an \(s\)-\(t\) cut has capacity less than \(r\). None of its crossing arcs can be a replacement of an original arc, because each such arc has capacity \(r\). All crossing arcs therefore have the form \(x^-\to x^+\). Let \(S\subseteq V(H)\setminus\{v\}\) be their original vertex indices. Then \(|S|<r\), and deleting these vertex arcs leaves no \(s\)-\(t\) path. Equivalently, \(H-S\) has no directed cycle through \(v\).

However, strong \(r\)-connectivity says that \(H-S\) is strongly connected, and

\[
|V(H-S)|\ge(r+1)-(r-1)=2.
\]

A strongly connected digraph with at least two vertices contains a nontrivial directed cycle through each vertex. This contradicts the asserted absence of a cycle through \(v\).

Thus every \(s\)-\(t\) cut has capacity at least \(r\). The integral max-flow/min-cut theorem supplies at least \(r\) units of integral flow. Discard flow circulations and decompose the flow into simple \(s\)-\(t\) paths. Each path passes through a capacity-one vertex arc, so it carries at most one unit; the same capacity constraint ensures that distinct paths use disjoint original vertices outside \(v\). Choose \(r\) paths and project them back to \(H\). They become simple directed cycles whose only common vertex is \(v\).

Each cycle uses at least \(g(H)-1\) vertices other than \(v\). Counting these disjoint sets gives \(n\ge1+r(g(H)-1)\). Therefore

\[
g(H)\le1+\left\lfloor\frac{n-1}{r}\right\rfloor
=\left\lceil\frac nr\right\rceil.
\]

∎

The lemma requires no regularity hypothesis. Its network proof is included so that the family exclusion does not depend on importing the stronger high-connectivity theorem below.

## Exclusion theorem

**Theorem.** Every complete-base permutation lift in the definition satisfies

\[
g(D)\le\left\lceil\frac{pq}{q-1}\right\rceil.
\]

**Proof.** If \(p=1\), the digraph is the complete symmetric digraph on \(q\) vertices. It has girth two, equal to \(\lceil q/(q-1)\rceil\).

Now assume \(p\ge2\). If \(g\le p\), then the desired inequality follows immediately from

\[
\frac{pq}{q-1}=p+\frac{p}{q-1}>p.
\]

If \(g>p\), the connectivity lemma gives strong \(r\)-connectivity with \(r=q-1\). Apply the return-cycle lemma to obtain \(g\le\lceil n/r\rceil\), which is the stated bound. ∎

At \(p=7,q=8\), assuming \(g\ge9\) would force \(\kappa=7\), and the return-cycle lemma would give

\[
56=n\ge1+7(9-1)=57,
\]

a contradiction. No numerical trial aimed at finding a counterexample among full graphs of this exact family is warranted, at these or other parameters. A change of family would have to remove a defining condition used in the proof, such as the complete set of ordered fiber pairs or the bijective matching requirement. An induced or weighted-support extraction may do this and would require a separate argument.

## Concrete noncommuting law

The proposed action law can also be rejected directly by a directed triangle, without the general theorem. Take states

\[
(a,y)\in\mathbb Z_7\times\mathbb F_2^3,
\]

where the three-bit vectors are labeled by the integers zero through seven and addition of these labels means bitwise XOR. Let

\[
C=(0\ 1\ 2\ 3\ 4\ 5\ 6),
\qquad
t_1=\operatorname{id},
\qquad
t_e=(0\ e-1)\quad(2\le e\le7).
\]

For each nonzero label \(e\), define

\[
T_e(a,y)=\bigl(t_e C t_e(a),\,y\mathbin{\mathrm{XOR}}e\bigr),
\]

with permutation composition read from right to left. Include exactly the seven arcs \((a,y)\to T_e(a,y)\), \(1\le e\le7\).

The second coordinates distinguish the seven heads and preclude loops. Each \(T_e\) is a permutation, and different labels also give distinct predecessors, so both degrees are seven. For every ordered pair \(y\ne z\) of fibers, the unique label \(e=y\mathbin{\mathrm{XOR}}z\) gives a complete perfect matching. Thus this law belongs to the excluded family.

Each first-coordinate permutation \(t_eCt_e\) has order seven, while XOR by \(e\ne0\) has order two. Therefore every action \(T_e\) has order fourteen, with all its vertex orbits of length fourteen. The actions do not commute: for example,

\[
T_1(T_4(0,0))=(5,5),
\qquad
T_4(T_1(0,0))=(2,5).
\]

Nevertheless, the mixed word with successive labels \(1,4,5\) gives the triangle

\[
(2,0)\xrightarrow{\ 1\ }(3,1)
\xrightarrow{\ 4\ }(1,5)
\xrightarrow{\ 5\ }(2,0).
\]

These three transitions follow by direct substitution: \(C(2)=3\), \(t_4Ct_4(3)=1\), and \(t_5Ct_5(1)=2\). There is no directed two-cycle. Returning the second coordinate after two steps forces both labels to be equal, but \(T_e^2\) has no fixed point because its first-coordinate permutation is the square of a seven-cycle. Thus the exact girth is three.

For completeness, define the fractional outgoing-neighborhood cover value by

\[
\tau(D)=\min\left\{\sum_vx_v:
x_v\ge0,\
\sum_{u\in N^+(v)}x_u\ge1\ \text{for every }v
\right\}.
\]

Here the uniform vector \(x_v=1/7\) is feasible with total eight. Summing all 56 covering inequalities counts each coordinate seven times, because every indegree is seven, and yields \(7\sum_vx_v\ge56\). Therefore \(\tau(D)=8\) exactly, without solving an LP. The long individual action periods and noncommutation do not prevent short mixed returns; this concrete law has \((n,r,g,\tau)=(56,7,3,8)\).

## Scope of the girth hypothesis

The family is not automatically highly connected without the girth condition. For a concrete example, take \(p\ge2,q\ge4\), label each fiber by sheets \(0,\ldots,p-1\), and use identity permutations for every ordered pair except \(F_1\to F_2\), whose matching shifts the sheet index cyclically by one.

Within each sheet, the unchanged arcs form a complete symmetric digraph with the arc from class one to class two removed; this remains strongly connected because a third class supplies a two-step replacement. The changed matching lets every sheet reach the next sheet, so the entire lift is strongly connected.

Deleting the class-one vertex from one sheet removes that sheet's only outgoing arc to a different sheet. The remaining vertices of that sheet cannot reach another sheet. Hence this example has \(\kappa=1<q-2\). It also contains directed two-cycles, so it does not meet the girth hypothesis used above.

## Primary-source audit

Jian Shen and D. A. Gregory, *On the Girth of Digraphs with High Connectivity*, **Ars Combinatoria 60** (2001), 201–207, [publisher article](https://combinatorialpress.com/ars-articles/volume-060-ars-articles/on-the-girth-of-digraphs-with-high-connectivity/), [publisher PDF](https://combinatorialpress.com/article/ars/Volume%20060/volume-60-paper-16.pdf).

The original scanned pages were visually inspected on 2026-09-12. Theorem 1, journal page 204, states that for positive

\[
r=\min\{\delta^+(G),\delta^-(G)\},
\qquad
\kappa(G)\ge r-1,
\]

one has \(g(G)\le\lceil n/r\rceil\). Page 201 permits loops and excludes multiple arcs; loopless simple digraphs are therefore included. Page 202 uses the strong-connectivity convention given above and records \(n-1\ge\kappa(g-1)\). The remark spanning pages 204–205 describes the \(\kappa\) cycles through a specified vertex used in the Menger–Dirac argument.

The theorem's bound uses a ceiling. Search-engine text extraction of the PDF sometimes renders it as a floor, so the printed formula was checked directly. The \(\kappa=r-1\) extension is valid, but the present exclusion only needs \(\kappa=r\).

The published theorem also gives a selection constraint beyond this family: a counterexample with minimum outdegree \(r\) and minimum indegree at least \(r\) must have \(\kappa\le r-2\). The weaker \(\kappa\le r-1\) follows from the return-cycle lemma for any counterexample of minimum outdegree \(r\). These are necessary conditions, not a construction rule or a reason to start a catalogue of small separators. In particular, minimum indegree need not be at least \(r\) in the full mother-conjecture objective.

The inspected PDF has SHA-256 `2082e54c5f4213c0cc3b411009fe708c51ef1e4d5e9b25657ff0017de69c7835`. No secondary manuscript was used as a theorem certificate.

## Review

The pair and connectivity arguments were proposed by the research lead and independently checked by two reviewing agents. The split-vertex proof was separately checked for the cut construction, integral path decomposition, and the surviving-order condition. In particular, \(q=2\), \(r=1\), and \(p=1\) introduce no omitted case. This note involved source inspection and symbolic proof only; no graph generation or solver run was performed.
