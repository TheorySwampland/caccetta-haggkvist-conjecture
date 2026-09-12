# Indistinguishable token quotient

This construction shares outgoing targets by forgetting token labels. It is analytically excluded as a source of a Caccetta–Häggkvist counterexample in the full state space. A separate phase argument excludes restricted state spaces only under an explicit target-girth gate. No graph generation, solver run, or numerical search was performed.

## Construction

Fix integers \(R\ge2\), \(k\ge1\), and \(M>kR\). Use either all \(k\)-element multisets of \(\mathbb Z_M\), or all \(k\)-element subsets. The graph order is respectively \(\binom{M+k-1}{k}\) or \(\binom Mk\).

Put an arc \(A\to B\) exactly when the token occurrences can be matched so that every token advances clockwise by an integer in \(\{1,\ldots,R\}\). Different matchings define the same arc. The condition \(M>kR\) excludes loops; loop deletion is not part of the rule.

The intended gain is that many ordered configurations and many choices of token movement share one unordered destination. The loss is that a return need only restore the configuration up to a permutation of its tokens.

## Exact return

Set \(\Phi(A)=\sum_{a\in A}a\pmod M\), counting multiplicity. Along any arc its positive lifted increment lies between \(k\) and \(kR\). A closed walk of length \(\ell\) therefore has positive total displacement divisible by \(M\), which implies \(\ell kR\ge M\).

This lower bound is attained in both state spaces. Let

\[
L=\left\lceil\frac{M}{kR}\right\rceil,
\qquad
a_i(t)=\left\lfloor\frac{(iL+t)M}{kL}\right\rfloor,
\qquad
A_t=\{a_i(t)\bmod M:0\le i<k\}.
\]

Because \(R\ge2\) and \(k<M\), one has \(L\le\lfloor M/k\rfloor\). Consequently \(1\le M/(kL)\le R\), so each token advances by either the floor or the ceiling of \(M/(kL)\), an allowed step. The token residues stay distinct: consecutive lifted positions differ by at least \(\lfloor M/k\rfloor\), and the last minus the first is at most \(M-\lfloor M/k\rfloor<M\). Finally \(A_L=A_0\) by cyclic reindexing. An earlier repeated configuration would contradict the lower bound.

Thus the directed girth is exactly \(L\). All displayed states are distinct-token states, so the realization applies without relying on repeated tokens. The assumed \(M>kR\) gives \(L\ge2\); no claim about the result of deleting loops when \(M\le kR\) is needed.

For a required girth of at least \(g\), the full construction therefore needs and suffices to have

\[
M>(g-1)kR.
\]

## Weighted obstruction

Define the ordinary weighted cover by

\[
\tau(G)=\inf\left\{\sum_B w_B:w_B\ge0,\quad
\sum_{B\in N^+(A)}w_B\ge1\ \text{for every }A\right\}.
\]

For both full state spaces,

\[
\tau(G)\ge\frac MR.
\]

For multisets, sum the cover constraints for the \(M\) coincident configurations \(A_x=\{x,\ldots,x\}\). Their successors are precisely the multisets supported in the length-\(R\) window \(\{x+1,\ldots,x+R\}\). Any target belongs to at most \(R\) such windows, as seen by fixing any one of its occupied positions. Hence \(M\le R\sum_Bw_B\).

For subsets, use the \(M\) packed configurations \(A_x=\{x,x+1,\ldots,x+k-1\}\). Put \(S=R+k-1<M\). Their successors are exactly the \(k\)-subsets of \(\{x+1,\ldots,x+S\}\): after unwrapping this window, the increasing matching gives token displacements between \(1\) and \(R\). In particular, each packed configuration has \(\binom{R+k-1}{k}\) successors.

To bound a target's multiplicity, let \(d_1,\ldots,d_k\) be its positive cyclic gaps, with sum \(M\), and put \(T=M-S\ge1\). The number of length-\(S\) windows containing this target equals

\[
m_B=\sum_{i=1}^k\max(d_i-T,0).
\]

Indeed, the complementary length-\(T\) window must lie inside an empty gap. If \(a\ge1\) gaps contribute, then

\[
m_B
=\sum_{\text{contributing }i}(d_i-1)-a(T-1)
\le M-k-(T-1)
=R.
\]

The bound is immediate if no gap contributes. Summing the packed-state constraints again gives \(M\le R\sum_Bw_B\). This argument uses consecutive distinct tokens, not coincident tokens.

Combining the exact girth and the cover bound gives

\[
\tau(G)\ge\frac MR>k(g-1)
\]

whenever the full graph has girth at least \(g\). This excludes the required \(\tau\le g-1\), including for positive integer blowups. It also excludes an unweighted counterexample, since assigning weight \(1/r\) to every vertex of a graph of minimum outdegree at least \(r\) gives \(\tau\le n/r\).

## Circular-phase extension

Let a nonempty sink-free graph have phases in \(\mathbb Z_M\), with every arc advancing phase by an integer in \(\{1,\ldots,K\}\), where \(K<M\). Duplicate phases are allowed. Then

\[
\tau\ge\frac MK.
\]

Choose one source representative at each occupied phase. Give it dual weight \(d/K\), where \(d\) is the clockwise gap to the next occupied phase; give all other vertices dual weight zero. For a target at phase \(q\), the possible representative predecessors within clockwise distance \(K\) form a consecutive block immediately before \(q\). Their forward gaps telescope to a distance at most \(K\), because \(q\) is itself an occupied phase. Thus the total dual weight entering any target is at most one, while the sum of dual weights is \(M/K\). Summing weighted cover constraints proves the bound. If the graph has a sink, the primal cover is infeasible instead.

Any nonempty vertex restriction or edge deletion of the token graph retains the phase \(\Phi(A)\), with \(K=kR\). Recompute the occupied-phase gaps after restricting. Therefore

\[
\tau\ge\frac{M}{kR}>g_{\mathrm{target}}-1
\qquad\text{if }M>(g_{\mathrm{target}}-1)kR.
\]

This excludes weighted feasibility at that explicit target threshold. It does not exclude a selected support whose actual girth is larger and for which \(M\le(g_{\mathrm{actual}}-1)kR\). The full-space bound \(\tau\ge M/R\) and the exact-girth realization do not automatically transfer after deleting their packed/coincident row states or their realizing cycle.

## Control and stopping rule

At \((M,k,R)=(64,1,21)\), the rule gives the standard \(64/21\) control with girth four. Forgetting the labels of two tokens at the same \(M,R\) creates the explicit digon

\[
\{0,32\}\longrightarrow\{16,48\}\longrightarrow\{0,32\},
\]

where every token advances by \(16\) on each step. To recover girth four in the full two-token construction requires \(M\ge127\); already at \(M=127\), the weighted bound is \(\tau\ge127/21>6\).

The stopping rule is analytic: do not generate or optimize this full family, or a restricted family at a target threshold satisfying \(M>(g_{\mathrm{target}}-1)kR\). Its target sharing is outweighed by permutation returns and the cover obstruction. Arbitrary induced supports outside this gate and general digraphs are not excluded.

The construction, exact return, both full-space cover arguments, and the circular-phase dual were independently checked by the `audit_token_quotient` research subagent on 2026-09-12. All arguments here are internal deductions; no external theorem or numerical evidence is used.
