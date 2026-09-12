# Projective return bounds on a type cycle

A count matrix can pass the new short-type-cycle tests and still force a digon under every point-line assignment. The exact countercontrol below demonstrates that gap. A cycle-specific reachability recurrence uses the same actual reachable sets at every step, strengthening the earlier cardinality and uniform-threshold screens. It does not yet exclude all balanced count matrices or the full 144-state [port family](direction_alternative.md).

## Return recurrence

Take a simple directed type cycle \((i_0,\ldots,i_{k-1})\), with indices modulo \(k\). Let \(S_j\subseteq V_{i_j}\) consist of owners assigned rows from block \(i_{j+1}\), and write

\[
a_j=|S_j|=n_{i_j,i_{j+1}},\qquad t_j=q_{i_j}+1.
\]

Assume every \(a_j>0\). Restrict transitions to these pools. If \(b\) distinct owners in the preceding pool are reachable, they carry distinct excluded lines of block \(i_j\). One excluded line has \(t_j\) points, two or more have at most one common point, and more than \(t_j\) cannot share a point. Consequently the number reachable in the next pool is at least

\[
F_j(b)=
\begin{cases}
0,&b=0,\\
\max\{0,a_j-t_j\},&b=1,\\
\max\{0,a_j-1\},&2\le b\le t_j,\\
a_j,&b>t_j.
\end{cases}
\]

Each function is monotone in \(b\). Starting with one specified owner in any layer, compose the appropriate functions around the cycle. If the resulting lower bound equals the full size of the starting pool after \(k\) transitions, that owner is reachable from itself. Distinct block types along the walk make this a directed \(k\)-cycle. The argument works simultaneously with the real reachable sets of any fixed wiring; it does not require a chain of separately minimizing incidence configurations.

The same recurrence can be continued for several laps. Full return after \(mk\) transitions forces a closed walk and hence a cycle of length at most \(mk\). The retained countercontrol diagnostic checks one lap on every simple type cycle, which already supplies the claimed digon; it makes no assertion that this is the complete necessary screen.

## Uniform dense-pool consequence

For the present two field orders, a simple type cycle of length \(k\ge3\) whose pools all satisfy \(a_j\ge q_{i_j}+3\) forces a directed \(k\)-cycle. Choose a rotation so the third transition crosses a nonincreasing field order; every cyclic sequence has such an edge. The first step reaches at least two owners. The second reaches at least \(a_j-1\ge q_{i_j}+2\) owners in its layer. On the chosen third transition their number exceeds the next block's concurrency bound, so that entire pool is reached. A full pool has at least six owners, exceeding either block's concurrency bound of at most five. Fullness therefore propagates back to the starting layer.

The rotation matters: an arbitrary third transition from order three to order four may carry five concurrent lines. The assertion is existence of a short cycle, with a suitably chosen starting layer. This consequence and the [three-owner/four-owner tests](port_expansion.md) were the weaker constraints used in the count model below.

## Exact countercontrol

The following integer matrix has both row and column margins \((13,13,13,21,21,21,21,21)\):

```text
 2  2  5  2  1  0  1  0
 2  2  2  2  2  1  0  2
 0  0  0  7  0  0  6  0
 0  7  2  2  2  0  6  2
 9  2  2  2  2  2  2  0
 0  0  0  2 13  2  2  2
 0  0  0  2  0  2  2 15
 0  0  2  2  1 14  2  0
```

All diagonal entries are at most two. Exact checking confirms the earlier opposite-flow inequalities and exclusions. No directed type cycle of length two or three has all flows at least three. No cycle of length four or five has all flows at least three with one at least four. No type cycle of length three through eight has every pool above the uniform dense threshold. These statements cover all 16,064 simple directed type cycles modulo rotation, retaining both orientations.

Nevertheless, the pair of zero-based types four and five has pools of size two and thirteen, both over the four-element field. Starting at either of the two owners in the first pool gives the exact lower bounds

\[
1\longmapsto13-5=8\longmapsto2.
\]

Eight distinct lines cannot share a point, so the second transition reaches both original owners, including the starting owner. Every realization of this count matrix therefore has a digon. The diagnostic records 75 simple type cycles rejected by the one-lap return bound; the first two-step certificate alone suffices. This matrix is an excluded countercontrol, not a selected wiring, feasible girth-twelve count witness, or graph benchmark.

## Computation and scope

One Sage 10.9/GLPK integer feasibility solve produced the matrix in approximately 0.437 seconds, under an external 25-second deadline. The model used integer counts with exact margins and binary indicators for thresholds three, four and the uniform dense threshold. Its objective was zero. Two preceding configuration attempts stopped before solving because this local GLPK interface rejected time-limit parameter names; the successful attempt used its supported simplex parameter and the external process deadline. No target graph or projective row assignment was encoded or searched, and no second count solve followed the stronger rejection.

The solver's status is not used as a proof. The frozen matrix is checked with integer arithmetic against every stated weaker constraint, and its impossibility under the stronger recurrence has the displayed two-step mathematical certificate. A different matrix returned on reproduction must be checked independently and is not covered by this stored witness. No count-family infeasibility is asserted.

[port_type_control.py](port_type_control.py) retains both the default exact diagnostic and the optional weaker count model; [port_type_control.json](port_type_control.json) records the matrix, complete cycle counts and return certificates. Reproduce only the exact diagnostic with:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/port_type_control.py
```

The optional `--solve-count-relaxation` mode requires Sage and an external deadline. It prints a fresh unverified count candidate and does not overwrite the exact diagnostic. Repeating that model is unnecessary to verify the present result. Passing count constraints remains weaker than point-line-compatible high girth; further work must address that distinction directly.
