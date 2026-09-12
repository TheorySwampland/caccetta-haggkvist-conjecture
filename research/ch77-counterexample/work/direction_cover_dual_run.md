# Global Boolean cover-dual diagnostic

## Selection

One fresh diagnostic tests the [reviewed dual-cut mechanism](direction_cover_dual.md) on ten labels. All 90 loopless adjacency entries vary. Ten nonempty-row clauses, 45 digon clauses and 240 oriented-triangle clauses require a complete sinkless graph of girth at least four. There is no seed graph, symmetry, degree balance, tight covering-row normalization or prescribed positive support. As proved in the theory note, zero-source padding includes existence on every smaller order.

The requested gate is strict ordinary full cover `tau<10/3`, using the preceding ten-label comparison. A lower cover is a comparison improvement within that declared domain; it is not automatically a new extremal benchmark or a counterexample. Every returned full graph and the positive support of its optimal cover are retained with actual girth. Higher actual girth is evaluated with its own counterexample threshold. Those extra checks are opportunistic: cuts preserve the strict full-cover gate and can exclude graphs whose larger mass might be useful at a higher girth or on another induced support. The old continuous relaxation already had denominator freedom, and the new cuts do not improve its natural selector relaxation bound. This is an empirical test of discrete separation.

## Execution

[The worker](direction_cover_dual.py) runs under the installed SageMath 10.9 Python 3.14.3. It launches a fresh CaDiCaL 3.0.1 process for each complete Boolean query; this is not an incremental solver. Every current CNF, raw solver output, status and duration are retained. Only a complete model satisfying all current clauses supplies an adjacency. CaDiCaL proof logging is disabled. A reported UNSAT therefore stops as unverified solver status and supplies no exclusion.

For each complete graph, two exact PPL LP calls compute an ordinary covering primal and its separate dual. Fraction checks validate nonnegativity, every outgoing row, every incoming column and equal objectives. Empty incoming columns give tautological dual inequalities. A completed optimal pair supplies either the strict gate or a rejecting dual of sum at least `10/3`. The latter creates the exact all-column disjunction from the theory note. Future graph rows may change arbitrarily to satisfy it. No fixed primal denominator or numerical covering tolerance is used.

To encode one column, keep its at most nine positive-weight arc variables. For every maximal subset of total integer weight at most `D`, require a selected violating column to include an arc outside that subset. A fresh selector for each column and an OR of those selectors encode `sum_i a_i E_ij>=D+1` for some column exactly. Nonnegative weights justify the maximal-subset reduction. Two small semantic controls check this new encoding: the literal four-cycle dual and a fractional dual column. These are encoding truth tables, with no historical graph search or control LP replay. The independent acceptance also checks every actually generated column encoding on all local assignments.

The worker saves each decoded graph before its LPs, and each completed certificate before refinement. Thus interruption can leave a valid graph whose cover is unfinished. Such a graph remains available, with its incomplete scope stated. The current selected optimum's positive induced support has the transferred cover; it is not claimed to have been reoptimized. For positive rational support weights, common-denominator multiplicities give a complete independent-clone expansion. Its exact order and minimum outdegree are computed from the compact representation; cycles project to closed walks and shortest base cycles lift, so its girth equals support girth. A qualifying compact finite graph receives independent acceptance before any counterexample claim.

Stop on the first strict full-cover improvement, an independently checkable compact counterexample candidate, a non-SAT or invalid return, or after 64 completed graph/oracle pairs. The last permitted rejection is recorded even if its cut is not subsequently queried. At most 64 master calls and 128 LP calls are allowed. All intermediate complete graphs and rational certificates are retained. No automatic continuation, parameter change, postrun tie scan or neighboring graph repair is selected.

## Resource and acceptance

[The supervisor](direction_cover_dual_run.py), invoked once through `uv` Python 3.13.2, owns a 60-second deadline beginning before frozen source validation and Sage startup. This includes both semantic controls, all CNF construction, solver calls, LPs and worker writes. It also monitors a 32 MiB artifact cap. Both limits are observed at polling boundaries; overshoot and cleanup time are reported rather than described as impossible. One process group contains the Sage worker and its CaDiCaL children. Existing hash-checked cleanup primitives terminate and reap the group, with a one-second TERM grace and a two-second KILL/reap interval. Only file hashing and terminal bookkeeping follow termination.

Every selected source, theory note, protocol, tool binary and the cleanup helper is bound before launch. The prior baseline is commit `9f54753e6132b00346839f9e206ef8932932d756`; all 73 historical output audits retain their bytes. Only a fresh output directory is accepted. A live tool handle is polled to termination; an observation timeout is not permission to restart the computation.

The [separate acceptance](direction_cover_dual_accept.md) runs once under its own 120-second limit, with no solver or worker imports. It checks graph and cover certificates, both girth methods, complete SAT assignments, cut truth tables, the sequence of prior cuts and all artifact bindings. A limited accepted prefix is distinct from a completed worker run. This finite diagnostic can assess new graph/cut behavior; it cannot turn an unfinished or unproved solver status into a global theorem.

From the research unit, the selected invocation is:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_cover_dual_run.py --freeze <reviewed-freeze-json>
~~~

The freeze file is metadata containing the reviewed SHA-256 bindings and the literal declared parameters. Its contents are copied into the artifact directory. No execution has occurred merely by writing this protocol; the result is recorded separately after the selected invocation and acceptance.
