# Step-deficit certificate

The complete nonempty 7-or-8 step family on 78 vertices is UNSAT under exclusion of cycles through length eleven. A compact exact encoding has 8,424 variables and 42,901 clauses. Its single bounded run returned UNSAT in 0.019880 solver seconds, and the independent DRAT checker verified the retained proof in 0.059864 seconds. This excludes a specific binary modification family of the circulant; it does not exclude general 78-vertex row repairs, weighted bases or CH77 counterexamples.

## Family and cycle coverage

For each vertex \(u\in\mathbb Z_{78}\), a bit \(F_u\) selects outgoing steps

\[
1,2,3,4,5,6,\quad 7+F_u.
\]

Every graph in this family has exactly seven distinct outgoing neighbors, with no loops or digons. Require at least one bit to be one. A cyclic rotation of the labels puts a chosen one at vertex zero, so the single normalization \(F_0=1\) preserves every nonempty assignment up to rotation. The encoding retains all 78 possible cycle roots; it imposes no selected cycle or fixed-row block.

A directed cycle of length at most eleven advances by a positive multiple of 78 when its steps are lifted to positive integers. Its total advance is at most \(11\cdot8=88<156\), so that multiple must be exactly 78. At most nine arcs advance at most 72, so the only possible short-cycle lengths are ten and eleven.

A ten-cycle must contain a step-eight arc because ten steps bounded by seven would advance at most seventy. Replace that arc by two step-four arcs, which are present at every tail. This gives an eleven-cycle. Its added intermediate vertex lies strictly within the replaced interval in the increasing lift of the original cycle; every proper partial sum remains strictly between zero and 78, so it is distinct from every other cycle vertex. Thus excluding all eleven-cycles is exactly equivalent to excluding every cycle of length at most eleven in this family.

## Exact deficit encoding

Fix a root \(u\). After \(k\) arcs, define the deficit \(t\) from the maximum advance \(8k\); the current vertex is necessarily

\[
v=(u+8k-t)\bmod78.
\]

Let \(D_{u,k,t}\) mean that such a walk is reachable. The initial state \(D_{u,0,0}\) is true. An eleven-cycle is exactly the terminal state \(D_{u,11,10}\), since \(88-10=78\); force that terminal false for every root.

A step \(s\) adds \(8-s\) to the deficit. For every source state and step whose new deficit is at most ten, emit the forward implication to the next state. Steps one through six are unconditional, step seven requires \(\neg F_v\), and step eight requires \(F_v\). Deficits never decrease, so paths whose deficit already exceeds ten cannot reach the forbidden terminal and may be omitted.

The implementation allocates auxiliary variables only for \(1\le k\le10\) and \(0\le t\le\min(10,7k)\). At \(k=0\), other deficits are impossible. At \(k=11\), other deficits have no constraint and no later transition; treating them as true removes their incoming clauses. These omissions give 8,346 reachability variables plus 78 choice variables.

Forward implications suffice. For any graph, they inductively force every actually reachable represented state. Consequently an eleven-cycle forces a false terminal and makes the CNF inconsistent. Conversely, for a graph without an eleven-cycle, assign each auxiliary its actual reachability value. Every implication then holds and every forbidden terminal remains false. This proves exact existential coverage of the auxiliary assignment, rather than relying on the solver's returned reachability labels.

## Small-parameter guard

For validation only, the same encoder accepts degree \(r\ge3\), forbidden bound \(b\ge2\), order \(n=rb+1\), and \(b<2r+3\). Steps one through \(r-1\) are fixed, and the last step is \(r\) or \(r+1\). The target deficit becomes \((r+1)b-n=b-1\).

The guard gives \((r+1)(b-2)<n\), while \((r+1)b<2n\), so only lengths \(b-1\) and \(b\) can form a short cycle. Any \((b-1)\)-cycle contains a step \(r+1\), which splits into fixed steps \(2+(r-1)\). Both are available because \(r\ge3\). The same one-wrap argument proves simplicity after splitting. The implementation rejects parameters outside this proved regime; it does not extrapolate the splitting claim to degree two.

## Validation and result

All four tests in [step_deficit_test.py](step_deficit_test.py) passed in 1.721 seconds under the pinned Python 3.13.2 environment.

* Exhaustive comparison covers all 9,344 bit assignments on orders 7, 10 and 13 with degree three and bounds two, three and four. The set-based deficit oracle agrees with independent directed BFS girth in every case.
* For all 1,152 assignments at orders 7 and 10, fixed-choice unit propagation of the CNF agrees with that graph predicate. Evaluating the CNF on the actual reachability extension also agrees.
* At the target order, 100 seeded random bit vectors and three controls—empty, one bit set, and all bits set—give matching deficit, CNF-extension and BFS results.
* The empty assignment is a positive control: its fully reconstructed graph passes independent BFS and Boolean-matrix verification with girth twelve. It correctly fails the mother-counterexample predicate. Additional tests reject incomplete models, failed independent verification, an empty assignment when nonempty is required, and unsupported generic parameters.

The [terminal result](step_deficit_result.json) records a 30-second solver limit and 120-second proof-checker limit. The solver is CaDiCaL 3.0.1. Encoding, solving, checking and archiving took 0.332164 seconds. No candidate graph was produced, so no new fractional LP was needed. The full proof is retained, not merely the checker transcript: its compressed size is 30,561 bytes, and the compressed CNF is 122,742 bytes. The checker reports a proof core using 171 input clauses and 519 resolution steps.

The source hash of [step_deficit.py](step_deficit.py) is `771f8271241870e1dbfdcf7dd7f5a8dc30dc0d844f605b7b1d887a9a473e57be`. The raw CNF hash is `c69ffb7727f852828c5e67cd6d486d7fef0f762e2758345764a9539fe403a7fb`; the raw proof hash is `d604efcc159bd69c70281591881c5a6d9cc0748a75ddb53a6cfa9b56920416de`. The JSON also binds the archive and imported-source hashes. Existing encoders and the separate regular-repair and seven-eight files were not changed.

## Reproduction

Run from the research-unit directory. The test filename intentionally stays within this batch's `step_deficit*` namespace and therefore uses an explicit discovery pattern:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run python -m unittest discover -s work -p step_deficit_test.py -v
uv run python work/step_deficit.py --seconds 30 --output /private/tmp/step_deficit_result.json
gzip -dc work/step_deficit_result.cnf.gz > /private/tmp/step_deficit_result.cnf
gzip -dc work/step_deficit_result.drat.gz > /private/tmp/step_deficit_result.drat
/Users/Reiko/.local/bin/drat-trim /private/tmp/step_deficit_result.cnf /private/tmp/step_deficit_result.drat -t 120
~~~

The independent checker must return zero and print `s VERIFIED` for the matching raw artifacts. The bounded solver process returned terminally during its first tool call; no continuing process or further run remains.
