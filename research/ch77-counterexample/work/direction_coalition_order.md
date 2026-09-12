# Total-order coalition representation

The [coalition operator](direction_coalition.md) with total-order parents has an exact description by thirteen arc colors. This reduction identifies what a constructive parent source must supply; it does not supply such a source. No independently useful fully specified digraph, computation, or search is selected here.

## Representation

Let \(D=(V,E)\) be a finite loopless simple digraph. For an arc coloring \(\gamma:E\to[13]\), write

\[
E_c=\{e\in E:\gamma(e)=c\}.
\]

The following conditions are equivalent:

1. There are 78 strict total orders \(O_{ab}\) on the same vertex set \(V\), indexed by \(\{a,b\}\in\binom{[13]}2\), whose coalition output \(H\) contains \(D\) as a spanning subgraph.
2. There is an arc coloring \(\gamma:E\to[13]\) for which \(D-(E_a\cup E_b)\) is acyclic for every pair \(\{a,b\}\).
3. There is an arc coloring \(\gamma:E\to[13]\) for which every directed cycle of \(D\) uses at least twelve distinct colors.

Here a total-order parent contains exactly the arcs pointing forward in its order. Its complete coalition output is

\[
uv\in E(H)
\quad\Longleftrightarrow\quad
\exists c\in[13]\;
\forall\{a,b\}\in\binom{[13]\setminus\{c\}}2,
\quad u<_{O_{ab}}v.
\tag{1}
\]

**Proof.** Assume condition 1. For each arc of \(D\), choose one witness \(c\) in (1) and assign that color. Every arc whose color lies outside \(\{a,b\}\) points forward in \(O_{ab}\). Therefore \(D-(E_a\cup E_b)\) is acyclic, proving condition 2.

Conversely, under condition 2 choose a topological order \(O_{ab}\) extending each pair-deleted DAG. If \(uv\) has color \(c\), it survives every deletion whose pair avoids \(c\), and hence points forward in every required \(O_{ab}\). Rule (1) accepts it. Thus \(D\subseteq H\), proving condition 1.

For a fixed coloring, conditions 2 and 3 are equivalent. A cycle using at most eleven colors leaves two unused labels and survives deletion of their color classes. Conversely, any cycle surviving one pair deletion uses only the other eleven colors. This proves all three equivalences.

The converse constructs containment, not equality: topological extensions may make (1) accept additional arcs. The existing coalition return proof guarantees that \(H\) still has no directed cycle of length at most eleven. Its minimum outdegree is at least that of \(D\), since no original arc is removed. Neither statement implies that an input satisfying a useful degree target has been constructed.

## Majority overlap

Suppose a coloring in condition 2 globally uses at most twelve labels. Choose an unused label \(c\) and take the twelve orders

\[
O_{cj},\qquad j\in[13]\setminus\{c\}.
\]

An arc with color \(d\ne c\) is required to point forward in all these orders except possibly \(O_{cd}\). It therefore receives at least eleven of twelve forward votes. The ordinary eleven-of-twelve majority output contains \(D\) as a spanning subgraph and has no directed cycle of length at most eleven, by the already established [majority counting argument](direction_majority.md).

This is also the [single convex aggregation rule](direction_convex_generation.md) with uniform weights and supporting weight strictly greater than \(10/11\): among twelve orders, that threshold accepts exactly eleven or twelve votes because

\[
\frac{10}{12}<\frac{10}{11}<\frac{11}{12}.
\]

Again the conclusion is containment, not equality. The unused color must be absent globally from the chosen witness coloring. Using all thirteen colors in one coloring does not prove a new obtainable graph class or exclude a different representation using fewer colors. The Boolean-rule separation in the original coalition note remains distinct from such a graph-class claim.

## Constructive gap

The required input can now be stated without parent-order language: independently generate a fully specified digraph with useful outgoing degrees and a thirteen-color arc assignment under which every directed cycle uses at least twelve colors. The topological-order conversion then supplies a valid parent family. Starting instead from a prescribed intended child merely changes its representation; leaving all 78 orders free does not itself provide an effective source of complementary outgoing rows.

No such independent graph input emerged in this bounded screen. Both equivalences and the majority containment received independent analytic review, including review of this final written note. No graph generation, import, build, optimizer, or solver was executed. The full mother-conjecture counterexample objective remains unchanged and unresolved.
