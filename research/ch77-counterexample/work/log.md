# Research log

## 2026-09-11

The research lead read [ENTRY.md](../ENTRY.md) in full, followed by the exact statement, input guide, source manifest, reference encoder, source index and local tool guide. The initial working tree was clean. Research writing and commits were confined to this unit; repository-level instructions and fixed inputs were left unchanged. All eight input-manifest hashes matched on recheck.

Parallel work covered independent acceptance, structural repair obstructions, exact SAT, and heuristic exploration. Later branches evaluated weighted blowups and a shortest-cycle decomposition. Contributors owned separate files and made no commits; the lead inspected current working-tree and staged changes and committed explicit paths. Independent reviewers audited both the proofs and consequential encodings, including corrections to provisional arguments.

The initial implementation uses an isolated CPython 3.13.2 environment, `uv` 0.11.24, and no third-party Python dependency. Cache and bytecode output go to temporary writable locations. CaDiCaL 3.0.1 performs bounded SAT search; a separate DRAT-trim program checks the retained certificates. Each solver or heuristic run uses one CPU thread. Sandbox restrictions prevented the initial process-list and hardware probes, so no measurement of total free machine capacity is claimed.

The first two commits established reproducible baseline graphs and independent verification. The third recorded reviewed structural obstructions, the exact SAT formulation, and proof-checked restricted certificates. The lead independently regenerated all four archived certificate CNFs from the implementation and report parameters, matched their uncompressed SHA-256 digests and compressed bytes, and reran DRAT-trim successfully; the audit is [recorded separately](../output/sat-certificate-check.json).

The main course corrections were substantive. The original deleted-78 baseline cannot be completed by additions, nor after just one legal row swap. A proposed return-distance bound for every row of a free interval was false for its interior rows; the corrected proof takes a sink among the first seven rows and excludes intervals through thirteen rows. The SAT exclusions of free suffixes of size seven and eight were initially treated as a separate family; inspection of the fixed rows identified them as subcases of the same circulant interval theorem. The final notes preserve these scope distinctions.

Ten million deterministic ejection proposals reached a graph not isomorphic to the seed, with 205 arcs removed and 205 added, but retained the seven-arc degree deficit. Its independent verification, byte-for-byte replay and subsequent weighted calculation provide evidence for changing the search objective and representation. Neither its search score nor the failed unrestricted SAT run establishes a global exclusion.

The current reviewed assessment and remaining mathematical gap are maintained in [output/report.md](../output/report.md). Continuation should start there and inspect the current worktree and result files before restarting any computation. A prior log entry alone is not evidence that a process remains active.
