# Acyclic processing with one reset

The single-reset mechanism is excluded by an elementary covering obstruction: if deleting a vertex \(z\) leaves an acyclic digraph and every outgoing row is nonempty, then

\[
\boxed{\tau(G)\ge g(G).}
\]

It therefore cannot satisfy the fractional counterexample gate \(\tau(G)\le g(G)-1\). This closes one construction mechanism without selecting its nearest relaxation. No target search, graph scan or solver call was made.

This reassessment follows a complete rereading of [ENTRY.md](../ENTRY.md) and the [direction review](direction.md). The objective remains an actual mother-conjecture counterexample. The mechanism considered here is a finite processing network: transitions move through an acyclic network, and a reset state permits repeated processing. Shared intermediate states, arbitrary branching and merging, unequal path lengths and nonuniform weights are all allowed. The only structural restriction is that every directed cycle passes through the same reset state. This is distinct from choosing an incidence matrix and permuting its row ownership, a circulant modification, or a permutation lift.

The apparent opportunity is to force every repeat to spend many transitions in the processing network while reusing weighted states across different routes. The obstruction shows that such reuse cannot make the covering cost smaller than the shortest repeat. A fixed cycle-length divisor or a homomorphism to a directed cycle is not needed for the argument.

## Disjoint-neighborhood certificate

Let \(G\) be a finite simple loopless digraph with no empty outgoing neighborhood, and suppose \(G-z\) is acyclic. Write

\[
\tau(G)=\min\left\{\sum_v x_v:\sum_{v\in N^+(u)}x_v\ge1\text{ for every }u,\ x_v\ge0\right\}.
\]

Construct owners \(u_1,\ldots,u_t\) whose outgoing neighborhoods are pairwise disjoint. Their row indicators give a feasible integral dual: each column belongs to at most one selected row. Consequently \(\tau(G)\ge t\).

Start with no packed target, and let \(R=V(G)\) be the remaining owners. Maintain the exact invariant that an owner belongs to \(R\) if and only if its outgoing neighborhood avoids every target packed so far. While \(z\in R\), choose a sink \(u\) of the acyclic graph \(G[R\setminus\{z\}]\); if \(R=\{z\}\), choose \(u=z\). Pack \(N^+(u)\), and remove from \(R\) every owner whose outgoing neighborhood meets this newly packed set.

The chosen row is disjoint from all previously packed rows by the invariant. The chosen owner is itself removed because its row is nonempty, so the procedure terminates. Sinkhood, or the final singleton case, also gives

\[
N^+(u)\subseteq (V(G)\setminus R)\cup\{z\},
\]

where \(R\) is measured before the removal. Thus every newly removed owner \(v\) has an arc to \(z\), or to an owner removed at an earlier step. After step \(j\), each removed owner other than \(z\) has a directed path to \(z\) of length at most \(j\). Its internal vertices have strictly decreasing removal times.

At the step \(t\) that removes \(z\), the same construction gives a directed cycle through \(z\) of length at most \(t\). The strictly decreasing times ensure that the internal vertices do not repeat. Therefore

\[
g(G)\le t\le\tau(G).
\]

This is a full structural proof over the stated class, not an inference from the control graph below. It does not assume strong connectivity, regular degree, positive indegree, an optimal positive primal or a particular network layering. All original row demands remain present.

Zero-weight support deletion does not bypass the obstruction. For any feasible cover \(x\), let \(H\) be the induced graph on its positive support. Every row of \(H\) is nonempty and still has outgoing weight at least one. The graph \(H-z\) is acyclic; moreover \(z\) must belong to \(H\), since a finite acyclic graph cannot have every outgoing row nonempty. Applying the theorem to \(H\) gives \(\sum_v x_v\ge\tau(H)\ge g(H)\). Thus no positive-support expansion of a one-reset graph can meet the fractional counterexample gate, even if deleting zero coordinates increases its girth. Reoptimizing after deleting row demands is a different program, but every induced subgraph with nonempty outgoing rows remains in the same excluded structural class.

## Exact asymmetric control

Take the seven-state graph

```text
0: 1,2,3
1: 4,5
2: 5,6
3: 4,6
4: 0
5: 0,4
6: 0
```

Deleting reset zero leaves an acyclic graph. The complete graph is strongly connected, has outgoing degrees one, two and three, and has directed girth three. It contains cycles \(0\to1\to4\to0\) and \(0\to1\to5\to4\to0\), of lengths three and four. Hence it has no homomorphism to a directed cycle of length at least two. Its unequal degrees exclude vertex transitivity.

Exact primal and dual vectors are

\[
x=(1,1/3,1/3,1/3,1/2,1/2,1/2),\qquad
y=(1,1/2,1/2,1/2,1,0,0).
\]

Every primal row sum is at least one, every dual column sum is one, and both objective values are \(7/2\). The primal is strictly positive, but uniqueness is not claimed. The additional arc \(5\to4\) leaves this certificate feasible and creates the four-cycle, showing that the obstruction extends beyond a periodically layered control.

The deterministic packing chooses owners \((4,1,0)\), with disjoint neighborhoods \(\{0\}\), \(\{4,5\}\), and \(\{1,2,3\}\). It certifies the lower bound three and produces the three-cycle \((0,1,4,0)\). The separate rational primal and dual establish the stronger exact optimum \(7/2\).

The displayed positive primal has coordinate denominator six. Its integer weights are \((6,2,2,2,3,3,3)\), with total \(N=21\), minimum outgoing weight \(r=6\), and expansion girth three. The normalized comparisons are

\[
\tau-(g-1)=\frac32,\qquad
N-r(g-1)=21-6\cdot2=9.
\]

This control is not a new benchmark: its girth-three covering value is worse than the already verified \(8/3\) example in the [composition assessment](direction_composition.md). Its role is to verify a distinct construction mechanism and expose the obstruction before spending effort on a family search. The denominator refers to this displayed positive cover, not a claim about the smallest denominator among all optimal covers.

## Record and decision

[direction_independent.py](direction_independent.py) and [direction_independent.json](direction_independent.json) retain the complete graph, exact primal and dual, the reset-deletion order, every packing transition and path, independent BFS and Boolean-power girth results, and the positive-weight expansion check. The standard-library diagnostic took approximately 0.0014 seconds. The source hashes bind the diagnostic and its existing verification helpers.

Reproduce the diagnostic from the research unit with:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_independent.py
```

The whole one-reset acyclic-network route is retired in its stated scope. This conclusion does not exclude unrestricted digraphs or establish the mother conjecture. No multi-reset extension, graph scan or other neighboring family is selected automatically. The present contribution is a reusable exact obstruction, not evidence favoring the separate projective-block proposal or a replacement preferred family.
