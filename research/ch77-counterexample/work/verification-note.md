# Verification basis

The acceptance conditions come from [the exact statement](../input/statement.md). The graph is encoded as a list of all outgoing-neighbor rows; vertex labels remain fixed. Validation rejects malformed types, ambiguous JSON keys, missing rows, duplicate targets, loops and degree failures before examining cycles. The general conjecture permits digons, which correctly produce girth 2 and rejection as a counterexample. CH77 requires exactly seven outgoing neighbors at every one of the 77 vertices.

## Correctness argument

For each root, BFS finds shortest directed paths to all reachable vertices. Every arc from a reached vertex back to the root closes a simple BFS path into a directed cycle. Conversely, take an arc of any shortest directed cycle and use BFS from its head: a shortest return path has no greater length than the rest of that cycle. Minimizing over roots therefore finds exactly the directed girth. The implementation retains a corresponding simple cycle as an explicit rejection witness.

Independently, Boolean matrix multiplication records existence of walks of exact length: the entry in row i and column j of the kth power is true precisely when such a walk goes from i to j. A nonzero diagonal entry is a closed walk. Any shortest positive closed walk is a simple directed cycle, because a repeated internal vertex would yield a shorter one. A graph with n vertices has no simple cycle longer than n, so examining the first n powers determines the girth, or establishes acyclicity. The code uses arbitrary-precision bitsets and logical OR, avoiding numerical walk-count overflow.

Positive minimum outdegree in a finite graph guarantees a cycle: follow outgoing edges until a vertex repeats. A passing counterexample report therefore requires both algorithms to find a cycle, agree on its girth, and place that girth strictly above the integer threshold `(n + r - 1) // r`. A disagreement fails acceptance. In CH77 mode the threshold is 11. For n=78 and r=7 it is 12, so the girth-12 baseline is correctly rejected.

## Independent check

The test suite compares both implementations with a separate enumeration of simple cycles on all 4,165 loopless graphs of orders 1 through 4. Additional tests cover bitsets beyond 64 vertices, strict parsing, degree and CH77 parameter failures, graph-hash semantics, protection of the input file, algorithm disagreement, and the exact 77/78 boundary. The research lead reran all 16 tests on CPython 3.13.2 successfully on 2026-09-11; a separate contributor also ran them on CPython 3.14.6. Both algorithms share only the validated adjacency data, not a reachability routine.

| Graph | Vertex count | Arc count | Minimum outdegree | BFS girth | Matrix girth | Counterexample |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [77 circulant](baseline/circulant77.json) | 77 | 539 | 7 | 11 | 11 | No |
| [78 circulant](baseline/circulant78.json) | 78 | 546 | 7 | 12 | 12 | No |
| [Deleted 78 circulant](baseline/deleted78.json) | 77 | 532 | 6 | 12 | 12 | No |

The matching `.verification.json` files bind these results to each actual graph. The raw digest includes the parameters, metadata, row ordering and whitespace. The canonical adjacency digest hashes compact UTF-8 JSON of the rows with sorted targets, preserving vertex labels and excluding metadata and r. Neither digest is an isomorphism invariant. A future complete candidate must receive a new report from the actual delivered bytes; these baseline checks cannot establish its validity.

## Reproduction

From the unit directory, configure the cache variables as in [README.md](../README.md), then run the commands in its Verification section. The verifier is an independent acceptance program; it does not trust SAT auxiliary variables, optimization scores, solver status or search-program invariants.
