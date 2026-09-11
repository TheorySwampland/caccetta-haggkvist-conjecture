# Recognizing novelty from a fixed cycle power

For the current four-fixed-step search, any nonbaseline graph is automatically nonisomorphic to the standard degree-seven circulant. This implication depends on the number of fixed short steps: it will fail if the construction is later broadened to three fixed steps.

## Label rigidity

Let \(C_n(1,\ldots,d)\) denote the directed circulant with forward steps one through \(d\). Suppose a graph \(G\), on the cyclic labels \(\mathbb Z_n\), contains all forward steps one through \(p\), and is isomorphic to this circulant. Assume

\[
1\le p\le d<n,\qquad pd<n,\qquad d<2p.
\]

Then \(G\) is exactly the standard circulant in its given labeling.

To prove this, let \(\pi:G\to C_n(1,\ldots,d)\) be an isomorphism. For each cyclic label \(u\), the fixed step-one arc implies that the positive residue

\[
a_u=(\pi(u+1)-\pi(u))\bmod n
\]

lies in \(\{1,\ldots,d\}\). The fixed step-\(p\) arc implies that the sum of each \(p\) consecutive increments is congruent modulo \(n\) to an integer in the same range. This sum is positive and at most \(pd<n\), so the congruence is equality and the sum is at most \(d\).

Summing over all starts gives

\[
p\sum_u a_u\le nd.
\]

The total \(\sum_u a_u\) is a positive multiple of \(n\), because the differences telescope modulo \(n\). But \(d<2p\) implies \(\sum_u a_u<2n\), so the total is exactly \(n\). Its \(n\) summands are positive integers, hence every \(a_u=1\). Therefore \(\pi(u)=\pi(0)+u\pmod n\). Such a translation preserves the standard circulant, proving the claim.

At \(d=7\), \(p=4\), and \(n=77\) or 78, both strict inequalities hold. Consequently a nonbaseline graph found by the four-fixed-step search would be a different isomorphism class. Unequal indegree is still a separate requirement for improving the uniform fractional bound; nonisomorphism does not imply it.

## Why three fixed steps differ

At order 77, the permutation \(\pi(u)=2u\pmod{77}\) defines a nonbaseline copy of \(C_{77}(1,\ldots,7)\) containing all steps one through three. Under this map those fixed steps become two, four and six. Step four becomes eight, which is absent from the target circulant.

At order 78, use

\[
\pi(2j)=4j\pmod{78},\qquad
\pi(2j+1)=4j+1\pmod{78}
\quad(0\le j<39).
\]

This is a permutation: the first expression runs through all even residues and the second through all odd residues. Consecutive image increments alternate between one and three. Every sum of one, two or three consecutive increments is at most seven, so the inverse image of the standard circulant contains all three short steps. Four consecutive increments sum to eight, so the fourth fixed step is absent. The resulting graph is nonbaseline in its labeling but isomorphic to the standard circulant.

These explicit controls show why a future three-fixed-step search cannot treat exclusion of the labeled baseline as exclusion of its whole isomorphism class. The finite checks in [cyclic_label_rigidity.py](cyclic_label_rigidity.py) reconstruct both complete graphs from the permutations, verify all arcs and the fixed-step condition, and apply both independent cycle algorithms. Their [record](cyclic_label_rigidity.json) is a control for this distinction, not a counterexample.
