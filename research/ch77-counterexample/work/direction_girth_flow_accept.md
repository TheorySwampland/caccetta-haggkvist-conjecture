# Independent acceptance of the three-row girth completion

Date: 2026-09-13. This protocol accompanies [the independent acceptor](direction_girth_flow_accept.py). Its first execution requires the finished generator, its protocol and the [threshold and flow derivation](direction_girth_flow_theory.md) to be frozen and their exact hashes inserted into the acceptor. Preparation and static review do not count as an execution. The complete mother-conjecture objective in [ENTRY.md](../ENTRY.md) remains open unless a full graph passes its strict counterexample criterion.

## Domain and binding

The sole input graph is state 60 of the immutable [balanced-exchange continuation](direction_return_exchange_finish.json), with canonical adjacency SHA-256 `0c042256de7404e00249bd320256d03f50434751a002dcc6cb4cc99e83c7d7aa`. Its original complete result and independent acceptance, their source files, the new generator, generator protocol, theory and strict verifier are bound by exact raw-byte SHA-256 values. The acceptor imports no generator or earlier acceptor. It loads only the independently written [strict graph verifier](verify.py), after checking its immutable SHA-256 `239c66021ca73a0dfe71f0f6399b6f5f7aad8fc625183bfde834a68df9e123dc`.

Source paths must resolve to the exact frozen bytes. A retained runtime executable is checked against the saved runtime hash when available. If that external runtime path is no longer available, the acceptance preserves its recorded digest and explicitly reports that its bytes were not locally rechecked; this does not alter the mathematical checks on archived graph data. The current acceptance interpreter and its executable digest are recorded separately.

The input is checked afresh as a complete loopless simple graph with all incoming and outgoing degrees seven. Independent BFS and Boolean powers give its actual girth. A separate least-vertex simple-cycle enumeration through length four must return exactly the directed cycle `12→55→59→58→12`. This justifies both the finite hitting domain and the retained-cycle premise.

The complete root domain consists of the 10,954 sorted triples intersecting `{12,55,58,59}`, in lexicographic order. The other 62,196 triples retain that four-cycle and are excluded analytically, not counted as executed flow or profile tests. Each selected triple has 56 lexicographically ordered profiles `(a,b,c)` with entries in `1,...,4` and `5 <= a+b+c <= 10`. At most 613,424 root/profile pairs belong to this finite domain.

## Independent calculation

For each committed root triple, the acceptor reconstructs the graph with those three outgoing rows empty, the sorted union of their original heads and every original column demand. It computes distances by forward BFS from each head, independently of the generator's reverse-root traversal. Zero distances are retained; unreachable roots are represented as JSON null. The input's unique-short-cycle certificate and the root intersection prove that the retained graph contains no cycle shorter than five.

For each committed profile the acceptor reconstructs the complete allowed-head mask from all three root-distance inequalities and the explicit self-loop prohibition. It computes every nonempty row-subset capacity

\[
\sum_x\min\{t_x,|X\cap M_x|\}
\]

and identifies the first deficient subset in integer-mask order 1 through 7. All profiles are included until the first feasible profile, or all 56 are included when none is feasible. The canonical profile record is compact, sorted-key JSON followed by one newline, containing `abc`, `allowed_masks`, `first_failed_mask` and `rhs`. The acceptor rebuilds the full stream hash, failure histogram, profile count and block status; it does not accept a digest supplied without reconstruction.

A saved successful flow is checked as a binary incidence certificate: exactly seven distinct allowed heads in each of the three rows, exact original demand at every column and total value 21. No flow solver is imported or run by the acceptor. The full graph is reconstructed literally and must agree with the saved solution, keep all other rows unchanged, preserve both degree sequences, and have actual girth at least five under the two strict graph algorithms. Any claimed rank-two update additionally requires a nonzero displayed two-by-two minor and the checked column-conservation upper bound. The strict CH77 verifier alone determines a counterexample verdict; girth five by itself is not a counterexample.

## Semantic control

The original controls are reconstructed once as part of this independent acceptance.

* All `5^6 = 15,625` six-cost root tables are checked by independently enumerating simple two- and three-root cycles. Their cycle condition is compared with domination by a normalized profile, and the first dominated profile index and complete case digest are reconstructed.
* For each of `(r,t)=(1,[1,1,1])`, `(2,[2,2,2])` and `(2,[1,2,3])`, all `8^3 = 512` allowed-mask triples are checked. The complete demand-respecting fibers have respectively six, six and three assignments. The acceptor also enumerates all partial binary assignments subject to row and column capacities, independently obtaining the exact maximum feasible flow value. It compares these direct assignments with every cut test and saved case-stream entry.
* For three disjoint digons, all six legal column-preserving three-row completions and all 56 threshold profiles are checked. Exactly two completions have girth at least five. The prescribed six-cycle completion receives full graph verification and an exact rank-two minor certificate. This is a semantic fixture, not a construction parent or a claimed local-minimum escape.

Case ordering and serialized fields are checked against the frozen generator contract. An incomplete control record supplies only bounded progress metadata. It cannot support a completed-control claim, and target blocks cannot follow an incomplete prerequisite control suite.

## Atomicity and scope

Only complete archived blocks receive mathematical acceptance. The acceptor checks their exact lexicographic prefix, every profile record in that prefix, all count totals and the first-success stopping rule. A pending record is checked for a valid next block, root triple, phase and progress range. It supplies no partial profile digest or partial infeasibility certificate; even a reported count of 56 pending profiles does not turn an uncommitted block into an exclusion.

Full fixed-neighborhood exclusion requires all 10,954 blocks to be committed with all 56 profiles rejected, together with the retained-cycle argument for the omitted triples. That certifies only the absence of a degree-preserving, at-most-three-row completion of this particular graph with girth at least five. It does not prove three-row lexicographic trace stationarity, exclude changes of four or more rows, exclude changed indegrees or other input graphs, or settle CH77.

Early success verifies the first archived successful graph and preceding failures, without exhausting the later root domain. An `UNKNOWN_LIMIT` outcome remains incomplete regardless of how many blocks were checked. If the alarm arrives after an atomic terminal commit, the complete committed evidence can still support that terminal verdict; the alarm flag alone does not invalidate it. Errors and inconsistent metadata do not receive a successful acceptance verdict.

## Resource and output

The acceptor uses pinned CPython 3.13.2 and the standard library. Its own one-shot `SIGALRM` covers 120 seconds of verification and output, separately from the generator's 60-second shared control-and-target bound. It does not restart either process, change any generation limit, replay the old descent or construct a new target graph beyond literal verification of a supplied candidate.

The command after source freeze and root review is:

```sh
uv run --python 3.13.2 work/direction_girth_flow_accept.py [record.json] [--output acceptance.json]
```

The default input is `work/direction_girth_flow.json`; the default output is `work/direction_girth_flow_accept.json`. An existing output is refused, and a new output is opened in exclusive creation mode. A successful JSON record binds the full generator record, all required source and input files, this acceptor and protocol, its interpreter, independent control counts, every committed block, the verified candidate if present, pending scope, resource use and the strongest justified finite-domain verdict. Failure or an acceptance deadline is not an accepted exclusion.
