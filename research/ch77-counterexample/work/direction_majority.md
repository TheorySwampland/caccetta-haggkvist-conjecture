# Fixed majority diagnostic

Status: complete, 2026-09-12. The single frozen candidate has exact ordinary cover four. Its returned positive support has eight vertices, inherited mass four and girth four. The control has cover \(64/21\). Neither yields a counterexample or a benchmark improvement.

## Construction and scope

The [original proposal](direction_construction_proposal.md) is preserved byte for byte, including its historical pre-execution status. Its SHA-256 is `df30b6c6c155d9c1ce1b03982b4b497230e220bdf1d70f8bc08a63a8dcc44c4e`. The complete graphs, four orders, rational certificates and acceptance records are in [the result](direction_majority.json).

Vertices are triples \((a,b,c)\in\{0,1,2,3\}^3\), labeled \(16a+4b+c\). For \(j=0,1,2,3\), let \(r_j(t)=(t-j)\bmod4\). Order \(j\) sorts the full tuple

\[
K_j^\lambda(a,b,c)=\bigl(\lambda r_j(a)+4r_j(b)+r_j(c),r_j(a),r_j(b),r_j(c)\bigr).
\]

An arc requires at least three of the four strict comparisons to point forward. Opposite arcs would require six votes among four. A directed triangle would require nine forward comparisons, whereas each total order contributes at most two, totaling at most eight. Every fixed \((a,b)\) contains the last-coordinate directed four-cycle, so the girth is exactly four.

Only the control \(\lambda=16\) and candidate \(\lambda=7\) were generated. The control is exactly \(C_4[C_4[C_4]]\), with degree 21 in both directions. Uniform primal and dual weights \(1/21\) certify its cover \(64/21\) without an LP. The candidate changes the original block partition: vertices 5 and 0 have different relations to vertex 32, although 5 and 0 share their first coordinate. This witnesses failure of that displayed substitution partition; it does not exclude all other hierarchical representations or assert non-circulancy.

This is an established representation. The historical [REGS 2009 record, Question 2](https://dwest.web.illinois.edu/regs/k-majority.html), states Charbit's corresponding four-majority outdegree question and describes iterated four-cycle substitution. The search-indexed [AIM workshop record](https://aimath.org/WWN/caccetta/caccetta.pdf), Conjecture 6.33 on printed page 11, attributes the restricted question to Thomassé and Charbit. Direct retrieval of that PDF remained unavailable: browser retrieval timed out and the separate download ended with a TLS connection error. No local PDF or visual inspection is claimed. These historical sources do not establish the restricted problem's status in 2026; all construction and acceptance arguments here are self-contained.

## Pretest correction

The independently reviewed [degree proof](direction_majority_bound.md) shows maximum incoming and outgoing degree twenty. Thus the uniform dual \(y=\mathbf1/20\) proves

\[
\tau(D)\ge16/5>64/21.
\]

This refuted the proposed full-graph improvement before any LP. A separate [finite count control](direction_majority_bound.json) checked the sixteen simultaneous-rotation representatives against all sixty-four destinations, with 1024 candidate comparisons and the same number for the control. Independent direct tuple comparisons agree with sorted-order-rank counting. The exact candidate degree extrema are thirteen and twenty, with 1032 arcs; the control has 1344 arcs.

The lead initially proposed canceling the entire diagnostic. Independent scope review corrected this: the frozen proposal also prescribed examining the returned positive support and, if necessary, one deterministic sink component at its actual girth. The full-row bound does not settle that secondary route. Completing the original test therefore remained warranted. No replacement coefficient, alternate optimum or support reoptimization was introduced.

## Exact result

The single candidate covering problem retains all sixty-four row demands. SageMath 10.9 with PPL returned primal and dual certificates of equal objective four; exact rational replay checks every inequality. These are two individual primal/dual solves for one ordinary covering problem. The control uses its explicit uniform certificate.

| Quantity | Control | Candidate |
| --- | ---: | ---: |
| Full order | 64 | 64 |
| Full arc count | 1344 | 1032 |
| Minimum / maximum outdegree | 21 / 21 | 13 / 20 |
| Full directed girth | 4 | 4 |
| Exact ordinary cover | \(64/21\) | 4 |
| Returned positive support order | 64 | 8 |
| Inherited support mass | \(64/21\) | 4 |
| Actual support girth | 4 | 4 |
| Primitive expansion \((N,r)\) | \((64,21)\) | \((8,2)\) |
| Rational gap \(M-(g-1)\) | \(1/21\) | 1 |
| Integer slack \(N-r(g-1)\) | 1 | 2 |
| Final thinned graph girth | 4 | 4 |

The candidate primal is \(1/2\) exactly at original labels

\[
2,12,17,23,38,40,59,61
\]

and zero elsewhere. In that increasing label order, the induced adjacency is

```text
0: 2 3
1: 0 3
2: 3 5
3: 4 5
4: 5 7
5: 6 7
6: 0 7
7: 0 1
```

Every retained row has inherited mass one. Both returned supports are strongly connected, so no sink restriction was needed. Their restricted orders reproduce their induced graphs exactly. No ordinary optimum of a smaller induced graph is inferred from the inherited weights, and no reoptimization was performed. Only the returned optimum was interpreted; this is not an enumeration of all optimal supports.

Clearing denominators gives unit clone multiplicities in both cases. The existing independent weighted verifier checks the base graph, expansion, thinning and final serialized graph with both breadth-first and Boolean-matrix girth algorithms. Final outdegrees are exactly 21 and 2 respectively, and both have girth four, equal to their CH threshold. Neither final graph is a counterexample. This final check is performed even when the base mass/girth sufficient predicate fails, since thinning can increase girth.

## Execution and replay

The [supervisor](direction_majority_run.py) reserved [its run record](direction_majority_run.json) exclusively before child launch. The [model](direction_majority.py) also reserved its result before graph construction. Existing artifacts prevent a second launch. A separate sixty-second process-group watchdog covers startup, native LP work and serialization. The run finished normally in 7.270721 external seconds; measured build work was 6.463885 seconds: graph 0.016782, cover including imports 6.422163, interpretation 0.021533. These phase timings omit final serialization, as explicitly labeled in the record. The 4096-vertex explicit-expansion memory guard was not reached. The [original log](direction_majority_run.log) and all source bindings are retained.

From this research unit, certificate-only replay requires no Sage import or optimizer:

```sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_majority.py --check
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_majority_bound.py --check
```

The lead's complete replay passed with zero new LP calls. Independent implementation and outcome reviews are recorded in [the batch audit](../output/majority-direction-check.json).

## Direction

The full-row hypothesis and the prescribed returned-support route both fail in this fixed instance. That result selects no neighboring coefficient, alternative tie-breaker, support search or larger order. It does not exclude the wider majority class.

Induced supports preserve the total orders. Independent clone fibers also preserve the four-majority relation by arranging each fiber contiguously, with two internal increasing and two decreasing orders. More generally, an \(\ell\)-cycle under an \((m-1)\)-of-\(m\) rule would require \(\ell(m-1)\le m(\ell-1)\), hence \(\ell\ge m\). This supplies a possible bridge to other girths without a claim that the representation covers all CH graphs. No higher-order test is selected here.

The other fresh brief proposed injective queues with several advances per graph arc. For words of length \(k=(g-1)h\) over \(k+q\) symbols, the proposed graph has \((k+q)!/q!\) states and equal in/outdegree \(\sum_{j=1}^h q^j\), with girth \(g\). Uniform primal/dual weights expose a factorial covering cost. Its example \((h,k,q)=(4,12,2)\) has 43,589,145,600 states and degree 30, vastly worse than a matched-degree control, with no supplied girth-preserving compression. It was declined before graph generation or optimization.

The research remains directed at a full mother-conjecture counterexample. Automatic circulant repairs, small weight-catalogue extensions and repeated low-degree toy variants remain paused. New mechanisms may receive a bounded first test with an explicit route to qualifying parameters; they need not arrive already competitive. Follow-up effort requires evidence of a gain that survives exact support, component and matched-reference comparison. This batch supplies a checked failed mechanism test and a corrected scope decision, not a solution of CH.
