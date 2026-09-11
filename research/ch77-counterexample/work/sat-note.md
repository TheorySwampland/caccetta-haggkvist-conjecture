# Exact SAT route

The unrestricted CH77 run remains **UNKNOWN**. The implementation supplies a substantially smaller exact encoding than the fixed source, an independently checked boundary example, and proof-checked exclusions of two restricted row-repair families. It supplies no counterexample and no unrestricted CH77 exclusion.

## Encoding

[sat_search.py](sat_search.py) uses Python's standard library and the installed CaDiCaL 3.0.1 executable. Each ordered pair of different vertices has one Boolean arc variable; loops therefore cannot occur. Opposite arcs receive a binary prohibition. Every row has an exact cardinality constraint, with no condition on indegree.

For each row, the threshold variable \(s_{i,j}\) means that at least \(j\) of its first \(i\) arc variables are true. The equivalence

\[
s_{i,j}\iff s_{i-1,j}\lor(s_{i-1,j-1}\land x_i)
\]

is encoded in both directions, with \(s_{i,0}=\mathrm{true}\), impossible thresholds false, and final constraints \(s_{n-1,r}\land\neg s_{n-1,r+1}\). Thresholds through \(r+1\) suffice. In particular, degree greater than seven cannot hide behind one-sided counter implications.

The `power11` girth encoding adds off-diagonal reachability variables \(R_2,R_4,R_8\), with \(R_1(i,j)=E(i,j)\). For \(a=1,2,4\), it imposes

\[
R_a(i,j)\Rightarrow R_{2a}(i,j),\qquad
R_a(i,k)\land R_a(k,j)\Rightarrow R_{2a}(i,j)
\]

for distinct endpoints and, in the second formula, three distinct vertices. It then prohibits

\[
R_8(i,j)\land R_2(j,k)\land E(k,i)
\]

for every ordered triple of distinct vertices.

Every simple path of length at most \(2a\) is either already covered by persistence or splits into two nonempty paths of length at most \(a\). Thus every cycle of length 3–11 can be split into three nonempty parts with lengths at most \((8,2,1)\), and violates a closing clause. Digons are separately forbidden. Conversely, in a graph with no cycle of length at most 11, assigning each reach variable its actual bounded-walk reachability satisfies all clauses: any violated closing clause would produce a closed walk of length at most 11, which contains such a simple cycle. The forward implications therefore give an exact existence encoding; reverse implications are unnecessary.

An optional first-row anchor fixes \(N^+(0)=\{1,\ldots,r\}\). This preserves every isomorphism class, because the outneighbors of a chosen vertex can be relabeled accordingly. It is never combined with fixed-row restrictions. No transitivity, equal indegree, cyclic symmetry, or fixed shortest cycle is imposed on the unrestricted search.

At \((n,r)=(77,7)\), the counts are:

| Component | Variable | Clause |
| --- | ---: | ---: |
| Arc | 5,852 | Included below |
| Exact-degree counter | 44,660 | 172,326 |
| Reachability, digon, closing | 17,556 auxiliary | 1,776,082 |
| Total, without anchor or fixed row | 68,068 | 1,948,408 |
| Unrestricted run, with first-row anchor | 68,068 | 1,948,484 |
| Fixed row | No additional variable | 76 per row |

Clauses stream to DIMACS, so Python need not retain the roughly two million clauses in memory. The `layered` option gives a conventional shared-source encoding for arbitrary forbidden bounds. The `cuts` option initially contains only exact degree and digon constraints. Each relaxation model undergoes complete directed BFS separation, and each witnessed forbidden cycle contributes the clause excluding its complete arc set. The separator finds at most one shortest cycle per root, deduplicated up to cyclic rotation. Cuts are necessary constraints for every valid target, but repeated restarts lose learned solver clauses and the number of needed cycle cuts can be large.

## Reference audit

The loop `range(2, k - 1)` in the [fixed reference](../input/source/sat_dir_graphs.py.txt) is correct for \(k\ge3\). Its base reachability has length one, its final layer has length at most \(k-2\), and its closing condition adds two arcs. For CH77, the last loop value is nine and the detected cycle bound is eleven. At \(k=2\), the isolated girth encoding also forbids triangles; the loop comment is therefore not a generally correct boundary justification.

The reference maintains a separate reachability calculation for every ordered pair of cycle endpoints. Direct counting at CH77 gives 3,563,868 allocated variables and 263,961,544 clauses, including its 77 allocated but overwritten counter variables. The current encoding shares reachability by source and destination and replaces the many sequential layers by powers 2, 4, and 8. Its smaller size is a modeling improvement, not evidence that unrestricted CH77 is computationally easy. A separate agent reviewed the endpoint analysis, the existence proof, and the implementation.

## Validation

[test_sat_search.py](test_sat_search.py) passes seven semantic tests:

* All 729 oriented graphs on four vertices, each checked at every exact degree 0–3 and forbidden bound 2–4, against permutation enumeration of simple cycles. This gives 8,748 fixed-assignment encoding checks.
* All 64 loopless directed graphs on three vertices at degree one and bound three, including digons.
* Every row bit pattern through seven possible neighbors, at every requested degree, for the exact counter.
* Directed cycles of every length 2–13 against `power11`, including positive controls at lengths 12 and 13.
* Cycle-witness simplicity and arc membership, and rejection of an incomplete model.
* External solver acceptance of fixed \(C_{12}(1)\) and \(C_{23}(1,2)\), both of girth 12.

The fixed degree-seven graph \(C_{78}(1,\ldots,7)\) also passes the same full `power11` encoding. Its 69,888-variable, 2,029,833-clause instance was SAT, and its returned adjacency was independently processed by [verify.py](verify.py). Both directed BFS and Boolean matrix powers give girth 12; see [sat_circulant78_verification.json](sat_circulant78_verification.json). Its CH threshold is 12, so this is an acceptance control and **not a counterexample**.

The direct and lazy-cut encodings at \((n,r,g)=(3,1,3)\) both produce UNSAT certificates accepted by the separate `drat-trim` executable. The lazy route takes two cycle cuts before exclusion. The two tiny CNF/proof pairs are retained as [sat_tiny_unsat.json](sat_tiny_unsat.json) and [sat_tiny_cuts.json](sat_tiny_cuts.json), with certificate filenames and hashes in each report.

## Bounded result

All runs used one solver process at a time. `--seconds` bounds the search phase approximately, including CNF writing; a currently writing CNF finishes before the time is checked, and the external timeout has a two-second termination allowance. Optional proof checking has its separately recorded budget; proof compression and report writing are additional finite work. A conflict cap is per solver call. UNKNOWN is recorded for any exhausted limit.

| Report | Family and limit | Outcome |
| --- | --- | --- |
| [sat_unrestricted.json](sat_unrestricted.json) | All CH77 isomorphism classes; first-row anchor; 30 seconds, 100,000 conflicts | UNKNOWN; 30.317 seconds elapsed |
| [sat_cycle_cuts.json](sat_cycle_cuts.json) | Same class; lazy cycle cuts; 30 rounds, 15 seconds | UNKNOWN; 937 cuts in 30 rounds, 6.151 seconds; final relaxation still has triangles |
| [sat_repair14.json](sat_repair14.json) | Fixed rows 0–62, free rows 63–76; 10,000 conflicts | UNKNOWN; 1,953,196 clauses; 2.704 seconds |
| [sat_repair7.json](sat_repair7.json) | Fixed rows 0–69, free rows 70–76 | Proof-checked UNSAT; 1,953,728 clauses |
| [sat_repair8.json](sat_repair8.json) | Fixed rows 0–68, free rows 69–76 | Proof-checked UNSAT; 1,953,652 clauses |

The repair family starts from \(C_{78}(1,\ldots,7)\), deletes vertex zero, and relabels each remaining old vertex \(v\) as \(v-1\). A fixed prefix row retains its original seven neighbors. Every free suffix row may discard all inherited arcs and choose any seven distinct targets, subject to the global target conditions. Thus the seven-row exclusion is stronger than failure of pure arc addition.

For every tested free suffix of size at least seven, all fixed prefix arcs are nonwrapping steps 1–7. Consequently this family is **identical** to fixing the same prefix of \(C_{77}(1,\ldots,7)\). These certificates independently verify subcases of the consecutive-row structural obstruction; they do not exclude a separate graph class and do not establish unrestricted CH77.

Both restricted UNSAT instances are already contradictory by unit propagation. The archived proof is the two-byte DRAT file `0` followed by a newline, independently rechecked against the full CNF. This replaces the solver's much larger preprocessing-deletion log. The seven-row checker uses an 869-clause core; the eight-row checker uses a 1,649-clause core. Each complete CNF is retained in gzip form, and each report records the SHA-256 of the **uncompressed** DIMACS and of the checked proof. The proof checker certifies the CNF; the encoding proof and semantic tests are also necessary to connect it to the graph family.

## Reproduction

Run from the unit root, using its isolated environment:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python -m unittest discover -s work -p test_sat_search.py -v
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/sat_search.py --mode repair --free-rows 8 --seconds 20 --conflicts 100000 --check-proof --proof-seconds 20 --output /private/tmp/ch77-sat-repair8.json
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/sat_search.py --anchor --seconds 30 --conflicts 100000 --output /private/tmp/ch77-sat-unrestricted.json
```

To check the archived certificate directly, with no solver search:

```sh
gzip -dc work/sat_repair8.cnf.gz > /private/tmp/ch77-sat-repair8.cnf
shasum -a 256 /private/tmp/ch77-sat-repair8.cnf work/sat_repair8.drat
drat-trim /private/tmp/ch77-sat-repair8.cnf work/sat_repair8.drat
```

The expected eight-row CNF hash is `8289a2a2638e8eea990274c6929d299972a4e58604a3aa3d082b808e42a9ebd9`; the proof hash is `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`. The seven-row CNF hash is `0c2d6d73917d1a539e498f08d9dda5903d62dd2e4be11698d8d9eaae91ec785b`; its proof is identical. The compressed CNFs are about 6.1 MiB each. Substitute `7` for `8` in the direct-check commands to verify the other family. The checker should print `s VERIFIED` and identify unit-propagation contradiction in the input.

The next useful exact route is stronger structural anchoring, particularly a rigorously justified shortest-cycle decomposition. The current unrestricted model reaches its time limit without a graph, while naive cuts keep producing triangles. Increasing these same bounded runs alone would provide little information about the mechanism needed for a counterexample.
