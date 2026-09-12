# Hall obstruction for a shared cycle attachment

The outgoing-cover problem for the single-cycle attachment has an exact transport description: its dual is the old graph's packing polytope intersected with a finite family of Hall inequalities. Only inequalities involving at most \(g-2\) auxiliary destinations can push its optimum down to the fixed-girth CH threshold \(g-1\). A loss caused only by larger Hall sets cannot cross that threshold.

This is a necessary condition for a future counterexample construction, not a proof that the attachment family preserves CH in general. The condition still permits small Hall sets to remove every old packing above the threshold. No new graph scan is performed here.

## Setting

Use the construction and notation of [Shared cycle attachment](direction_shared_attachment.md). The finite old graph \(H\) has positive outdegree at every vertex. The auxiliary vertices are \(e_i\), indexed by \(\mathbb Z_g\), with \(g\ge2\). The outgoing rows of the attachment \(G\) are

\[
N_G^+(x)=N_H^+(x)\cup\{e_{a(x)}\},
\qquad
N_G^+(e_i)=N_H^+(f(i))\cup\{e_{i+1}\}.
\]

Constant old outdegree is unnecessary for the cover arguments below. Parent repetitions and repeated entry indices are allowed. Define

\[
\tau(D)=\min\left\{\sum_v w_v:w_v\ge0,\quad
\sum_{v\in N_D^+(u)}w_v\ge1\ \text{for every }u\right\}.
\]

The cover LP is feasible and finite. Its dual maximizes total row weight subject to total incoming row weight at each column being at most one. Positive outdegree bounds every individual dual row weight by one, so all the packing optima used below are attained.

All transport and threshold statements below hold for the displayed outgoing rows independently of girth. To interpret the threshold as a counterexample condition at girth \(g\), also assume that \(H\) has girth at least \(g\) and that the exact admissibility condition holds:

\[
1+d_H^+(f(i),x)+\delta(a(x),i)\ge g
\qquad(i\in\mathbb Z_g,\ x\in V(H)).
\tag{1}
\]

Here \(d_H^+\) is the shortest nonempty directed-walk length, including when its arguments agree. The existing return proof then gives actual girth exactly \(g\), because the auxiliary \(g\)-cycle remains.

## Exact dual projection

For each old row \(x\), let

\[
J_x=\{a(x)\}\cup\{i+1:f(i)=x\}\subseteq\mathbb Z_g,
\qquad
R_U=\{x:J_x\subseteq U\}.
\]

Every \(J_x\) is nonempty. Its elements are the possible auxiliary destinations of copies of old row \(x\): the original row is one copy, and every auxiliary row whose parent is \(x\) supplies another. The notation is a set, so repeated copies with the same destination contribute that destination only once.

Write the old packing polytope as

\[
P_H=\left\{z\ge0:\sum_{x:y\in N_H^+(x)}z_x\le1
\quad\text{for every }y\in V(H)\right\}.
\]

Then

\[
\boxed{\displaystyle
\tau(G)=\max\left\{\sum_x z_x:z\in P_H,\quad
z(R_U)\le |U|\ \text{for every }U\subseteq\mathbb Z_g\right\}.}
\tag{2}
\]

To prove the forward direction, take a feasible dual row weighting \(y\) on \(G\) and aggregate each auxiliary row into its old parent:

\[
z_x=y_x+\sum_{i:f(i)=x}y_{e_i}.
\]

The old-column constraints become exactly the constraints defining \(P_H\), and total dual weight is preserved. Each unit of aggregated weight at \(x\) is assigned to an auxiliary destination in \(J_x\). The constraint at auxiliary column \(e_j\) says that at most one unit is assigned to destination \(j\). All weight at rows in \(R_U\) must be assigned inside \(U\), giving \(z(R_U)\le|U|\).

Conversely, let \(z\in P_H\) satisfy these inequalities. Construct a flow network with capacity \(z_x\) from the source to old row \(x\), an unrestricted edge from \(x\) to each \(j\in J_x\), and capacity one from each destination \(j\) to the sink. Fractional Hall feasibility says that all row mass can be transported exactly when

\[
z(X)\le\left|\bigcup_{x\in X}J_x\right|
\qquad(X\subseteq V(H)).
\]

The displayed inequalities in (2) imply this condition: set \(U=\bigcup_{x\in X}J_x\), so that \(X\subseteq R_U\). Necessity follows by taking \(X=R_U\). This is also an immediate source-to-sink minimum-cut calculation. The empty set creates no condition because \(R_\varnothing=\varnothing\).

A feasible transport can be lifted to a weighting of the actual rows of \(G\): for each pair \((x,j)\), place its transported mass on any row copy with old parent \(x\) and auxiliary destination \(j\). Such a copy exists by the definition of \(J_x\). If there are several copies, any division among them works. Old-column loads equal those of \(z\), auxiliary-column loads are at most one, and total weight is preserved. LP duality proves (2).

In particular,

\[
\tau(G)=\tau(H)
\quad\Longleftrightarrow\quad
\text{some optimal packing of }H\text{ satisfies every Hall inequality.}
\tag{3}
\]

An arbitrary gain therefore has a precise cause: every optimal old packing is removed by at least one Hall inequality. This extends the directed-cycle parent control's equality proof without assuming that control's parent or entry condition.

## Cover loss

Let a feasible cover of \(G\) assign old weights \(h_x\) and auxiliary weights \(t_j\). Put

\[
S=\sum_xh_x,\qquad Q=\sum_jt_j,\qquad W=S+Q,
\qquad b_x(t)=\min_{j\in J_x}t_j.
\]

All copies of row \(x\) impose exactly the combined requirement

\[
h(N_H^+(x))\ge1-b_x(t).
\]

For any \(z\in P_H\) with total mass \(Z\), multiplying these requirements by \(z_x\) and using the old-column capacities gives

\[
W\ge Z+Q-\sum_xz_xb_x(t).
\tag{4}
\]

Define the Hall defect \(d_z(U)=z(R_U)-|U|\) and the level set \(U_s=\{j:t_j\ge s\}\). Integration of the nonnegative weights gives the exact identity

\[
\sum_xz_xb_x(t)-Q
=\int_0^\infty d_z(U_s)\,ds.
\tag{5}
\]

Indeed, \(b_x(t)\ge s\) is equivalent to \(J_x\subseteq U_s\). Thus any total-cover improvement against \(Z\) is bounded by the accumulated Hall defect of the auxiliary-weight level sets. This formula does not assume that \(z\) is optimal for \(H\).

## Threshold reduction

Retain only the Hall inequalities on small destination sets:

\[
P_{\mathrm{small}}=
\{z\in P_H:z(R_U)\le|U|\text{ whenever }|U|\le g-2\},
\qquad
T_{\mathrm{small}}=\max_{z\in P_{\mathrm{small}}}\sum_xz_x.
\]

Then, for every attachment with the displayed full outgoing rows,

\[
\boxed{\tau(G)\le g-1\quad\Longleftrightarrow\quad
T_{\mathrm{small}}\le g-1.}
\tag{6}
\]

One implication follows immediately from (2): \(\tau(G)\le T_{\mathrm{small}}\). For the other, the following quantitative statement proves more than strict threshold preservation. Suppose \(z\in P_{\mathrm{small}}\) has mass \(Z>g-1\), and put \(\Delta=Z-g+1>0\). Then

\[
\tau(G)\ge g-\frac{g-1}{Z}>g-1.
\tag{7}
\]

To prove (7), take an optimal cover. Its coordinates may be capped at one: a row containing a capped coordinate still receives weight at least one, and every other row is unchanged. Let \(a\) and \(b\) be the smallest and second-smallest auxiliary weights, counting multiplicity. For levels below \(a\), the Hall defect is \(Z-g=\Delta-1\). Between \(a\) and \(b\), there are exactly \(g-1\) destinations, so the defect is at most \(\Delta\). Above \(b\), every level set has size at most \(g-2\), so its defect is nonpositive. Ties simply make the corresponding interval empty. Equations (4) and (5) therefore imply

\[
W\ge Z-\Delta b+a.
\tag{8}
\]

The auxiliary row ending at an index where the minimum \(a\) occurs requires \(S+a\ge1\). Also \(Q\ge a+(g-1)b\). Consequently,

\[
W\ge1+(g-1)b.
\tag{9}
\]

Dropping the nonnegative \(a\) in (8) and minimizing the maximum of (8) and (9) over \(0\le b\le1\) gives their intersection at \(b=(Z-1)/Z\), proving (7). The argument includes \(g=2\), where the small-set family consists only of the empty set.

Thus a counterexample at the fixed threshold requires small Hall cuts to eliminate **every** old packing with total mass greater than \(g-1\). A defect involving only \(g-1\) destinations can produce a strict cover gain, but it cannot by itself cross the threshold.

There is also equality below the threshold: if \(T_{\mathrm{small}}\le g-1\), every feasible \(z\in P_{\mathrm{small}}\) automatically satisfies the omitted Hall inequalities, since \(z(R_U)\le\sum_xz_x\le g-1\le|U|\) whenever \(|U|\ge g-1\). Hence \(\tau(G)=T_{\mathrm{small}}\) in that regime.

## Admissibility strengthens the gap

Under (1), every immediate old neighbor of \(f(i)\) has entry index in \(\{i+1,i+2\}\). Writing \(A_j=a^{-1}(j)\), this gives

\[
N_H^+(f(j-1))\subseteq A_j\cup A_{j+1}.
\tag{10}
\]

For \(g=2\), the right side is all entry classes, which is consistent with the same statement. For larger \(g\), (10) follows by substituting \(d_H^+(f(i),x)=1\) into (1). No zero-length walk from a parent to itself is used.

Let \(k=\lfloor g/2\rfloor\). Choose a maximum independent set \(I\) of the undirected cycle on auxiliary indices containing an index where \(t_j=a\). Such a set has size \(k\); for \(g=2\), choose that single index. The sets \(A_j\cup A_{j+1}\), \(j\in I\), are pairwise disjoint. Therefore the corresponding old parent neighborhoods are disjoint, even when other parent rows repeat. Summing their auxiliary-row constraints gives

\[
S\ge k-\sum_{j\in I}t_j,
\qquad
W\ge k+\sum_{j\notin I}t_j
\ge k+(g-k)b.
\tag{11}
\]

Combining (8), with \(a\) dropped, and (11), and balancing at \(b=(Z-k)/(Z+1-k)\), proves

\[
\boxed{\displaystyle
\tau(G)\ge g-\frac{g-k}{Z+1-k}
=g-1+\frac{\Delta}{\lceil g/2\rceil+\Delta}>g-1.}
\tag{12}
\]

This applies to any small-Hall-feasible old packing of mass \(Z>g-1\), in particular to one attaining \(T_{\mathrm{small}}\). For the fixed girth-four diagnostic, \(Z=4\) gives \(\tau(G)\ge10/3\). The independently certified exact optimum of that diagnostic remains \(7/2\).

## Fixed diagnostic as a packing truncation

For the fixed base and attachment in [Shared cycle attachment](direction_shared_attachment.md), the destination sets are

\[
\begin{array}{c|cccccccc}
x&0&1&2&3&4&5&6&7\\\hline
J_x&\{0,1,2\}&\{2\}&\{2,3\}&\{2\}&\{0,3\}&\{3\}&\{0\}&\{0\}.
\end{array}
\]

The old optimal packing with unit weights on \(\{1,2,4,6\}\) has mass four. It satisfies every Hall inequality on at most two destinations. Its only positive Hall defect is

\[
U=\{0,2,3\},\qquad z(R_U)-|U|=4-3=1.
\]

The displayed optimal cover has \(t_0=t_2=t_3=1/2\) and \(t_1=0\). Equation (5) gives accumulated defect exactly \(1/2\), explaining the exact loss from four to \(7/2\). This is a large-set Hall loss of the type excluded from threshold crossing by (6).

The exact value also follows transparently from the projected packing. For an arbitrary old packing write

\[
u=z_0,\quad v=z_1,\quad B=z_2+z_3,\quad C=z_4+z_5,\quad D=z_6+z_7.
\]

The old-column constraints include \(u+v\le1\), \(u+D\le1\), \(B\le1\), and \(C\le1\). Hence its total mass is at most \(4-u\). The Hall inequality on \(U=\{0,2,3\}\) is \(v+B+C+D\le3\), so a packing surviving all Hall cuts has total at most \(3+u\). Together these give a maximum of \(7/2\).

That bound is attained by

\[
z=(1/2,1/2,1,0,1,0,1/2,0).
\]

A feasible transport sends \(z_0\) to destination one, \(z_1\) to destination two, half of \(z_2\) to each of destinations two and three, half of \(z_4\) to each of destinations three and zero, and \(z_6\) to destination zero. Destination loads are \((1,1/2,1,1)\), proving full Hall feasibility and the matching lower bound in (2).

## Limit and construction requirement

Admissibility does not automatically make an optimal old packing satisfy the small Hall inequalities. An explicit example takes \(g=4\) and \(H\) to be the disjoint union of directed four-cycles \(A=(a_0,a_1,a_2,a_3)\) and \(B=(b_0,b_1,b_2,b_3)\). Assign every vertex of \(A\) entry zero and every vertex of \(B\) entry two, and choose \(f=(b_0,b_0,a_0,a_0)\). For reachable targets in (1), \(\delta(a(x),i)\) is two or three and the nonempty distance is at least one; other targets are unreachable. Thus the attachment is admissible. The unique optimal old packing is \(z\equiv1\), with mass eight, but \(R_{\{0\}}=A\setminus\{a_0\}\) has mass three and violates a singleton Hall inequality. Here \(T_{\mathrm{small}}=\tau(G)=4\): the singleton cuts leave at most one unit on each cycle away from its named parent and at most one unit at each parent; those four units can be routed to the four distinct auxiliary destinations. A matching cover has \(t_0=t_2=h_{a_1}=h_{b_1}=1\) and all other weights zero.

The actionable requirement is consequently an optimization condition, not a condition on one arbitrary old optimum. A proposed threshold-crossing attachment must make the small Hall cuts reduce every packing above \(g-1\), while independently satisfying the exact return condition (1). The fixed gain does not do this. This document selects no next instance and performs no parent, entry, base, or support scan.

Every threshold statement here concerns the full outgoing rows of the displayed attachment and the fixed parameter \(g\). Deleting zero-weight vertices and reoptimizing a resulting graph may remove the auxiliary cycle and increase actual girth. These results do not exclude all such higher-girth positive supports, do not establish closure under support reduction, and do not settle the mother CH conjecture.

## Verification

The transport proof, layer-cake identity, threshold equivalence, and quantitative bound are finite analytical derivations. The fixed adjacency and its original rational certificates remain bound to the independent checker linked from [Shared cycle attachment](direction_shared_attachment.md); no discovery scan or LP was rerun for this note. On 2026-09-12, the independent child `hall_adversarial_review` rederived the transport and cover arguments and reviewed the complete note. It found no mathematical correction necessary, explicitly checking repeated row copies, finite attained optima, the \(g=2\) boundary, the fixed \(7/2\) transport, the two-cycle example, and the full-row scope limitation. That review performed no enumeration or solver execution.
