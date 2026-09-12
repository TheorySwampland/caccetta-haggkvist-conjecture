# Suppression diagnostic result

The fixed independent-set suppression diagnostic produced seven complete retained shortcuts, but no improvement in covering gap. Its one evidence-driven selection correction found an explicit old-row dual obstruction for every one of the parent's 1,390 independent sets. The ordinary full-graph covering optimum of every such shortcut is at least its actual girth. This is a finite result for one frozen irregular parent, not a general obstruction to suppression or to arbitrary induced graphs.

## Construction and correction

The [pre-execution protocol and operator proof](direction_suppression.md) selected record 1 of [the old graph bank](new_fractional_result.json), a strongly connected 24-vertex graph with 114 arcs and girth twelve. Its nonconstant outgoing degrees, one through thirteen, show that it is not a circulant. Its optimal cover is the indicator of vertices 12 through 23, with mass twelve. Reducing to that support first would leave only a twelve-cycle and erase the exterior adjacency that the new operation was meant to use.

The original generator completed all 1,390 independent sets in 0.212883959 seconds. One graph per actual-girth stratum was selected by inherited mass, total row surplus, then deletion-label order:

| Girth | Deleted original labels | Exact full cover | Original packing owners retained |
| --- | --- | --- | --- |
| 12 | none | 12 | 12 |
| 11 | 12 | 11 | 11 |
| 10 | 13, 23 | 10 | 10 |
| 9 | 13, 21, 23 | 9 | 9 |
| 8 | 13, 19, 21, 23 | 8 | 8 |
| 7 | 13, 17, 19, 21, 23 | 7 | 7 |
| 6 | 13, 15, 17, 19, 21, 23 | 6 | 6 |

The inherited primal mass equals girth in every row of this table. The surviving old packing rows remain pairwise disjoint, so giving them dual weight one supplies a matching certificate. Ordinary LP optimization became unnecessary before launch. The positive support of each selected graph is its remaining second-bank directed cycle, whose exact mass and girth agree. Thus neither the complete graph nor this prescribed support improves the parent/control gap one.

This exposed the selection score's failure: the large surplus sits in rows carrying no weight in the old dual. The [single correction protocol](direction_suppression_correction.md) required an eligible set to break every size-girth subfamily of the surviving old packing before using the old score. It kept the same parent, set order and limits.

The correction again completed 1,390 independent sets, in 0.214204458 seconds. It found no eligible set. Each retained rejection record supplies a literal family of pairwise disjoint, nonempty outgoing rows in that shortcut, of cardinality its actual girth. The girth counts are:

| Girth | Independent sets | Sets with a certified blocking row family |
| --- | --- | --- |
| 6 | 14 | 14 |
| 7 | 216 | 216 |
| 8 | 525 | 525 |
| 9 | 448 | 448 |
| 10 | 162 | 162 |
| 11 | 24 | 24 |
| 12 | 1 | 1 |

For each graph \(H\), its saved row family is an ordinary feasible dual of value \(g(H)\). Therefore

\[
\tau(H)\ge g(H).
\]

This rules out a full-graph gap below one, including a full-graph fractional counterexample, for this finite suppression domain. Outside the seven selected equal-bound cases, no exact optimum is asserted merely from this lower certificate.

## Execution and scope

There were exactly two independent-set scans of the same finite parent: initial selection and one measured correction. Each used pinned CPython 3.13.2, one worker, a 60-second SIGALRM limit and a 20,000-completed-set cap. Both finished far below either cap. Winner/count/histogram updates block SIGALRM briefly to keep interruption accounting consistent.

The seven selected full graphs, the parent, all deletion sets, exact inherited weights and every corrected rejection witness are retained. No graph-search solver, LP optimizer, parameter scan, subsequent parent trial or expansion toward a counterexample ran. An unused PPL draft was discarded after the direct certificates made it unnecessary; it contributed no output. No historical bank, audit, or source binding was rewritten.

The dual obstruction concerns the shortcut's complete set of row demands. Deleting different row owners can destroy that packing and increase actual girth; no classification of all induced graphs or alternative supports is claimed. The explicitly retained cycle supports have gap one. The fixed parent and correction are now complete; a failed filter does not select another parent automatically.

The broader direction change remains useful: simultaneous suppression has an exact feasible-cover transfer and an exact girth cost, permits high-girth irregular progenitors with zero optimal coordinates, and differs from local circulant repair. This test demonstrated its mechanics while failing to break the diagnosed packing. Further construction requires a concrete source of new overlap after suppression, or another independently motivated global mechanism. The full mother-conjecture objective remains active.

## Independent acceptance

The separately implemented [acceptor](direction_suppression_accept.py) is responsible for independently enumerating the finite domain, reconstructing shortcuts, checking actual girths and all row-packing witnesses, and verifying the seven exact full-graph and cycle-support certificates. Its [saved output](direction_suppression_accept.json) records the executed acceptance result and source bindings. The generator and correction are not imported by that checker.

The one acceptance ran after root and separate static source review, under pinned CPython 3.13.2 with a 60-second limit. It returned ACCEPTED in 0.520962875 seconds. An independent include/exclude enumeration reproduced all 1,390 sets, the seven original selection tie breaks and every correction witness. It checked strong connectivity, exact rational primal/dual inequalities, all seven literal cycle supports, and a digon-to-loop calibration that prevents silently dropping shortcut loops. All source and input bindings matched.

The executed command, from the research unit, was:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_suppression_accept.py
~~~

That entry point refuses to overwrite the original result. A read-only replay can call its acceptance function and compare the mathematical fields, preserving execution metadata:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python - <<'PY'
import json, signal, sys
from pathlib import Path
sys.path.insert(0, "work")
import direction_suppression_accept as check
def deadline(*_):
    raise TimeoutError("fixed sixty-second replay")
signal.signal(signal.SIGALRM, deadline)
signal.alarm(60)
result = {}
check.accept(*(json.loads((check.ROOT / name).read_text()) for name in check.INPUT_NAMES), result)
saved = json.loads((check.ROOT / "direction_suppression_accept.json").read_text())
assert all(saved[key] == value for key, value in result.items())
signal.alarm(0)
print("Read-only mathematical replay accepted")
PY
~~~

The standalone [two-bank return theorem](direction_transitive_bus.md) was also completed during this direction review. Arbitrary triangle-free connections \(T\to U\to V\to T\), with \(T\) transitive and \(U,V\) independent, force actual girth four and cover at least four, even on any viable induced support. Its sharp seven-vertex positive control and proof were reviewed analytically; no construction search ran for that class.
