# Research direction review

Owner requested this reassessment on 2026-09-12. The lead reread [ENTRY.md](../ENTRY.md) in full. The objective is the complete mother-conjecture counterexample; CH77 is an initial preference. Changing parameters, construction and representation is authorized. Reliable restricted theorems remain useful, but they are not the objective and do not by themselves justify the next neighboring search.

## Diagnosis

Recent effort was too concentrated on circulants. Retaining six, five, four and then three short steps, increasing order 78 to 79, and splitting one then two vertices broadened particular families while keeping much of the same structure. Independent reviews made those results trustworthy; they did not make the construction mechanisms independent. The [single-split classification](circulant_split_classification.md) now retires its entire addition-only family. The double-split observations and successive UNKNOWN runs provide no positive reason to expand their neighboring families automatically.

Several intermediate metrics had acquired too much influence over direction selection. More arcs, unequal indegrees, a broken homomorphism, an invalidated optimal dual, a large denominator and a successful suite of checks each answer a specific question. None alone is evidence of approaching a counterexample. At girth twelve, improving a worse seed still needs comparison with the known \(78/7\) benchmark and threshold eleven. Across parameters, record both the rational gap \(\tau-(g-1)\) and the integer slack \(N-r(g-1)\), with the graph, denominator and support. Critical circulants already make the rational gap small by increasing degree.

The earlier experiment starting from unrelated cycle seeds does not dispose of non-circulant constructions. It used much the same safe-addition and repair machinery and completed only two of 64 coordinated moves. That is evidence about those transitions. The new portfolio changes what is held fixed and how a complete graph is represented.

## Decision

Pause automatic circulant repair, additional split variants and further step-clause batches. Preserve their verified results in the assessment. For the next two constructive batches, devote at least two thirds of the effort to routes without a retained circulant backbone. A local branch can reopen only with a specific mechanism predicting escape from a proved obstruction, followed by a bounded diagnostic. A family exclusion closes that family; it does not automatically select its nearest relaxation.

The independently considered alternatives are:

| Route | Material change | Diagnostic and decision |
| --- | --- | --- |
| Unrestricted short-cycle search | All outgoing rows are free; no Hamiltonian cycle, cyclic order or indegree condition is imposed. | The unpinned order-22, degree-seven boundary is verified SAT; order 21 is UNKNOWN after thirty seconds. This establishes a usable unrestricted control, with no evidence for another immediate run. |
| Neighborhood system with variable ownership | Fix the covering LP and assign complete abstract neighborhoods to vertices through a perfect matching. An assignment can change every graph row globally. | The 50-point system passed its checked transversal filter and produced a verified girth-four graph; the girth-six stage was UNKNOWN and stopped the pilot before the girth-twelve target. |
| Permutation lift and heterogeneous composition | Change closed-walk spectra through independent arc permutations, or solve an exact quotient covering problem for substitution. | The exact identities, parameter gates and concrete seven-vertex proposal passed independent review. Its necessary five-sheet core screen is the next bounded candidate experiment; no lift search has run. |
| Larger unrestricted weighted base | Permit more than one disjoint long cycle outside a chosen anchor, beyond the previous small-base regime. | Keep as an alternative if the selected assignment mechanism fails its gate. This is a substantive structural change within an existing weighted method, not a new representation. |

The [exact-search review](direction_exact.md), [constructive review](direction_constructive.md), [duality review](direction_duality.md) and [composition review](direction_composition.md) preserve the independent arguments and their limitations. The separate strategic reviewer identified the metric and allocation problems above without modifying any accepted result.

## Assignment pilot

Let \(B\) be a square zero-one matrix whose rows are nonempty subsets of the vertex labels. A permutation of row ownership produces adjacency matrix \(A=PB\), subject to no self-loops. The inequalities \(Ax\ge\mathbf1\) and \(Bx\ge\mathbf1\) are identical up to order, so the entire covering problem is unchanged. This separates covering geometry from directed cycle geometry. A fixed \(B\) is still a restricted family; the representation covers arbitrary digraphs only when the outer choice of \(B\) is also free.

The reviewed 50-point construction uses independent regular incidence blocks with degrees \(\bigl(\begin{smallmatrix}1&3\\3&2\end{smallmatrix}\bigr)\). With 25 weights one and 25 weights two, both primal and dual weights divided by seven are positive and certify \(\tau=75/7\). An exact nonsingularity certificate makes the full-support primal unique under every ownership. This rules out the previous escape of the optimizer onto a smaller uniform circulant support within this family; it does not establish any high-girth ownership.

A loopless assignment with girth at least twelve would expand directly into a 75-vertex simple digraph of exact outdegree seven, giving the required counterexample. The integer slack would be \(75-7\cdot11=-2\). That calculation concerns a conditional construction: a covering certificate without such an assignment is not a graph result or a benchmark improvement.

Before girth search, test whether eleven columns meet every row. If such a transversal \(T\) exists, every ownership gives each vertex of \(T\) an outgoing neighbor in \(T\), forcing a directed cycle of length at most eleven. The test is a necessary filter only. If a checked UNSAT proof rules out such a transversal, the predeclared assignment schedule is: exclude cycles through length three for ten solver seconds; if SAT, exclude through length five for fifteen seconds; if SAT again, test the actual length-eleven bound for twenty seconds. A stage returning UNKNOWN stops that pilot. A checked UNSAT result rejects the frozen incidence system for that stage and all stronger girth targets. Any target witness must pass independent graph and weighted-expansion verification.

The [completed pilot](ownership_search.md) followed that schedule. A checked UNSAT proof excludes size-eleven transversals. The first assignment stage returned a verified girth-four, non-circulant graph in 0.065545 solver seconds, retaining the unique positive nonuniform optimum. The girth-six stage returned UNKNOWN after 15.016191 seconds; the actual girth-twelve target was not run. This is a concrete transition between graph structures at fixed covering geometry, with no demonstrated approach to the required girth. The next batch should examine the independently proposed composition mechanism or an incidence-level obstruction, rather than automatically extend this timeout.

The composition review now supplies a concrete next screen. A seven-vertex asymmetric base has exact optimum \(22/9\); a five-sheet lift of girth fourteen would give a 110-vertex, exact-outdegree-nine counterexample. Before testing that full lift, test its necessary five-vertex induced core under the same sheet count and girth. Six independent arc permutations remain after tree normalization. All short closed walks must be handled, including projections with repeated vertices. The core has minimum outdegree one, so treating it as degree two would incorrectly discard the route. Independent review passed the exact certificates, parameter arithmetic and exclusions for two through four sheets. This is a sharply specified untested prerequisite, not evidence that the full lift exists; an excluded five-sheet case does not automatically authorize a long six-sheet search.

The independently generated random 48-point system illustrates why the filters need care. Its supplied positive cover targets girth ten, but its unique optimum is smaller and has zero coordinates, so girth nine on the optimal positive support would suffice at different expansion parameters. A nine-point transversal rejects the original girth-ten target. It does not reject the smaller-support route. Separate checked size-eight transversal exclusions leave that necessary filter open. Neither the large denominator nor passing a necessary filter is a construction. The current pilot uses the positive 50-point system to keep these scopes separate.

## Renewal criterion

* A complete graph with independent acceptance and the full implication to the mother conjecture achieves the objective.
* A verified new same-girth benchmark, or a concrete graph exhibiting a previously missing mechanism, can justify another bounded batch. State exactly which obstacle it overcomes and how far its cycle bound remains from the target.
* Repeated known supports, repeated unsuccessful transitions, or another UNKNOWN are not renewal evidence. Change the mechanism or redirect effort before repeating a run.
* A cheap universal obstruction to a new representation is valuable information. Record and reuse it without turning its closest untested variant into an automatic research program.
* Keep graph transitions, distinct structural outcomes, compute cost and review cost visible. Test counts, commit counts and proof volume measure reliability or coverage, not counterexample promise.

## Literature check

Primary literature also cautions against treating a single extremal family as representative. [Razborov's paper](https://arxiv.org/abs/1107.2247) describes a more elaborate extremal landscape and proves the triangle conjecture for specified forbidden-induced-subgraph classes. Its abstract was inspected during this review; no new forbidden-pattern clause is imported from it. [Hladký, Král and Norin](https://arxiv.org/abs/0908.2791) give a general minimum-outdegree triangle bound, used in the exact branch only to screen parameters, with no claim that the remaining cases are likely counterexamples.

The [nonuniform-degree and rainbow paper](https://arxiv.org/abs/2110.11183) and [Aharoni rainbow-generalization paper](https://arxiv.org/abs/2101.04716) show adjacent set-system questions. Their statements are broader or different problems: a counterexample to a proposed rainbow strengthening would not automatically refute CH. The ownership formulation above is instead an exact adjacency construction with its own explicit acceptance implication. External papers guide perspective; the current computation relies on the locally reviewed formulas and independently checked graph data.
