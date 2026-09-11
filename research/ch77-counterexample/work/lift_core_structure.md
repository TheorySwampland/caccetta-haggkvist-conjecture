# Short-return obstruction for the five-vertex lift core

Every five-sheet or six-sheet permutation lift of the five-vertex core \(Q\) has directed girth at most 13. This excludes both untested targets from the [composition assessment](direction_composition.md): a five-sheet lift of the seven-vertex base \(B\) with girth 14, and a six-sheet lift with girth 16. Together with the previously proved sheet and denominator bounds, the entire uniform-permutation-lift family of that particular \(B\) is excluded as a fractional counterexample route.

The proof uses only local rooted closed walks and bijectivity of the arc permutations. It assumes neither commuting permutations nor transitivity. A complete finite audit of the local permutation claims passed; no full lift assignment search or solver was run. This is a restricted composition-family exclusion, not a proof of CH77 or the mother conjecture.

## Core and normalization

The base graph is the five-vertex graph from Figure 2 of St-Louis, Gendron and Hertz, with labels renamed as in the composition assessment:

~~~text
0: 1,4
1: 2,4
2: 0,4
3: 0,1,2
4: 3
~~~

Its exact adjacency, fractional certificates and source scope are preserved in the [composition assessment](direction_composition.md) and its [certificate data](direction_composition_result.json). In particular its minimum outdegree is 1.

A \(q\)-sheet permutation lift has an arbitrary permutation on each base arc. Relabel the sheets separately in each vertex fiber so that the four arcs

\[
0\to4,\quad1\to4,\quad2\to4,\quad4\to3
\]

all have identity permutations. These edges form a spanning tree in the underlying undirected graph, so independent fiber relabelings achieve this successively along that tree.

For \(i\in\{0,1,2\}\), let \(a_i\) be the permutation on the rim edge \(i\to i+1\pmod3\), and let \(b_i\) be the permutation on \(3\to i\). Composition is right-to-left. The following returns begin and end at the same base vertex \(i\):

\[
P_i:\ i\to4\to3\to i,\qquad
R_i:\ i\to i+1\to4\to3\to i.
\]

Their lengths and monodromies are

\[
|P_i|=3,\quad \sigma(P_i)=b_i;\qquad
|R_i|=4,\quad \sigma(R_i)=c_i=b_i a_i.
\]

A fixed point of the monodromy of any positive closed base walk produces a lifted closed walk of the same length. A positive closed walk contains a simple directed cycle of no greater length. Thus girth at least 14 forces every monodromy considered below at lengths at most 13 to be fixed-point-free. The base walks are allowed to repeat vertices and edges.

## Two elementary permutation facts

**Return-image exclusion.** Let \(b\) be a \(q\)-cycle and \(c\) any permutation on the same \(q\) points. If \(b^kc\) is fixed-point-free for every \(k=0,\ldots,s\), then

\[
c(x)\notin\{x,b^{-1}(x),\ldots,b^{-s}(x)\}
\]

for every point \(x\). Indeed, \(b^k(c(x))=x\) is equivalent to \(c(x)=b^{-k}(x)\).

For \(s=q-2\), exactly one point in the \(b\)-orbit remains available, namely \(b(x)\). Hence \(c=b\). For \(s=q-3\), the remaining choices are

\[
c(x)\in\{b(x),b^2(x)\}.
\]

**Two cyclic matchings.** If \(b\) is a \(q\)-cycle and a permutation \(c\) satisfies \(c(x)\in\{b(x),b^2(x)\}\) at every point, then \(c=b\) or \(c=b^2\).

To prove this, set \(d=b^{-1}c\), so \(d(x)\in\{x,b(x)\}\). If \(d(x)=x\) everywhere, then \(c=b\). Otherwise choose \(x\) with \(d(x)=b(x)\). Injectivity prohibits \(d(b(x))=b(x)\), forcing \(d(b(x))=b^2(x)\). Repeating this argument around the one \(q\)-cycle forces \(d=b\), giving \(c=b^2\). The conclusion would generally fail if the relative permutation had multiple orbits: distinct orbits could make different choices.

## Five sheets

Suppose a five-sheet lift of \(Q\) had girth at least 14, and fix a rim vertex \(i\). Write \(b=b_i\), \(c=c_i\).

Repeating \(P_i\) once or twice gives walks of lengths 3 and 6. Thus \(b\) has no orbit of length 1 or 2. A permutation on five points with neither such orbit must be a single 5-cycle: all remaining orbit sizes are at least 3, and two such orbits cannot fit.

For each \(k=0,1,2,3\), traverse \(R_i\) and then \(P_i\) exactly \(k\) times. The resulting closed walk has length

\[
4+3k\in\{4,7,10,13\}
\]

and monodromy \(b^kc\). All four monodromies must be fixed-point-free. The return-image exclusion removes four of the five points in the \(b\)-orbit, so \(c=b\). Since \(c=b a_i\), we conclude \(a_i=\mathrm{id}\).

The same argument holds independently for \(i=0,1,2\). All three rim permutations are identity, so each sheet contains the triangle \(0\to1\to2\to0\), contradicting the assumed girth. Therefore

\[
\boxed{g(L_5(Q))\le13.}
\]

Only the lengths 3, 4, 6, 7, 10 and 13 were used.

## Six sheets

Suppose a six-sheet lift had girth at least 14. Repeating \(P_i\) once, twice or three times gives lengths 3, 6 and 9. Thus \(b=b_i\) has no orbit of length 1, 2 or 3. On six points, this forces a single 6-cycle: two orbits of size at least 4 cannot fit.

The same four mixed returns \(R_iP_i^k\), for \(k=0,1,2,3\), have lengths at most 13. Their forbidden fixed points now leave

\[
c(x)\in\{b(x),b^2(x)\}.
\]

The two-cyclic-matchings fact gives \(c=b\) or \(c=b^2\). If \(c=b^2\), then \(c^3=b^6=\mathrm{id}\); repeating \(R_i\) three times gives a lifted closed walk of length 12. That is forbidden. Hence \(c=b\) and \(a_i=\mathrm{id}\).

As for five sheets, this holds at all three rim vertices and forces a lifted triangle. Consequently

\[
\boxed{g(L_6(Q))\le13.}
\]

This is stronger than the originally needed exclusion of girth 16. It does not require any length-15 condition.

## Transferable criterion

The mechanism is local. A short return whose monodromy is one long orbit determines almost every forbidden image of a second return through their short concatenations. When only one image per point remains, the second return equals the first. When two consecutive images remain, bijectivity reduces the choices to two entire cyclic matchings. A short power can then discard one of those matchings.

More formally, let two closed base walks at the same root have lengths \(\ell,m\) and monodromies \(b,c\). The short powers \(b^j\), for \(1\le j\le\lfloor q/2\rfloor\), already suffice to force \(b\) to be a \(q\)-cycle when they are all fixed-point-free: every partition of \(q\) into at least two orbit sizes has a part at most \(q/2\).

Once \(b\) is a \(q\)-cycle, absence of lifted closed walks of all lengths

\[
m+k\ell,\qquad k=0,\ldots,q-2
\]

forces \(c=b\), provided these walks are formed by the second return followed by \(k\) first returns. If the same test is available only through \(k=q-3\), for \(q\ge3\), it instead forces \(c=b\) or \(c=b^2\). The second option is eliminated whenever the walk of length \(mq/\gcd(q,2)\) formed by repeating the second return is forbidden, since that is the orbit length of \(b^2\) multiplied by \(m\).

These statements are independent of any special property of \(Q\). The application to \(Q\) is useful because \(c_i=b_i a_i\), so equality eliminates a rim permutation and ultimately forces a short cycle elsewhere. For example, it also sharpens the prior four-sheet bound to \(g(L_4(Q))\le8\): powers at lengths 3 and 6 force \(b\) to be a 4-cycle, mixed returns at lengths 4 and 7 leave \(c=b\) or \(b^2\), and the latter has a forbidden repeat at length 8. This corollary is proved by the general lemmas; the finite audit below remains limited to five and six sheets.

For this particular core, the same one-image argument also yields the general bound

\[
g(L_q(Q))\le3q-2\qquad(q\ge2).
\]

Indeed, if the girth exceeded \(3q-2\), repetitions \(P_i^j\) for \(1\le j\le\lfloor q/2\rfloor\) would force \(b_i\) to be a \(q\)-cycle. The mixed returns have lengths \(4+3k\le3q-2\) for \(0\le k\le q-2\), so \(c_i=b_i\), again forcing the rim triangle. The special six-sheet matching argument improves this general bound from 16 to 13. No additional sheet search is implied by this corollary.

## Consequence for the proposed seven-vertex base

The seven-vertex \(B\) in the composition assessment replaces vertex 4 of \(Q\) by a directed triangle. It contains an induced copy of \(Q\) on each of \(0,1,2,3,j\), for \(j\in\{4,5,6\}\). Restricting any uniform \(q\)-sheet lift of \(B\) to those five fibers produces a \(q\)-sheet lift of \(Q\). Hence

\[
g(L_q(B))\le g(L_q(Q)).
\]

The prior exact identity and denominator gate are

\[
\tau(L_q(B))=\frac{22q}{9},
\qquad
2\le q\le6
\]

as necessary conditions for \(\tau(L_q(B))\le g(L_q(B))-1\). The prior two-, three- and four-sheet core bounds are respectively 4, 7 and 9, which already exclude those sheet counts. The present bounds finish the remaining two:

| Sheets | Exact lift optimum | Required girth for fractional target | Proved core girth upper bound |
| ---: | ---: | ---: | ---: |
| 5 | \(110/9\) | 14 | 13 |
| 6 | \(44/3\) | 16 | 13 |

Thus no uniform permutation lift of this fixed \(B\) meets the fractional counterexample inequality. In particular the proposed fixed positive-weight expansions on 110 or 132 vertices, of exact outdegree 9, cannot be counterexamples.

This conclusion retains every original row demand in the fractional program. It does not exclude changing the base, deleting vertex rows before reoptimizing, unequal sheet counts with different inter-fiber relations, or arbitrary non-covering constructions. The earlier composition assessment remains frozen as a record of the initially admissible targets; this note closes that particular next experiment.

## Exact local audit

The [checker](lift_core_structure.py) exhausts all permutations on five or six points, filters \(b\) by the necessary short powers, and then exhausts every pair of a surviving \(b\) and an arbitrary \(c\). It verifies the image restrictions and the final equality \(c=b\). The [stored result](lift_core_structure_result.json) preserves each surviving \(b\), its stage counts and final \(c\), together with the source SHA-256.

| Sheets | All permutations | Surviving full cycles \(b\) | Local pairs audited | After \(k=0\) | After \(k=1\) | After \(k=2\) | After \(k=3\) | Final pairs |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 120 | 24 | 2,880 | 1,056 | 312 | 48 | 24 | 24 |
| 6 | 720 | 120 | 86,400 | 31,800 | 9,600 | 2,400 | 240 | 120 |

For six sheets, the final filter rejects \(c=b^2\) by checking \(c^3\) for fixed points. The five-sheet audit uses the powers \(b,b^2\); the six-sheet audit uses \(b,b^2,b^3\). These finite checks therefore corroborate the stronger common upper bound 13.

This is exhaustive only for the stated local pairs, not for all six-permutation lift assignments. The mathematical argument proves why each local equality is necessary and why the three equalities are globally inconsistent. The final recorded run took about 0.079 seconds; the two development runs together used less than 0.2 seconds of measured computation.

From the research unit:

~~~sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv run work/lift_core_structure.py --output /private/tmp/ch77-lift-core-structure-replay.json
~~~

All mathematical fields and the source hash should match the stored result; elapsed time may differ. This proof introduces no new external theorem beyond the previously sourced base and composition bounds. The local permutation arguments are given in full here.
