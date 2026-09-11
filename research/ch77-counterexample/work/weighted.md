# Weighted blow-up route

Exact weighted evaluation excludes the two deleted-circulant baselines and the current heuristic graph as fixed templates. The ejection search preserved its best degree deficit but produced a worse fractional objective than the deleted baseline. No counterexample was found in this batch.

## Exact construction

Let \(Q\) be a finite simple loopless digraph of girth at least \(12\), and assign every vertex a positive integer \(w_v\). Replace \(v\) by an independent set of \(w_v\) vertices; replace each base arc by all arcs between the corresponding sets. The blow-up has

\[
N=\sum_v w_v,\qquad d^+(\text{a copy of }v)=\sum_{u\in N_Q^+(v)}w_u.
\]

A directed cycle in the blow-up projects to a closed directed walk in \(Q\), which contains a directed cycle no longer than itself. Conversely, a shortest cycle of \(Q\) lifts by selecting one copy of each vertex. Thus girth is preserved, as are simplicity, absence of loops, and absence of digons.

Consequently the constraints

\[
w_v\in\mathbb Z_{\ge1},\qquad \sum_v w_v\le77,\qquad Aw\ge7\boldsymbol1
\]

give an exact sufficient construction for CH77. Expand the graph, retain seven outgoing arcs per vertex, and append vertices with seven outgoing neighbors in the original graph until the order is \(77\). No original vertex points to an appended vertex, so padding adds no cycle. The final graph still requires the independent [complete verifier](verify.py).

Every weight may be capped at \(7\): a row containing a capped coordinate still has sum at least \(7\), and every other row is unchanged. Thus the fixed-base integer search can use \(w_v\in\{1,\ldots,7\}\). Equalities \(Aw=7\boldsymbol1\) are unnecessary because thinning happens after expansion.

## Fractional objective and support

For adjacency matrix \(A\), define

\[
\tau(Q)=\min\{\boldsymbol1^\mathsf T x:Ax\ge\boldsymbol1,\ x\ge0\}.
\]

The equivalent-conjecture statement is \(g(Q)-1<\tau(Q)\), rather than \(g(Q)\le\tau(Q)\). The author paper proves the equivalence in Theorems 5–6; its five-vertex illustration has \(g=3,\tau=8/3\), which violates the latter stronger inequality but satisfies the correct one. Source: [St-Louis, Gendron and Hertz, *Total Domination and the Caccetta–Häggkvist Conjecture*](https://www.gerad.ca/~alainh/Caccetta.pdf), 2009 author version, PDF pages 5–7.

For this route the fractional target is \(\tau(Q)\le11\). Given a rational feasible vector reaching it, restrict to the nonempty support \(S=\{v:x_v>0\}\) and choose a common denominator \(q\). The positive integers \(w_v=qx_v\) on \(Q[S]\) have total \(N\le11q\) and weighted outdegree at least \(q\). Support restriction cannot decrease girth. The blow-up is therefore a mother-conjecture counterexample at \(r=q\). Its denominator may prevent a CH77 realization at \(r=7\), but not the mother-counterexample implication.

The ordinary LP retains **every original row constraint**, even at zero-weight vertices. Hence \(\tau(Q)>11\) excludes all weights satisfying these original constraints, in particular every positive blow-up of this fixed \(Q\). It does not exclude a new problem obtained by deleting vertices and discarding their row constraints before reoptimizing. Searching induced supported bases is a separate operation.

Another invalid relaxation is to relax a shortest-cycle model to \(x\ge0\), \(Ax\ge x\), and \(\sum x\ge1\). Every directed cycle supports a feasible vector of total \(1\); thus its optimum is always \(1\) when a cycle exists. That objective has lost the short-cycle threshold.

## Exact certificate

If \(y\ge0\) and \(A^\mathsf T y\le\boldsymbol1\), multiplying and summing the weighted row inequalities proves

\[
\sum_v w_v\ge7\sum_v y_v.
\]

Positivity supplies a stronger model: put \(w=\boldsymbol1+z\), with \(z\ge0\). Its constraints are \(Az\ge7\boldsymbol1-A\boldsymbol1\), and the same dual condition proves

\[
\sum_v w_v\ge
|V(Q)|+\sum_v(7-d_Q^+(v))y_v.
\]

Zero and negative right-hand sides are valid here. A feasible primal vector attaining a feasible dual value proves the exact LP optimum. An LP-feasible vector alone does not prove integer feasibility.

## Evaluated graph

The [result file](weighted_result.json) embeds each evaluated adjacency list, its SHA-256, and exact primal and dual vectors.

| Fixed base | Girth | \(\tau(Q)\) | Minimum positive integer total at demand \(7\) |
| --- | ---: | ---: | ---: |
| Deleted \(78\)-vertex circulant | 12 | \(67/6\) | 79 |
| Its maximal safe extension | 12 | \(67/6\) | 79 |
| Heuristic ejection graph snapshot | 12 | \(12\) | 84 |

The positive-weight LP optima are \(79,79,84\); the stored optimal primals are integral, so these are also the exact integer minima. All ordinary fractional optima exceed \(11\). These certificates exclude the three fixed templates. At base order \(77\), positive integer weights with total at most \(77\) already force every weight to be \(1\); the ordinary fractional objective remains useful for the broader mother-conjecture search.

The five-vertex illustration was checked from its adjacency matrix. Weights \((1,1,1,3,2)\) produce order \(8\), minimum outdegree \(3\), and girth \(3\), satisfying CH. At demand \(7\), the exact positive integer minimum is \(19\): the lower bound \(7(8/3)\) rounds up to the stored feasible witness. The exhaustive five-variable check uses only weights \(1,\ldots,7\), justified by the capping argument above.

## Excluded family

**Vertex-transitive base with nonuniform weights.** Such a base of order \(m\) and degree \(d\) also has indegree \(d\). Summing all demands gives \(d\sum w_v\ge7m\). Hamidoune's bound in [the structural note](structure.md) gives \(m\ge11d+1\) at girth at least \(12\), so \(\sum w_v>77\). Thus even weights that destroy all symmetry cannot rescue a vertex-transitive base.

**Compressed circulant.** Let \(Q_d=C_{11d+1}(1,\ldots,d)\). Its girth is \(12\), and uniform primal and dual weights \(1/d\) certify \(\tau(Q_d)=(11d+1)/d\). For \(d\le7\), its exact positive integer demand-\(7\) minimum is

\[
N_d=\left\lceil\frac{7(11d+1)}d\right\rceil
=77+\left\lceil\frac7d\right\rceil.
\]

The lower bound follows by summing rows. For attainment, put \(m=11d+1\) and

\[
w_i=\left\lfloor\frac{(i+1)N_d}{m}\right\rfloor-
\left\lfloor\frac{iN_d}{m}\right\rfloor,\qquad 0\le i<m.
\]

Extend periodically. Every \(d\) consecutive weights sum to at least \(\lfloor dN_d/m\rfloor\ge7\); all weights are positive because \(N_d\ge m\). The script checks these constructions and their expanded girths.

| Degree \(d\) | Base order | Minimum expanded order |
| ---: | ---: | ---: |
| 1 | 12 | 84 |
| 2 | 23 | 81 |
| 3 | 34 | 80 |
| 4 | 45 | 79 |
| 5 | 56 | 79 |
| 6 | 67 | 79 |
| 7 | 78 | 78 |

**Maximum base outdegree two.** The covering LP has only constraints \(x_u\ge1\) or \(x_u+x_v\ge1\), so it has a half-integral optimum. To see this, cap values at \(1\) and inspect tight pair constraints on strictly fractional coordinates. A bipartite component permits a small alternating perturbation, contradicting extremality; a nonbipartite component forces value \(1/2\).

Scale an optimum by \(2\) and retain its positive support. The blow-up has minimum outdegree at least \(2\), order \(2\tau(Q)\), and girth at least \(g(Q)\). The proved degree-two case, also implied by Shen's bound in [the structural note](structure.md), gives \(2\tau(Q)\ge2g(Q)-1\). At girth \(12\), every integer demand-\(7\) blow-up therefore needs at least \(\lceil7(23/2)\rceil=81\) vertices. The degree-two circulant above attains this bound.

**Small base.** The [complete small-base proof](weighted_small_base.md) establishes that a strongly connected digraph of girth \(g\ge7\), with at most two vertices outside a shortest cycle, has \(g\) pairwise-disjoint outgoing neighborhoods. Summing their weighted demands gives total weight at least \(7g\).

Restrict a proposed weighted base to a sink strongly connected component; its weighted demands survive and its total weight cannot increase. If that component has order at most \(14\) and girth at least \(12\), it has at most two vertices outside a shortest cycle. The lemma forces weight at least \(84\), exceeding \(77\). Hence every viable sink component has at least **15 base vertices**. This excludes small weighted representations and does not exclude general CH77 graphs. The accompanying [stdlib checker](weighted_small_base.py) verifies the finite symbolic certificates in the proof.

## Next experiment

The next proposed experiment is a weighted SAT search over base orders \(m=15\) upward, without imposed vertex transitivity. Use adjacency variables for a simple loopless base, weights \(w_v\in\{1,\ldots,7\}\), total weight at most \(77\), weighted outdegree at least \(7\), and exclusion of directed cycles of lengths \(2\) through \(11\). At the initial order there are only \(15\cdot14=210\) off-diagonal adjacency positions, compared with \(77\cdot76=5852\) in direct CH77. This experiment has not been implemented or run in this batch.

Use exact \(\tau(Q)\) as an additional objective when evaluating bases, keeping rational dual certificates when rejecting a fixed template. A promising base must have maximum outdegree at least three and escape the family exclusions. The heuristic graph has \(\tau=12\), versus \(67/6\) for the deleted baseline, so preserving the best degree deficit does not preserve the fractional objective.

For a fixed promising base, solve \(1\le w_v\le7\), \(Aw\ge7\boldsymbol1\), \(\sum w_v\le77\) integrally. An exact rational solution at or below \(11\) should instead trigger denominator clearing, expansion, and independent verification at its resulting mother-conjecture parameters. No such candidate was found in this batch.

## Reproduction and source scope

Run from the research-unit directory, using the writable cache exports in [the README](../README.md). Verify the stored LP certificates without Sage or third-party Python packages:

~~~sh
uv run work/weighted_verify.py work/weighted_result.json
~~~

Recompute the bounded examples with the installed exact PPL backend:

~~~sh
DOT_SAGE=/private/tmp/ch77-weighted-sage uv run /usr/local/bin/sage -python work/weighted_probe.py --output work/weighted_result.json
~~~

The tested runtime is SageMath 10.9. Temporary Sage, bytecode, and uv cache locations avoid sandbox writes to user-level caches. No dependency was installed. The [stdlib verifier](weighted_verify.py) checks primal and dual inequalities, objective equality, graph hashes, and directed girth using exact rational arithmetic. The result also records the generating-script hash and heuristic-source snapshot hash.

The primary PDF is dated 2009-12-02 and was accessed on 2026-09-11. Definitions, Theorems 5–6 and their full proofs, the figure's adjacency matrix, and Section 3 were read. A search located the 2012 publication in *Discrete Optimization* 9(4), 236–240, DOI 10.1016/j.disopt.2012.07.004. Opening that author's published PDF encountered access denial; the mathematical source used here is the readable 2009 version. No current-status claim is inferred from the search, and no prose quotation is copied.
