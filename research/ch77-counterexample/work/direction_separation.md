# Joint graph and continuous-cover optimization

The single unseeded pilot returned a fully verified graph but did not improve the benchmark. Exact support reduction gives \(C_7(1,2)\), with girth four and covering optimum \(7/2>10/3\). Its primitive expansion has seven vertices and outdegree two, so it satisfies the conjecture. This demonstrates complete graph discovery while changing adjacency, weights, and support together; it supplies no exclusion or competitive construction.

The scope differs from the earlier integer-weight order-17 model and the unweighted 21-vertex triangle target. It has no denominator cap, fixes no shortest cycle or row, permits zero weights and sources, and optimizes the covering objective.

## Exact formulation

For each distinct ordered pair among ten labels, choose a binary adjacency variable \(E_{uv}\). Continuous weights \(x_v\in[0,1]\) and products \(z_{uv}\in[0,1]\) satisfy

\[
z_{uv}\le E_{uv},\qquad z_{uv}\le x_v,\qquad
z_{uv}\ge E_{uv}+x_v-1.
\]

These three inequalities are exactly \(z_{uv}=E_{uv}x_v\) when \(E_{uv}\) is binary. Capping any covering weight at one preserves all row demands.

Zero weights give complete coverage of bases of order at most ten. Restrict a feasible graph to its positive support; conversely, pad a smaller supported graph by zero-weight sources copying a covered old row. No old vertex points to a new source, so padding adds no cycle. Every row demand, including those of zero-weight owners, remains present.

The model uses the independently reviewed [tight-row normalization](direction_joint_tight.md):

\[
\sum_{v\ne u}z_{uv}=1\quad\text{for every }u.
\]

This preserves every attainable objective threshold when adjacency is free and smaller supports are allowed. Optimize a covering LP at an extreme point, delete zero-weight vertices, and reoptimize until a positive optimal extreme point remains. Only its covering rows can be active, so every remaining row is tight and independent. Pad by copying tight rows. This argument is not pointwise equivalence for a fixed graph; the two fixed controls have their own equality-feasible certificates.

All digons and both oriented triangles on every unordered triple are excluded:

\[
E_{uv}+E_{vu}\le1,\qquad
E_{uv}+E_{vw}+E_{wu}\le2.
\]

Thus girth is at least four. The model has 90 binary adjacency variables, ten continuous weights, 90 continuous products, and 566 constraint rows. There is no anchor, indegree, unweighted degree, connectivity, positive-support-size, or forbidden-induced-template condition.

Minimize \(W=\sum_vx_v\), with \(W\le4\). The wider ceiling permits complete subcompetitive incumbents without changing the global optimum: the verified \(C_{10}(1,2,3)\) control already attains \(10/3\). Improvement means strictly below \(10/3\); \(W\le3\) suffices for a girth-four counterexample. Larger actual support girth is also checked using its actual integer ceiling. Rational coefficients ensure that any feasible fixed graph has a rational covering certificate, with no denominator bound imposed here.

## Dynamic order separation and its limit

For a general forbidden length \(b\), absence of cycles of length at most \(b\) is equivalent to acyclicity of every induced subgraph on at most \(b\) vertices. A witnessed short cycle can therefore trigger a topological-order constraint on its entire vertex set, or a containing set of size at most \(b\). This excludes every cyclic induced graph on that set, rather than one cycle alone. Adding violated blocks is an exact finite separation scheme; efficient convergence is not implied.

Each block needs its own order. A single shared order would wrongly exclude allowed long cycles. The retained \(C_4\) control has an acyclic induced graph on each three-vertex subset but no common topological order. At \(b=3\), explicit triangle inequalities give the full condition immediately, so the actual pilot uses no dynamic loop or rank variables. Its substantive change is joint continuous-cover optimization.

## Control and acceptance

The [semantic diagnostic](direction_separation.json) evaluates all 729 oriented four-vertex graphs and all 81 vectors in \(\{0,1/2,1\}^4\), using true product assignments. All 59,049 full-model checks agree with independent girth and weighted-row checks; six pass. Eighteen separate product cases and both full ten-vertex controls also pass. This finite grid calibrates the implementation; the algebra supplies continuous-domain coverage.

The controls are:

* \(C_{10}(1,2,3)\), with primal and dual weights \(1/3\), has exact optimum \(10/3\).
* Replacing one vertex of a directed four-cycle by a directed four-cycle gives positive primal \((3/4,1,1,1/4,1/4,1/4,1/4)\) and dual \((1,1,3/4,1/4,1/4,1/4,1/4)\), both totaling \(15/4\). Three added zero-weight sources exercise empty incoming columns and support deletion. Its primitive expansion is \((N,r)=(15,4)\).

Only control runs pin adjacency. The target receives no graph, weights, or warm start.

[Exact acceptance](direction_separation_accept.py) checks every decoded graph with BFS and Boolean matrix algorithms. It separately seeks an exact PPL equality-model certificate; an operational failure means uncertified, not infeasible. It then solves the ordinary covering LP, verifies rational primal/dual inequalities and equal objective values with Fraction, deletes zeros, and reoptimizes until the support is positive. Every intermediate graph and certificate is saved.

The reoptimized cover need not satisfy every equality row on its original fixed graph. Its covering certificate remains valid. Denominators are cleared and primitive weights normalized before full independent expansion, thinning, and exported-graph verification. Thinning can increase girth, so the final counterexample predicate uses the final graph. Fixed-graph dual certificates do not prove global MILP optimality.

## Recorded pilot

The installed SciPy 1.17.1 interface used HiGHS 1.12.0 with one thread. Each fixed control had a five-second solver limit. After both passed exact acceptance, the target received one 30-second call with a 32-second external limit. Exact acceptance ran separately. No additional target solve followed.

| Instance | Solver seconds | Total seconds | Exact supported optimum | Primitive expansion |
|---|---:|---:|---:|---|
| [Fixed circulant control](direction_separation_control_circulant10.json) | 0.009521 | 5.889035 | \(10/3\) | \(N=10,r=3\) |
| [Fixed nonuniform control](direction_separation_control_nonuniform10.json) | 0.002350 | 2.873474 | \(15/4\) | \(N=15,r=4\) |
| [Unseeded target](direction_separation_target.json) | 30.004945 | 32.809330 | \(7/2\) | \(N=7,r=2\) |

The target ended at its time limit with an incumbent. The [log](direction_separation_target.solver.stdout.log) records numerical objectives \(4,3.75,3.714285714,3.5\); intermediate graphs were not retained or certified. Only the final incumbent has a complete graph and exact certificate. The final numerical dual bound, approximately \(1.289\), is not a certified global bound.

The exact equality cover is

\[
(1/2,0,1/2,1/2,1/2,0,1/2,0,1/2,1/2).
\]

The positive original labels are \((0,2,3,4,6,8,9)\). In the cycle order \((0,8,2,4,3,6,9)\), every supported vertex points exactly to the next two positions. The [identification record](direction_separation_analysis.json) verifies all adjacency entries of the isomorphism to \(C_7(1,2)\). The exact optimum is \(7/2\) before and after support reduction.

The run report's zero restart count means no additional external pilot call. HiGHS made six internal branch-and-bound restarts within its one 30-second process, as recorded in the log. All processes are terminal.

## Information gained and stopping gate

Even with equality rows, the bare continuous relaxation has exact optimum \(10/9\). Setting every \(E,x,z\) variable to \(1/9\) satisfies every rational row after relaxing integrality. Conversely, summing

\[
1=\sum_{v\ne u}z_{uv}\le\sum_{v\ne u}x_v
\]

gives \(10\le9W\). The [post-run checker](direction_separation_analysis.py) verifies the full rational witness without optimization. This explains why the small model and easy controls do not imply a competitive global bound.

The pilot discovered and fully certified a graph while varying its cover and support, but it did not improve the benchmark or establish optimality. Independent subset orders alone do not address this graph/cover relaxation gap. A further pilot would need a justified mechanism coupling adjacency and fractional cover more strongly, with a distinct information-gain gate; this batch starts none.

[direction_separation.py](direction_separation.py) specifies the rational model; [direction_separation_run.py](direction_separation_run.py) retains every model, raw incumbent, numerical status, log, exact acceptance stage, weighted input, and exported graph. Reports bind all runtime sources. The target model SHA-256 is c578ad9edac2bd9275d277754a1eade1f0fafc728db29d7e565cdc49aecf2a0d. No numerical infeasibility or optimality status is promoted to a global proof.

Replay the exact diagnostics without overwriting frozen results, from the research unit:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python - <<'PY'
import json, sys
sys.path.insert(0, "work")
from direction_separation import diagnostic
from direction_separation_analysis import run
print(json.dumps({"model_diagnostic": diagnostic(), "post_run": run()}, indent=2))
PY
~~~

The historical target command was:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_separation_run.py --target --output work/direction_separation_target.json
~~~

The runner refuses an existing output prefix. Rerunning the target is unnecessary for artifact verification and is not an automatic continuation of this batch.
