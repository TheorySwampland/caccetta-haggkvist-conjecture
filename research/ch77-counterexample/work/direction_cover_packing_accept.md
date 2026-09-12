# Independent acceptance of the packing initialization

The [acceptor](direction_cover_packing_accept.py) is a source derivative of the frozen [cover-dual acceptor](direction_cover_dual_accept.py), whose SHA-256 is `3ebaaf824b4d5c27cb743defa538b595459e06c82f4764939986b5d81707eee6`. The predecessor remains unchanged and is not imported or executed. The [selected protocol](direction_cover_packing.md) fixes the fresh ten-label diagnostic, strict full-cover threshold `10/3`, at most 64 rounds, and the supervisor's 60-second and 32-MiB limits. This document records no execution.

## Added verification

The original ninety arc variables and 295 sinklessness, digon and triangle clauses remain. For each unordered pair of owners and each destination different from both, variable `q[a,b,v]` means that both owners have an arc to that destination. The acceptor independently reconstructs all 360 variables, numbered 91 through 450, and their 1080 clauses expressing both directions of the AND equivalence. Every definition is checked under all eight assignments of its two arcs and its `q` variable.

For each of the 210 four-owner sets, the base formula includes the OR of its 48 eligible shared-destination variables. Four pairwise disjoint outgoing neighborhoods force any full-row cover to have mass at least four; consequently these clauses preserve every graph satisfying the selected strict threshold. They do not characterize that threshold. The complete base has 450 variables and 1585 clauses, reconstructed in full. Every saved SAT model is also checked directly for a nonempty neighborhood intersection among some pair in every four-owner set, independently of the auxiliary variables. Learned dual-cut selectors begin at 451.

The new controls comprise the eight AND-template assignments and two literal complete assignments to all 450 base variables. A four-cycle padded by six sources fails the packing clauses. A seven-cycle with steps one and two, padded by three sources, passes them: every outgoing neighborhood has two destinations among seven old vertices, so four disjoint neighborhoods are impossible. Both padded graphs have actual girth four. The acceptor reconstructs their adjacency, all auxiliary values and the exact list of violated clauses. The positive control certifies the packing condition only; it does not meet the strict cover gate. No old control suite, solver call or LP solve is replayed.

## Retained acceptance boundary

The predecessor's remaining acceptance logic is retained: full cumulative CNF and raw SAT-model checking; exact rational primal and dual feasibility and equality; sound dual cuts with complete column truth tables; independent BFS and Boolean-power girth; exact positive-support induction and transferred cover; primitive clone multiplicities and the literal compact counterexample predicate `girth > ceil(order / minimum_outdegree)`. A mass below `10/3` only improves the selected ten-label comparison. It is not by itself a counterexample or a benchmark across all orders.

Frozen source and tool bytes, manifests, logs, inventories, runtime launch data, resource observations and saved round counters are checked under the new packing schemas and baseline. Graphs, individual LP certificates, matching pairs and worker-committed pairs remain separately counted. The existing atomic-checkpoint and ERROR-stage distinctions are preserved. Temporary files and unsaved returns remain incomplete. Solver UNSAT without a proof, a timeout and the round cap never certify exclusion. The ordinary strict-gate cuts do not provide completeness for opportunistic higher-girth or positive-support counterexamples.

## Sole invocation

After root's source review and freeze, root owns one invocation:

```sh
uv run --python 3.13.2 python work/direction_cover_packing_accept.py [artifact-directory] [--output acceptance.json]
```

The defaults are `work/direction_cover_packing_artifact/` and `work/direction_cover_packing_accept.json`. The acceptor uses only CPython 3.13.2's standard library, calls no solver, and creates no expanded adjacency. Its own 120-second alarm includes exclusive output writing. Existing output is refused. No acceptance outcome automatically selects another run.
