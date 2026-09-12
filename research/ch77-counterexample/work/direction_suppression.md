# Independent-set suppression

The construction question is whether removing several row owners and shortcutting all paths through them can break an integral outgoing-neighborhood packing and create a cheaper fractional cover. This changes many complete outgoing rows together and permits a controlled loss of girth. It is different from the private unit-coordinate contraction in [the minimum-core reduction](direction_core_contraction.md), and from [factor exchange](direction_stochastic_factor.md), which preserves all closed-walk lengths. It is not an assertion that every parent benefits.

## Exact operator

Let \(D\) be a finite loopless digraph without empty outgoing rows, let \(S\) be independent, and put \(R=V(D)\setminus S\). The shortcut graph \(H\) on \(R\) retains every old arc inside \(R\) and adds \(u\to v\) whenever \(u\to s\to v\) for some \(s\in S\). Multiple witnesses give one arc. Loops, if present, must be retained when computing girth rather than silently discarded.

For every feasible ordinary cover \(x\) of \(D\), its restriction \(x_R\) covers \(H\). A row not meeting \(S\) retains all its old mass. A row meeting \(S\) acquires the whole neighborhood of one such \(s\); independence puts that covered neighborhood entirely in \(R\). Thus

\[
\tau(H)\le \mathbf1^Tx-x(S).
\]

There is also an exact girth identity, with the minimum over original directed simple cycles:

\[
g(H)=\min_C |V(C)\setminus S|.
\]

An original cycle projects to a shortcut cycle on its distinct surviving vertices. Conversely, lift a shortest shortcut cycle, choosing an old edge or a two-edge witness for each edge. The resulting closed walk may repeat vertices of \(S\). Its decomposition into original simple cycles contains a cycle with at most as many surviving vertices as the shortcut cycle. These two inequalities prove the identity. Independence ensures that every original cycle has a surviving vertex. Strong connectivity is preserved on the remaining vertices by shortcutting any original directed path.

In particular \(\lceil g(D)/2\rceil\le g(H)\le g(D)\). For a desired girth \(h\), only original cycles of length at most \(2h-2\) can violate the exact constraint \(|C\cap S|\le |C|-h\). A longer cycle retains at least \(h\) vertices.

For an optimal parent cover, write \(m=x(S)\), \(g=g(D)\), \(g'=g(H)\), and \(\delta=\tau(D)-(g-1)\). Then

\[
\delta(H)\le\delta+(g-g')-m.
\]

The inequality can be strict after ordinary reoptimization. Failure of \(m>g-g'\) does not exclude an improvement. Requiring a positive parent optimum would wrongly discard some possible inputs to this operator.

## Fixed diagnostic protocol

This section is recorded before execution. The only discovery parent is record 1 in [the frozen noncirculant seed bank](new_fractional_result.json): the first stored strongly connected graph of cover twelve, on 24 vertices with 114 arcs and girth twelve. Its saved exact primal is the indicator of labels 12 through 23. The previously selected arc-rich record 10 was inspected but rejected before a shortcut trial: it is just a sink twelve-cycle with acyclic outsiders, which cannot supply a new cyclic interaction under this operator. Read-only strong-component inspection of all fourteen old records was used for this selection; no old search was rerun.

The named loss is the parent's twelve disjoint covered outgoing rows. Suppression removes some of their owners and simultaneously changes the neighborhoods of the surviving owners. Because the inherited primal is integral, every shortcut's inherited mass is at least its actual girth: its positive support still has nonempty rows and hence contains a cycle. Therefore improving the parent's gap one requires **fractional reoptimization**, not inherited mass deletion alone.

* Enumerate independent subsets of this one parent by increasing-label depth-first extension, including the empty set. Stop after 20,000 completed subsets or 60 seconds, whichever comes first. An interrupted enumeration is incomplete.
* Construct each shortcut literally and compute its actual girth. All outcomes lie in the seven strata 6 through 12.
* In each actual-girth stratum retain one graph: first minimize inherited total mass, then maximize the sum of all inherited outgoing-row surpluses, then choose the lexicographically least tuple of deleted labels. This is a deterministic selection heuristic, not an exact optimization of ordinary cover.
* Retain the complete parent, all selected graphs, every selected deletion set, inherited weights, and old-packing survival/overlap diagnostics. Calibrate the operator on a twelve-cycle with its six even labels deleted; the result is a six-cycle with mass six and unchanged gap one.
* Evaluate exact ordinary primal and dual LPs for the parent and selected graphs. Retain each graph and every successive positive-support restriction, reoptimizing until a positive support is reached. One separate stage has a 60-second deadline and at most forty paired primal/dual LP evaluations; a limit leaves remaining stages explicitly unfinished. No new independent set is selected after seeing an LP result.
* Independently reconstruct the selected shortcuts, validate their girths and rational certificates, and compare actual-girth gaps. A negative result concerns only the selected graphs and recorded support chains, even if independent-set enumeration finishes. It does not exclude all shortcuts of the parent.

The full counterexample objective in [ENTRY](../ENTRY.md) is unchanged. A rational cover meeting its actual-girth threshold requires the usual independently checked support, integer expansion and final graph acceptance. No necessary pattern, circulant seed, row-equality restriction, or positive-optimum requirement is added to this diagnostic. A failed outcome will not automatically select another parent or a larger subset budget.
