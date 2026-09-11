# Constructive direction reassessment

## Assessment against ENTRY

[ENTRY.md](../ENTRY.md) asks for a counterexample to the mother conjecture and makes CH77 an initial priority, not a restriction on parameters or representation. The work on cycle powers, arc changes and vertex splits has yielded useful restricted exclusions and exact computational controls. However, these were not independent constructive directions: their optimal supports repeatedly returned to the same critical circulants, even after the complete graphs became asymmetric and after a selected dual certificate was invalidated.

The earlier [disjoint-cycle experiment](new_fractional.md) did start from different graphs, but its returned integer duals exhibited at least twelve disjoint outgoing neighborhoods. That obstruction made their girth-twelve fractional target impossible. Extending saturation after either recurring phenomenon would add computation without resolving the principal construction gap.

A different experiment should choose its covering constraints before choosing the directed graph. The proposal here fixes an irregular set system with a sufficiently small feasible covering value, then assigns its rows globally to vertex labels to seek large directed girth. It has no prescribed cycle, cyclic order, step set, split vertex or map onto a circulant. Crucially, its covering LP cannot deteriorate during the assignment search.

## Family and invariant

Let \(S_0,\ldots,S_{m-1}\) be nonempty subsets of a fixed column set \(V=\{0,\ldots,m-1\}\), and let \(B\) be their incidence matrix. For a permutation \(\pi\) of the rows, define

\[
N^+_{G_\pi}(u)=S_{\pi(u)}.
\]

The graph's covering constraints are precisely the original set-system constraints, in a different order:

\[
\tau(G_\pi)
=\min\left\{\sum_v x_v:\sum_{v\in S_i}x_v\ge1\ \text{for every }i,\ x\ge0\right\}
=\tau(B).
\]

If \((x,y)\) is an exact primal/dual certificate for \(B\), the graph uses the same \(x\) and dual coordinate \(y_{\pi(u)}\) at vertex \(u\). Thus row ownership is a global graph-construction variable while the entire LP, including all row demands, stays fixed. An assignment is not automatically loopless or of large girth; those are the remaining constraints to solve.

One concrete generator chooses positive integer column weights \(a_v\) and a demand \(q\), then samples distinct row sets satisfying

\[
\sum_{v\in S_i}a_v=q\qquad(0\le i<m).
\]

The vector \(a/q\) is a full-positive feasible cover. If an assignment has directed girth greater than \(\lceil\sum_v a_v/q\rceil\), replacing vertex \(v\) by \(a_v\) clones gives a counterexample with exactly \(q\) outgoing neighbors per clone. Changing \(m,a,q\) changes the target parameters directly; there is no requirement to remain at order 77 or degree seven.

## Completed diagnostic

[direction_constructive.py](direction_constructive.py) generated 48 row sets on 48 columns, using sixteen column weights each of 1, 2 and 3, demand 11, and seed 4801101. Every row has total weight exactly eleven. The supplied vector has total \(96/11\), so the original proposed target was girth ten, yielding an expanded graph of order 96 and exact outdegree eleven.

The row sizes range from four through eight and the column counts from two through ten. Both distributions are nonconstant and are preserved, as multisets, under row ownership. Therefore every complete row-assigned graph differs from a regular circulant. This checks a structural change in the entire candidate family, beyond merely choosing different labels for a known graph.

Exact LP optimization gave a different, better cover:

\[
\tau(B)=\frac{1105}{147},
\qquad |\operatorname{supp}(x)|=29,
\qquad \operatorname{lcm}(\operatorname{denominator}(x_v))=441.
\]

There are 27 distinct positive coordinate values. The incidence matrix has rank 48. A separate exact rank check of the constraints forced by complementary slackness also gives rank 48, proving that this stored optimum is unique. It is not full-positive, and neither is the stored optimal dual. The original full-positive vector \(a/11\) is feasible but is **not optimal**. Incidence rank alone would not establish that a supplied feasible cover is optimal.

The uniqueness certificate uses the rows with positive dual coordinates and the coordinate equations \(x_v=0\) where the dual column has positive slack. Every optimal primal must satisfy these equations. Their full rank determines the primal uniquely. This fixes the original LP optimum under every row assignment; it does not assert uniqueness or the same optimum after discarding rows to form a different induced-support problem.

A perfect matching produced one loopless row assignment, whose directed girth is two. It is a control for the data interface and LP invariance, not a search result toward the girth target. No target-girth search was performed on the 48-column matrix.

The diagnostic also exhaustively assigned rows in three independently sampled eight-column systems. Their column weights were four ones and four twos, demand four, and the supplied-cover target was girth four. Each system has eight distinct rows, so all \(8!=40{,}320\) permutations were checked.

| Seed | Exact \(\tau\) | Loopless assignments with girth 2 | With girth 3 | Maximum girth |
| --- | --- | --- | --- | --- |
| 80401 | 2 | 1,078 | 0 | 2 |
| 80402 | 3 | 1,236 | 2 | 3 |
| 80403 | 3 | 2,151 | 13 | 3 |

All other permutations have a loop. A separate Boolean-matrix enumeration reproduced the counts, while the generator used explicit digon checks and directed BFS. These complete small controls falsify their prescribed girth-four assignment targets; they do not exclude other incidence systems.

The generation, four LP evaluations and small enumeration took 0.482798 seconds after Sage setup. Exact certificates, rows, weights and complete control graphs are in [direction_constructive_result.json](direction_constructive_result.json); the independent LP, rank and enumeration audit is in [direction_constructive_check.json](direction_constructive_check.json).

## Ownership-independent filter

A transversal \(T\) meeting every row set is an immediate obstruction. For every row assignment and every vertex \(u\in T\), its outgoing neighborhood meets \(T\). The induced graph on \(T\) has positive minimum outdegree and therefore contains a directed cycle of length at most \(|T|\). Consequently, a transversal of size at most \(g-1\) excludes every complete row assignment of girth at least \(g\).

The saved 48-column matrix has the explicitly checked transversal

\[
T=\{10,12,17,20,21,38,44,45,47\}.
\]

It has nine elements and meets all 48 rows. This retires the original full-positive \((N,r,g)=(96,11,10)\) target before any ownership SAT is attempted. High denominator and nonuniform weights were evidence of different LP structure, not evidence that this target could be realized.

The lower exact optimum must be considered separately. Clearing its denominator gives \(N=3315\) and minimum outgoing degree at least \(r=441\), with

\[
\left\lceil\frac{3315}{441}\right\rceil=8.
\]

Its counterexample target is therefore girth nine. A nine-element transversal does not exclude that target. Two additional bounded tests looked for a transversal of size at most eight: first among all 48 columns, then restricted to the 29 positive primal columns. Both were UNSAT with independently checked DRAT proofs, in 0.238430 and 0.010472 solver seconds. Together with the displayed witness, the unrestricted transversal number is exactly nine. The restricted test is retained explicitly even though unrestricted nonexistence implies it.

The support restriction matters for interpreting a positive-cover construction. A transversal contained in the positive support forces its cycle to survive deletion of zero-weight vertices. An arbitrary transversal can force only a cycle in the full assigned graph. Neither a size-eight transversal nor a girth-nine assignment has been found here. The actual optimal-cover route survives this necessary filter and remains unresolved; this is not positive evidence of realizability.

The two formulas, proofs and terminal statuses are recorded in [direction_constructive_hitting8.json](direction_constructive_hitting8.json). All computation in this diagnostic and its checks remained below the allocated twenty seconds. No ownership solver or larger graph search was run.

## Falsifiable next experiment

For the frozen matrix, use Boolean variables \(P_{ui}\) assigning exactly one row \(i\) to each vertex \(u\), with each row used exactly once. The directed adjacency is

\[
E_{uv}\iff\bigvee_{i:\,v\in S_i}P_{ui}.
\]

Looplessness forbids \(P_{ui}\) when \(u\in S_i\). Exact cycle or reachability clauses then exclude all directed cycles through length eight for the optimal-cover girth-nine target. No covering optimization is required inside this search. A SAT witness must be exported as a complete graph, checked independently, and expanded using the exact rational weights before being called a counterexample.

For a support-only pilot, the exported base is the induced graph on the 29 positive columns, and the loop and short-cycle constraints need only apply there. Assigning distinct original rows to these 29 owners extends to a full row permutation. Every original row remains in the fixed LP and certificate, even though only the positive-support graph is exported. This is a different target from requiring the entire 48-vertex assigned graph to have girth nine and must be recorded separately.

The information-gain rule should precede further computation:

* Recompute the actual target girth from the chosen exact cover, rather than using a worse supplied vector's target.
* Reject a frozen target immediately when a sufficiently small transversal in the relevant vertex set is found.
* Prefer independently certified full-positive, unique-optimum incidence systems for a first ownership pilot; they avoid the zero-support distinction. Nonconstant row and column counts and nonuniform weights are novelty checks, not success criteria.
* Give a surviving frozen matrix one bounded global ownership experiment. SAT produces a verifiable object; a checked UNSAT proof excludes that matrix's stated ownership family; UNKNOWN supplies neither result and should not automatically trigger longer repetitions.
* If a small fixed batch of independently generated matrices repeatedly fails the same incidence-level filter, change the set-system design rather than increasing the number of local graph edits or seeds.

This proposal keeps the original counterexample objective while moving the difficult variable from local modifications of a familiar graph to global ownership of a fixed, irregular covering system. The saved matrix is a reproducible test case, with an excluded supplied-cover target and an unresolved stronger optimal-cover target. It supplies no counterexample and no statement about the mother conjecture outside those explicit scopes.
