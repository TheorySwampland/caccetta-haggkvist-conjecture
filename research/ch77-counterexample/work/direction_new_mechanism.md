# Asynchronous source flips

The complete-state version of this dynamics is excluded as a counterexample mechanism. For any connected simple undirected graph \(H\) on \(h\ge2\) vertices, each complete state component below has

\[
g=h,\qquad \tau\ge h.
\]

This is a cheap structural gate, not a search result. Arbitrary state deletion is outside the conclusion and is not selected as a follow-up.

## Dynamics and exact gate

A state is an acyclic orientation of \(H\). A legal update chooses a source and reverses every incident edge, turning that source into a sink. Reversal preserves acyclicity. Every state has a source, and distinct sources give distinct successor states. Since \(H\) is connected and \(h\ge2\), every update changes the state. These rules define a finite simple loopless digraph with nonempty outgoing rows.

The proposed mechanism couples local concurrent choices to return length: an update changes the availability of neighboring updates, while a full return must restore all edge directions. There is no chosen incidence matrix, ownership permutation or circulant order. A complete component means that every legal update from each of its states is retained.

Here is a phase formula that does not assume path independence or aperiodicity. Root a spanning tree of \(H\). Give each tree edge, directed from parent to child as its reference direction, a flow equal to the child's subtree size. Give non-tree edges zero flow. The divergence is \(-1\) at each nonroot vertex and \(h-1\) at the root. Define \(\phi(O)\) as the sum of the flows on edges whose orientation in \(O\) agrees with their reference direction, modulo \(h\).

When a source \(v\) fires, the change in this sum is minus the flow divergence at \(v\). Thus every legal update satisfies

\[
\phi(O')=\phi(O)+1\pmod h.
\]

Every positive closed walk has length divisible by \(h\), so directed girth is at least \(h\). Conversely, take a topological order of any state and fire every vertex once in that order. Each firing is legal: its original predecessors have fired, and its original successors have not. Every edge is reversed twice, so the state returns after exactly \(h\) updates. The phase formula prevents an earlier repetition. Any prescribed first source can begin such a topological order, so every arc belongs to an \(h\)-cycle. Consequently each weak component is strongly connected, has girth \(h\), and contains all \(h\) phases.

For any feasible nonnegative cover, choose a row from phase \(j-1\). All its targets belong to phase \(j\), so the total cover mass in phase \(j\) is at least one. Summing gives \(\tau\ge h=g\), excluding the required \(\tau\le g-1\).

This also excludes strictly positive rational expansions, which preserve girth. Deleting arbitrary states can remove the displayed \(h\)-cycles. The phase map still survives, but \(\tau\ge h\) alone does not compare the covering optimum with the potentially larger new girth. No exclusion of that different support problem is inferred.

## Eight-state control

Take the four-vertex path, with reference edges \((0,1),(1,2),(2,3)\) and flows \((3,2,1)\). All eight orientations are acyclic; a state's three binary digits indicate agreement with these references. Their full adjacency is

```text
0: 4
1: 0,5
2: 1,6
3: 2,7
4: 2
5: 3,4
6: 5
7: 6
```

The phases are \((0,3,2,1,1,0,3,2)\). Exact primal and dual vectors are

\[
x=(0,0,1,0,1,1,1,0),\qquad
y=(1,0,0,0,1,0,1,1).
\]

They certify \(\tau=4\), with all eight original row demands retained. The four singleton rows force this primal to be the unique optimum. Its positive support is \(\{2,4,5,6\}\), inducing exactly the directed four-cycle \(2\to6\to5\to4\to2\). The integral support expansion has \((N,r)=(4,1)\); its rational gap \(\tau-(g-1)\) and integer slack \(N-r(g-1)\) both equal one. This is a known cycle control, not a new benchmark or evidence favoring state deletion.

[direction_new_mechanism.py](direction_new_mechanism.py) and [direction_new_mechanism.json](direction_new_mechanism.json) retain the complete graph, every phase increment, a four-cycle through every arc, exact certificates, and independent BFS/Boolean checks of the full graph and its optimal support. The diagnostic took approximately 0.0008 seconds and enumerated only the definition of this one eight-state control. No solver, target trial or candidate-family scan ran. All general claims above are proved directly; no external theorem is assumed.

Reproduce from the research unit with:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_new_mechanism.py
```

The gate retires the complete-state mechanism. It neither establishes a new default construction family nor triggers an adjacent dynamics or support search.
