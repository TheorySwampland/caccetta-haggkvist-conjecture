# Three additional outgoing steps

The 77-vertex family retaining cyclic steps one through four and choosing three distinct extra outgoing steps per row is UNSAT, with a retained independently DRAT-checked proof. At order 78, the only graph in that family with girth at least twelve is the original step-one-through-seven circulant; a second retained proof excludes every other choice vector. Full-family coverage combines the exact reduced-domain formulas with the reviewed maximum-extra bound. No new graph or counterexample was obtained.

## Family and coverage premise

At order \(n=77\) or \(78\), every row contains steps \(1,2,3,4\) and exactly three extras. An extra step at least \(n-40\) closes using at most ten fixed steps, so the initial necessary domains are \(5,\ldots,36\) and \(5,\ldots,37\).

The reviewed recurrence bound in [three_extension_structure.md](three_extension_structure.md) narrows the maximum extra to eighteen at order 77 and twenty-two at order 78. Those are the bounds used by this implementation. Any stronger reductions investigated elsewhere are not used as SAT premises or emitted as additional clauses. Full-family coverage depends on the analytic domain bound; the formula is exact for its explicitly recorded reduced domain independently of that theorem.

The 77-vertex target has no further graph restriction. The 78-vertex target requires some selected extra to exceed seven, excluding exactly the all-\(\{5,6,7\}\) labeled baseline. Unequal indegree is checked only if a graph is returned; it is not imposed. Every root is retained, and no row, rotational or shortest-cycle anchor is fixed.

## Exact row cardinality

Each possible extra arc has a Boolean variable. For every row, an exact threshold counter records the number of selected extras through threshold four. Its recurrence is

\[
z\leftrightarrow a\lor(b\land x),
\]

where \(a\) and \(b\) are the preceding prefix's threshold and next-lower threshold, and \(x\) is the new arc bit. Four clauses enforce this equivalence, with constant endpoints simplified. At the final prefix, threshold three is true and threshold four is false. This gives exactly three distinct extra arcs and, together with the four fixed arcs, exact outdegree seven.

The counter recurrence is the same independently tested recurrence used in the earlier exact encoders. The new tests also evaluate all row cardinalities on eight possible extras and compare complete graph acceptance against an independent cycle oracle. The model decoder independently recounts the selected extras rather than trusting counter bits.

## Every length and every return multiple

After \(k\) arcs from root \(u\), let the positive lifted advance be \(p\). The current tail is \((u+p)\bmod n\). A closed walk has \(p\) equal to a positive multiple of \(n\). The maximum possible advance within eleven arcs is 198 at order 77 or 242 at order 78, so the respective forbidden return advances are

\[
\{77,154\},\qquad \{78,156,234\}.
\]

All those advances are forbidden at every length from one through eleven. The largest extra steps here cannot all be split into two fixed steps, so the earlier single-terminal deficit argument is not assumed. A closed walk of any forbidden length contains a directed cycle of no greater length; conversely every short cycle produces one of the represented returns.

The start state \(R_{u,0,0}\) is true. A represented reachable state forwards to its next lifted position unconditionally for a fixed step, or conditionally on the chosen extra arc at its current tail. The following simplifications are exact:

* Positions in \([k,4k]\) are reachable using only fixed arcs, so they are constants true. None is a forbidden return because \(44<n\).
* Positions below \(k\) or above the maximum possible advance after \(k\) arcs are impossible.
* A position beyond the last possible return multiple cannot later reach a forbidden position because every step is positive.
* At length eleven, nonreturn positions need no variable or outgoing transition and may be treated as true.

Every return state is constant false. A transition out of such a state can be omitted: if an actual walk already returned earlier, that earlier contradiction rejects the graph. Otherwise the forward implications force its successive reachable states and eventually its first forbidden return. Conversely, for a graph with no short closed walk, assign the actual lifted reachability relation to every represented auxiliary; all implications and terminal conditions hold. This proves exact existential coverage of the auxiliary assignment.

The generic interface computes all possible return multiples from \(M b\), where \(M\) is its explicit maximum step and \(b\) its forbidden length bound. The necessary-domain guard implies \(fb<n\) for \(f\) fixed steps, so the fixed-only interval never contains a return. The previously audited lifted-state function is imported from [step_extension.py](step_extension.py); prior files are unchanged and their hashes are recorded.

## Semantic validation

Five tests in [three_extension_test.py](three_extension_test.py) passed in 4.550 seconds under the pinned Python 3.13.2 environment.

* Small graph equivalence covers 17,640 assignments: all \(4^7\) choices at order seven, \(4^4\) assignments on four free rows of a nine-vertex control, and \(10^3\) assignments on three free rows of an eleven-vertex control. Independent simple-cycle enumeration, a separate lifted-walk oracle, fixed-choice CNF unit propagation and complete auxiliary-extension evaluation agree.
* All 256 assignments of eight possible extra bits in one row exercise every cardinality from zero through eight; graph acceptance additionally checks the cycle predicate.
* A ten-vertex regression has a three-cycle advancing twenty and no short one-wrap return at any root.
* A seventeen-vertex regression has a five-cycle \(0\to10\to3\to13\to6\to0\), with steps ten, ten, ten, ten and eleven. It advances 51, and no return of advance seventeen or 34 exists within five arcs at any root. Thus a formula checking only the first two wraps would miss this cycle. These two regressions use the generic one-extra interface to isolate the return logic.
* At each target order, ten seeded random graphs, the baseline and the maximum-extra control give matching independent BFS and lifted-oracle results. The baseline additionally receives full CNF-extension evaluation. Independent BFS and Boolean-matrix verification accept the 78-vertex baseline with girth twelve and reject its counterexample predicate; the 77-vertex baseline is rejected for girth eleven. Tests also reject incomplete models, excess extras, fixed-data errors and failed independent verification.

## Bounded result

| Instance | Variable | Clause | Solver second | Checker second | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Fixed 78-vertex baseline | 82,992 | 1,499,316 | 0.326540 | — | SAT, independently verified |
| Order 77 | 60,984 | 918,610 | 3.898716 | 1.169725 | UNSAT, DRAT verified |
| Order 78, baseline excluded | 82,992 | 1,499,083 | 14.010768 | 3.428171 | UNSAT, DRAT verified |

The [full baseline control](three_extension_control.json) fixed all extras to \(\{5,6,7\}\), then reconstructed and independently verified the complete graph. Its girth is twelve, all in- and outdegrees are seven, and it correctly fails the counterexample predicate.

The [77-vertex result](three_extension_77.json) completed encoding, solving, independent checking and archiving in 10.039606 seconds. Its full CNF and proof are retained with raw and compressed hashes. This is an exclusion of the reduced exact family; combined with the reviewed maximum-extra bound, it excludes the entire fixed-four-step, exact-outdegree-seven family at this order. It does not exclude general CH77 graphs whose rows need not retain all four fixed cyclic steps.

Each target has one 30-second solver limit and a separate 120-second proof-checker limit. The order-78 nonbaseline search was started only after the order-77 proof had passed independent checking. No extra variant is authorized in this batch.

The [78-vertex result](three_extension_78.json) completed encoding, solving, independent checking and archiving in 25.619407 seconds. Its retained proof excludes all nonbaseline choices in the reduced domain. The maximum-extra bound extends that exclusion to the full fixed-four-step family, while the positive control establishes that the baseline itself remains valid. Both actual process handles reached terminal completion; no background solve remains. Since the only returned graph was the prescribed baseline, no new fractional LP evaluation was required.

The complete compressed CNF/proof pairs occupy 3,688,951/4,014,544 bytes at order 77 and 6,136,801/10,324,961 bytes at order 78. These are retained proof artifacts, not only solver or checker transcripts.

## Minimum-outdegree corollary

The result also applies when the original graph has minimum outdegree at least seven and contains the fixed fourth power of the directed Hamilton cycle. Retain steps one through four and select any three of the remaining outgoing arcs in each row. The resulting exact-outdegree-seven subgraph cannot have smaller girth.

At order 77, this would produce a graph in the excluded family. Thus no CH77 counterexample of minimum outdegree at least seven can contain \(C_{77}^{4}\) under a cyclic labeling.

At order 78, suppose such a graph of girth at least twelve had any arc outside steps one through seven. Select that arc as one member of its tail's extra triple, choose two other extra arcs in the same row, and choose arbitrary extra triples in all remaining rows. Each choice is possible because the original minimum outdegree is at least seven. This gives a nonbaseline graph in the excluded exact family, a contradiction. Hence every original arc lies among steps one through seven; the degree condition forces all seven at every row. The original graph is therefore exactly the baseline in that labeling, even when higher outdegree was initially permitted.

This corollary uses the same analytic domain bound and the same two SAT certificates. It imposes the fourth-power containment condition and does not exclude arbitrary CH77 graphs.

The encoder SHA-256 is `e4e54d3b830e654ae48502ccd1a72251d5b73150844b0e1d565e0280c49d1487`, and the frozen analytic-premise note SHA-256 is `e66fddf0c14ee52a807b0d9b9b8b3542490cda99f7e44404c7d2e4b5700c5047`. Each report binds both, together with imported helper and verifier hashes. The raw CNF hashes are `bdb0809c30f3e692fd6579955a1646099b4b6d55ba2fc74c7ab663e39442f5f1` at order 77 and `8c13c2cee7ac004778b572a83fac0549772137e4e8fecfc0b02f6f1c6021f28f` at order 78. The solver is CaDiCaL 3.0.1.

## Reproduction

Run from the research-unit directory with this batch's explicit test pattern:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run python -m unittest discover -s work -p three_extension_test.py -v
uv run python work/three_extension.py --n 78 --control --seconds 10 --output /private/tmp/three_extension_control.json
uv run python work/three_extension.py --n 77 --seconds 30 --output /private/tmp/three_extension_77.json
uv run python work/three_extension.py --n 78 --nonbaseline --seconds 30 --output /private/tmp/three_extension_78.json
gzip -dc work/three_extension_77.cnf.gz > /private/tmp/three_extension_77.cnf
gzip -dc work/three_extension_77.drat.gz > /private/tmp/three_extension_77.drat
/Users/Reiko/.local/bin/drat-trim /private/tmp/three_extension_77.cnf /private/tmp/three_extension_77.drat -t 120
gzip -dc work/three_extension_78.cnf.gz > /private/tmp/three_extension_78.cnf
gzip -dc work/three_extension_78.drat.gz > /private/tmp/three_extension_78.drat
/Users/Reiko/.local/bin/drat-trim /private/tmp/three_extension_78.cnf /private/tmp/three_extension_78.drat -t 120
~~~

For a completed UNSAT report, decompress its CNF and DRAT archives, match their raw hashes to the report, and run `/Users/Reiko/.local/bin/drat-trim` on the matching pair with `-t 120`. Independent verification requires exit status zero and `s VERIFIED`. A solver verdict alone is not recorded as a checked exclusion.
