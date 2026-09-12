# Incremental subset-order review

This is an independent analytical review of the proposed unplanted CH77 generator. No code, API behavior, solver execution, or generated graph was examined for this note. The construction target remains a complete graph on 77 vertices with exactly seven outgoing neighbors at every vertex and no directed cycle of length at most eleven.

The proposed domain leaves all 5,852 off-diagonal arcs free, with exact outgoing-degree constraints, 2,926 digon clauses, and both cyclic-triangle clauses on each of the 73,150 unordered triples. The 146,300 triangle clauses therefore precede the first target solve. No incoming-degree condition, fixed parental row, supplied cycle, or common vertex order is justified by this review.

## Block equivalence

Let a selected eleven-vertex set be \(S=\{s_0,\ldots,s_{10}\}\), listed in increasing label order. For each \(i<j\), introduce one private Boolean variable \(p_{ij}\), meaning that \(s_i\) precedes \(s_j\) in this block's order. Distinct blocks must have distinct variables even when they contain the same vertex pair.

For each \(i<j<k\), add both clauses

\[
(\neg p_{ij}\lor\neg p_{jk}\lor p_{ik}),
\qquad
(p_{ij}\lor p_{jk}\lor\neg p_{ik}).
\]

These forbid the two directed triangles in the tournament of pairwise comparisons. Every tournament without a directed triangle is transitive: a shortest directed cycle of length greater than three has a chord that either shortens it or closes a triangle. Thus the comparison bits describe a strict total order. One clause per triple would not suffice.

For each \(i<j\), add

\[
(\neg E_{s_i s_j}\lor p_{ij}),
\qquad
(\neg E_{s_j s_i}\lor\neg p_{ij}).
\]

Every present arc then points forward, so \(D[S]\) is acyclic. Conversely, every acyclic \(D[S]\) has a topological order whose comparison bits satisfy all clauses. Therefore the block is exactly an acyclicity constraint on the induced graph, with 55 auxiliary variables, 330 comparison clauses, and 110 arc implications. Absent arcs do not require reverse implications.

## Separation completeness

A graph on 77 vertices has no directed cycle of length at most eleven if and only if every eleven-vertex induced subgraph is acyclic. The forward implication follows because every cycle in such a subset has length at most eleven. For the converse, pad the vertices of any shorter cycle to an eleven-set.

After each complete relaxation model, inspect the full decoded adjacency. Any witnessed simple cycle of length four through eleven may be padded by distinct additional vertices to an eleven-set. Its new block excludes the whole current cyclic induced graph and all other cyclic induced graphs on that set. It excludes no valid CH77 graph, because each valid graph independently supplies a topological order on every selected set.

A valid model cannot contain a cycle inside an already constrained set. Hence a correctly separated invalid model supplies at least one new block. Adding at most eight distinct blocks per model preserves this progress argument whenever at least one is added. Without resource limits, only finitely many eleven-sets exist, so repeated exact solving and separation eventually finds a valid graph or establishes inconsistency. This is a termination argument, not an efficiency estimate.

The local orders impose no common global order. A directed twelve-cycle has an acyclic induced graph on every eleven-set and satisfies every such block with different local orders. It admits no global topological order. Sharing pair-order variables between blocks would therefore change the target and can incorrectly exclude allowed long cycles; an order on all 77 vertices would also contradict positive minimum outdegree immediately.

## Acceptance and scope

Only a complete adjacency with every off-diagonal position determined can become a target candidate. It must independently pass looplessness, distinct-neighbor and exact-degree checks, followed by the full directed-cycle check through length eleven. Absence of a cycle in the selected blocks alone is insufficient. Directed BFS return checks and exact Boolean matrix powers provide separate acceptance implementations; passing them gives the actual finite mother-conjecture counterexample because \(\lceil77/7\rceil=11\).

The proposed limits are 120 seconds in total, at most 32 complete relaxation graphs, and at most eight new blocks per graph. Thus at most 256 blocks add 14,080 variables and 112,640 clauses; these are upper bounds, not executed counts. A partial solver assignment, an interrupted solve, an exhausted limit, or a complete graph still containing a forbidden cycle leaves the target UNKNOWN. Complete failed relaxations can be retained with their actual girths and cycle witnesses, but are not counterexamples. A reported UNSAT relaxation logically excludes the full target only through the reviewed necessity argument; an independently checkable exclusion additionally requires the accumulated input and a successfully checked proof. This note supplies neither.

The subset-order theorem was already recorded in [the separation note](direction_separation.md), whose girth-four pilot used explicit triangle inequalities and no dynamic blocks. [The earlier SAT route](sat-note.md) implemented individual cycle cuts, with repeated solver restarts and a final relaxation still containing triangles. The present proposal changes the executed construction method through complete initial triangle coverage, a persistent incremental solver, and stronger local acyclicity blocks at CH77. It does not claim a new theorem, a new structural graph class, or a counterexample before full acceptance. Actual retention of learned clauses and deadline behavior remain implementation questions for a separate review.
