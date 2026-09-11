# Critical transversals constrain global ownership

Fix a square incidence system with nonempty rows \(H_i\). A bijection assigns row \(H_i\) to each vertex as its outgoing neighborhood. Fix a target girth \(g\ge2\). The previous small-transversal filter used sets meeting every row with size less than \(g\): such a set forces a cycle shorter than \(g\) under every ownership.

There is a further necessary condition at size exactly \(g\). Call such a transversal \(T\) critical. Every ownership of girth at least \(g\) must induce **exactly a directed \(g\)-cycle** on \(T\). Consequently, for every \(u\in T\), the row owned by \(u\) must intersect \(T\) in exactly one vertex.

## Proof

Since \(T\) meets every abstract row, every vertex of the induced graph on \(T\) has an outgoing neighbor in \(T\). Following outgoing arcs gives a directed cycle of length at most \(|T|=g\). The girth hypothesis forces this cycle to span all of \(T\).

Any additional internal arc \(u\to v\) would close with the return path from \(v\) to \(u\) along that spanning directed cycle. If the arc is not already the cycle successor, the return path has length at most \(g-2\), creating a cycle of length at most \(g-1\). A loop is forbidden as well. Thus the spanning cycle contains every internal arc, proving the condition.

For any verified collection \(\mathcal T\) of critical transversals, a necessary owner domain is therefore

\[
D(u)=\{i:u\notin H_i,\quad |H_i\cap T|=1
\text{ for every }T\in\mathcal T\text{ containing }u\}.
\]

No target ownership exists if a set \(U\) of owners satisfies

\[
\left|\bigcup_{u\in U}D(u)\right|<|U|.
\]

This is a direct pigeonhole certificate: distinct owners would need distinct rows from too small a union. Completeness of the transversal collection is unnecessary for such an exclusion. Conversely, a perfect matching of these domains proves only that the necessary unary restrictions can coexist. It does not prove that the induced successor relations form cycles of the required length or that the full graph has the desired girth.

## Strict control

The four-row system

~~~text
H0 = {1}
H1 = {0}
H2 = {3}
H3 = {0,1,2}
~~~

has no transversal of size at most two, and it admits a loopless row assignment. Thus neither the original girth-three transversal filter nor initial matching rejects it. Its critical transversal \(T=\{0,1,3\}\) does reject it. Row \(H_3\) can only be owned by vertex 3 without a loop, but it meets \(T\) twice. The filtered domains contain only rows 0, 1 and 2 for all four owners, giving a Hall deficiency of one. Every loopless ownership therefore has a digon. This is a strict control for the new filter, not a counterexample to CH.

The [checker](critical_transversal.py) validates the lemma on all 2,401 loopless digraphs on four vertices with no empty outgoing row, using both independent girth algorithms. It checks every applicable critical transversal at target girths two through four, all resulting necessary owner inclusions, and all 24 assignments of the strict control. The [record](critical_transversal_result.json) preserves the exact counts and Hall witness.

## Application to the current system

The [50-point incidence system](direction_duality_result.json) has no transversal of size at most eleven by the previous checked gate. The new [size-twelve query](critical_transversal_seed.json), using the unchanged independently reviewed cardinality encoder, also returned **UNSAT with a checked DRAT proof**. Its solver took 0.943298 seconds. Full compressed CNF and proof are retained.

Thus there is no critical transversal of size twelve to use in this particular application. The proposed collection and Hall-pruning phase was not run. This is a limitation of this filter on the frozen matrix, not an exclusion of its girth-twelve ownerships and not a reason to repeat the previous girth-six timeout. The matrix's integer transversal number is at least thirteen; its exact fractional value remains \(75/7\). No new graph or counterexample was obtained.

The root [audit](../output/critical-transversal-check.json) binds the source, finite controls, regenerated target formula and independently rechecked proof. The saved query's filename records its intended role as a possible first transversal; its actual terminal status is UNSAT and contains no seed witness.
