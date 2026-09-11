# Structural reduction and deleted-circulant obstruction

This note records rigorous reductions and a complete obstruction for one neighborhood of the standard \(78\)-vertex construction. It does not exclude general CH77 graphs and does not produce a counterexample. The target and quantifier remain those in [the statement](../input/statement.md).

## General reduction

**Exact outdegree.** A finite simple loopless digraph with minimum outdegree at least \(r\) can be reduced to exact outdegree \(r\) by independently retaining \(r\) outgoing arcs at each vertex. Arc deletion creates no directed cycle. Thus exact outdegree is a safe existence restriction for the mother conjecture at fixed \(n,r\).

**Sink component.** In a finite digraph, contract each strongly connected component. The resulting acyclic digraph has a sink component \(S\). Every outgoing arc from a vertex in \(S\) stays in \(S\), so the induced digraph retains the original minimum outdegree and contains no new cycle. If a CH77 counterexample has such a component of order \(m\le77\), that component is a counterexample to the mother conjecture because its girth exceeds \(11\ge\lceil m/7\rceil\). This justifies searching strongly connected graphs over a range of orders at most \(77\). It does **not**, by itself, justify imposing strong connectivity in a search restricted to exactly \(77\) vertices.

Conversely, any exact-outdegree-\(7\), girth-at-least-\(12\) graph of order \(m\le77\) can be extended to order \(77\): append vertices with seven distinct outgoing neighbors among the original vertices, and give original vertices no arcs to the appended vertices. Each appended vertex has indegree zero and belongs to no cycle. Therefore searching all smaller orders is still directly relevant to the CH77 branch.

**Girth exactly \(12\), using Shen's published bound.** Shen's theorem states

\[
g(D)\le\max\{\lceil n/r\rceil,2r-2\}.
\]

For \(n=77,r=7\), this gives \(g(D)\le12\). Hence a CH77 counterexample has girth exactly \(12\), and one may label a shortest directed \(12\)-cycle by \(0,1,\ldots,11\) without loss of generality. The same bound proves the conjectured bound for \(n\ge2r^2-3r+1=78\) at \(r=7\). These applications rely on the published theorem; this work checked the author's theorem statement in the [primary journal abstract](https://www.sciencedirect.com/science/article/pii/S0012365X99003234), not its full proof.

**Transitive family.** Hamidoune's Corollary 6 states that a loopless vertex-transitive digraph of outdegree \(r\) and girth \(g\) has at least \(1+r(g-1)\) vertices. Thus a vertex-transitive CH77 candidate with girth \(12\) would require at least \(78\) vertices. This excludes all Cayley digraphs and circulants from the target, including cyclic step-set searches with seven generators. Source: [Hamidoune, arXiv:math/0603504v1](https://arxiv.org/pdf/math/0603504v1), Corollary 6 and its application on PDF page 5. The displayed proof and its relation to the preceding ball-growth statement were inspected; the cited underlying connectivity results were not independently reproved here. This is a family exclusion, and neither regular indegree nor vertex transitivity may be imposed on unrestricted CH77 graphs.

## Baseline

Let \(C\) have vertex set \(\mathbb Z_{78}\) and arcs \(u\to u+s\) for \(s=1,\ldots,7\), modulo \(78\). A directed closed walk with at most \(11\) edges has a positive sum of forward increments at most \(77\), which cannot be divisible by \(78\). A \(12\)-cycle exists: use eleven increments of \(7\), followed by one increment of \(1\). Therefore \(C\) has exact outdegree \(7\) and girth \(12\); it satisfies the mother conjecture at \(n=78\).

Delete vertex \(0\) and call the induced graph \(G\). Retain labels \(1,\ldots,77\) in this note. Vertices \(71,\ldots,77\) have outdegree \(6\); all other vertices have outdegree \(7\). Thus \(G\) has \(532\) arcs and is seven arcs short of the CH77 row condition. Its girth remains \(12\), as confirmed independently by BFS and Boolean relation powers below.

## Exact distance

For distinct \(v,u\in\{1,\ldots,77\}\), set \(\delta=(u-v)\bmod78\in\{1,\ldots,77\}\). Then

\[
d_G(v,u)=\left\lceil\frac\delta7\right\rceil+
\mathbf1_{\{7\mid\delta,\ v>u,\ 7\mid(78-v)\}}.
\]

To prove this, write \(\delta=7k-t\), where \(k=\lceil\delta/7\rceil\) and \(0\le t\le6\). No path can use fewer than \(k\) edges: its positive forward displacement is congruent to \(\delta\) modulo \(78\), and each step is at most \(7\).

If \(t>0\), compare two \(k\)-step paths: put the step \(7-t\) first in one path and last in the other, and use step \(7\) elsewhere. Their interior partial sums are disjoint, since one set is congruent to \(-t\) modulo \(7\) and the other to \(0\). Along an interval of forward displacement less than \(78\), there is at most one deleted position \(0\). At least one path avoids it. For \(k=1\), the single edge already avoids it because both endpoints survive.

If \(t=0\), the only \(k\)-step path uses step \(7\) throughout. It hits \(0\) exactly when \(v>u\) and \(7\mid(78-v)\). In that case replace the two consecutive steps \(71\to0\to7\) by \(71\to77\to6\to7\), whose increments are \(6,7,1\). This produces a surviving path with one additional edge. The unique shortest path was deleted, so the displayed formula follows.

## Complete additions-only classification

Adding an absent arc \(u\to v\) to \(G\) preserves girth at least \(12\) exactly when \(d_G(v,u)\ge11\). Any new short cycle would consist of that new arc and a returning path in \(G\).

An absent nonloop arc has forward displacement at least \(8\), so its reverse displacement \(\delta\) is at most \(70\). By the distance formula, \(d_G(v,u)\ge11\) occurs only when \(\delta=70\) and the exceptional case applies. Solving these conditions gives exactly

\[
A=\{(7j,7j+8):j=1,\ldots,9\}.
\]

None of these nine arcs has its tail in \(\{71,\ldots,77\}\). Therefore no supergraph of \(G\) obtained only by additions can satisfy the CH77 degree condition, even if its full-degree rows are allowed to exceed degree \(7\). Indeed every newly added arc in a girth-at-least-\(12\) supergraph must already be individually safe relative to \(G\).

There is also a unique inclusion-maximal such supergraph: \(H=(V(G),E(G)\cup A)\). To see that all nine arcs coexist, define \(c(v)=\mathbf1_{\{v\equiv1\pmod7\}}\), and assign an arc \(u\to v\) the adjusted increment

\[
w(u,v)=((v-u)\bmod78)+c(u)-c(v).
\]

For every arc of \(H\), \(0\le w(u,v)\le7\). For original steps at most \(6\), this follows from \(c(u)-c(v)\in\{-1,0,1\}\). Original nonwrapping \(7\)-steps preserve residues modulo \(7\). A surviving wrapping \(7\)-step has source \(72,\ldots,77\), where \(c(u)=0\), so its adjusted increment is at most \(7\). Each added \(8\)-step has source residue \(0\) and target residue \(1\), giving adjusted increment \(7\).

On a directed cycle, the correction terms telescope and the unadjusted positive increments sum to \(78q\), where \(q\ge1\) is an integer. Consequently a cycle of length \(\ell\) satisfies \(78\le78q\le7\ell\), so \(\ell\ge12\). Since any other absent arc is already forbidden by a return path in \(G\), \(H\) is the unique inclusion-maximal extension. It has \(541\) arcs but still has all seven deficient rows; total arc count alone does not certify the required minimum outdegree.

## One-row rewire obstruction

A single row rewire removes an existing arc \(a\to b\) and inserts an absent arc \(a\to z\), preserving that row's degree. If \(G\) contains a simple returning path \(z\leadsto a\) of length at most \(10\), that path cannot use an outgoing arc at \(a\). Thus deleting \(a\to b\) cannot remove the forbidden cycle caused by \(a\to z\). Every girth-preserving single row rewire must consequently insert one of the nine arcs in \(A\). There are exactly \(9\cdot7=63\) such rewires, and they are all individually legal.

After any one of these rewires, no deficient vertex can gain a safe outgoing arc. Here is a direct proof. Write the inserted arc as \(a\to a+8\), where \(a=7j\), \(1\le j\le9\). For a deficient tail \(t\in\{71,\ldots,77\}\), every absent arc \(t\to v\) has \(1\le v<t\) and reverse displacement \(\delta=t-v\le70\). A return path of at most ten edges survives the rewire:

* If \(\delta\le7\), the direct return edge starts at \(v\ge64\), whereas \(a\le63\), so it was not removed.
* If \(\delta\ge8\) and \(7\nmid\delta\), the two shortest paths used in the distance proof have disjoint interior vertices and hence no common edge. One survives the single deletion.
* If \(7\mid\delta\) and \(\delta\le63\), start with the path using only \(7\)-steps. If one step was deleted, replace it by steps \(1,6\). The resulting path has at most ten edges and remains in the interval \([v,t]\).
* If \(\delta=70\), the unique ten-step path can have a deleted edge with tail divisible by \(7\) only when \(t=77,v=7\). In that case reach \(a=7j\) from \(7\) in \(j-1\) steps, use the newly inserted \(8\)-step, then cover the remaining displacement \(77-(a+8)=7(9-j)+6\) in \(10-j\) steps. The total is ten edges.

Therefore a process that starts from \(G\), makes one legal single row rewire, and then adds an edge at a deficient row cannot succeed. This does not exclude two or more rewires, larger changes made simultaneously, or graphs farther from the baseline.

## Cyclic-order warning

On \(\mathbb Z_{77}\), requiring every arc to have forward difference in \(\{1,\ldots,7\}\) and requiring outdegree \(7\) forces all seven available arcs at every vertex. Its \(+7\) arcs form seven directed \(11\)-cycles. Thus retaining that narrow cyclic-order template makes CH77 impossible for an elementary reason; this is weaker than the vertex-transitive exclusion but does not require an external theorem.

## Reproduction

From the unit directory, configure the cache variables as in [README.md](../README.md), then run:

```sh
uv run work/structure_check.py --output work/structure_result.json
```

The [standard-library script](structure_check.py) checks all \(77^2=5929\) ordered-pair distances against the formula, enumerates every missing nonloop arc, verifies all \(541\) adjusted increments of \(H\), and checks all \(63\) legal single row rewires. The baseline and its maximal extension are also checked by Boolean relation powers independently of BFS. The [result](structure_result.json) records the script SHA-256 and interpreter version. These are reproducible checks of the stated restricted theorem, not an exhaustive CH77 search.

## Source boundary

Both external sources were accessed on 2026-09-11. The Shen source is the primary article abstract for *On the girth of digraphs*, *Discrete Mathematics* 211 (2000), 167–181, DOI 10.1016/S0012-365X(99)00323-4. The Hamidoune source is the primary author preprint *On the size of spheres of relations with a transitive group of automorphisms*, arXiv:math/0603504v1, submitted 2006-03-21. This note paraphrases their stated results and copies no prose quotation. Neither source is used to make a claim about the current open/closed status of the unrestricted conjecture.
