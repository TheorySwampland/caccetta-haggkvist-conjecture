# Independent acceptance of the cover-dual diagnostic

The [acceptor](direction_cover_dual_accept.py) checks one frozen archive of the ten-label diagnostic using CPython 3.13.2 and only its standard library. It imports no worker, previous acceptor, graph generator or optimizer, and invokes no solver. Root reviews and freezes both sources and protocols before the sole acceptance invocation. This protocol records no executed check or result.

## Exact evidence

Every complete saved adjacency must agree with its checked SAT assignment and satisfy sinklessness, simplicity and girth at least four. Separate BFS and Boolean matrix powers compute its actual girth; a saved shortest cycle is checked literally. All rational certificate entries use canonical `Fraction` strings. Every available completed primal or dual certificate is checked separately. Feasible primal and dual vectors with equal objectives certify the full graph's covering optimum. A graph saved before an LP return remains a checked graph with an incomplete covering result; a single completed LP or an uncommitted matching pair is counted separately from a worker-committed pair.

Positive support is exactly the set of positive primal coordinates. Its adjacency is reconstructed by induction, its inherited covering constraints are checked again, and both girth algorithms are rerun there. The full graph's optimum does not establish optimality of the inherited support cover. A strict full mass below `10/3` improves the selected ten-label comparison; it does not by itself establish a new benchmark across all orders. The sufficient weighted counterexample condition instead requires actual support girth greater than the ceiling of its feasible mass.

The acceptor also validates a standalone compact finite graph: clear the positive weights' denominators, divide every integer multiplicity by their common divisor, and replace each support vertex by that many clones, with every support arc giving all arcs between its two clone classes. Its exact order and minimum outdegree are the sums of these multiplicities and the minimum outgoing multiplicity sum. Its girth equals the support girth: every expanded return projects to a closed walk containing a support cycle, while a shortest support cycle lifts through positive clone classes. The compact certificate consists of the full support adjacency and multiplicity list. Its literal acceptance predicate is `girth > ceil(expanded_order / minimum_outdegree)`. No expanded adjacency is materialized. This stronger predicate is recorded separately from the sufficient mass predicate.

## Cut and Boolean encoding

The base CNF is reconstructed independently: ninety off-diagonal arc variables, ten nonempty-row clauses, forty-five digon exclusions and 240 oriented triangle exclusions. Every complete round CNF must equal this base followed by exactly the preceding certified cut deltas. Its signed SAT assignment must satisfy every clause and decode to the stored graph. Solver stdout, stderr, status, assignment and return code are cross-checked against their bound bytes.

For a rejected graph, the acceptor checks a nonnegative feasible dual of mass at least `10/3`, the least denominator `D`, and every scaled coefficient `a_i=D*y_i`. Each future graph must overload at least one column: `sum_i a_i*A_ij >= D+1`. The current rejected graph must fail every disjunct. This is the independently verified weak-duality separation; primal failure alone supplies no cut. Zero coefficients can be omitted from a column encoding.

Each column selector implies precisely its integer overload threshold, and one selector must hold. The acceptor reconstructs the inclusion-maximal false masks and their guarded clauses. It independently checks all assignments of every column's at most nine eligible arc variables against the exact threshold, including the inactive-selector case. Every future complete graph is additionally checked directly against every earlier OR over column inequalities. The five small selected encoding controls are reconstructed and checked without replaying an old experiment or calling a solver.

## Archive and interruption

The supervisor's `terminal.json` binds every other archived file by hash and byte count, including both worker logs, partial files and `bindings.json`. Frozen source and tool files are checked against their current bytes. The supervisor command, resource parameters, environment overrides, start and deadline, runtime binding, process cleanup and the worker manifest are cross-checked. Worker inventories and completed counters must agree with the saved round prefix. Progress may lag the round record by one atomic checkpoint event.

Incomplete startup, CNF writing, SAT returns, LP stages and candidate publication remain incomplete. Unbound CNF bytes or temporary files are inventoried without being treated as finished formula or mathematical evidence. The acceptor checks every complete published graph and certificate even if the worker stopped afterward; its result separates mathematical evidence from observed deadline or byte-cap conditions. A status or elapsed time does not substitute for missing evidence. A worker error may leave valid earlier objects, which remain separately identifiable.

No UNSAT proof is produced in this diagnostic. A reported solver UNSAT is therefore always unverified as an exclusion, even after the saved encoding and cuts pass. A timeout or round limit also proves no exclusion. The cuts preserve the selected strict full-cover gate; opportunistic higher-girth or positive-support counterexample checks do not enlarge any exhaustion claim.

## Invocation

After root freezes the source and archive interface, root owns the single invocation:

```sh
uv run --python 3.13.2 python work/direction_cover_dual_accept.py [artifact-directory] [--output acceptance.json]
```

The default input is `work/direction_cover_dual_artifact/` and the default output is `work/direction_cover_dual_accept.json`. Output must be outside the input archive and must not exist. One 120-second alarm covers all verification and exclusive output writing. A raised error or alarm yields no successful acceptance; an interrupted output is not a certificate. Successful output reports exact verified counts, unfinished scope, all input bindings and any complete compact counterexample certificate. Acceptance performs no automatic renewal or follow-up execution.
