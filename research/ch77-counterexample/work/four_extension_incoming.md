# Incoming capacity clause search

This batch adds the reviewed incoming pair/triple capacity clauses to the complete modular four-extra encoding in [four_extension.py](four_extension.py). It retains every row choice and every modular girth constraint from that encoder. The added clauses introduce no variables and preserve the represented graph family.

## Scope

At order 77, each row contains the cyclic steps 1, 2, 3 and exactly four distinct extras from 4 through 46. At order 78, the extra domain is 4 through 47. These upper bounds are necessary: an extra of size at least \(n-30\) closes with at most ten fixed steps. The formula forbids all directed cycles of length at most eleven, including cycles whose positive lifted steps wind around the vertex set more than once.

The order-78 target additionally has indegree at least eight at vertex zero. Every row has outdegree seven, so the mean indegree is seven and unequal indegree is equivalent to the existence of a vertex with indegree at least eight. A cyclic rotation moves that witness to zero while preserving all step domains and fixed arcs. Thus the target covers every graph in this family with unequal indegree, up to this rotation. It does not cover the other regular graphs. No graph anchor or particular baseline labeling is imposed on either target.

The two controls fix the entire graph to the ordinary order-78 baseline and its explicit parity relabeling. The latter has extra steps 40, 41, 42, 43 in even rows and 39, 40, 41, 42 in odd rows. Both are regular with girth twelve and are tested with nonregularity disabled. Their fixed labels are control restrictions, not search symmetries.

## Added clause

The sole new mathematical premise is the completed incoming-domain argument in [four_extension_structure.md](four_extension_structure.md). Write \(D=\{4,\ldots,n-31\}\). An incoming extra of size \(s\) at vertex \(v\), followed by an outgoing extra of size \(t\), closes a short cycle with fixed steps whenever \(n-27\leq s+t\leq n\). Consequently the outgoing extra choices compatible with that incoming arc form

\[
A_s=\{t\in D:s+t\notin[n-27,n]\}.
\]

If a set of selected incoming arcs has fewer than four common allowed outgoing extras, it is impossible in the target family. The cited proof shows that every such local failure contains a minimal pair or triple and supplies the complete formulas for those patterns. For each pattern \(P\) and every head \(v\), the encoder adds

\[
\bigvee_{s\in P}\neg X_{(v-s)\bmod n,s}.
\]

At order 77 there are 74 pairs and 264 triples per head, giving 26,026 clauses. At order 78 there are 70 pairs and 312 triples per head, giving 29,796 clauses. These clauses concern selected incoming arcs; the separate row counters still enforce four outgoing extras. No separated two-extra kernel clauses or other structural restriction are added.

The subclass emits the original formula first and this all-negative suffix second. The original forward implications force every actual exact-length reachable endpoint. Assigning those actual reachable sets to the auxiliary variables provides the converse. False return states at every length through eleven exclude every short directed cycle. Since every valid graph also satisfies the proved incoming capacity clauses, their addition preserves exact coverage of the stated target.

## Validation

The five tests in [four_extension_incoming_test.py](four_extension_incoming_test.py) passed in 13.392 seconds, with a source-bound [test record](four_extension_incoming_test_result.json). An independent reviewer approved the source before the targets and reran all five tests in 13.497 seconds. They independently enumerate all 903 pairs and 12,341 triples in the order-77 domain and all 946 pairs and 13,244 triples in the order-78 domain. Direct outgoing-domain intersections reproduce exactly the emitted minimal obstruction patterns; every singleton retains at least four choices.

Every translated clause is compared against the independently enumerated pattern set. Its literals are checked to be negative, distinct, and incident to one common head. Selecting its full pattern falsifies it, while releasing any one literal satisfies that clause. All 55,822 translated clauses are counted without duplicates. A separate streaming comparison verifies the entire inherited clause prefix at both target orders, the exact suffix, and unchanged variable maps. Both order-78 control labelings satisfy their full formulas under actual reachability and exact counter assignments and pass the inherited independent graph decoder.

The earlier [base test](four_extension_test.py) covers the modular encoding's small exhaustive graph semantics, exact-four cardinality, multiple-wrap returns, and rotated nonregular witness. This batch changes none of those mechanisms.

## Recorded result

The source, imported encoder and verifier files, structural source, and theorem note are hash-bound in every result. Each process uses one CaDiCaL worker. The positive controls have a ten-second solver limit and each target has a thirty-second limit. A reported UNSAT result would require the retained full DRAT proof to pass the bounded independent checker before being classified as checked UNSAT.

| Run | Variables | Clauses | Solver seconds | Total seconds | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| [Baseline control, order 78](four_extension_incoming_control_baseline.json) | 64,740 | 2,118,090 | 0.425676 | 2.810734 | SAT, independently verified |
| [Parity relabeling control, order 78](four_extension_incoming_control_p3.json) | 64,740 | 2,118,090 | 0.441635 | 2.860342 | SAT, independently verified |
| [Order 77 target](four_extension_incoming_77.json) | 62,755 | 2,011,779 | 30.045228 | 32.315944 | UNKNOWN, solver limit |
| [Order 78 with unequal indegree](four_extension_incoming_78.json) | 64,950 | 2,118,570 | 30.044068 | 32.438995 | UNKNOWN, solver limit |

Both positive models have exact outdegree seven, constant indegree seven, and independently verified girth twelve. The target results provide neither a witness nor an UNSAT certificate. Their scope remains unresolved. No proof checker was invoked because neither target reported UNSAT. All four processes are terminal; no further variant or solver run belongs to this batch.

The added clauses increase the order-77 target from 1,985,753 to 2,011,779 clauses and the order-78 target from 2,088,774 to 2,118,570 clauses, with variable counts unchanged. Both corresponding [original searches](four_extension.md) also reached their thirty-second limits. These bounded outcomes do not establish a performance advantage or mathematical exclusion.

Every SAT witness requires independent graph verification. A girth-twelve order-78 witness would then need exact fractional LP analysis before it could support a weighted counterexample construction.

## Reproduction

Run from `research/ch77-counterexample/` with the unit's uv environment:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python -m unittest discover -s work -p four_extension_incoming_test.py -v
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/four_extension_incoming.py --n 78 --control baseline --seconds 10 --output <baseline-report.json>
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/four_extension_incoming.py --n 78 --control p3 --seconds 10 --output <p3-report.json>
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/four_extension_incoming.py --n 77 --seconds 30 --output <order77-report.json>
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/four_extension_incoming.py --n 78 --nonregular --seconds 30 --output <order78-report.json>
```

Output path placeholders should be replaced with unused filenames. Source and CNF hashes make regeneration independently checkable; solver elapsed times are hardware dependent.
