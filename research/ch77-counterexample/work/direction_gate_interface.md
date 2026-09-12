# Complete reset gate and mixed return

This interface was developed while testing whether shared acyclic routes can save outgoing covering mass. It gives an exact way to certify **all** returns, including paths using several different reset gates. It does not supply a cover improvement. The separate [construction proposal](direction_gate_proposal.md) records the concrete sharing ideas and their unresolved support loss; no gate graph search was selected in this batch.

## Definition

Let \(B\) be a finite directed acyclic graph on \(V\). For each \(i\in\{1,\ldots,k\}\), choose nonempty exit and entry sets \(E_i,S_i\subseteq V\). Form the Boolean union

\[
G=B\cup\bigcup_{i=1}^k(E_i\times S_i).
\]

Every permitted pair gives one arc, even when several terms contain it. The rectangles can overlap each other and the arcs of \(B\). For the loopless CH application require \(E_i\cap S_i=\varnothing\) for each gate. The theorem below also handles loops, which then have length one.

Let \(d_B(S,E)\) be the minimum length of a \(B\)-path from a member of \(S\) to a member of \(E\), permitting length zero; put \(d_B(S,E)=\infty\) when no such path exists. Define the gate transition matrix

\[
D_{ij}=1+d_B(S_i,E_j).
\tag{1}
\]

Finite entries are positive integers. A transition \(i\to j\) means: after using gate \(i\), follow an acyclic path to an exit of gate \(j\), then take its reset arc.

## Exact return theorem

**Theorem.** The directed girth of \(G\) equals the minimum total weight of a directed simple cycle in the gate graph with weights \(D_{ij}\). Diagonal loops are included. Both sides are infinite when their respective graph is acyclic.

**Proof.** Take any directed cycle of \(G\). At least one of its arcs lies outside \(B\), because \(B\) is acyclic. Label each arc outside \(B\) by any reset rectangle containing it, and leave the other arcs unlabeled. Between consecutive reset arcs labeled \(i\) and \(j\), the cycle follows a path in \(B\) from \(S_i\) to \(E_j\). That path and the following reset arc have length at least \(D_{ij}\). The labels therefore give a gate closed walk of weight at most the graph cycle's length. A positive weighted closed walk contains a simple gate cycle of no greater weight.

Conversely, take a finite weighted gate cycle. For each transition \(i\to j\), choose a shortest \(B\)-path from \(S_i\) to \(E_j\). These choices may have different endpoints within the same entry or exit set. Completeness of \(E_j\times S_j\) joins the end of the incoming path to the start of the outgoing path at gate \(j\). Stitching all these paths and reset arcs gives a positive closed walk in \(G\) whose length is exactly the gate cycle's weight. It contains a directed simple graph cycle of no greater length. The two inequalities prove equality, and the constructions prove the simultaneous acyclic case. ∎

The proof needs neither unique reset labels nor disjoint paths. In particular, checking only \(D_{ii}\), only pairs of gates, or the length of each private route is insufficient when \(k\ge3\). All simple gate cycles must be considered. Their count depends on the number of gates, while the distance computation still depends on the full acyclic network.

## Exact degree and covering interface

The degree count is a union count:

\[
d_G^+(v)=d_B^+(v)+
\left|\left(\bigcup_{i:v\in E_i}S_i\right)\setminus N_B^+(v)\right|.
\tag{2}
\]

For nonnegative weights \(x\), the corresponding covering demand is

\[
\sum_{u\in N_B^+(v)\,\cup\,\bigcup_{i:v\in E_i}S_i}x_u\ge1.
\tag{3}
\]

Repeated destinations must not be counted more than once. A distance matrix alone proves neither (2) nor (3). In particular, summing separate gate masses overstates the available outgoing mass at an owner that belongs to overlapping exit sets.

Full independent-vertex blowups preserve the complete reset relations and the girth. Induced vertex restrictions also preserve the form, after intersecting every entry and exit set with the retained support and discarding empty gates. Distances and actual girth must then be recomputed. Arbitrary deletion of reset arcs can destroy completeness, in which case (1) need not describe the actual return problem.

This interface does not by itself restrict the full graph problem: any finite digraph can be represented with \(B\) empty and one singleton-tail gate \(\{v\}\times N^+(v)\) for each nonempty row. Its value for a construction comes from a concrete small gate system and an independently established covering saving, not from that universality.

## One-gate control

The simplest version cannot save enough mass. Suppose \(G=B\cup(E\times S)\) is finite, loopless, and has minimum outdegree at least \(r\ge1\). Write \(g=g(G)\). Then

\[
|V(G)|\ge |S|+(g-1)r\ge gr.
\tag{4}
\]

To prove this, a sink of \(B\) must lie in \(E\), because every \(G\)-row is nonempty. Its outgoing neighborhood is exactly \(S\), so \(|S|\ge r\). The return theorem gives \(g=1+d_B(S,E)\). For \(0\le t\le g-1\), let \(R_t\) be the vertices reachable from \(S\) in at most \(t\) steps in \(B\). For \(t\le g-2\), the set \(R_t\) avoids \(E\). Choose its topologically last vertex. All its at least \(r\) outgoing neighbors lie in \(B\), outside \(R_t\), and inside \(R_{t+1}\). Hence each difference \(R_{t+1}\setminus R_t\) has at least \(r\) vertices. Start from \(|R_0|=|S|\) and sum these \(g-1\) differences to obtain (4).

The same argument excludes the ordinary-cover target for the one-gate class, including any feasible induced support. Given a rational cover on its positive support \(H\), clear denominators and take the complete positive blowup. It remains a one-gate graph, has order \(m\sum x_v\), minimum outdegree at least \(m\), and girth \(g(H)\). Equation (4) gives \(\sum x_v\ge g(H)\). Rational optima exist for each finite feasible cover problem, so \(\tau(H)\ge g(H)\). This conclusion also applies when several displayed gates collapse to one rectangle, for example when they have a common entry set.

This is a calibration obstruction. It does not establish a bound of this form for multiple distinct gates or select a catalogue of their nearest variations.

## Review and decision

The root derived the exact return identity while an independent constructive contributor developed a sharing proposal. A separate reviewer checked both directions of the proof, Boolean overlaps, zero-length paths, the loop convention, the degree union formula, and the one-gate bound. Root checked the weighted transfer by support restriction and complete blowup. These are symbolic proofs; no graph generation, optimizer, or finite theorem checker was run for this note.

The completed finite experiment instead uses the [geometry proposal](direction_geometry.md): its fixed instance provides a concrete high-degree test of individual versus mixed returns. The gate interface remains available for a future complete proposal that explains its remaining covering loss. Neither a small gate matrix nor the fact that a network is noncirculant supplies such a gain by itself.
