# Joint reflection synthesis result

The [frozen joint-certificate proposal](direction_switch_synthesis.md) completed one unplanted target call after both fixed controls passed. The target returned UNKNOWN at its internal 120-second limit, with a normal worker exit and no candidate assignment. It supplies no graph, covering gain or infeasibility proof. No optimizer or target restart followed.

## Construction selected after analytic review

The first proposed twelve-vertex, three-outregular reflection parent was [excluded analytically](direction_switch_parent.md), including singular parents and arbitrary rational denominators. It received no model build, solver call or control execution. Its uniform row degree was an implementation convenience that forced the incidence and routing obstruction.

The executed target instead chose all eligible arcs and certificates jointly on sixteen vertices, with an independent reflected block of size four and arbitrary outside rows. Integer numerator vectors \(p,q,z\), with denominator twelve, satisfy

\[
Ap=12\mathbf1,\qquad A^{\mathsf T}q=12\mathbf1,\qquad
p>0,\quad q,z\ge0,\qquad
\mathbf1^{\mathsf T}p=\mathbf1^{\mathsf T}q=48,
\]

and seek

\[
Hz\ge12\mathbf1,\qquad \mathbf1^{\mathsf T}z\le47,\qquad H=SAS.
\]

The parent would have exact cover four; the literal reflection would admit cover at most \(47/12\), at the same actual girth. This would cross the preceding bipartite calibration's cover-four floor, without necessarily improving the known extremal benchmark. No uniform outgoing degree, inverse matrix, transported-primal sign, indegree balance, symmetry, prescribed cycle or graph seed was imposed. Positive tight parent certificates, the fixed order and denominator remain substantive finite restrictions.

## Execution

Root and independent reviewers read the complete [generator](direction_switch_synthesis.py) and proposal before any solve. The executed source SHA-256 is e7710a3ca9915b36b3a84163bd4b0a2ab7e49ca985f0840838bcd692f9034937, and the frozen proposal SHA-256 is 8d37985a810b59690435e11e79634b8e268913840f71c231743130a25dc80f4c. A single build-only run verified the final target's model structure and wrote no artifacts. Preliminary installed-API inspection constructed only a two-variable API demonstration, with no solve; the abandoned twelve-vertex draft was never built.

All three solver calls used pinned CPython 3.13.2 and ephemeral OR-Tools 9.15.6755, with one CP-SAT worker, random seed zero and no objective. The internal limits were five seconds for each control and 120 seconds for the target; separate external deadlines were seven and 122 seconds from the worker's ready marker, plus a twenty-second startup allowance.

| Call | Parent adjacency | Child numerator cap | Variables | Linear constraints | Observed solve time | Terminal status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Control four | Fixed four-layer blowup | 48 | 1,320 | 3,415 | 0.050073042 seconds | OPTIMAL |
| Control gain | Same fixed graph | 47 | 1,320 | 3,415 | 0.003730084 seconds | INFEASIBLE |
| Target | All eligible arcs free | 47 | 1,320 | 3,175 | 120.001012959 seconds | UNKNOWN |

OPTIMAL in the positive control means the satisfaction problem returned a feasible assignment; there was no optimization objective. The two fixed graphs have exact cover four, independently certified by uniform weights \(1/4\). That dual also proves the negative control's numerator cap 47 impossible. It does not exclude the unplanted target.

The target's original text model has 543,282 bytes and SHA-256 e80999b582fb77db50c657c16d1aa654f08c44c12e8d9425b6b74738ccf6d645. Its binary protobuf has 110,547 bytes and SHA-256 122c5bd3db460768e3a6add1fa015c68b7cd31b1622421e498b6feccf6755afb. The complete JSON variable/constraint manifest has 351,509 bytes and SHA-256 9da099343e1d7935567e568386e027031d8af5210271f40efbf1bb7d36ae130b. Every model constraint is linear, with exact Boolean enforcement for products and reflection. The negative control differs only by its final 240 parent-pinning constraints; the positive control additionally raises the child mass cap by one.

The target worker returned normally with code zero. Its response reports 2,971,527 conflicts, 7,015,701 branches and 2,789 internal search restarts. Those are operations inside the single call, not additional target invocations. Worker user CPU was 117.871184 seconds, system CPU 1.031852 seconds, and maximum resident set size 152,977,408 bytes on macOS. The observed interval from ready to completed parent processing was 120.041480417 seconds. No external kill was needed.

The saved [positive control](direction_switch_synthesis_control4.json), [negative control](direction_switch_synthesis_control_gain.json), and [target record](direction_switch_synthesis_target.json) bind their original model, response and assignment artifacts. UNKNOWN's default status may be omitted from protobuf text, and its empty solution does not encode a graph. No target assignment file exists.

## Independent acceptance

Root read the complete separate [acceptor](direction_switch_synthesis_accept.py) before its single execution. The standard-library run returned [ACCEPTED](direction_switch_synthesis_accept.json) in 0.114463250 seconds under Python 3.13.2, with a sixty-second SIGALRM limit. It imported neither the generator, OR-Tools nor an optimizer.

* It reconstructed the entire semantic constraint multiset: all 3,175 target constraints and all 3,415 constraints in each control, together with the exact names and domains of all 1,320 variables.
* It checked the positive control's complete assignment against every original constraint and every exact graph/certificate condition. The returned certificate coordinates were checked as supplied; uniformity was not assumed.
* It independently constructed the scaled reflection matrix \(M=2S\), verified \(M^2=4I\) and all 256 entries of \(MAM=4H\), and checked closed-walk trace equality through length sixteen.
* It recomputed both control girths by BFS and Boolean powers, checked explicit shortest cycles and their induced cycle controls, and verified that reflection exchanges the two chosen twin pairs.
* It supplied the fixed negative control's exact proof: summing all child row demands gives \(4\sum z_i\ge192\), contradicting \(\sum z_i\le47\).
* It verified terminal metadata, saved responses, control prerequisites and absence of a target assignment. The target stays UNKNOWN, with no infeasibility conclusion.

All raw artifact hashes are checked. The complete logical model is reconstructed from its JSON manifest; raw text/binary protobuf bytes are bound without a separate independent binary decoder. The saved text response's entire solution agrees with the complete assignment. There was no additional solver call, optimizer evaluation, expansion or graph construction during acceptance.

## Direction consequence

This diagnostic directly synthesized the intended gain, instead of treating a negative transported dual as sufficient evidence or restricting every parent to an invertible matrix. Its unresolved outcome does not close the general operator. It also supplies no returned graph or observed covering loss from which to select a correction. The conditional gain remains unachieved, and the full mother-conjecture counterexample objective remains active.

The independent [elementary shear analysis](direction_shear.md) developed a different simultaneous adjacency operation. Its full-graph degree and covering gain is dominated by deleting one parent vertex, so that proposed diagnostic closed before computation. The proof also covers child-induced graphs retaining both distinguished vertices; other support cases retain their stated limits and were not selected for a search.
