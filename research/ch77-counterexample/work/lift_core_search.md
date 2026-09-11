# Complete five-sheet core screen

This is the predeclared necessary-core experiment from [direction_composition.md](direction_composition.md). It asks whether the five-vertex graph

\[
Q:\quad 0\to\{1,4\},\quad1\to\{2,4\},\quad
2\to\{0,4\},\quad3\to\{0,1,2\},\quad4\to\{3\}
\]

has any five-sheet permutation lift with girth at least fourteen. Every such lift has 25 vertices and 50 arcs; its minimum outdegree is one. A successful core would only satisfy a necessary condition for the seven-vertex substitution construction. It would not itself be a counterexample, since its covering optimum is \(40/3>13\).

## Coverage

The four arc permutations on \(0\to4,1\to4,2\to4,4\to3\) are identity. These arcs form a spanning tree in the underlying undirected graph. Independently relabeling sheets in each fiber makes those permutations identity in any lift, preserving the whole graph up to an explicit isomorphism. The remaining six permutations are unrestricted elements of \(S_5\). No commutativity, cycle type, connectivity, vertex transitivity, or other structural reduction is imposed.

For each free base arc \(u\to v\), Boolean variables \(X_{uvij}\) represent the image \(i\mapsto j\). Every matrix row and column has exactly one true entry, enforced by one at-least-one clause and all pairwise at-most-one clauses. Thus every bijection and only a bijection is represented. The target has 150 permutation variables.

The lifted graph uses labels \(5u+i\). Its possible arcs are the twenty fixed identity-matching arcs and the 150 variable arcs. For every lifted root \(a\), exact walk length \(k=2,\ldots,12\), and endpoint \(b\ne a\), introduce \(R_{a,k,b}\). Length-one states alias the corresponding arc constant or variable; nonexistent arcs are false. Return states \(R_{a,k,a}\) are false at every positive length through thirteen. Nonreturn endpoints at length thirteen can be true constants, because they have no outgoing recurrence.

For every possible lifted arc \(u\to v\), every root \(a\), and \(k=1,\ldots,12\), impose

\[
\bigl(R_{a,k,u}\land E_{uv}\bigr)\Rightarrow R_{a,k+1,v}.
\]

Constants are simplified. The clauses force every actual reachable state along a path until its first return. A shortest forbidden cycle therefore forces a false return state. Conversely, for a graph without a short cycle, assigning the actual exact-length reachability relation satisfies every implication. This proves exact existential coverage. A simple lifted cycle may project to a base walk with repeated vertices; it is still covered because the recurrence operates on the full lifted graph. No restriction to simple base cycles is used.

The target has 6,750 variables: 150 permutation choices and 6,600 reachability variables. Its 42,620 clauses include 660 permutation clauses and 41,960 walk implications after constant simplification. The independently developed short-word exclusion is a separate mathematical result and contributes no clause or domain reduction here. Only the previously reviewed spanning-tree gauge connects this labeled encoding to all lifts of \(Q\).

## Validation

All six tests in [lift_core_search_test.py](lift_core_search_test.py) passed on the final source in 0.233 seconds; [the record](lift_core_search_test_result.json) binds their sources. Independent source review found no defect and reran the same six tests in 0.208 seconds before the target solve. The checks include:

* All 528 Boolean matrix assignments at sheet counts two and three, with direct row/column bijection comparison; each of the 120 permutations is also accepted at each of the six \(S_5\) domains.
* All 64 normalized two-sheet lifts at four forbidden bounds, with independent BFS, fixed-choice unit propagation, and actual auxiliary extensions agreeing in all 256 cases.
* All 1,024 arbitrary two-sheet assignments before tree normalization, with every transformed arc checked against the explicit vertex bijection.
* Lifted cycles of lengths six, nine, and fifteen, accepted immediately below their lengths and rejected at their lengths. A separate girth-seven lift of \(Q\) supplies a cycle whose projection repeats base vertices, accepted at bound six and rejected at bound seven.
* Twenty complete five-sheet assignments checked against BFS and the complete target formula, plus independent decoder checks for a positive girth-four lift, incomplete models, nonbijective rows, mismatched fixed controls, and verifier disagreement.

An actual positive solver control uses a five-sheet lift of a directed triangle, with two identity tree arcs and a cyclic shift on the remaining arc. It is a 15-cycle and must satisfy the same forbidden-length bound thirteen. Its full model passed both independent girth algorithms. This control supplies every permutation explicitly; it is a semantic control, not evidence that unrestricted search finds a high-girth lift.

## Recorded run

| Run | Variables | Clauses | Solver seconds | Checker seconds | Total seconds | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Fixed 15-cycle control](lift_core_search_control.json) | 2,335 | 5,105 | 0.005535 | — | 0.019300 | SAT, independently verified |
| [Complete five-sheet core](lift_core_search_q5.json) | 6,750 | 42,620 | 0.019954 | 0.050861 | 0.215967 | UNSAT, full DRAT checked |

The target was run once with a thirty-second solver cap and a separate 120-second checker cap. It completed during the first process call. The checker returned zero with its explicit VERIFIED verdict. The full compressed [CNF](lift_core_search_q5.cnf.gz) is 161,281 bytes and the full compressed [DRAT proof](lift_core_search_q5.drat.gz) is 15,780 bytes. The report stores raw-content and compressed-archive hashes separately.

Thus **every five-sheet permutation lift of \(Q\) has a directed cycle of length at most thirteen**. Since every five-sheet lift of the seven-vertex \(B\) contains an induced five-sheet lift of \(Q\), this also excludes the proposed \(B\)-lift construction with girth fourteen. It makes no claim about other bases or arbitrary mother-conjecture candidates. The [analytic short-word argument](lift_core_structure.md) independently reaches and extends the core exclusion, but is not a premise of this SAT certificate. No six-sheet or full seven-vertex-base solver run occurred, and no process remains active.

## Reproduction

Run from the research unit with the README's cache environment:

    env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python -m unittest discover -s work -p lift_core_search_test.py -v
    env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/lift_core_search.py --control cycle15 --seconds 10 --output <control-report.json>
    env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/lift_core_search.py --seconds 30 --output <target-report.json>

Use unused report paths. The default LiftEncoding constructor regenerates the target formula; write_dimacs with an empty extra-cut list produces the recorded DIMACS bytes. Every result binds the encoder, imported DIMACS/archival/verifier helpers, and original composition note by SHA-256.

To check the retained proof without running the solver again:

    gzip -dc work/lift_core_search_q5.cnf.gz > /private/tmp/ch77-lift-core-check.cnf
    gzip -dc work/lift_core_search_q5.drat.gz > /private/tmp/ch77-lift-core-check.drat
    /Users/Reiko/.local/bin/drat-trim /private/tmp/ch77-lift-core-check.cnf /private/tmp/ch77-lift-core-check.drat -t 120

The uncompressed CNF SHA-256 is 52b04676ba1a40e04e3fbafc0a9bcb8e95396b9b1b4e44bcc75e8e102b6e4a20. The uncompressed proof SHA-256 is 9068d0ef22c181b71d89c2aea003b5aea2c70c4f0f5b08f7bc9d711bb16c5753. Both must match the report before checking or comparing regenerated data.
