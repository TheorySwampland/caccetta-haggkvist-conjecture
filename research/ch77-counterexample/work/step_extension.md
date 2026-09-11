# Larger forward-step certificate

The exact SAT search excludes every 77-vertex choice graph with fixed forward steps one through six and one additional outgoing step per row. At 78 vertices, it excludes every such graph except the original step-one-through-seven circulant. Both conclusions have retained independently DRAT-checked proofs. The separately verified baseline is the only SAT control returned; no new graph or counterexample was found.

## Exact family and necessary domain

Vertices are cyclically labeled \(0,\ldots,n-1\), with \(n=77\) or \(78\). Every row contains steps \(1,\ldots,6\), plus one selected step \(s_u\). The fixed steps are present at every tail. If \(s_u\ge n-60\), the return distance \(n-s_u\) lies between one and sixty. Write that distance as a sum of at most ten integers in \(1,\ldots,6\); their fixed arcs close the selected arc into a cycle of length at most eleven. Thus a valid graph necessarily satisfies

\[
7\le s_u\le n-61.
\]

The tested domains are therefore \(7,\ldots,16\) at order 77 and \(7,\ldots,17\) at order 78. Each row has one-hot choice variables: an at-least-one clause and all pairwise at-most-one clauses. Exact outdegree seven and simplicity follow directly from the row construction. All roots and all lengths through eleven are represented; no selected shortest cycle, root normalization or theorem-based exclusion clause is imposed.

The 77-vertex run has no further restriction and would return a full CH77 counterexample if satisfiable. The 78-vertex run additionally requires at least one \(s_u\ne7\), expressed as one disjunction over all non-seven choice variables. This excludes the labeled baseline vector. It does not impose unequal indegree or assert that a different vector must be nonisomorphic to the baseline; those would require further verification of a returned graph.

## Lifted reachability

Lift each positive forward step to an integer. A walk beginning at root \(u\), after \(k\) arcs with total advance \(p\), ends at vertex \((u+p)\bmod n\). A closed walk corresponds to a positive multiple of \(n\). At order 77, eleven arcs advance at most \(176<3n\), and at order 78 at most \(187<3n\); both \(n\) and \(2n\) must therefore be forbidden, at every length through eleven. A closed walk of any such length contains a directed cycle of no larger length, and each forbidden cycle supplies a closed walk.

For each root, the encoding represents reachability \(R_{u,k,p}\). The initial state \(R_{u,0,0}\) is true. Every \(R_{u,k,n}\) and \(R_{u,k,2n}\), for \(1\le k\le11\), is false. From a state with current tail \(v=(u+p)\bmod n\), a fixed step \(s\le6\) implies \(R_{u,k+1,p+s}\) unconditionally. A selected step \(s\ge7\) implies that state conditional on the corresponding one-hot variable at tail \(v\).

Several exact simplifications reduce the representation:

* Every position in \([k,6k]\) is reachable by \(k\) fixed steps, so these states are constants true. Here \(6\cdot11<n\), so none is a forbidden return.
* Positions below \(k\) or above the maximum possible advance for that length are impossible.
* Positions exceeding \(2n\) cannot later reach either forbidden advance because all steps are positive.
* At length eleven, nonreturn positions need no variable because there is no subsequent transition. They may be treated as true.

The generic test interface applies the same argument to fixed steps \(1,\ldots,f\), forbidden bound \(b\), and maximum choice \(n-f(b-1)-1\). It computes every possible positive return multiple, rather than hardcoding two. It rejects an empty necessary choice domain. Nonemptiness implies \(fb<n\), which justifies the fixed-interval constants.

Only forward implications are required. In a satisfying assignment, induction forces every actual reachable state until a forbidden return; the first such return would force a constant false and is impossible. Conversely, if the graph has no forbidden closed walk, assign every represented auxiliary its actual lifted reachability value. Each implication holds, the fixed-interval constants agree with actual reachability, and no terminal is reached. This proves exact existential coverage of the auxiliary variables. No reachability approximation or omitted second-wrap constraint is used.

## Validation

All four tests in [step_extension_test.py](step_extension_test.py) passed in 2.472 seconds under the pinned Python 3.13.2 environment.

* Exhaustive checks cover 8,780 choice assignments in three small families: \((n,f,b)=(5,1,2),(7,1,3),(8,2,2)\). Direct simple-cycle enumeration, the separate set-based lifted-walk oracle, fixed-choice CNF unit propagation and the actual reachability extension all agree.
* A regression requires the second wrap: at order ten with fixed step one and bound three, choose step seven everywhere except step six at vertex four. There is no return of lifted length ten within three arcs at any root, but \(0\to7\to4\to0\) advances twenty and is a three-cycle. The full encoding rejects it.
* At each target order, ten seeded random assignments, the all-seven baseline and the all-maximum assignment give matching BFS, lifted-oracle and CNF-extension results.
* Acceptance tests cover exact-one choice, the nonbaseline condition, incomplete models, failed independent verification and the empty-domain guard. The 77-vertex all-seven graph is rejected for girth eleven; the 78-vertex baseline independently has girth twelve.

Before either target search, the [full baseline control](step_extension_control.json) fixed every choice to seven at order 78. CaDiCaL returned SAT. The decoder reconstructed the complete graph and checked exact degree, girth and cycle existence with the independent BFS and Boolean-matrix verifier. All indegrees are seven. The graph correctly fails the mother-counterexample predicate because its girth equals \(\lceil78/7\rceil=12\).

## Bounded result

| Instance | Variable | Clause | Solver second | Checker second | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Order-78 fixed baseline control | 46,410 | 684,138 | 0.137757 | — | SAT, independently verified |
| Order 77 | 42,119 | 580,349 | 0.139818 | 0.283193 | UNSAT, DRAT verified |
| Order 78, some choice differs from seven | 46,410 | 684,061 | 0.295886 | 0.537649 | UNSAT, DRAT verified |

The [77-vertex report](step_extension_77.json) records 2.947968 seconds for encoding, solving, checking and archiving; the [78-vertex report](step_extension_78.json) records 4.664447 seconds. Each target was run once with a 30-second solver limit and a separate 120-second checker limit. Both processes returned terminally and no continuing process remains. The complete compressed proofs are retained: 130,093 bytes at order 77 and 1,563,930 bytes at order 78. Their compressed CNFs occupy 2,203,040 and 2,425,784 bytes respectively.

These certificates are independent corroboration of the separately developed structural arguments: they encode the complete necessary choice domains directly and add no analytic rigidity conclusion as a clause. The results classify this fixed forward-interval family, not arbitrary digraphs or arbitrary row repairs. No new LP evaluation was needed because the only returned graph was the prescribed baseline. Uniform primal and dual fractional covering vectors \(1/7\) already certify that baseline's value \(78/7\).

## Reproduction and binding

The [source](step_extension.py) SHA-256 is `48c9f354b94687e86359ab24817bd8650ac7e50b56b9fd60cc97f87212754e5d`. Each report records the imported helper and verifier hashes as well as separate raw and compressed certificate hashes. The solver is `/opt/homebrew/bin/cadical`, version 3.0.1. No existing encoder or prior result was modified.

Run from the research-unit directory; use the explicit test pattern because all files in this batch share the `step_extension*` prefix:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run python -m unittest discover -s work -p step_extension_test.py -v
uv run python work/step_extension.py --n 78 --control --seconds 10 --output /private/tmp/step_extension_control.json
uv run python work/step_extension.py --n 77 --seconds 30 --output /private/tmp/step_extension_77.json
uv run python work/step_extension.py --n 78 --nonbaseline --seconds 30 --output /private/tmp/step_extension_78.json
~~~

Check the archived proofs without rerunning the solver:

~~~sh
gzip -dc work/step_extension_77.cnf.gz > /private/tmp/step_extension_77.cnf
gzip -dc work/step_extension_77.drat.gz > /private/tmp/step_extension_77.drat
/Users/Reiko/.local/bin/drat-trim /private/tmp/step_extension_77.cnf /private/tmp/step_extension_77.drat -t 120
gzip -dc work/step_extension_78.cnf.gz > /private/tmp/step_extension_78.cnf
gzip -dc work/step_extension_78.drat.gz > /private/tmp/step_extension_78.drat
/Users/Reiko/.local/bin/drat-trim /private/tmp/step_extension_78.cnf /private/tmp/step_extension_78.drat -t 120
~~~

Each checker must return zero and print `s VERIFIED` for the matching raw artifacts. The raw CNF hashes are `324d300364e6b9727d6c47c59b9d2ab20c86881308abf9c7a7a054a98e1bc605` at order 77 and `99694b1bd905af5cce895fe31b9700626c7a5c72f454a9b017d6eba2765e698b` at order 78.
