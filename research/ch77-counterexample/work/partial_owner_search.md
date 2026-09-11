# Partial row ownership from an empty assignment

This diagnostic changes the constructive search mechanism while preserving the frozen 50-row incidence system and its exact covering optimum \(75/7\). The authorized paired pilot reached both 2,500-node limits without completing an ownership. Every owner started unassigned; there was no retained graph, cyclic order, prescribed cycle, or fixed row ownership. The existing girth-four ownership was used only to test the implementation. No new graph, covering benchmark, or family exclusion was obtained.

The comparison is depth-first construction with exact single-row safety, either with nonempty-domain forward checking alone or with an additional perfect-matching test. The research lead approved one paired pilot at target girth five: seed 5041203, at most 2,500 visited nodes and five seconds per mode, at most ten search seconds in total. It stopped after that pair, with no girth-six or girth-twelve continuation. The declared gate and complete semantic controls were stored before this target search in [partial_owner_search_control.json](partial_owner_search_control.json).

## Exact safe domain

Let \(H_i\) be the indexed incidence rows and \(\pi\) a partial injection from owner vertices to row indices. Only assigned owners have outgoing arcs, namely \(u\to v\) for \(v\in H_{\pi(u)}\). Assume this partial graph has no directed cycle shorter than \(g\).

For an unassigned owner \(u\), let \(P(u)\) contain \(u\) and all vertices with a directed path of at most \(g-2\) arcs to \(u\) in the current partial graph. The exact safe domain is

\[
D(u)=\{i:\ i\text{ is unused and }H_i\cap P(u)=\varnothing\}.
\]

If a row intersects \(P(u)\), a new edge from \(u\) closes a cycle of length at most \(g-1\). The identity path handles a self-loop. Conversely, a new simple short cycle after assigning just one row must use exactly one new outgoing arc from \(u\), followed by an existing return path. Thus this criterion is exact for the single insertion. It is not sufficient for assigning several individually safe rows simultaneously.

`safe_domains(rows, partial_assignment, target_girth)` computes these sets by reverse bitset breadth-first expansion. The partial assignment is a length-\(n\) list with `-1` for unassigned owners. Row identities remain distinct even when their target sets coincide. Every integer target girth at least two is supported, including an impossible full target larger than the order. The function documents the valid-partial-graph precondition; the search maintains it inductively from the empty graph.

## Matching gate

Unused rows and unassigned owners must admit a perfect matching through the safe pairs. `matching_check(domains)` either returns such a matching or an explicit deficient owner set \(W\) with

\[
\left|\bigcup_{u\in W}D(u)\right|<|W|.
\]

`hall_certificate` stores this set, its complete allowed-row union, the partial assignment, and a short return path for every pair between a Hall owner and an unused row outside that union. Such a certificate rejects every completion of that fixed partial assignment. It does not reject another branch or the whole incidence system. Passing the matching gate remains only necessary: later row insertions can create cycles using several new owners.

The constructor selects an owner with the smallest domain, breaking ties with a deterministic seeded vertex order. It tries safe rows in a fixed seeded row order. The matching option only rejects branches; it does not change these priorities. Both modes begin independently at the empty assignment. All visited states, row insertions, undos, empty-domain rejections, and Hall certificates are retained. A deepest partial assignment is a diagnostic, not an accepted higher-girth ownership.

## Control

The four-row strict control uses

\[
H_0=\{1,3\},\quad H_1=H_2=\{0\},\quad H_3=\{2\}.
\]

At target girth three, the acyclic prefix \(\pi(0)=0,\pi(2)=1\) leaves both remaining owners with the single safe row 3. Thus every individual domain is nonempty while the matching gate rejects the prefix. Another complete ownership, \((3,1,0,2)\), has girth three. The rejection is therefore explicitly a branch obstruction in a feasible incidence system.

A stronger six-row control uses \(H_0=\{1,2,3\}\), \(H_1=H_2=\{4\}\), and \(H_3=H_4=H_5=\{0\}\). After assigning only \(\pi(0)=0\), owners 1, 2, and 3 each have safe domain \(\{1,2\}\). Every unassigned owner and every unused row has at least two safe partners, but these three owners need the same two rows. The complete ownership \((1,3,4,5,0,2)\) has girth three. Two additional controls on six and nine vertices test repeated indexed rows and larger deficient sets. All four store explicit short-path certificates and loopless completions of the dead prefixes, which necessarily contain forbidden cycles.

For the frozen 50-row girth-four graph, the control checker replays all 51 prefixes in each of two owner orders. At every prefix it checks that all remaining choices of the known complete ownership are still safe and form a matching. It also stops just before closing a known four-cycle: the final choice is safe at target girth four and forbidden at target girth five. The complete control passes independent BFS and Boolean matrix checks, transports the exact positive primal and dual, and expands its integer column weights. Its girth remains four, so it is not a counterexample.

Two tiny four-row searches also start from no assigned owners and reach verified girth-three ownerships. These are semantic controls, not searches of the 50-row target. The complete local control suite takes approximately 0.045 seconds and performs no SAT or other solver call.

The research lead's separate [tiny-case oracle](partial_owner_check.py) compares the domain implementation against direct trial-graph BFS and Boolean matrix checks and checks matching against exhaustive remaining-row permutations. Its current audit covers 344 incidence systems, 11,871 partial states, and 5,875 exact Hall path certificates. It finds 250 states whose individual domains are nonempty although matching fails, and 502 matching passes that still have no girth-compatible complete ownership. These controls verify both the usefulness and the limitation of the matching gate; they do not settle the frozen 50-row system.

## Acceptance and stopping rule

A novel completed result must have actual girth at least five, improving on the previously stored girth-four ownership. It must use all 50 indexed rows exactly once and pass independent BFS and Boolean matrix girth verification. `accept_frozen_ownership` then checks the transported exact fractional primal and permuted dual against every row and column, preserves their full positive support, and runs the complete weighted expansion verifier. At actual girth at least twelve, the demand-seven expansion has order 75 and must satisfy the full counterexample predicate. No support or row demand is discarded.

The paired pilot compares complete girth, visited nodes, maximum assigned depth, empty-domain and Hall rejections, matching calls, and total elapsed time under identical branching priorities. It stops after the two declared budgets, whether or not a complete ownership is found. A node or wall limit does not exclude a family. An `exhausted` search status would also remain a bounded computational observation here unless the entire traversal were independently checked; it is not automatically promoted to a proof.

## Paired result

Both modes stopped at their node limits. The total measured search time was 1.853825 seconds; no solver was called.

| Mode | Visited nodes | Maximum assigned owners | Empty-domain rejections | Hall rejections | Search seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward checking | 2,500 | 30 | 960 | 0 | 0.281245 |
| Forward checking and Hall | 2,500 | 26 | 354 | 1,132 | 1.572417 |

The Hall mode made 2,146 matching calls. It detected dead partial assignments beyond empty individual domains, but was slower and reached a lower assigned depth under the equal node caps. This paired observation supplies no acceleration claim and no structural improvement in the target graph. Neither mode produced a complete ownership of girth five, and no weighted expansion or new LP benchmark is claimed for the partial assignments.

[partial_owner_search_pilot.json](partial_owner_search_pilot.json) contains compact run metadata and binds the complete [trace archive](partial_owner_search_pilot.json.gz). The archive decompresses to the exact original 37,342,944-byte JSON report, with raw SHA-256 `9012a4e389e97493e93969344ed2f8520879722a7fb2f3c524fb9a5f13d38c9f`. Its deterministic gzip is 1,089,606 bytes, SHA-256 `792df9aafc5733085ea32de9b128dd85d07a32619a1af366539c0ecfcf6bb3c0`. After verifying byte-for-byte decompression, the separate archive step moved the raw copy to the temporary directory and retained the compact summary at its original path. The actual search source remains unchanged and hash-bound in the archived report.

[partial_owner_search_verify.py](partial_owner_search_verify.py) replays the two recorded traversals without calling the constructor. It independently computes domains by forward BFS instead of reverse bitsets and checks successful matching gates with breadth-first augmenting paths instead of the constructor's depth-first matcher. It reconstructs both empty roots and seeded priorities, verifies the selected owner and row at every branch, every insertion and undo, all empty-domain rejections, all 1,132 Hall certificates, and all 157,224 explicit forbidden-pair return paths. The traces contain 17,401 events and 5,000 safe assignment choices, including each terminal assignment whose subsequent visit hit the node limit. The [replay report](partial_owner_search_verification.json) binds the exact archive, metadata, input, and source files. A separate reviewer also checked every recorded assignment and rejection without repeating the searches.

The replay establishes that the recorded explored branches obeyed the declared rules. Both traversals stopped with unexplored choices remaining, so neither excludes the 50-row ownership family. The goal of an actual higher-girth ownership remains open.

## Reproduction

The source is [partial_owner_search.py](partial_owner_search.py); its main module does not start a search. The separate [control program](partial_owner_search_control.py) reads the known graph only inside its control routine. The [paired pilot runner](partial_owner_search_pilot.py) reads the frozen incidence matrix but no known ownership and refuses to overwrite an existing run record.

From the research unit, reproduce the semantic controls or replay the existing pilot without repeating its search:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/partial_owner_search_control.py
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/partial_owner_search_verify.py
```

Control and pilot records bind their source files and frozen inputs by SHA-256. The previous ownership SAT timeout is unchanged; this is a different construction algorithm on the same still-unresolved incidence system.
