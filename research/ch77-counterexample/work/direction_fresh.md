# Collision exclusion in a two-agent dynamics

This one finite candidate/control diagnostic confirms a return delay caused by collision exclusion. It gives no benchmark improvement: after accounting for the optimal support and its components, covering cost increases by exactly the girth increase. The raw collision-free graph also has deadlocks, which must be disclosed before any covering comparison. No other candidate, parameter scan or target solve was performed.

The complete definitions, graph data and exact certificates are in [direction_fresh.py](direction_fresh.py) and [direction_fresh.json](direction_fresh.json). This is a new finite test of a two-agent mechanism, not a claim that its whole class is excluded or promising.

## Matched object and causal gate

Let the four-state directed graph \(D\) have rows

\[
N_D^+(0)=\{1,2\},\qquad N_D^+(1)=\{3\},\qquad
N_D^+(2)=\{1\},\qquad N_D^+(3)=\{0\}.
\]

Two distinguishable agents move simultaneously, one along an arc of \(D\) and the other along an arc of its reverse \(D^{\mathrm{op}}\). The full control \(T\) has all 16 ordered states \((u,v)\), with

\[
(u,v)\longrightarrow(u',v')
\quad\Longleftrightarrow\quad
u\longrightarrow u'\text{ in }D\ \text{ and }\ v'\longrightarrow v\text{ in }D.
\]

The candidate rule deletes the four diagonal states \((u,u)\) and retains the induced transitions. Collision here means equality at an integer time; no additional prohibition on paths crossing between times is imposed. The predeclared causal test was whether deleting collision states raises girth at covering cost \(\Delta\tau<\Delta g\), with all row demands retained, deadlocks resolved explicitly, and support/component changes reported. The budget was exactly this one finite pair, with exact checks only and no automatic continuation.

The only directed cycles of \(D\) are \((0,1,3,0)\) and \((0,2,1,3,0)\). Indeed, every cycle must pass through 0, and its choice there determines the remaining route. There are no digons. Every triangle of \(T\) projects onto the unique base triangle in opposite directions. Index that triangle by \(c_0,c_1,c_2\). The two coordinates are \(c_{a+t}\) and \(c_{b-t}\), so they collide when \(2t=b-a\pmod3\), which always occurs. Thus deleting the diagonal removes every triangle. The record checks all three control triangles and their diagonal vertices directly.

The collision-free graph retains the four-cycles

\[
(0,2)\to(2,0)\to(1,3)\to(3,1)\to(0,2)
\]

and

\[
(0,3)\to(2,1)\to(1,2)\to(3,0)\to(0,3).
\]

Its girth is therefore exactly four. Independent BFS and Boolean matrix powers check the girths of every reported graph.

## Ordinary covering cost and support

Throughout,

\[
\tau(G)=\min\{\mathbf1^{\mathsf T}x:A_Gx\ge\mathbf1,\ x\ge0\},
\]

with one demand for every vertex of the stated graph. Primal and dual certificates use exact integers; no numerical LP solver is needed.

Both \(D\) and \(D^{\mathrm{op}}\) have unique primal optimum \(x=(1,1,0,1)\), of value three. Dual optima are respectively \((0,1,1,1)\) and \((1,0,1,1)\). Their tensor products give feasible primal and dual vectors for the full 16-state control, both of value nine. Its nine singleton rows force precisely the nine positive coordinates, proving uniqueness. This optimal support is \(\{0,1,3\}^2\); its induced graph consists of three disjoint directed triangles. The full 16-state control itself is strongly connected, so this decomposition occurs only after optimal-support restriction.

The raw 12-state collision-free graph has three empty rows: \((1,0),(2,3),(3,2)\). Its ordinary covering LP is **infeasible**, since any empty row requires \(0\ge1\). It cannot itself be used as a positive-minimum-outdegree construction.

Repeatedly deleting current sinks defines the unique maximal induced subgraph with every row nonempty: every such induced subgraph must omit each deleted sink, inductively. Here a single round deletes exactly the three deadlocks, leaving nine states. The whole resulting core is retained, including the transient source \((0,1)\). Its other eight vertices form the two displayed four-cycles; the source points to \((1,2)\) and \((2,0)\), one vertex in each cycle.

On this nine-state core, give the source weight zero and each cycle vertex weight one. The same vector is a feasible dual, certifying \(\tau=8\). Eight singleton rows force all eight positive coordinates to be at least one, so this optimum is unique. Its support is exactly the two disjoint four-cycles. Source-row demand is included in the original certificate and has mass two, while every other row has mass one.

This is also an exact countercontrol to imposing all-row equality within the fixed construction. The two singleton rows entering \((1,2)\) and \((2,0)\) force both target weights to equal one under \(Ax=\mathbf1\), whereas the source row would require their sum to equal one. Hence \(Ax=\mathbf1\) is infeasible on the nine-state core, although its ordinary covering LP is feasible and exactly solved. Global results allowing changes of adjacency or support do not assert such pointwise equality for a fixed mechanism.

| Stated graph | Order | Minimum outdegree | Girth | Exact ordinary \(\tau\) | Unique positive support |
| --- | ---: | ---: | ---: | ---: | --- |
| Full product control | 16 | 1 | 3 | 9 | Three disjoint triangles, nine states |
| Raw collision-free graph | 12 | 0 | 4 | Infeasible | None |
| Maximal viable induced core | 9 | 1 | 4 | 8 | Two disjoint four-cycles, eight states |

For the full control and core, the direct unweighted ratios \(n/r\) are respectively 16 and 9. Clearing the unique optimal support weights has denominator one, so the primitive positive expansions are \((N,r)=(9,1)\) and \((8,1)\). Their girths are three and four; rational gaps \(N/r-(g-1)\) and integer slacks \(N-r(g-1)\) are respectively seven and five. The weighted verifier independently checks both full exported support graphs, which are unchanged by expansion or thinning.

## Component-aware outcome

The aggregate comparison gives \(\Delta g=1\), \(\Delta\tau=-1\), and therefore an apparent joint gain of two. This is not constructive progress toward CH: the number of cyclic optimal-support components has fallen from three to two. Comparing their component types gives

\[
(g,\tau)=(3,3)\quad\longrightarrow\quad(4,4),
\qquad \Delta g=\Delta\tau=1.
\]

Every component has positive gap one and primitive degree one. The candidate component's value four and the aggregate value eight both exceed the existing girth-four comparison benchmark \(10/3\), and the counterexample threshold three. The collision rule delays actual returns, but this pair shows no component-adjusted improvement in covering cost and no new competitive support. It supplies no renewal evidence for another candidate or a larger trial.

Reproduce the exact record from the research-unit directory with `env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/direction_fresh.py --check`. The record binds the source and three read-only verification helpers by SHA-256. This replay reconstructs only the specified finite graphs and exact certificates; it performs no search.
