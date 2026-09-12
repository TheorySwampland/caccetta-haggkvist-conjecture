# Mixed returns in projective finite dynamics

One literal candidate/control pair raises directed girth from three to four at the same exact covering cost seven, order 14 and degree two. Both ordinary optima are unique and positive on every vertex, and both graphs are strongly connected. The matched gain therefore survives support restriction and sink-component comparison. Neither graph improves a benchmark or approaches a counterexample at these parameters. The case of minimum outdegree two is already a proved case of CH; this test concerns the interaction of update words only.

The complete graphs and exact certificates are in [direction_trial.json](direction_trial.json); [direction_trial.py](direction_trial.py) reconstructs them without a solver. The predeclared list contains only the control \(t=1\) and candidate \(t=2\), with a five-second finite-check budget and no parameter scan or automatic follow-up. The successful check took 0.004048 seconds. Two additional fixed graphs are comparison references, not construction seeds.

## Literal update rule

The 14 states are the projective line \(\mathbb F_{13}\cup\{\infty\}\). At each step either of two state-dependent fractional-linear updates may be applied:

\[
f(x)=-\frac1{x+3},\qquad
g_t(x)=t-\frac1{x-t+3}.
\]

All arithmetic is modulo 13. A pole maps to \(\infty\), with \(f(\infty)=0\) and \(g_t(\infty)=t\). Their determinant-one matrices are

\[
F=\begin{pmatrix}0&-1\\1&3\end{pmatrix},\qquad
G_1=\begin{pmatrix}1&1\\1&2\end{pmatrix},\qquad
G_2=\begin{pmatrix}2&1\\1&1\end{pmatrix}.
\]

Here \(g_t\) is the conjugate of \(f\) by translation through \(t\). The graph has exactly the arcs \(x\to f(x)\) and \(x\to g_t(x)\); there is no state deletion, arc saturation or imported cycle pattern.

The proposed causal effect was to change mixed-word fixed points while keeping the individual update periods, state count, degree and ordinary covering optimum unchanged. A return of length \(k\) is precisely a fixed state of a word of length \(k\) in the two updates. Fixed points can therefore be checked by both exact matrix multiplication and direct iteration on all 14 states.

For each tested \(t\), the permutations \(f\), \(g_t\) and \(f^{-1}g_t\) each consist of two seven-cycles. The record checks every power through seven and all permutation cycles directly. In particular, the two outgoing targets are distinct, both incoming and outgoing degree are exactly two, and there are no loops.

The \(f\)-orbit of \(\infty\) is \(\{\infty,0,4,11,12,6,10\}\), while \(g_t(\infty)=t\) lies in the other orbit for both tested parameters. Thus one \(g_t\)-arc crosses between the two \(f\)-orbits. Since \(g_t\) is a permutation, a crossing also exists in the opposite direction. Following the seven-cycles and these crossings proves strong connectivity; direct reachability from every state independently confirms it.

## Covering and return certificate

For the ordinary covering problem \(\min\{\mathbf1^Tx:Ax\ge\mathbf1,\ x\ge0\}\), the vectors \(x=y=\tfrac12\mathbf1\) are primal and dual certificates of value seven. No equality normalization is imposed. Rather, the positive dual proves that every ordinary optimum must satisfy all row equalities. After a row permutation, \(A\) has the form \(I+P\), where \(P\) has two odd seven-cycles. Its kernel is zero: alternating a kernel coordinate around an odd cycle forces that coordinate to vanish. Hence the optimizer is unique. Exact integer elimination also gives \(|\det A|=4\) in both cases.

Consequently, every optimal coordinate is \(1/2\); support restriction removes nothing. The sole sink SCC is the entire graph. The least denominator is two, and primitive integer weights are all one with demand two. The resulting expansion is the same 14-vertex graph, independently checked by the weighted verifier.

The following traces cover all words through length three up to cyclic rotation. The determinant is one, and a nonsquare value of \(\operatorname{tr}(M)^2-4\) means that the projective map has no fixed state, since it has no eigenline over \(\mathbb F_{13}\).

| Word type | Trace for \(t=1\) | Trace for \(t=2\) |
| --- | ---: | ---: |
| \(F,G_t\) | 3 | 3 |
| \(F^2,G_t^2\) | 7 | 7 |
| \(FG_t\) | 6 | 3 |
| \(F^3,G_t^3\) | 5 | 5 |
| \(F^2G_t,FG_t^2\) | 2 | 6 |

The traces 3, 5, 6 and 7 have nonsquare discriminants 5, 8, 6 and 6, respectively. The control's trace-two mixed words are noncentral matrices with a fixed state; one resulting triangle is \((7,9,8,7)\). For the candidate, no word of length at most three has a fixed state. But \(\operatorname{tr}(F^3G_2)=2\), and the noncentral matrix has a fixed state, producing the four-cycle \((1,8,7,9,1)\). The girths are therefore exactly three and four.

The implementation checks all 30 nonempty words through length four by two forms of evaluation, and separately enumerates the graph's short simple cycles. It finds two control triangles and three candidate four-cycles. The corresponding vertex-incidence totals are six and twelve; neither is divisible by 14. Thus shortest-cycle incidence cannot be constant on vertices, proving both graphs are non-vertex-transitive and hence non-circulant. This is a checked graph invariant, not an inference from the displayed labels or update formulas.

An auxiliary hand estimate initially predicted four candidate four-cycles. Direct enumeration corrected it to three: \(\operatorname{tr}(F^2G_2^2)=11=-2\pmod{13}\), giving one fixed state for that word type. This did not change the girth, degree, covering, support or component predictions. The same two prescribed instances were retained.

## Matched effect and remaining loss

| Graph | \(n\) | Incoming/outgoing degree | Girth | Exact \(\tau\) | \(\tau-(g-1)\) | Primitive integer slack |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Control \(t=1\) | 14 | 2 | 3 | 7 | 5 | 10 |
| Candidate \(t=2\) | 14 | 2 | 4 | 7 | 4 | 8 |
| Same-order, same-degree reference \(C_{14}(1,2)\) | 14 | 2 | 7 | 7 | 1 | 2 |
| Girth-four, order-at-most-14 reference \(C_{13}(1,2,3,4)\) | 13 | 4 | 4 | \(13/4\) | \(1/4\) | 1 |

The pair has \(\Delta g=1\) and \(\Delta\tau=0\), with the same full support and single SCC on each side. Unlike the earlier collision test, the gain is not explained by deleting components or reducing to directed cycles. It is a real finite improvement in mixed return behavior at fixed cost.

The remaining losses are explicit. At the same order and degree, the candidate returns three steps earlier than \(C_{14}(1,2)\). At girth four within 14 states, its cover exceeds the supplied \(13/4\) reference by \(15/4\). The earlier \(10/3\) reference applied to the smaller budget of at most ten states. None of these references is asserted to be a global optimum of its entire budget class.

The degree-two theorem gives \(g\le\lceil n/2\rceil\); its primary-source application is documented in the reviewed [contraction note](direction_core_contraction.md). Thus the present degree-two construction is outside a possible unweighted CH counterexample even before its actual girth is measured. The candidate still has the mixed four-step obstruction just exhibited, despite both individual updates having period seven. This identifies a concrete return loss, but does not establish that suppressing it or adding more updates preserves the favorable covering cost. No scaling claim, additional value of \(t\), or larger-degree family is authorized by this result.

Reproduce the record from the research-unit directory with `env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run work/direction_trial.py --check`. The record binds its source and three read-only exact verification helpers by SHA-256. The replay checks only the fixed pair and its supplied references.
