# Anchored exact search

The 90-second CH77 run of the cycle-anchored exact encoding finished **UNKNOWN**. No candidate graph or unrestricted exclusion was obtained. The model implements the independently reviewed [cycle-anchor reduction](cycle_anchor.md), reduces the number of clauses, and exposes the cycle attachments directly to the solver. This is a search over the full CH77 counterexample question subject to the published girth bound described below, rather than a fixed-row neighborhood.

## Scope

Shen's bound, recorded with its source limitation in [structure.md](structure.md), implies that a CH77 counterexample has girth exactly 12. Accordingly, relabel one shortest cycle as \(0\to1\to\cdots\to11\to0\). Every other nonloop arc among these twelve vertices is forbidden: such a chord would close with the original cycle to produce a cycle of length at most 11. The remaining vertices form \(X=\{12,\ldots,76\}\).

Without the published bound, the implementation is still an exact search over graphs containing this prescribed shortest 12-cycle. Its coverage of every possible CH77 counterexample depends on that bound. For a generic cycle length \(k\ge3\), the code makes no claim that every minimum-degree graph contains a shortest cycle of length \(k\).

All rows have exactly seven outgoing arcs. The twelve cycle rows therefore send six arcs each into \(X\), a total of 72. No indegree, transitivity, attachment-type, maximum-indegree anchor, or extra first-row-neighbor restriction is imposed. Pure incoming-only and outgoing-only attachment patterns remain possible.

## Implementation

[sat_anchor.py](sat_anchor.py) imports the already tested exact-degree counter, DIMACS writer, model parser, and graph checks from [sat_search.py](sat_search.py), which this batch leaves unchanged. The base encoding supplies all arc variables, exact degree, and digon prohibitions. The anchor fixes 132 cycle arc positions, of which twelve are present.

The induced graph on \(X\) independently receives the exact \(R_2,R_4,R_8\) girth encoding from [sat-note.md](sat-note.md): three shared powers, followed by the \((8,2,1)\) closing prohibition. These reachability matrices contain only the 65 external vertices.

For attachments, let \(P_t(j,y)\) mean that a walk starts with \(j\to X\) and then takes at most \(t\) further arcs entirely within \(X\), ending at \(y\). The base and forward implications are

\[
P_0(j,y)=E(j,y),\qquad
P_{t-1}(j,y)\Rightarrow P_t(j,y),
\]

\[
P_{t-1}(j,x)\land E(x,y)\Rightarrow P_t(j,y),
\qquad t=1,\ldots,9,\quad x,y\in X,\ x\ne y.
\]

For an exit \(y\to i\) into the cycle, the forbidden return clauses are

\[
\neg P_9(j,y)\lor\neg E(y,j)
\]

and

\[
\neg P_{s-3}(j,y)\lor\neg E(y,j+s),
\qquad s=3,\ldots,11,
\]

where cycle labels are reduced modulo 12. The code also includes the redundant, direct binary attachment prohibition for \(j\to y\to i\) whenever \((i-j)\bmod12\notin\{1,2\}\).

Every actual external excursion is forced into the relevant prefix level. In a graph satisfying the girth condition, assigning each prefix its actual walk interpretation gives a satisfying extension. Forward implications therefore suffice for existence. The separate exterior girth encoding is essential, because an external cycle disconnected from the anchor need not affect any prefix variable.

The exactness proof for cycles using multiple excursions is given in [cycle_anchor.md](cycle_anchor.md). In brief, every excursion of length \(L\le11\) must make a positive cyclic advance at most \(L\). A purported short cycle meeting the anchor would have positive total advance divisible by 12, yet no greater than its length, at most 11. Generic \(k\) replaces the return horizon nine by \(k-3\), and the exterior girth bound by \(k-1\); generic small cases use layered exterior reachability.

## Model size

| Component at CH77 | Auxiliary variable | Clause |
| --- | ---: | ---: |
| Exact degree | 44,660 | 172,326 |
| Global digon prohibition | 0 | 2,926 |
| Fixed cycle | 0 | 132 |
| Direct attachment prohibition | 0 | 7,800 |
| Exterior power and closing condition | 12,480 | 1,060,800 |
| Prefix propagation | 7,020 | 456,300 |
| Excursion return condition | 0 | 7,800 |
| Total, including 5,852 arc variables | **70,012 variables** | **1,708,084** |

The unanchored exact encoding has 68,068 variables and 1,948,408 clauses before its optional first-row symmetry fixing. The new encoding removes 240,324 clauses, approximately 12.33%, while adding 1,944 auxiliary variables. This comparison does not establish a runtime improvement: the search runs have different limits and different symmetry fixing, and both return UNKNOWN.

## Validation and result

[test_sat_anchor.py](test_sat_anchor.py) passes eight tests in the unit's CPython 3.13.2 environment. The tests include:

* Every one of the 19,683 oriented graphs consisting of a fixed chordless 4-cycle and two external vertices. Each graph is checked both against the structural CNF and against the full exact-outdegree-one CNF, with independently enumerated simple cycles as the expected result.
* Every oriented single-external-vertex attachment for cycle lengths 3–6.
* All 132 combinations of an external excursion with 0–10 internal arcs and a return to each of the twelve cycle positions. These include both the forbidden and allowed sides of every return horizon.
* Exterior cycles of all lengths from two through the prescribed girth for cycle lengths 4, 5, and 12; 400 deterministically sampled graphs with multiple possible excursions; explicit chord rejection; and failure on a disagreeing independent verifier.
* External solver acceptance of fixed relabelings of \(C_5(1)\), \(C_{12}(1)\), and \(C_{23}(1,2)\).

The full degree-seven positive control [sat_anchor_circulant78.json](sat_anchor_circulant78.json) relabels a shortest 12-cycle of \(C_{78}(1,\ldots,7)\) onto labels 0–11 and fixes all rows. Its 71,868-variable, 1,783,521-clause instance is SAT. The returned graph passes exact degree, the prescribed chordless cycle, and the independently written BFS and Boolean-matrix checks, both giving girth 12. The report retains the complete adjacency and the inverse relabeling. This is not a counterexample: its mother-conjecture threshold is 12.

[sat_anchor_ch77.json](sat_anchor_ch77.json) records the target run. CaDiCaL 3.0.1 ran with a 90-second solver wall-time limit and no conflict cap. It returned UNKNOWN after 90.047 seconds in the solver phase; total encoding, solving, and cleanup time was 90.918 seconds. The exact generated CNF has SHA-256 `e04cb76fce9bac4cbce408013dd47b3249db6da4abc35c3586643d96c7dcaa2b`. No completed SAT model or UNSAT certificate was produced. The temporary CNF can be regenerated from the hash-bound source and parameters.

The separate tiny run [sat_anchor_tiny_unsat.json](sat_anchor_tiny_unsat.json) uses six vertices, exact outdegree two, and a prescribed shortest 4-cycle. Its 112-variable, 331-clause instance is UNSAT, and `drat-trim` independently verifies the certificate. This exercises the new runner's binary-DRAT and compressed-artifact path. The report's CNF and proof hashes refer to the **uncompressed** contents; its artifact filenames refer to gzip files.

Accepted SAT status requires exact rows, no prohibited cycle, the prescribed chordless cycle, agreement of both independent girth algorithms, and a positive finite girth at least the anchor length. For CH77 it additionally requires the verifier's explicit `is_ch77_counterexample` verdict. UNSAT remains only `solver_reported_unsat` unless the separate proof checker succeeds. A separate agent reviewed the prefix horizons, generic boundary cases, integration with the base encoder, and result handling without finding a semantic defect.

## Reproduction

Run from the research-unit root:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python -m unittest discover -s work -p test_sat_anchor.py -v
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/sat_anchor.py --n 78 --fixed-circulant --seconds 10 --output /private/tmp/ch77-anchor-control.json
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/sat_anchor.py --seconds 90 --check-proof --proof-seconds 30 --output /private/tmp/ch77-anchor-search.json
```

The solver limit starts after CNF generation. The external timeout allows two additional seconds for termination, and proof checking, if needed, has its own recorded limit. Runs use one solver process at a time. To regenerate the target CNF without another search:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python - <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, 'work')
from sat_anchor import AnchorEncoding
from sat_search import sha256, write_dimacs
path = Path('/private/tmp/ch77-anchor.cnf')
count = write_dimacs(path, AnchorEncoding(77, 7, 12), [])
print(count, sha256(path))
PY
```

To check the tiny archived proof without solver search:

```sh
gzip -dc work/sat_anchor_tiny_unsat.cnf.gz > /private/tmp/ch77-anchor-tiny.cnf
gzip -dc work/sat_anchor_tiny_unsat.drat.gz > /private/tmp/ch77-anchor-tiny.drat
drat-trim /private/tmp/ch77-anchor-tiny.cnf /private/tmp/ch77-anchor-tiny.drat
```

The next informative improvement would use a proved normalization of the chosen cycle or of its 65 external labels, or derive stronger consequences of the attachment structure. The optional maximum-indegree-sum anchor in [cycle_anchor.md](cycle_anchor.md) is one available exact restriction; it has not been encoded or tested here. The present experiment leaves the counterexample objective unresolved.
