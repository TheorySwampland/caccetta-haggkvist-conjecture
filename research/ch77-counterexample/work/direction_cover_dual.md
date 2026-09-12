# Exact separation by outgoing-cover dual certificates

## Status and source

This note proves a graph-specific separation rule for globally variable adjacency and ordinary outgoing cover. It is mathematical preparation for the proposed Boolean diagnostic on ten labels, with girth at least four and strict covering threshold `10/3`. No model, graph-generation call, optimizer, or computational control is executed for this note. A separate protocol must specify any actual diagnostic and its resource and acceptance rules.

The earlier [joint continuous-cover formulation](direction_separation.md) already allowed every off-diagonal adjacency, real covering weights without a denominator cap, zero weights and sources. Its product constraints were exact at binary adjacency, and its global tight-row normalization preserved attainable thresholds. Those features are prior work here. The present change is to learn constraints on adjacency from exact covering-dual failures, while keeping forbidden short cycles as hard graph constraints.

The methodological source is Hooker and Ottosson's author-hosted [*Logic-Based Benders Decomposition*](https://johnhooker.tepper.cmu.edu/benders2.pdf), dated November 1995 and revised November 2000. Section 2 explains how a subproblem's rejection proof can identify other master assignments for which the same proof remains valid. Hooker's [author bibliography](https://johnhooker.tepper.cmu.edu/papers.html) associates the work with *Mathematical Programming* 96 (2003), 33–60. The inspected source section supplies that framework; the graph-cover formulas and their proofs below are derived here. No novelty or general performance claim is made.

## Graph and covering problem

Fix a label set `V={0,...,n-1}`, with `n>=2`. An adjacency matrix `E` has entries in `{0,1}`, zero diagonal and at least one outgoing arc in every row. All eligible arcs remain free unless the declared graph domain says otherwise. To require girth at least `g`, forbid every directed simple cycle of length `k<g` by

\[
\sum_{(i,j)\in C}E_{ij}\le |C|-1.
\tag{1}
\]

Together with sinklessness and the zero diagonal, the complete family (1) gives precisely the stated graph condition. The graph is finite and sinkless, so it has a directed cycle and finite actual girth.

Define its ordinary outgoing-cover optimum by

\[
\tau(E)=\min\{\mathbf1^{\mathsf T}x:Ex\ge\mathbf1,\ x\ge0\}.
\tag{2}
\]

Every owner row remains present, including a row whose owner's covering coordinate is zero. Clamping a coordinate of `x` above one to one preserves feasibility: every row using that coordinate still receives at least one, and other rows are unaffected. Thus imposing `x<=1` does not change (2), but the uncapped form has the simple dual

\[
\tau(E)=\max\{\mathbf1^{\mathsf T}y:E^{\mathsf T}y\le\mathbf1,\ y\ge0\}.
\tag{3}
\]

The primal is feasible at `x=1` because there are no empty outgoing rows. The dual is feasible at zero. For each owner `i`, choose an outgoing destination `j`; its dual capacity inequality implies `y_i<=1`. Hence the dual feasible set lies in `[0,1]^n`. Both optima are finite and attained, and ordinary linear-programming strong duality gives (3). Since all constraint coefficients are rational, rational optimal primal and dual certificates exist.

For any feasible primal and dual pair, the directly checkable weak-duality proof is

\[
\mathbf1^{\mathsf T}y
\le y^{\mathsf T}Ex
=x^{\mathsf T}E^{\mathsf T}y
\le\mathbf1^{\mathsf T}x.
\tag{4}
\]

Rational nonnegativity, all primal rows, all dual columns and equal objective values certify an optimum without trusting a numerical solver status. A feasible primal already suffices for acceptance below the requested threshold; a sufficiently large feasible dual already suffices for rejection. Neither certificate needs to be optimal merely to justify its respective conclusion.

## Dual-cut theorem

Let `E` be a queried graph and let `y>=0` satisfy `E^T y<=1`. There are two threshold conventions:

| Required covering gate | A rejecting dual certificate |
| --- | --- |
| `tau(E)<=B` | `sum(y)>B` |
| `tau(E)<T` | `sum(y)>=T` |

Here `B` and `T` are fixed rational thresholds. In either case, every future adjacency `E'` satisfying the required gate must obey

\[
\boxed{\quad
\bigvee_{j\in V}\left[\sum_{i\in V}y_iE'_{ij}>1\right].
\quad}
\tag{5}
\]

**Proof.** If every column load were at most one, the same vector `y` would be dual-feasible for `E'`. Weak duality would give `tau(E')>=sum(y)`, contradicting the required inclusive or strict gate with the respective rejection inequality in the table. Therefore at least one column must violate the old dual capacity. This is an OR over all destinations. No column is removed because it was empty or had zero covering weight in the queried graph. ∎

Write the rational certificate as `y_i=a_i/D`, with integers `a_i>=0` and `D>=1`. Since `E'` is binary, (5) is exactly

\[
\boxed{\quad
\bigvee_{j\in V}\left[\sum_{i\in V}a_iE'_{ij}\ge D+1\right].
\quad}
\tag{6}
\]

The threshold is `D+1`, including for strict covering acceptance. A column load equal to one does not violate dual feasibility. The strict versus inclusive distinction occurs in the rejection test on `sum(y)`, not in a different column threshold. Clearing a certificate's denominators imposes no fixed denominator on future covering vectors.

The queried graph fails every disjunct of (5). Every subgraph on the same labels also fails, because deleting arcs can only reduce these nonnegative column loads. Thus one cut excludes the queried adjacency and all its subgraphs, including any sinkless members of that collection. It can also exclude unrelated rewired graphs for which the same packing remains feasible. Future rows, incoming degrees, destinations and covering supports otherwise remain free.

A cut says that one particular excessive packing must be broken. Satisfying it does not supply a new covering vector or prove that the full covering gate has been reached. Different feasible dual certificates can produce different cuts; no universal dominance between those choices is asserted.

## Completeness and finite termination

Consider all cuts (5) arising from nonnegative rational vectors whose sums meet the applicable rejection test. Every graph satisfying the covering gate satisfies every such cut. Conversely, if a sinkless graph fails the gate, an attaining rational dual optimum from (3) supplies a rejecting vector that is feasible for that graph. The graph fails its associated cut. Therefore the complete family characterizes the covering gate exactly on the declared binary adjacency domain.

It is enough to use vectors in `[0,1]^n`, since the rejecting optimal vector for each sinkless graph already lies there. An implemented procedure need not list this rational family in advance. It can alternate:

1. Obtain a complete adjacency satisfying the graph constraints and all retained cuts, or establish that the exact master is infeasible.
2. Produce an exact primal certificate meeting the covering gate, or an exact dual certificate rejecting it.
3. In the latter case retain the corresponding cut (6), which removes the queried adjacency, and return to the master.

If the master and covering oracle are complete, this process terminates after finitely many rejected adjacencies: each rejection removes the current binary graph permanently, and the fixed-label adjacency set is finite. At termination it supplies a qualifying graph and cover, or an exhausted declared graph domain. The argument uses neither a fixed covering denominator nor a bound on the number of distinct rational dual vectors.

This is a finite completeness statement, not a useful worst-case running-time bound. A partial cut family remains a relaxation of the cover gate. An interrupted master, an uncertified LP return, incomplete cycle constraints, or a time limit cannot be promoted to exhaustion. Any computational exclusion requires independent validation of the master encoding, all cuts and its final infeasibility proof. The result would concern only the stated order and graph conditions, not all graphs in the mother-conjecture problem.

## Positive support and zero-source padding

Suppose `x` is a feasible cover of `E` and let `S={j:x_j>0}`. Every row has a destination in `S`, because its outgoing covering sum is at least one. For each surviving owner `i in S`, deleting destinations outside `S` removes only zero contributions. Therefore the induced graph `E[S]` is sinkless and has feasible cover `x|S`, with

\[
\tau(E[S])\le\sum_{j\in S}x_j.
\tag{7}
\]

Its actual girth is at least that of `E`, because deleting vertices creates no cycle. If `x` is optimal, (7) gives `tau(E[S])<=tau(E)`; equality is not asserted. Deleted owner rows may have imposed additional demands on the full graph.

Conversely, let `H` be any sinkless graph on `m<=n` labels with a feasible covering vector. Choose one old outgoing row. Add `n-m` new vertices, each with that same outgoing row into the old labels, and give them weight zero. Retain the old adjacency and add no incoming arc to a new vertex. The new vertices are sources, their covering demands duplicate an existing demand, and they lie on no directed cycle. Thus padding preserves actual girth.

Padding also preserves the optimum exactly. An optimal old cover extended by zeros is feasible for the padded graph, giving an upper bound `tau(H)`. Conversely, every padded cover restricts to a feasible cover on the old labels; its mass there is at most its full mass. Hence every padded cover has mass at least `tau(H)`, proving

\[
\tau(\operatorname{pad}_n H)=\tau(H),
\qquad g(\operatorname{pad}_n H)=g(H).
\tag{8}
\]

Consequently, with zero weights and arbitrary source rows permitted, a fixed `n` domain covers existence on all smaller orders as well. This source-padding argument does not establish the corresponding statement under added requirements of positive incoming degree, strong connectivity, fixed incoming balance or full positive covering support. No impossibility claim under those other conditions is inferred. The cuts themselves retain all `n` row demands and all `n` destination columns.

## Exact four-cycle control

Take the directed cycle `0->1->2->3->0`. Its four singleton outgoing demands force each covering coordinate to be at least one. The primal and dual vectors both equal `1`, so its exact optimum is four.

For the inclusive threshold `B=3`, or the strict threshold `T=10/3`, this dual is rejecting. It has `D=1`, and (6) becomes

\[
\bigvee_{j=0}^{3}\left[\operatorname{indeg}(j)\ge2\right].
\tag{9}
\]

Every relabeling of the directed four-cycle fails (9). Hence this one cut is stronger than excluding just the queried Boolean assignment. With four labels, sinklessness and girth at least four already force a directed four-cycle: a shortest cycle uses all four labels, and each additional chord creates a digon or triangle. This gives a completely analytical negative control without enumeration or a solver.

To exercise the ten-label interpretation, pad the cycle by six sources as in (8), and set `y=1` on the four cycle owners and zero on the six sources. It remains a feasible dual of sum four. Its cut requires some destination, including any of the new labels, to be shared by at least two of those four owners' outgoing rows. This is a precise requirement to break four disjoint weighted demands, with no prescribed replacement arcs.

The cut is not sufficient. For example, the known ten-label graph whose row `i` contains the next three positions modulo ten passes that overlap requirement. It has girth four: three steps can advance at most nine positions, while increments `3,3,3,1` give a four-cycle. Uniform primal and dual weights `1/3` certify exact cover `10/3`. It therefore fails both `tau<=3` and `tau<10/3` despite passing this first four-cycle cut. This is a symbolic control comparison, not a newly generated graph or a proposed construction parent.

## Limit of the natural selector relaxation

The exact Boolean disjunction (6) can be represented with binary selectors `s_j` by

\[
L_j(E'):=\sum_i a_iE'_{ij}\ge(D+1)s_j,
\qquad\sum_js_j\ge1.
\tag{10}
\]

For binary adjacency and selectors, this is equivalent to (6). The following calculation concerns the particular continuous relaxation of (10), obtained by allowing `0<=s_j<=1`; it makes no claim about all Boolean encodings or stronger convex-hull formulations.

At order ten, retain the earlier product-model fractional point

\[
E'_{ij}=z_{ij}=\frac19\quad(i\ne j),\qquad
x_j=\frac19,\qquad E'_{ii}=0.
\tag{11}
\]

It satisfies every relaxed product inequality, every unit row equality, and all digon and triangle inequalities from the [earlier formulation](direction_separation.md#information-gained-and-stopping-gate). Its objective is `10/9`.

Now take any learned cut whose dual came from a sinkless graph. As proved above, `0<=y_i<=1`, so `0<=a_i<=D`. Write `Y=sum(y)`. At (11),

\[
L_j=\frac{\sum_i a_i-a_j}{9}\le D,
\qquad\sum_jL_j=DY.
\tag{12}
\]

Choose `s_j=L_j/(D+1)`. Then every inequality in (10) is satisfied, each selector lies in `[0,1]`, and

\[
\sum_js_j=\frac{DY}{D+1}.
\tag{13}
\]

For inclusive `B=3`, every learned rejecting dual has `Y>3`, so (13) is greater than `3D/(D+1)>=3/2`. For strict `T=10/3`, it is at least `10D/(3(D+1))>=5/3`. Thus (11) survives every learned cut under this selector relaxation; each cut may use its own selectors.

In particular, merely appending (10) to that continuous relaxation does not remove the old `10/9` objective witness, even if all cuts are supplied. Summing the ten unit rows gives the matching lower bound `10<=9*sum(x)`, so the relaxed optimum remains `10/9`. This does not negate the exact Boolean cuts or their ability to forbid many discrete graphs. It rules out claiming that this natural selector formulation, by itself, repairs the earlier continuous relaxation gap.

## Comparison and remaining question

At binary adjacency, the earlier continuous product formulation already represented ordinary graph-cover feasibility exactly when using covering inequalities. Its additional tight-row normalization was equivalent for attainable thresholds across free graphs and supports, not for every fixed graph. The present oracle always evaluates the ordinary full-row covering problem (2). No claim of first introducing global adjacency, continuous weights, support deletion or denominator freedom is warranted.

A fixed integer-weight SAT model restricts the available scaled weights unless its denominator range is proved complete. Here the only integer coefficients introduced by (6) encode an already certified rational dual. They do not restrict the rational denominators of future primal covers. Conversely, changing how the gate is represented does not itself prove fewer solver decisions or faster convergence than either earlier formulation.

The concrete coupling is that every queried graph already satisfies the hard short-cycle condition, and each rejected cover produces a reusable weighted row-overlap obligation. Subsequent adjacency may change globally to meet those obligations. This addresses a different issue from decreasing a soft return objective while retaining short cycles. Whether this exact separation scheme yields useful complete graphs within a bounded Boolean diagnostic remains an empirical question.

The proposed strict `tau<10/3` gate at girth at least four compares with the selected ten-label reference; it is not a claim about the best covering ratio across all orders. If a returned graph has actual girth four, a cover of mass at most three meets the existing weighted mother-counterexample criterion; mass merely below `10/3` does not. Any greater actual girth must be evaluated with its own threshold and complete graph certificate. A qualifying weighted witness still needs the prescribed exact finite expansion or compact representation and independent acceptance. This mathematical note selects no execution and reports no graph, new benchmark or counterexample.
