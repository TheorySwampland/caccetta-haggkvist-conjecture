# Fixed formula proof recovery

## Purpose

The [packing-initialized SMS result](direction_sms_packing_result.md) ends with a complete native UNSAT report whose logical refutation was not independently checked. This allocation addresses that specific missing proof. The full finite mother-counterexample objective in [ENTRY](../ENTRY.md) remains active. No new adjacency trajectory, local circulant repair, denominator initialization or parameter enlargement is selected by this protocol.

One ordinary CaDiCaL invocation will attempt a DRAT refutation of the exact final supplied CNF together with its saved symmetry clauses. Only after a normal UNSAT result and a nonempty saved proof will a separate DRAT-trim process check that exact formula/proof pair. A standalone metadata acceptor will then verify the saved reconstruction, bindings, execution conditions and checker verdict. Failure or interruption leaves the historical UNSAT result unverified.

## Fixed input

The mathematical provenance input is [the immutable packing acceptance](direction_sms_packing_accept.json), SHA-256 `115354b6ac698aa3b096903b799654a9f681038ac7031c064db1dab1ec83fc52`. It accepted all 23 saved graph/certificate pairs, 23 rational cuts, 24 supplied formulas and all completed symmetry witnesses. The new driver and acceptor hash-check its complete 129-file archive and frozen source/tool/input bindings, including the nested old four-vertex receipt provenance. They do not rerun the old acceptance, native enumeration, graph search or LP optimization.

Reconstruct the final supplied formula by concatenating, in order, the retained base and the 23 retained cut deltas. Its exact dimensions are 725 variables and 6,115 clauses; its serialized bytes have length 124,748 and SHA-256 `0dbf6223042292c85ce1fd0b405567ed3163c27769e8648ebf0a603fee926105`. These are the query-23 bytes already independently accepted; the transient original file was intentionally removed after publication.

Next append precisely the 706 clauses in the final query's saved `sym_clauses` list. Convert each signed arc triple using the original row-major off-diagonal numbering. Do not append witnesses from earlier queries. The resulting fixed input has exactly 725 variables and 6,821 clauses. The new archive retains this complete CNF, its supplied-prefix hash and the exact reconstruction metadata. Its hash is fixed before either native process runs.

The driver may import only the already frozen packing acceptor's DIMACS and symmetry-witness helper functions. Importing the module does not execute its command-line acceptance. The new independent acceptor implements its own DIMACS parsing and direct witness validation without importing either research worker or the old acceptor. It reconstructs the joined bytes independently, rather than trusting the driver's stated hash alone.

## Logical consequence

For a loopless sinkless ten-vertex graph \(E\), let

\[
\tau^+(E)=\min\{\boldsymbol1^{\mathsf T}x:x\ge0,\ Ex\ge\boldsymbol1\}.
\]

This finite rational LP is feasible and attains an optimum. A graph with girth at least five and \(\tau^+(E)\le4\) satisfies every initial packing requirement: five disjoint outgoing rows would force covering mass at least five. Its arc assignment extends uniquely to the shared conjunction/intersection variables.

Each archived cut has a rational vector \(y=a/D\) of mass strictly above four and requires some destination to satisfy \(\sum_i a_i E_{ij}>D\). If the cut were false, that same vector would be dual feasible on the proposed graph, contradicting weak duality. This reasoning holds in every labeling. Choosing an overloaded destination supplies a feasible selector extension for each cut.

Every checked symmetry clause preserves every strip-minimal labeling. The independent witness condition checks the exact moving-arc prefix and the final strict-comparison pair; a false clause would certify a lexicographically smaller relabeling. Thus every genuine target has a canonical labeling satisfying all appended clauses simultaneously. Those clauses need not follow logically from the unaugmented formula: the independent argument that some labeling of every target survives is sufficient.

A checked UNSAT proof for this augmented fixed formula therefore excludes the entire specified ten-vertex, girth-at-least-five, full-cover-at-most-four domain. It does not certify a graph isomorphism census, the validity of every possible native symmetry implementation, arbitrary graph orders or the full mother conjecture.

## Sharper bound from the same input

The actual 23 accepted cut vectors have masses `9/2` six times and `24/5` seventeen times. Therefore every graph with \(\tau^+(E)<9/2\), with strict inequality, also satisfies every archived cut. Its packing requirements remain necessary because its cover is less than five. The canonical-preservation argument uses exactly the same formula and witnesses.

Consequently a checked refutation would establish \(\tau^+(E)\ge9/2\) for every loopless sinkless ten-vertex graph of girth at least five. The accepted literal control obtained from `C9(1,2)` by duplicating one outgoing row at a new indegree-zero vertex has cover exactly `9/2`, so the minimum at order ten would be exactly `9/2`. Equality is not excluded; a cut of mass exactly `9/2` need not be necessary for a graph whose cover equals that value.

The lower bound would extend to every nonempty sinkless order at most ten. Pad any smaller graph to ten by adding new indegree-zero vertices, each with an outgoing row equal to one existing nonempty row and with no arcs into the new vertices. No new cycle is introduced. Extending any old primal by zero weights covers all new rows, while restricting any padded primal to the old coordinates still covers every original row. Hence both actual girth and exact cover are preserved. Equality is attained at orders nine and ten; it is not asserted at every smaller order. Orders below five have no sinkless graph of girth at least five. No literature-novelty claim accompanies this conditional result.

The stronger consequence is a separate mathematical inference from the accepted cut masses and explicit equality controls. It does not change the frozen search gate, any historical record or the fixed CNF. It remains conditional until the new proof is independently verified.

## Tool and acceptance contract

The [tool provenance record](direction_sms_proof_tools.json) binds the installed executables and embeds their installation metadata. Ordinary CaDiCaL is the Homebrew 3.0.1 binary at `/opt/homebrew/bin/cadical`, resolving to its versioned Cellar path, SHA-256 `601c9fa8ba5d09fd81bb00c89b3e54832f138bccc3422bd8652e8cda4d74d1fa`. DRAT-trim is `/Users/Reiko/.local/bin/drat-trim`, SHA-256 `f58f63b0f76945d4c4c9ff6e87afaf870f579e67c0f7cca589492df8fc7ebd47`; its installation record pins upstream commit `2e3b2dc0ecf938addbd779d42877b6ed69d9a985`.

Root reads the installed CaDiCaL README and both installation records. Independent static inspection of the exact binaries confirms the command formats and embedded result strings. A matching full source tree for each installed executable was not available in the inspected locations. There is no rebuild, download, `--help` invocation or numerical control in this allocation.

The generation command is `cadical <joined.cnf> <proof.drat>`, with default binary DRAT output and no additional option. Accept generation as ready for checking only if the process exits normally with code twenty, its stdout contains the standalone exact line `s UNSATISFIABLE`, and the retained proof is nonempty. A SAT result, UNKNOWN, malformed output or interrupted proof supplies no exclusion.

The independent checker command is `drat-trim <joined.cnf> <proof.drat>`, using default backward UNSAT checking and no optional mode flag. Require both normal return code zero and a standalone exact `s VERIFIED` line. Code zero alone is insufficient; timeout, `s DERIVATION` and `s NOT VERIFIED` are not accepted as refutations. The CNF and proof must retain identical hashes before and after checking. All raw stdout and stderr streams are retained separately without whitespace rewriting.

The [new acceptor](direction_sms_proof_accept.py) calls no solver or checker. It independently reconstructs the fixed formula, checks source/input/tool provenance and archive inventories, checks exact native command lines and stage lifecycle records, and validates the recorded proof/checker binding and success conditions. Its accepted conclusion is a checked refutation of this precise fixed CNF; the graph-domain consequence additionally uses the reviewed preservation proof above.

## Allocation and reproducibility

| Stage | Wall allowance | Retained storage scope |
| --- | ---: | --- |
| Binding and fixed-input preparation | 30 seconds | One cumulative 32 MiB archive |
| Ordinary CaDiCaL proof generation | 60 seconds | Same archive, including the growing proof |
| Independent DRAT-trim verification | 120 seconds | Same archive, including the retained CNF/proof |
| Independent saved-evidence acceptance | 120 seconds | Exclusive result outside the archive |

The [driver](direction_sms_proof_run.py) uses Python 3.13.2 through `uv`. Its generation and checking subprocesses have separate process groups, with sampling at most 20 milliseconds apart under normal scheduling and the existing frozen cleanup helper. Time and byte limits use scheduled observation; cleanup can overshoot and records its events. Native logs, partial proofs and all terminal metadata remain available even when a stage fails. The checker is never launched after failed generation. No automatic restart, replacement formula, alternate proof format or allowance increase is selected. Posttermination inventory hashing is finalization, not additional mathematical work.

The source freeze contains five files: the new driver, new acceptor, this protocol, the existing cleanup helper and the immutable packing acceptor whose helper definitions are reused. Two tool bindings identify ordinary CaDiCaL and DRAT-trim. Two inputs identify the accepted packing receipt and the new embedded tool provenance. All nested provenance files are checked as specified above; the current Python executable/version/hash is recorded separately. Root and independent reviewers read the complete new implementation before freezing and executing it.

The baseline is `7b380d45044e784dd3e39e4aae1eb87aafd2640f`. Root verifies all 161 sources of the preceding audit both at its unique introducing commit and in the initial worktree, and preserves all 80 historical audit files. This new proof allocation does not revise their unverified UNSAT status retroactively; a separate result and audit will record whatever new evidence is obtained.

From the research unit:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_sms_proof_run.py --bindings <reviewed-freeze-json> --out <new-absolute-artifact-directory>
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run --python 3.13.2 python work/direction_sms_proof_accept.py <completed-artifact-directory> --output <new-acceptance-json>
~~~
