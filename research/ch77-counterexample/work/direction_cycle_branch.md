# A cycle with one branching row

The persistent packing in the [suppression diagnostic](direction_suppression_result.md) has a structural explanation independent of its finite enumeration. A cycle whose vertices have singleton outgoing rows except at one possible owner forces ordinary covering value at least actual girth. Independent-set suppression preserves this condition. The obstruction concerns full outgoing rows, not just the arcs induced on a cycle.

## Covering obstruction

Let \(D\) be a finite digraph with every outgoing row nonempty, and write

\[
\tau(D)=\min\{\mathbf1^{\mathsf T}x:A_Dx\ge\mathbf1,\ x\ge0\}.
\]

Suppose \(C=(c_0,\ldots,c_{k-1})\) is a directed simple cycle and, for one possible exceptional owner \(q\in C\),

\[
N_D^+(c_i)=\{c_{i+1}\}\qquad(c_i\ne q),
\]

with indices modulo \(k\). The exceptional row contains its cycle successor and may have arbitrary additional destinations. All exterior rows are unrestricted. Then

\[
\boxed{\tau(D)\ge g(D).}
\]

For \(k=1\), retain the loop: \(g(D)=1\), and any covered row requires total mass at least one. Assume henceforth \(k\ge2\). The \(k-1\) nonexceptional rows are distinct singletons, so their unit row weights form a feasible dual packing of value \(k-1\).

If the exceptional row contains another vertex of \(C\) besides its cycle successor, that arc followed by the cycle back to \(q\) gives a directed cycle of length at most \(k-1\). A self-loop is included in this case. Thus \(g(D)\le k-1\le\tau(D)\).

Otherwise the exceptional row meets \(C\) only at its successor. Its remaining destinations are exterior, while every other cycle row is a singleton on a different cycle vertex. All \(k\) rows are therefore pairwise disjoint, giving \(\tau(D)\ge k\ge g(D)\). This proves the claim without any indegree, regularity, connectivity or positive-optimum hypothesis.

## Preservation under suppression

Let \(S\) be independent, meaning that no arc has both ends in \(S\), and apply the literal [suppression operator](direction_suppression.md): delete \(S\), retain old arcs between surviving vertices, and add every shortcut \(u\to s\to v\). Keep any resulting loop.

The surviving vertices of \(C\) form a compressed directed cycle. They are nonempty because independence forbids deleting the entire original cycle. If \(q\notin S\), every other retained cycle row is still the singleton consisting of its next surviving cycle vertex. Only \(q\)'s row can branch.

If \(q\in S\), its immediate cycle predecessor \(p\) survives. It inherits the old row of \(q\), and becomes the sole possible exceptional owner. Independence also gives \(N_D^+(q)\cap S=\varnothing\), so simultaneous exterior deletions do not create an additional intermediate step or exceptional cycle row. Every other suppressed cycle vertex had a singleton row, which simply advances its predecessor to the next surviving cycle vertex.

Thus the shortcut graph satisfies the same cycle condition, including a possible compressed loop, and its full covering optimum is at least its actual girth.

## Frozen parent and constructive meaning

Record 1 of [the frozen graph bank](new_fractional_result.json) contains the cycle on labels \(12,13,\ldots,23\), in that order. Every row on this cycle is a singleton successor except

\[
N_D^+(13)=\{14,5\}.
\]

The theorem therefore explains the obstruction for all its independent-set shortcuts without another enumeration. Its mechanism is precise: if the exceptional row starts sharing a cycle destination with another row, the same arc gives a shorter cycle, compensating for the lost member of the disjoint-row packing.

This is not a fixed-period explanation. Besides the twelve-cycle, the parent contains the thirteen-cycle

\[
13\to5\to14\to15\to\cdots\to23\to12\to13,
\]

obtained by replacing \(13\to14\) with \(13\to5\to14\). Their lengths have greatest common divisor one. Consequently the graph has no homomorphism to a directed cycle of length at least two.

The full-row premise is essential: an induced chordless cycle alone supplies no such packing when its owners have other outgoing arcs. Deleting different row owners can also destroy the displayed cycle; this argument does not classify arbitrary induced subgraphs. For construction, changes confined to the exterior cannot repair this obstruction while the forcing cycle retains its singleton rows. A global sharing mechanism must be able to change those rows together. This diagnosis does not select a two-exception variant, another suppression parent, or a neighboring search.

Two independent mathematical reviews checked the packing argument, the suppression closure and the loop boundary. No computation or new graph construction was needed for this note.
