# Simultaneous regular-circulant row repair

The anchored 14-row repair family is excluded by an independently checked SAT proof. The 21-row expansion returned UNKNOWN after 60.014102 solver seconds. No new graph or counterexample was obtained. This experiment seeks a new fractional-weight template near the full 78-vertex circulant, rather than an immediate CH77 graph.

## Exact family

Start with the original-label graph \(C_{78}(1,\ldots,7)\), whose row \(u\) contains \(u+1,\ldots,u+7\pmod{78}\). For the 14-row run only original rows \(64,\ldots,77\) are free; for the 21-row run only rows \(57,\ldots,77\) are free. Every other outgoing row is fixed exactly. Each free row must still contain exactly seven distinct neighbors, and all loops and digons are forbidden. The free rows change simultaneously, with no requirement that an intermediate graph retain its degree or girth.

Both runs also preserve this particular baseline cycle:

\[
0\to1\to8\to15\to22\to29\to36\to43\to50\to57\to64\to71\to0.
\]

The cycle vertices are relabeled \(0,\ldots,11\) internally; the complete inverse permutation is recorded in each result. The [existing anchored encoder](sat_anchor.py) pins its cycle arcs, forbids its chords, and excludes all cycles of length at most eleven using the independently reviewed [excursion decomposition](cycle_anchor.md). Thus the accepted graph has girth exactly twelve, without a theorem about existence of some shortest cycle. Preserving this specific cycle while keeping the fixed rows and labels is an additional restriction: these UNSAT results do not exclude arbitrary row repairs that destroy it. The new implementation imports the old encoders without modifying them.

Require at least one vertex to have indegree at least eight. The total number of arcs is \(78\cdot7=546\), so the average indegree is seven. Consequently this existential condition is equivalent to nonconstant indegree. It excludes every graph isomorphic to the baseline circulant, although it also omits other graphs whose indegrees all equal seven. No particular target vertex is selected.

## Threshold encoding

For each target \(v\), let \(f_v\) count its incoming arcs from fixed rows. Count the incoming arc variables from free tails, excluding the nonexistent loop. An exact threshold indicator represents

\[
\sum_{u\text{ free},\,u\ne v}E_{uv}\ge8-f_v.
\]

The recurrence is the inherited exact cardinality recurrence \(z\leftrightarrow a\lor(b\land x)\), with thresholds only through the required value. A nonpositive required value gives the constant true; a required value larger than the available bit count gives false. The final clause is the disjunction of all target indicators. Free-row arcs forced by the cycle remain among the free variables, so they are counted exactly once. All fixed-row counts use the explicit fixed adjacency data.

Model acceptance checks the complete outgoing rows against the fixed data, then independently verifies exact outdegree, the preserved cycle and directed girth by BFS and Boolean matrix powers. It separately recomputes every indegree and rejects a regular model when nonregularity is required. The graph at order 78 with girth twelve would still satisfy the mother conjecture: its role is a template for subsequent exact fractional LP evaluation. Uniform weights \(1/7\) give a feasible fractional covering vector of total \(78/7\); unequal indegree alone does not prove a strict improvement. A new graph would need an independently checked rational primal/dual LP certificate, and a covering value at most eleven would trigger construction and verification of the corresponding blowup.

## Validation

Five new tests pass under the unit's pinned Python 3.13.2 environment. They check 8,748 complete assignments: every oriented graph on four vertices, two exact outdegree values, three fixed-row configurations and both settings of the unequal-indegree condition. The expected answer uses direct degree and indegree counts, explicit anchor membership and an independent permutation cycle oracle. Additional checks cover constant-true and constant-false threshold endpoints, the original-label mapping, malformed-model rejection and a satisfiable nonregular four-vertex control.

The full fixed baseline [control](regular_repair_control.json) disables unequal indegree and fixes all 78 rows. CaDiCaL returns SAT; independent verification finds exact outdegree seven, all indegrees seven and girth twelve, with no changed row. This control correctly fails the counterexample predicate.

## Bounded result

| Family | Variable | Clause | Solver second | Result |
| --- | ---: | ---: | ---: | --- |
| Fixed baseline control | 71,868 | 1,783,521 | 0.834310 | SAT, independently verified |
| Final 14 original rows free | 73,912 | 1,789,366 | 3.214457 | UNSAT, DRAT verified |
| Final 21 original rows free | 75,921 | 1,796,275 | 60.014102 | UNKNOWN |

The [14-row result](regular_repair_14.json) records a 30-second solver limit and a 120-second independent checker limit. Its checker completed successfully in 3.365845 seconds. Encoding, solving, checking and proof compression took 26.351708 seconds. The compressed CNF and complete binary DRAT proof are retained; their raw and archive hashes are recorded separately. This is a restricted nonexistence certificate, not a uniqueness proof for the baseline and not an exclusion of any unrestricted CH77 or weighted family.

The [21-row result](regular_repair_21.json) records a terminal UNKNOWN, with 61.024972 seconds for encoding and solving. It supplies no graph and no UNSAT certificate. Its CNF hash permits exact regeneration without retaining an incomplete proof. The larger family therefore remains unresolved, and the authorized run budget is exhausted. No new fractional LP was required because neither search returned a candidate graph.

## Reproduction

The source hash of [regular_repair.py](regular_repair.py) is `561c78bcf437754330b89cdeea8c7b8f57f016ed21f4fd6be137c10c08a68981`. Each report also binds the imported encoder and independent-verifier source hashes. The solver is `/opt/homebrew/bin/cadical`, version 3.0.1. Run from the research-unit directory:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run python -m unittest discover -s work -p test_regular_repair.py -v
uv run python work/regular_repair.py --control --seconds 10 --output /private/tmp/regular_repair_control.json
uv run python work/regular_repair.py --free-rows 14 --seconds 30 --output /private/tmp/regular_repair_14.json
uv run python work/regular_repair.py --free-rows 21 --seconds 60 --output /private/tmp/regular_repair_21.json
~~~

Independently check the archived proof without rerunning SAT:

~~~sh
gzip -dc work/regular_repair_14.cnf.gz > /private/tmp/regular_repair_14.cnf
gzip -dc work/regular_repair_14.drat.gz > /private/tmp/regular_repair_14.drat
/Users/Reiko/.local/bin/drat-trim /private/tmp/regular_repair_14.cnf /private/tmp/regular_repair_14.drat -t 120
~~~

The checker must return status zero and print `s VERIFIED`. Its success is meaningful only for the matching archived CNF; the JSON binds both raw hashes and archive hashes. The subprocess runner bounds solver and checker separately and waits for the actual process result. No background solve is left unobserved.
