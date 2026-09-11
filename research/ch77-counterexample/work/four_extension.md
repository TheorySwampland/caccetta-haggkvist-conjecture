# Four extra arcs with modular reachability

Both target searches retaining cyclic steps one through three and choosing four distinct extra outgoing arcs per row returned UNKNOWN after their separate 30-second solver limits. The 77-vertex CH77 family and the order-78 unequal-indegree family remain unresolved. Both positive baseline labelings passed independent graph verification, and their regularity caused the intended proof-checked rejection when the indegree constraint was enabled. No new graph or counterexample was obtained.

## Graph family and degree condition

For \(n=77\) or \(78\), every row contains forward steps \(1,2,3\) and four distinct extras. A step at least \(n-30\) closes through at most ten fixed steps, giving a cycle of length at most eleven. The complete necessary extra-step domains are therefore \(4,\ldots,46\) at order 77 and \(4,\ldots,47\) at order 78. No stronger structural bound or local compatibility cut is used in the recorded formulas.

An exact threshold counter per row enforces four true extra-arc variables and a false fifth threshold. The recurrence \(z\leftrightarrow a\lor(b\land x)\) uses the same verified exact-cardinality clauses as the preceding encoders. Together with the three fixed arcs, this ensures exact outdegree seven and 539 or 546 total arcs respectively.

The 77-vertex target imposes no indegree constraint. The 78-vertex constructive target requires unequal indegree. Since the average indegree is seven, this is equivalent to the existence of a vertex with indegree at least eight. A cyclic rotation moves that witness to vertex zero without changing any allowed relative step. At zero there are exactly three fixed incoming arcs. The remaining condition is consequently

\[
\sum_{s=4}^{47}X_{-s\bmod78,s}\ge5.
\]

The encoding enforces that threshold directly. No other graph anchor or symmetry restriction is used. This witness normalization preserves every nonregular graph in the unfixed family up to rotation; it is not a relabeling claim for arbitrary fixed-control data.

Unequal indegree excludes every relabeling of the regular circulant. It also excludes other regular graphs, including any nonisomorphic regular graph that might exist. Thus an UNSAT result with this condition would exclude nonregular templates only, not classify all regular graphs in the family. Every SAT witness requires independent graph verification. A girth-twelve order-78 witness would then need exact fractional LP analysis before it could support a weighted counterexample construction.

## Modular exact-length encoding

The earlier lifted encoding can require positions through six complete laps for these step bounds. Instead, let \(R_{u,k,v}\) mean that a walk of exactly \(k\) arcs from root \(u\) reaches vertex \(v\) modulo \(n\). Returning to \(u\) is forbidden for every \(1\le k\le11\), regardless of the walk's lifted advance. This represents every wrap count automatically.

At length one, the state is exactly its arc: a constant true for fixed steps, the corresponding Boolean variable for an available extra step, or false otherwise. No length-one auxiliary is needed. At lengths two through ten, the nonroot states are Boolean reachability variables except for the known fixed-only interval. A walk of \(k\) fixed steps realizes every advance in \([k,3k]\); these states are constants true. Since \(33<n\), that interval contains no return. At length eleven, nonroot endpoints have no subsequent transition and may be true.

For each root, length and current tail, a fixed arc forwards reachability unconditionally. An extra arc forwards it conditional on its selection variable. The diagonal state is always false. If a walk returns earlier, that earlier return already rejects the graph, so no continuation from a false diagonal is needed.

These forward implications are exact in the existential auxiliary sense. An actual short cycle forces its successive exact-length states and then a false return state. Conversely, when no forbidden closed walk exists, assign the actual exact-length modular reachability relation; every implication, arc alias and fixed-only constant agrees. Every short closed walk contains a cycle no longer than itself. Thus the formula is equivalent to forbidding all directed cycles through length eleven, without a single-wrap or cycle-splitting assumption.

The selected representation has 43,659 reachability variables at order 77 and 44,928 at order 78. It stores only residues at each length, instead of a separate state for each possible lifted position. This is a model-size decision; no runtime improvement over an unrun lifted variant is claimed.

## Explicit regular control

The ordinary baseline uses extras \(\{4,5,6,7\}\) in every row. The second control independently reconstructs the inverse image of the standard circulant under

\[
\pi(2j)=4j\pmod{78},\qquad \pi(2j+1)=4j+1\pmod{78}.
\]

This is a permutation. Its relabeled graph retains fixed steps one through three but omits step four. Even tails have extras \(\{40,41,42,43\}\), and odd tails have extras \(\{39,40,41,42\}\). The tests compare the independently reconstructed permutation and every adjacency row against the existing [cyclic-label record](cyclic_label_rigidity.json). Both controls are regular, have girth twelve, and are isomorphic to the same standard circulant. A merely nonbaseline labeled graph would therefore be insufficient as a novelty test.

For a negative order-77 control, the permutation \(\pi(u)=2u\pmod{77}\) gives extras \(\{39,40,41,42\}\) at every row. Its girth is eleven, so it must be rejected even when regular graphs are allowed.

## Validation

Five tests in [four_extension_test.py](four_extension_test.py) passed in 5.219 seconds. Independent review reran them successfully in 5.734 seconds and approved the encoding before either target solve.

* Small-family comparison covers 7,082 graph/configuration cases: all \(3^6\) one-extra assignments at order six, all \(3^7\) two-extra assignments at order seven, and \(5^4\) assignments on four free rows of an eleven-vertex four-extra control, each with the indegree condition disabled and enabled. Simple-cycle enumeration, modular reachability, full fixed-choice CNF unit propagation and complete auxiliary extension agree. The accepted cases include nonregular graphs.
* All 256 assignments of eight possible extra bits in a row test exact-four cardinality together with the graph predicate.
* At orders 77 and 78, both explicit baseline labelings receive complete CNF-extension evaluation with nonregularity disabled and enabled. The 78-vertex controls pass only when regularity is allowed; the 77-vertex controls fail the girth condition. Accepted controls are reconstructed and independently checked with both BFS and Boolean-matrix verification.
* Two-wrap-only and three-wrap-only short-cycle regressions are rejected. An explicit nonregular six-vertex graph is rotated to put its high-indegree vertex at zero, then accepted with the witness constraint.
* Decoder and parameter checks reject incomplete models, failed independent verification and a step beyond the proved necessary domain.

## Bounded result

The authorized target pair consists of one 30-second order-77 solve and one 30-second order-78 nonregular solve. Positive controls have individual ten-second solver limits; their rejection controls use the same limit. Proof checking has a separate 120-second bound.

| Instance | Variable | Clause | Solver second | Result |
| --- | ---: | ---: | ---: | --- |
| Ordinary baseline, regular allowed | 64,740 | 2,088,294 | 0.465307 | SAT, independently verified |
| p3 baseline, regular allowed | 64,740 | 2,088,294 | 0.422509 | SAT, independently verified |
| Ordinary baseline, indegree witness imposed | 64,950 | 2,089,086 | 0.510810 | UNSAT, DRAT verified |
| p3 baseline, indegree witness imposed | 64,950 | 2,089,086 | 0.664465 | UNSAT, DRAT verified |
| Order 77 | 62,755 | 1,985,753 | 30.043289 | UNKNOWN |
| Order 78, unequal indegree | 64,950 | 2,088,774 | 30.038085 | UNKNOWN |

The [ordinary baseline](four_extension_control_baseline.json) was SAT in 0.465307 solver seconds, and the [p3 relabeling](four_extension_control_p3.json) was SAT in 0.422509 seconds. Each has 64,740 variables and 2,088,294 clauses. Their complete graphs were independently verified, with all in- and outdegrees seven and girth twelve; both correctly fail the counterexample predicate.

The [ordinary rejection control](four_extension_reject_baseline.json) passed independent DRAT checking in 2.091768 seconds, and the [p3 rejection control](four_extension_reject_p3.json) passed in 1.817017 seconds. Their total encoding, solving, checking and archival times were 25.789088 and 26.026561 seconds. The complete CNFs and proofs are retained. These proofs reject the two fixed regular controls under a deliberately incompatible indegree condition; they are not exclusions of the unfixed search families.

The [order-77 target](four_extension_77.json) used 32.365125 seconds including encoding. Its terminal UNKNOWN supplies no graph and no UNSAT certificate. The recorded CNF hash is `72eb9fbe41e1d7b8664599f3aad27bf13bc9a8f6c58c2e94002fb55e70cf8d6a`. The fixed-three-step CH77 family remains unresolved by this run.

The [order-78 target](four_extension_78.json) used 32.453120 seconds including encoding and likewise returned terminal UNKNOWN. Its CNF hash is `b873ffa55dabd325e7e78ec1719c5e05c7b4637b21af2513cb63190f2b5141ae`. No candidate graph was available for a new exact fractional LP. Both actual target process handles reached terminal completion, and the batch stopped without another variant. No exclusion of an unfixed family follows from these results.

The source SHA-256 is `2c7fa55a3e8749562034020e2062455ccdda29b3b76aeec8ceb82200d823d118`. Every result binds this source and the imported helper/verifier hashes. The solver is CaDiCaL 3.0.1. The separately developed local compatibility clauses were not used; evaluating them would require a new, explicitly recorded experiment. Earlier sources and artifacts were not changed.

## Reproduction

Run from the research-unit directory:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run python -m unittest discover -s work -p four_extension_test.py -v
uv run python work/four_extension.py --n 78 --control baseline --seconds 10 --output /private/tmp/four_extension_control_baseline.json
uv run python work/four_extension.py --n 78 --control p3 --seconds 10 --output /private/tmp/four_extension_control_p3.json
uv run python work/four_extension.py --n 78 --control baseline --nonregular --seconds 10 --output /private/tmp/four_extension_reject_baseline.json
uv run python work/four_extension.py --n 78 --control p3 --nonregular --seconds 10 --output /private/tmp/four_extension_reject_p3.json
uv run python work/four_extension.py --n 77 --seconds 30 --output /private/tmp/four_extension_77.json
uv run python work/four_extension.py --n 78 --nonregular --seconds 30 --output /private/tmp/four_extension_78.json
gzip -dc work/four_extension_reject_baseline.cnf.gz > /private/tmp/four_extension_reject_baseline.cnf
gzip -dc work/four_extension_reject_baseline.drat.gz > /private/tmp/four_extension_reject_baseline.drat
/Users/Reiko/.local/bin/drat-trim /private/tmp/four_extension_reject_baseline.cnf /private/tmp/four_extension_reject_baseline.drat -t 120
gzip -dc work/four_extension_reject_p3.cnf.gz > /private/tmp/four_extension_reject_p3.cnf
gzip -dc work/four_extension_reject_p3.drat.gz > /private/tmp/four_extension_reject_p3.drat
/Users/Reiko/.local/bin/drat-trim /private/tmp/four_extension_reject_p3.cnf /private/tmp/four_extension_reject_p3.drat -t 120
~~~

For a completed UNSAT result, decompress its matching `.cnf.gz` and `.drat.gz` artifacts, compare their raw hashes with the report, and invoke `/Users/Reiko/.local/bin/drat-trim` with both paths and `-t 120`. Checked exclusion requires return status zero and `s VERIFIED`, in addition to the solver's verdict.
