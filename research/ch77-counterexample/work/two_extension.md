# Two additional outgoing steps

Both bounded exact searches are UNSAT with retained independently DRAT-checked proofs. The reduced 77-vertex family has no graph of girth at least twelve. At 78 vertices, its only such graph is the original step-one-through-seven circulant. The analytic maximum-step bound in [two_extension_structure.md](two_extension_structure.md) extends these conclusions to the full family retaining cyclic steps one through five and adding exactly two distinct outgoing steps per row. No counterexample or new fractional template was found.

## Coverage premise

Every vertex retains forward steps \(1,\ldots,5\). The structural note proves that girth at least twelve forces both additional steps into \(\{6,7,8\}\) at order 77 or \(\{6,7,8,9\}\) at order 78. Its proof first excludes an extra step at least \(n-50\) using a return of at most ten fixed steps. A separate greedy-excess argument then excludes every maximum of nine or more at order 77 and ten or more at order 78.

That bound is an explicit analytic premise for full-family coverage. The SAT formulas themselves cover the reduced domains exactly: each of 77 rows independently chooses one of three pairs, or each of 78 rows independently chooses one of six pairs. No row is required to retain step six, and no selected-cycle or row-rotation anchor is imposed. The optional anchors described in the structural note are not used here.

At order 77 there is no additional restriction. At order 78 a single disjunction requires that some row contain step eight or nine. With exactly two extras, this is equivalent to excluding the all-\(\{6,7\}\) baseline vector. It does not impose unequal indegree. The baseline is separately reconstructed and independently verified.

## Exact cardinality and cycle encoding

Let \(X_{u,s}\) indicate that row \(u\) selects extra step \(s\). If there are \(q\) possible extras, put a positive clause on every \((q-1)\)-subset of its row variables and a negative clause on every triple. The former forbids fewer than two true variables; the latter forbids more than two. Together they enforce exactly two distinct extras, hence exact outdegree seven when added to the five fixed steps.

The maximum permitted step is \(M=8\) at order 77 and \(M=9\) at order 78. A cycle with at most eleven arcs advances by a positive multiple of \(n\), but its total advance is less than \(2n\). It therefore makes exactly one lap.

Any such cycle can be extended to length eleven. If its current length is smaller than eleven, some arc has step at least two because the total advance is \(n>11\). Every step from two through \(M\le9\) splits into two positive steps at most five, both fixed and available at every tail. Splitting inserts a vertex strictly inside the replaced interval in the increasing one-lap lift, so no repeated vertex is introduced. Repeat until the cycle has eleven arcs. Thus exclusion of eleven-cycles is equivalent to exclusion of every cycle through length eleven in these reduced families.

For each root \(u\), after \(k\) arcs let \(t\) be the deficit from maximum advance \(Mk\). The current tail is

\[
v=(u+Mk-t)\bmod n.
\]

Start with the constant true state \(D_{u,0,0}\). Each fixed step \(s\le5\) forwards reachability unconditionally to \(D_{u,k+1,t+M-s}\); an extra step forwards it conditional on \(X_{v,s}\). For every root, the forbidden terminal is

\[
D_{u,11,11M-n}=\mathrm{false},
\qquad 11M-n=
\begin{cases}
11,&n=77,\\
21,&n=78.
\end{cases}
\]

Deficits never decrease, so states beyond the target can be omitted. At length zero only deficit zero is possible. At length eleven only the forbidden terminal matters, and other terminal states can be true. Auxiliary variables are allocated only for lengths one through ten and deficits at most both the target and \(k(M-1)\).

Forward implications suffice for exact existential coverage. They force every actually reachable represented state, making an eleven-cycle inconsistent with its false terminal. Conversely, if a graph has no eleven-cycle, assigning the actual reachability relation satisfies every implication and terminal condition. Together with the splitting argument and exact row cardinality, this establishes the formula's equivalence to the reduced graph family without relying on the solver's auxiliary labels.

The generic test interface explicitly requires \(f+2\le M\le2f\), \(M<n\), \(2\le b<n\), and \(n\le bM<2n\), where fixed steps are one through \(f\) and the forbidden bound is \(b\). These guards ensure that every relevant cycle makes one lap and can be extended to length \(b\) using fixed-step splits. The implementation rejects parameters outside this proved regime.

## Validation

All five tests in [two_extension_test.py](two_extension_test.py) passed in 0.730 seconds under the pinned Python 3.13.2 environment.

* Exact graph/CNF comparison covers 3,564 small assignments: all 2,187 assignments at order seven with three possible extra pairs, all 81 assignments on four free rows of an eleven-vertex positive control, and all 1,296 assignments on four free rows of a fifteen-vertex control with six possible pairs. Independent simple-cycle enumeration, a separate set-based deficit oracle, fixed-choice unit propagation and actual-reachability CNF extension agree.
* A separate check covers all sixteen truth assignments of a row with four possible extras, including cardinalities zero, one, three and four.
* Forty-four target-order assignments—twenty seeded random graphs and two controls at each order—give matching BFS, deficit-oracle and CNF-extension results.
* A two-cycle at order eleven is explicitly split into a three-cycle, exercising the shorter-cycle reduction. Decoder tests reject nonbaseline violations, excess selected extras, incomplete assignments and failed independent verification; unsupported generic parameters are also rejected.

Before either target solve, the [78-vertex baseline control](two_extension_control.json) fixed every pair to \(\{6,7\}\). It was SAT. The complete graph passed the independent BFS and Boolean-matrix verifier with exact outdegree seven, every indegree seven and girth twelve. It correctly fails the mother-counterexample predicate. The 77-vertex baseline is rejected by the tests because its girth is eleven.

## Bounded result

| Instance | Variable | Clause | Solver second | Checker second | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| Fixed 78-vertex baseline | 16,068 | 108,420 | 0.029056 | — | SAT, independently verified |
| Order 77 | 9,163 | 47,894 | 0.020190 | 0.056665 | UNSAT, DRAT verified |
| Order 78, baseline excluded | 16,068 | 108,265 | 0.076742 | 0.103203 | UNSAT, DRAT verified |

The [77-vertex report](two_extension_77.json) records 0.338324 seconds including encoding, solving, checking and archiving; the [78-vertex report](two_extension_78.json) records 0.908490 seconds. Each target was solved once with a 30-second limit and a separate 120-second proof-checker limit. Both returned terminally during their initial tool calls. No continuing process or additional variant remains.

The complete compressed CNF/proof pair occupies 154,955/24,303 bytes at order 77 and 358,356/164,195 bytes at order 78. These are proof certificates for the reduced exact families. Combining them with the separately proved maximum-extra bound excludes the full fixed-five-step family at order 77 and gives baseline uniqueness at order 78. This does not exclude general graphs or row repairs that also remove one of the first five fixed steps. No new LP was required because no new graph was returned.

## Minimum-degree consequence

The classification also applies when the minimum outdegree is at least seven and the graph contains all five fixed cyclic steps. Select any two additional outgoing arcs in each row and delete the other additional arcs. This preserves the fixed steps, gives exact outdegree seven, and cannot create a short cycle.

At order 77, the selected subgraph contradicts the proved exclusion. At order 78, every such selection must give the baseline pairs \(\{6,7\}\) in all rows. If an additional arc with any other step existed, selecting it together with another additional arc at its tail would contradict that classification. The minimum-degree condition supplies at least two additional arcs, so the only possible original graph is exactly \(C_{78}(1,\ldots,7)\).

Thus no CH77 counterexample can contain the fifth power of a directed Hamiltonian cycle. At order 78, a girth-at-least-twelve graph of minimum outdegree at least seven containing that power must be the standard circulant. These statements are invariant under relabeling but retain the full fixed-power premise. The thinning argument and its uniqueness consequence passed independent review.

## Reproduction and source binding

The [encoder](two_extension.py) SHA-256 is `88cbfa2abfaf76b2f6573774fdd918deb4613ad060168119f57525c258adb5f5`. Each report also binds the exact structural-premise note, whose SHA-256 is `a91e26e7ae1b5969d97ba8bd7e31661b5c8b39106170c11ddfe9b485f05c8152`, and the imported helper/verifier sources. The raw CNF hashes are `b2e69311802192b17741188bcfb4135e4b0fb3baa35967d7adb5ce51325a3552` at order 77 and `5fb21b8ac407d3c9d996b5014a4b7818cc6f88f65b04ad304a4975da1932a7c4` at order 78. Raw and archive proof hashes are recorded separately in the JSON reports. The solver is CaDiCaL 3.0.1.

Run from the research-unit directory with an explicit test pattern for this batch's namespace:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run python -m unittest discover -s work -p two_extension_test.py -v
uv run python work/two_extension.py --n 78 --control --seconds 10 --output /private/tmp/two_extension_control.json
uv run python work/two_extension.py --n 77 --seconds 30 --output /private/tmp/two_extension_77.json
uv run python work/two_extension.py --n 78 --nonbaseline --seconds 30 --output /private/tmp/two_extension_78.json
gzip -dc work/two_extension_77.cnf.gz > /private/tmp/two_extension_77.cnf
gzip -dc work/two_extension_77.drat.gz > /private/tmp/two_extension_77.drat
/Users/Reiko/.local/bin/drat-trim /private/tmp/two_extension_77.cnf /private/tmp/two_extension_77.drat -t 120
gzip -dc work/two_extension_78.cnf.gz > /private/tmp/two_extension_78.cnf
gzip -dc work/two_extension_78.drat.gz > /private/tmp/two_extension_78.drat
/Users/Reiko/.local/bin/drat-trim /private/tmp/two_extension_78.cnf /private/tmp/two_extension_78.drat -t 120
~~~

Each independent checker must return zero and print `s VERIFIED` for the matching raw artifacts. Earlier encoders and result files were not modified.
