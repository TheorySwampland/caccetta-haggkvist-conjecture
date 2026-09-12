# Coalition graph aggregation

This note records a reviewed graph aggregation rule based on the covering number of a family of dissent sets. It preserves the absence of directed cycles of length at most eleven while permitting membership patterns that no single weighted threshold can reproduce. No independently competitive parent family or target graph is supplied. No graph generation, numerical optimization, solver execution, or computational experiment is selected by this note.

## Connection and overlap

The connection is the Nakamura number of a simple game: the minimum number of winning coalitions with empty intersection. The precise source consulted is Josep Freixas and Sascha Kurz, *Bounds for the Nakamura number*, [arXiv:1711.06611v3](https://arxiv.org/abs/1711.06611v3), revised 29 November 2018, §2, Definition 1 and Lemma 1. The version and definition were checked against the [primary full-text copy](https://upcommons.upc.edu/bitstream/handle/2117/131906/1711.06611.pdf), whose first page identifies version 3. The source was accessed on 13 September 2026. Its definition supplies the connection; the concrete aggregation and proofs below are derived directly here, without a literature-novelty claim.

The initial independent symbolic-dynamics idea overlapped the existing [amalgamation](direction_amalgamation.md), [state calibration](direction_state_calibration.md), [rectangle representation](direction_rectangle_theory.md), and [acyclic suppression](direction_dag_suppression.md) work and was not pursued. A subsequent total-order majority idea overlapped [the majority diagnostic](direction_majority.md) and [its degree bound](direction_majority_bound.md). Those records already include the general all-but-one voting argument. The [convex generation note](direction_convex_generation.md) also establishes the strict weighted threshold, its iteration, and its universality. The present rule differs at the level of a single aggregation of a fixed parent family. A keyword and note comparison found no earlier instance of this star-based coalition rule in the unit; that bounded overlap check does not establish novelty outside the unit.

## Exact operator

Let

\[
I=\binom{[13]}2,
\qquad |I|=78,
\qquad
S_c=\{\{a,b\}\in I:c\in\{a,b\}\}
\quad(c\in[13]).
\]

The members of \(I\) index parent graphs, not vertices of the child. Take 78 loopless simple digraphs \(G_{ab}\), all on the same finite labeled vertex set \(V\). Define the complete child adjacency by

\[
uv\in E(H)
\quad\Longleftrightarrow\quad
\exists c\in[13]\;
\forall\{a,b\}\in\binom{[13]\setminus\{c\}}2,
\quad uv\in E(G_{ab}).
\tag{1}
\]

Equivalently, if

\[
M(uv)=\{\{a,b\}\in I:uv\notin E(G_{ab})\},
\]

then \(uv\) is accepted exactly when \(M(uv)\subseteq S_c\) for some \(c\). Membership in the twelve parents indexed by \(S_c\) is unrestricted; membership in each of the other 66 parents is required. Distinct accepted ordered pairs give distinct arcs, and all loops are rejected because every parent is loopless.

The minimal winning coalitions are \(I\setminus S_c\). A union of at most eleven stars misses the pair of any two unused centers, while any twelve stars cover \(I\). Their covering number, and hence this game's Nakamura number, is exactly twelve.

## Common parent and return

**Proposition.** Every set of at most eleven child arcs is contained in the arc set of a common parent. Consequently, if every parent has no directed cycle of length at most eleven, neither does the child.

For each of the selected child arcs, choose one witness \(c\) in (1). At most eleven distinct centers have been used, so choose two unused labels \(a,b\). For every selected arc, the pair \(\{a,b\}\) avoids its chosen witness and hence \(G_{ab}\) contains that arc. A directed cycle of length at most eleven in \(H\) would therefore occur in a parent, contradicting the parental condition.

More quantitatively, any set of \(s\le11\) child arcs is contained in at least

\[
\binom{13-s}{2}
\]

parents: all pairs outside the chosen center set work, and that set has at most \(s\) elements. Parent graphs may be acyclic total-order graphs, or may themselves contain longer directed cycles. The proof does not assume regularity, a common vertex order, or a group action on \(V\).

## Separation from weighted threshold

A full-star membership pattern is one whose missing-parent set is exactly \(S_c\). Rule (1) accepts all thirteen such patterns. For any nonnegative weights \(p_{ab}\) with total one,

\[
\sum_{c=1}^{13}p(S_c)=2,
\qquad
\max_c p(S_c)\ge\frac2{13}.
\]

Each parent index belongs to exactly two stars, which proves the identity. At least one accepted full-star pattern therefore has supporting weight at most

\[
1-\frac2{13}=\frac{11}{13}<\frac{10}{11}.
\]

Thus no weighted rule requiring supporting weight strictly greater than \(10/11\) accepts all thirteen patterns. The conclusion also holds if that comparison is made non-strict, because the displayed bound is strictly below \(10/11\). For comparison, \(11/13\) is the largest inclusive quota at which some weights accept all thirteen full-star patterns; uniform weights attain it. With a strict quota, every quota below \(11/13\) works for these thirteen patterns under uniform weights, but quota \(11/13\) does not. These last statements concern just the thirteen patterns, not exact representation of the whole rule.

In fact, the whole Boolean rule is not any single weighted threshold. It is invariant under every permutation of the thirteen labels. If a weighted threshold represented it, averaging its weights over those permutations while retaining the quota would preserve every accepted and rejected classification and make all pair-index weights equal. This is valid under either the strict or inclusive threshold convention: the relevant strict inequalities remain strict under finite averaging. The resulting uniform threshold would depend only on the number of supporting parents. But (1) accepts a full-star missing set of size twelve, with 66 supporting parents, and rejects a missing set consisting of two disjoint pair indices, with 76 supporting parents. No monotone uniform threshold can do this.

This separates Boolean aggregation rules on the same parent coordinates. It does not prove a strict separation between the classes of graphs obtainable when arbitrary different parents, additional orders, or multiple aggregation stages are allowed. In particular, it does not contradict the previously established universality of iterated convex aggregation. The full-star patterns need not all occur in an arbitrary supplied graph family.

## Degree and disagreement

Every accepted arc occurs in at least 66 of the 78 parents. Therefore, under a uniformly selected parent,

\[
\frac1{78}\sum_{\{a,b\}\in I}d^+_{G_{ab}}(v)
\ge\frac{11}{13}d_H^+(v)
\quad\text{for every }v.
\tag{2}
\]

Parents can also contain arcs that the child rejects, so (2) is a lower bound. If every child arc has an exact full-star missing set, a uniformly selected parent contains exactly an \(11/13\) fraction of the child arcs in expectation, regardless of how frequently different centers occur.

A statement about each fixed parent's fraction needs a further hypothesis. Write \(m_c\) for the number of child arcs having the exact missing set \(S_c\), and assume all child arcs have this form, with total \(m=\sum_c m_c>0\). Then

\[
\frac{|E(H)\cap E(G_{ab})|}{m}
=1-\frac{m_a+m_b}{m}.
\tag{3}
\]

Only when center frequencies are balanced, \(m_c=m/13\) for all \(c\), does (3) give the fraction \(11/13\) for every fixed parent. No balanced profile or other parent family has been constructed here. The expectation claim must not be substituted for this per-parent statement.

This permits structured disagreement beyond the single convex operator's strict supporting-weight threshold \(10/11\). It does not by itself improve minimum outdegree. Indeed, if every parent has maximum outdegree at most \(d_0\le10\), then the child also has maximum outdegree at most \(d_0\): otherwise choose \(d_0+1\le11\) arcs from an offending child row, and their common parent contradicts its degree bound. In particular, a bank whose maximum outdegree is six cannot produce a child row of degree seven. This proof does not extend the same invariant to a parental maximum of eleven, since twelve child arcs need not coexist in a parent.

The common-parent argument additionally shows that a child row with seven arcs forces at least \(\binom62=15\) parents to have degree at least seven at that vertex. The parents supplying these rows can vary with the vertex. These observations do not exclude total-order parents: on \(n\) vertices their row degrees range from zero to \(n-1\), and the required uniform upper bound of six is absent. They identify the need for complementary high-degree rows, without establishing that suitable parents exist.

## Remaining input and status

The operator provides exact adjacency and a short return certificate while relaxing the permitted structure of parent disagreement. The missing constructive step is an independently generated family of parents whose combined outgoing rows meet a useful complete-graph target. No competitive family, seven-outregular graph on 77 vertices, ordinary-cover gain, or benchmark improvement is supplied. Expressiveness of the rule alone does not provide an efficient parent-selection procedure.

The common-parent proof, exact covering number, full-star threshold bound, nonrepresentability argument, and degree consequences received independent analytic review. No graph or solver program was run, and this note selects no computation, parameter change, or family scan. The full mother-conjecture counterexample objective remains unresolved.
