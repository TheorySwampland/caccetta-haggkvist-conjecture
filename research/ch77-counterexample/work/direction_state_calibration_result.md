# State elimination calibration result

The fixed [protocol](direction_state_calibration.md) completed successfully. The single independent [checker](direction_state_calibration.py) returned **ACCEPTED** in 0.3792995829717256 seconds under pinned CPython 3.13.2, with a sixty-second wall alarm. Its [saved result](direction_state_calibration.json) contains both parent/child pairs, exact covering certificates, induced-mask witnesses, independent-deletion masks and component comparisons. The loop control's three-cycle input is specified in source; its resulting loop is stored in the result. No solver, optimizer, unknown-graph search, execution correction or repeat ran.

## Exact comparison

Write the covering gap as \(\Delta(G)=\tau(G)-g(G)+1\), and compare every nonempty sinkless induced graph when taking an induced envelope.

| Control | Full parent \((n,g,\tau)\) | Full child \((n,g,\tau)\) | Relevant best-gap comparison |
| --- | --- | --- | --- |
| Equal-column amalgamation | \((8,4,4)\) | \((7,4,7/2)\) | Parent induced envelope \(1\); child induced envelope \(1/2\) |
| Acyclic transit suppression | \((15,9,38/3)\) | \((5,3,8/3)\) | Every single independent suppression has induced envelope \(1\); specified DAG deletion returns child gap \(2/3\) |

For amalgamation, all 256 parent masks and 128 child masks were examined, including the empty masks' explicit exclusion. There are respectively 45 and 29 nonempty sinkless induced graphs. Exact binary covers and disjoint-row dual packings certify all their optima except the full seven-state child, whose uniform half-weight primal and dual are used. The checker verifies the two rectangular matrix products and trace equality through power eight. The [rectangular proof](direction_amalgamation.md#exact-amalgamation), rather than a finite trace list alone, establishes equality at every positive power.

For suppression, all 32,768 deletion masks of the fifteen-state parent were examined. Exactly 902 are independent; they produce 112 five-coordinate chain-length patterns. Each actual shortcut was checked against its serial description and a separate Boolean elimination implementation, and its exact lifted certificates and BFS/Boolean girth were checked. The prescribed ten-state deleted subgraph consists of five disjoint arcs; its first-return child is the literal known graph \(Q\). A separate three-cycle control produces a retained loop of girth one after deleting two adjacent vertices.

The complete proper-component classification has four triangles and three four-vertex gate graphs, together with the full five-state base. All eight cyclic strongly connected induced base graphs received exact certificates. The superset of chain lengths in \(\{1,2,3\}^5\) satisfying \(\ell_3+\ell_4\ge3\) has 216 vectors. All \(216\cdot8=1728\) serial component checks satisfy cover at least actual girth. The [terminal-component proof](direction_dag_suppression.md#terminal-component) extends these checks to arbitrary viable induced supports of every independent shortcut. Those supports were not individually enumerated. A retained core triangle, expanded to a directed cycle, attains gap one for every independent deletion.

## Interpretation

The earlier reflection and shear failures cannot be extended to a claim that preserving all closed-walk counts prevents an induced-envelope gain. The eight-to-seven control supplies an explicit counterexample to that extrapolation. However, the general line-graph inverse and its entire parent-induced covering obstruction were already established in [rectangle theory](direction_rectangle_theory.md#inverse-of-the-line-graph). They were recognized as overlapping work before any new experiment.

The fifteen-to-five control demonstrates a capability beyond one independent deletion. General acyclic elimination can itself be performed by successive singleton eliminations, so it does not define a new graph universe beyond all iterative independent suppressions. The [one-branch-cycle proof](direction_dag_suppression.md#one-branch-cycle-obstruction) also survives every acyclic suppression, and therefore closes this full-row extension on the previously frozen parent without a new scan. Arbitrary induced supports destroying that forcing cycle remain outside that last theorem.

Both successful controls reverse-expand already known children. The seven-state child is the degree-two critical circulant, with integer slack one. The five-state child is the published noncirculant control; its primitive positive expansion has order eight, degree three, girth three and integer slack two. Neither child is a new benchmark or a counterexample.

The calibration questions are complete. Renewing these operators requires a proposal for generating an unknown input independently of its intended child and a concrete complete-graph comparison. Free adjacency and independently motivated constructions retain their development opportunity under the [current allocation](direction.md#current-allocation). No neighboring parent, larger parameter, or historical UNKNOWN restart is selected by this batch.

## Record

The source froze at SHA-256 `baf694d356deb34f377ae0da03d95a5d9312aecf9a6678452c7019af56b8c046`; the protocol froze at `d6b9d09828d2a44cd618c747b0e413d8aabb34eb0e38b92d23943731b929efae`. Static independent review passed before execution. Its minor domain-accounting comment was resolved before the first invocation by explicitly examining and excluding each empty mask. Both mathematical notes also received separate completed-file analytic review. The result's SHA-256 is `b97b16f997146192d965dae1f07876aa7e68c4cd4d2d53e30798f52258e382b2`.

The [immutable audit](../output/state-elimination-check.json) binds this batch at its unique introducing commit. Older audits and their execution fields retain their original bytes. To replay the checker, pass `--output <new-path>` through the pinned `uv` invocation; it refuses to overwrite an existing result. A replay produces a new execution record and does not replace the historical result.
