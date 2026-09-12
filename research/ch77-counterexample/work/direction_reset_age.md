# Reset age construction

This is an exact analytic diagnostic of globally noninjective transition maps. It gives a strongly connected graph with seven different outgoing destinations at every vertex, indegrees ranging from one to 79, and directed girth twelve. Its order is far too large for a counterexample. The construction demonstrates safe merging under every mixed transition word, while its matched control and a failed coarse quotient identify the unresolved cost of retaining the return information. No graph generation, solver, or parameter search was run.

## Construction

Use tags in \(\mathbb Z_{12}\) and ages in \(\mathbb Z_{13}\). The vertex set is

\[
V=\{(t,x):t\in\mathbb Z_{12},\ x\in\mathbb Z_{13}^{12},\ x_t=0\}.
\]

For each \(i\in\{0,1,\ldots,6\}\), define \(T_i(t,x)=(u,y)\) by

\[
u=t+i\pmod {12},\qquad
y_u=0,\qquad y_j=x_j+1\pmod {13}\quad(j\ne u).
\tag{1}
\]

Put an arc from each vertex to each of its seven images. The tags of these images are distinct, so the graph is simple and exactly seven-outregular. An arc with \(i\ne0\) changes its tag. An arc with \(i=0\) changes every noncurrent age. Thus there are no loops. The order is

\[
n=12\cdot13^{11}=21\,505\,924\,728\,444.
\tag{2}
\]

The map \(T_0\) is a permutation. For \(i\ne0\), an output with tag \(u\) is in the image precisely when \(y_{u-i}=1\). The input age \(x_u\) is forgotten and can take any of thirteen values; all other input data are recovered from the output. Consequently each of these six maps has rank \(n/13\), with exactly thirteen preimages for every image vertex. This is actual merging of distinct source states, rather than a relabeling of permutation channels.

The indegree of a vertex \((u,y)\) is

\[
d^-(u,y)=1+13\left|\{i\in\{1,\ldots,6\}:y_{u-i}=1\}\right|.
\tag{3}
\]

The first term comes from \(T_0\); each other admissible predecessor tag contributes thirteen vertices. Both extrema, one and 79, occur.

## Every mixed return

Consider any transition word of length \(k<12\), starting at any vertex. Each step resets just one age coordinate, so at least one of the twelve coordinates is never reset. That coordinate increases by \(k\) modulo thirteen. Since \(1\le k<12<13\), it cannot return to its initial value. Thus every such word is fixed-point-free, including words mixing all seven maps in any order. The directed girth is at least twelve.

For equality, at tag \(t\) assign age \(a\) to coordinate \(t-a\pmod {12}\), for \(a=0,\ldots,11\). Applying \(T_1\) moves to the next tag and preserves this description. The twelve tags give a simple directed twelve-cycle. Therefore

\[
g=12.
\tag{4}
\]

Repeating \(T_0\) gives a simple thirteen-cycle through every vertex: the tag stays fixed and every other age advances by one. Since the graph has both a twelve-cycle and a thirteen-cycle, it has no homomorphism to a directed cycle of length greater than one. Its girth certificate is not a common unit phase on cyclic layers. The tag projection alone also fails to certify the girth, because \(T_0\) fixes every tag.

## Full recurrent support

The whole graph is one strongly connected component. Here is an explicit route from an arbitrary state to any prescribed target \((u,y)\).

First reach tag \(u+1\) using \(T_1\). Then visit each tag once in cyclic order,

\[
v_0=u+1,\ v_1=u+2,\ldots,\ v_{11}=u,
\]

using \(T_1\) to move between successive tags and using \(T_0\) to wait at a tag. Let \(\ell_j\in\{1,\ldots,13\}\) represent \(y_{v_j}-y_{v_{j+1}}\) modulo thirteen, for \(0\le j<11\). After moving from \(v_j\) to \(v_{j+1}\), wait \(\ell_j-1\) steps at \(v_{j+1}\). The gap between the final resets of these successive coordinates is then exactly \(\ell_j\).

At the end, the age of \(v_j\) is the sum of all subsequent gaps, which telescopes modulo thirteen to \(y_{v_j}-y_u=y_{v_j}\). Every coordinate has been reset during this route, so the initial ages have no effect. The target is reached exactly. Thus deleting transient states or choosing a sink component does not reduce (2).

Write \(\tau(V)\) for the ordinary full-state outgoing-cover minimum. Summing its \(n\) covering constraints and using (3) gives

\[
n\le\sum_{v\in V}d^-(v)w_v\le79\sum_{v\in V}w_v,
\qquad
\frac{n}{79}\le\tau(V)\le\frac{n}{7}.
\tag{5}
\]

The upper bound uses uniform weight \(1/7\). Even the lower bound is above \(2.7\cdot10^{11}\), whereas a girth-twelve fractional counterexample would require a feasible support with total cover at most eleven. Equation (5) concerns the complete state set only; it does not exclude arbitrary induced supports or later cover reoptimization on them.

## Matched control

Remove the reset from (1): use every \((t,x)\in\mathbb Z_{12}\times\mathbb Z_{13}^{12}\), change the tag to \(t+i\), and add one to all twelve ages. The condition \(x_t=0\) is no longer invariant and is not imposed. This control has thirteen times as many displayed states, and every map is a permutation.

Every coordinate difference \(x_j-x_0\) is invariant. Fixing the eleven differences gives exactly \(13^{11}\) components, each with 156 states. Within a component, write a state as \((t,a)\in\mathbb Z_{12}\times\mathbb Z_{13}\); its arcs are

\[
(t,a)\longrightarrow(t+i,a+1),\qquad i=0,\ldots,6.
\]

Each component is strongly connected. For example, a thirteen-step word using only \(i=0,1\) can preserve \(a\) and change the tag by any prescribed residue modulo twelve; subsequent \(i=0\) steps set \(a\). Each component has girth thirteen, since the second coordinate advances by one on every arc and thirteen repetitions of \(i=0\) form a cycle. It is seven-inregular and seven-outregular, so summing the covering constraints and using the uniform cover gives the exact value

\[
\tau(\text{one control component})=\frac{156}{7}.
\tag{6}
\]

The reset construction therefore gains a raw order factor of thirteen over the full control while joining previously separate behavior into an enormous recurrent graph and reducing the girth from thirteen to twelve. Its order and full-cover cost are much worse than those of one control component. The raw factor of thirteen is not a gain surviving component reduction. The two constructions are a matched change of transition rule, not an asserted graph quotient.

The actual-girth degree-seven reference is also decisive: the existing critical construction has 78 vertices at girth twelve and full cover \(78/7\), whereas (5) is vastly larger. At the control's girth thirteen, the corresponding critical order is 85 and cover \(85/7<156/7\). These are comparison formulas, not additional graph generations or renewed cyclic searches. No proper support optimum, higher support girth, or primitive fractional expansion has been computed for the reset graph.

## Exact compression failure

A tempting reduction records only whether an age is zero, one, or another residue, while retaining the tag. Give every noncurrent coordinate age two. One application of \(T_0\) changes those ages to three, leaves the current age zero, and leaves the tag fixed. Both endpoints have exactly the same coarse record. The existential quotient obtained by identifying equal records therefore has a self-loop.

This closes that particular compression: tracking only the reset and immediate post-reset classes loses the mixed-return certificate. It does not prove that every smaller representation is impossible. A useful correction would need to reduce the recurrent state or cover cost while retaining enough age information to prevent such false returns. No such correction or subsequent search is selected here.

## Status

This is a complete analytic construction and a negative diagnostic, not a CH counterexample or an improvement toward the required order. Six transition maps each merge thirteen source states, the indegree imbalance is real, and every mixed return is controlled. The remaining loss is the twelve modular age registers: the complete recurrent state set has the order (2) and the full-cover lower bound (5). The matched control and the explicit failed quotient prevent the merging factor from being reported as a construction gain.

An independent contributor checked the pointwise destination count, map ranks, indegree formula, fixed-point argument, both displayed cycle lengths, strong-connectivity route, control component decomposition, and coarse-quotient self-loop. These checks were symbolic; no graph instance was materialized.


The subsequent [quotient classification](direction_reset_congruence.md) closes all deterministic tag-retaining compression of the complete seven-action graph at girth twelve. The separate [support theorem](direction_reset_support.md) now closes ordinary subgraphs of the expanded reset family and fixed-parameter weighted supports of actual girth twelve through 23. Those stronger results do not follow merely from the full-row bound (5); their separate hypotheses and proofs are recorded there.
