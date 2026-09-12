# Joint return constraints and covering weights

A free adjacency matrix and a continuous covering vector can be optimized together without a fixed neighborhood system, cyclic labeling or denominator bound. The exact formulation below permits every graph on at most a prescribed number of vertices. Its continuous relaxation, however, has only the trivial loopless covering bound, even after all short-cycle edge cuts and strong-connectivity cuts are added. This identifies a computational limitation; it does not predict the outcome of a bounded discrete trial.

This note follows the [current direction](direction.md), which retires the fixed incidence and projective families. It introduces no neighboring family or target run. The lead has separately selected an unanchored girth-four adjacency/weight diagnostic; that experiment uses explicit cycle constraints rather than the optional rooted potentials developed here.

## Exact joint formulation

Fix an order bound \(m\ge3\) and target girth \(g\ge3\). For each ordered pair \(u\ne v\), let \(a_{uv}\in\{0,1\}\) indicate an arc. Diagonal entries are zero. Choose continuous weights \(0\le x_v\le1\), and variables \(z_{uv}\) satisfying

\[
0\le z_{uv}\le x_v,\qquad
z_{uv}\le a_{uv},\qquad
z_{uv}\ge x_v+a_{uv}-1.
\tag{1}
\]

For binary \(a_{uv}\), these inequalities are exactly \(z_{uv}=a_{uv}x_v\). Impose \(\sum_{v\ne u}z_{uv}\ge1\) for every owner \(u\), and minimize \(\sum_v x_v\). Clipping any covering coordinate above one to one preserves feasibility, so the upper bound on \(x\) loses no covering optimum.

One compact, exact way to impose girth is to give every root \(s\) continuous potentials

\[
p_s(s)=0,\qquad 1\le p_s(v)\le g-1\quad(v\ne s),
\]

and require, for every \(u\ne v\),

\[
\begin{aligned}
p_s(v)&\le p_s(u)+1+(g-2)(1-a_{uv}) &&(s\ne v),\\
p_v(u)&\ge1+(g-2)a_{uv}.&&
\end{aligned}
\tag{2}
\]

If a directed cycle of length \(\ell<g\) started at \(s\), its first \(\ell-1\) arcs would give potential at most \(\ell-1\) at the predecessor of \(s\). The return arc requires that potential to be \(g-1\), a contradiction. Conversely, for any graph of girth at least \(g\), shortest distances from each root, capped at \(g-1\), satisfy (2); an unreachable vertex receives \(g-1\). The return inequality holds because any shorter root-to-predecessor path would close a forbidden cycle. Thus real potentials suffice, and the formulation covers every allowed adjacency.

Zero weights cause no loss of the counterexample implication. Restricting a feasible graph to its positive support retains every remaining owner's covering demand and cannot shorten the girth. At fixed binary adjacency the remaining constraints form a rational linear program, so a feasible target admits rational weights. A rational vector of total \(t\le g-1\), cleared to denominator \(q\), gives an expansion with \(N=qt\), minimum outdegree at least \(q\), and girth at least \(g>\lceil N/q\rceil\). Conversely, a graph on fewer than \(m\) positive owners can be padded with zero-weight sources copying a covered original row, with no incoming arcs to the new vertices. This preserves all demands and girth. No strong-connectivity or positive-indegree restriction is needed for that embedding.

## Tight-row normalization of the global optimum

When the adjacency is fully free, replacing every covering inequality by

\[
\sum_{v\ne u}z_{uv}=1
\tag{3}
\]

preserves the optimum over all graphs of order at most \(m\). This is a statement about the free graph problem, not every fixed adjacency.

The [tight-row normalization proof](direction_joint_tight.md) gives the full support-reduction and zero-source-padding argument, its optional positive-dual consequence, and a fixed-graph countercontrol where equality is impossible. This normalization leaves the weak relaxation below unchanged.

## Sharp weakness of the continuous relaxation

Replace the arc integrality by \(0\le a_{uv}\le1\). For every \(m\ge3\) and \(g\ge3\), set

\[
\alpha=\frac1{m-1},\qquad
a_{uv}=x_v=z_{uv}=\alpha\ (u\ne v),\qquad
p_s(v)=1+(g-2)\alpha\ (s\ne v).
\tag{4}
\]

All diagonal arc, product and root-potential entries remain zero. Every row sum is exactly one. The product inequalities hold, and the return potential inequality is tight. The only nontrivial forward potential check is at \(s=u\), where it reduces to \(\alpha\le1-\alpha\), true for \(m\ge3\). The no-digon inequality \(a_{uv}+a_{vu}\le1\) also holds.

Every simple cycle edge inequality \(\sum_{e\in C}a_e\le|C|-1\) is satisfied: for \(|C|=\ell\ge2\), its left side is \(\ell/(m-1)\le\ell-1\). Every nontrivial directed cut has value \(|S|(m-|S|)/(m-1)\ge1\), so all usual strong-connectivity cut inequalities hold as well. This remains a fractional point, not a graph or ownership.

Summing the row demands and using \(z_{uv}\le x_v\) gives

\[
m\le\sum_u\sum_{v\ne u}z_{uv}\le(m-1)\sum_vx_v.
\]

Thus the relaxed optimum is exactly \(m/(m-1)\), attained by (4), with either inequalities or the normalized equalities (3). For the planned order-ten, girth-four diagnostic this is \(10/9\), far below the counterexample threshold three. The result cautions against interpreting this relaxation as meaningful progress toward high-girth feasibility. It does not veto a bounded integer search or establish its difficulty empirically.

## One exact control and scope

The four-state graph

\[
N^+(0)=\{1\},\quad N^+(1)=\{2\},\quad
N^+(2)=\{0,3\},\quad N^+(3)=\{1\}
\]

has girth three. The positive, nonuniform vectors \(x=y=(1/2,1,1,1/2)\) satisfy \(Ax=\mathbf1\) and \(A^Ty=\mathbf1\), certifying optimum three. The supplied optimizer is not claimed unique. Its denominator-two expansion has six vertices, exact outdegree two, girth three, rational target gap one and integer target slack two. This is a calibration, not a counterexample or benchmark improvement.

[direction_joint.py](direction_joint.py) and [direction_joint.json](direction_joint.json) check that graph, its exact primal/dual and rooted potentials, its expansion, and one arithmetic instance of (4). They make no solver call or target graph trial. All mathematical statements above follow from the displayed arguments; no external theorem or unrecorded software claim is used. Reproduce from the research unit with:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_joint.py
~~~
