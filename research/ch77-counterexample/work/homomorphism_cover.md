# Covering bounds under a graph homomorphism

A surjective directed-graph homomorphism gives a useful obstruction for the weighted construction: the source graph's fractional covering optimum cannot be smaller than the target's. Splitting vertices while preserving all projected arcs therefore cannot improve the known target optimum. For every proper split of one vertex of \(C_{78}(1,\ldots,7)\), explicit primal and dual vectors below give the exact value \(67/6\). The split-vertex experiment must add arcs that break the collapse map before improving the stronger \(78/7\) benchmark is possible.

## Aggregating weights over a fiber

For a directed graph \(G\), write

\[
\tau(G)=\min\left\{\sum_{v\in V(G)}x_v:x\ge0,\ \sum_{w\in N_G^+(v)}x_w\ge1\text{ for every }v\right\}.
\]

Suppose \(\pi:V(G)\to V(H)\) is surjective and maps every arc of \(G\) to an arc of \(H\). For any feasible vector \(x\) on \(G\), define

\[
y_u=\sum_{\pi(v)=u}x_v.
\]

For each \(u\in V(H)\), choose a preimage \(v\). Every outgoing neighbor of \(v\) maps to an outgoing neighbor of \(u\), so nonnegativity gives

\[
\sum_{z\in N_H^+(u)}y_z
=\sum_{\pi(w)\in N_H^+(u)}x_w
\ge\sum_{w\in N_G^+(v)}x_w
\ge1.
\]

Thus \(y\) is feasible on \(H\) and has the same total weight as \(x\). Consequently,

\[
\tau(G)\ge\tau(H).
\]

This argument needs a preimage of every target vertex and nonnegative weights. It does not require equal fiber sizes, equal degrees, or an edge-surjective map. If a proposed map misses target vertices, the statement applies to its induced image instead, whose covering optimum can differ. Adding an arc whose image is absent from \(H\) invalidates this particular certificate; it does not by itself imply an improvement or rule out another homomorphism.

## Splitting one vertex of the critical circulant

Start with \(H=C_{78}(1,\ldots,7)\). Split vertex zero into vertices zero and 78, each with outgoing neighbors \(1,\ldots,7\). Partition the seven incoming arcs, from tails \(71,\ldots,77\), between the two copies, with both parts nonempty. All other arcs remain as before. Call the resulting graph \(G\).

Every vertex of \(G\) has outdegree seven. Collapsing vertex 78 to zero is a surjective homomorphism to \(H\), so \(\tau(G)\ge78/7\). The same map sends every directed cycle to a closed walk, showing that the girth of \(G\) is at least twelve. The graph is strongly connected: the vertices \(1,\ldots,77\) and the copy receiving the arc from 77 form a directed cycle through fixed step-one arcs; the other copy is entered from one of those vertices and can leave to vertex one.

In fact, every proper incoming partition satisfies the strict bounds

\[
\frac{78}{7}<\tau(G)<\frac{79}{7}.
\]

Neither inequality asserts that adding further arcs preserves either strict bound.

### Strict lower bound

The unique optimal covering vector on \(H\) is uniform \(1/7\). To see uniqueness, the positive uniform dual forces every row constraint to be tight at optimum. Differences of consecutive tight row equations give \(y_u=y_{u+7}\). Since \(\gcd(78,7)=1\), every coordinate equals \(1/7\).

On \(G\), give each unsplit vertex dual weight \(1/7\), and give each split copy weight \(1/14\). For any column other than the split pair, the total incoming dual weight is one: the two copy weights replace the old single weight where applicable. At the two split columns, the incoming dual weights are \(k/7\) and \((7-k)/7\), with \(1\le k\le6\). Both are strictly below one. This is a feasible dual vector of total \(78/7\).

If \(\tau(G)=78/7\), complementary slackness with this feasible dual forces both split vertices to have primal weight zero. Aggregating a primal optimum along the collapse map would then give an optimum on \(H\) with weight zero at vertex zero, contradicting the uniqueness just proved. The finite feasible LP attains its optimum, so equality is impossible and the lower bound is strict.

### Strict upper bound

Uniform primal weight \(1/7\) on the 79 vertices is feasible, giving \(\tau(G)\le79/7\). By the reviewed [incoming-balance criterion](regular_duality.md), equality would require a nonnegative vector \(z\) with \(A_G^Tz=\mathbf1\).

Collapse the two copy weights by setting \(w_0=z_0+z_{78}\), and \(w_u=z_u\) for \(1\le u<78\). Summing the two split-column equations, while leaving the other columns unchanged, gives

\[
A_H^Tw=\mathbf1+e_0.
\]

Subtract consecutive column equations and put all subscripts modulo 78. Then

\[
w_t-w_{t-7}=\mathbf1_{t=77}-\mathbf1_{t=0}.
\]

Along the orbit \(0,7,14,\ldots\pmod{78}\), the first eleven entries, ending at 70, equal \(w_0\). The remaining 67 entries, beginning at 77, equal \(w_0+1\). Summing the column equations also gives \(7\sum w=79\). Hence

\[
78w_0+67=\frac{79}{7},\qquad w_0=-\frac57,
\]

contradicting nonnegativity. The upper bound is therefore strict, independently of which proper incoming partition was chosen.

## Exact value for every proper partition

Define

\[
R=\{0,7,14,\ldots,70\},\qquad
T=\mathbb Z_{78}\setminus R.
\]

The set \(T\) has 67 vertices and excludes both copies of the split vertex. Give primal and dual weight \(1/6\) to every vertex in \(T\), and zero to every other vertex of \(G\).

Every seven consecutive cyclic positions contain at most one member of \(R\), because successive members are separated by seven positions, except for the last gap of eight. Thus every original row has at least six outgoing targets in \(T\). Redirecting an arc from zero to vertex 78 does not change that count, and the new copy also has six targets in \(T\). The proposed primal is feasible.

For the dual, every interval of seven cyclic positions contains a member of \(R\), except for the interval \(\{71,\ldots,77\}\). Consequently every original column other than zero has at most six incoming tails in \(T\). The exceptional interval is partitioned between the two split columns. Each part has at most six tails because both parts are nonempty. Hence the proposed dual is feasible too. Their equal objectives prove

\[
\tau(G)=\frac{67}{6}=\frac{78}{7}+\frac1{42}
\]

for every proper incoming partition, without running an LP for each partition.

In cyclic order, every vertex of \(T\) has exactly its next six \(T\)-vertices as outgoing neighbors within \(T\). The induced positive support is therefore \(C_{67}(1,\ldots,6)\), whose uniform primal and dual vectors have the same optimum. This also explains why taking that particular induced support cannot improve the seed.

## A first arc outside the collapse map

Interchanging the two copies permits the normalization that tail 71 enters the copy labeled zero. There are \(2^6-1=63\) proper partitions in this normalization. The other copy, vertex 78, may safely acquire the additional outgoing arc \(78\to8\).

Before that addition, a cycle using the new arc and having length at most eleven would require a return path from 8 to 78 of length at most ten. Its projection onto \(H\) advances from label 8 to zero. Ten steps of size at most seven have total advance at most 70, so such a path must have exactly ten steps, all seven. Its last tail is 71, whose outgoing arc enters the other copy. Thus this return path is absent, and the additional arc preserves girth at least twelve. Its projected arc \(0\to8\) is absent from \(H\), so the original collapse homomorphism no longer applies.

The additional arc preserves the exact value \(67/6\). The old primal remains feasible when a neighbor is added. The old dual is also unchanged in every column, because the added arc's tail, vertex 78, has dual weight zero. Thus the same explicit primal and dual vectors certify all 63 singly augmented seeds. Breaking the collapse map alone has not removed their covering obstruction.

More generally, let \(x,z\) be an optimal primal/dual pair on a graph, and add arcs while keeping its vertex set fixed. The primal remains feasible. The same dual remains feasible precisely when the added incoming mass at each column does not exceed its old slack:

\[
\sum_{(u,v)\text{ added}}z_u
\le1-\sum_{u\to v\text{ old}}z_u
\qquad\text{for each }v.
\]

If these inequalities hold, equal objective values certify that the optimum is unchanged. In particular, adding only arcs whose tails have dual weight zero cannot improve the covering value. An improvement must invalidate the current optimal dual somewhere; doing so is necessary, not sufficient. Subsequent additions must still pass the independent cycle check.

## Finite check and scope

The [control program](homomorphism_cover.py) reconstructs all 63 normalized proper partitions. For every seed it checks the complete collapse map, exact outdegrees, both explicit dual vectors, the optimal primal, and the full induced-support isomorphism. It verifies the seed and the graph with the additional arc using both independent cycle algorithms and the common exact covering certificate, and checks the collapsed incoming-balance calculation with exact rational arithmetic. Its [record](homomorphism_cover.json) stores each partition and both graph hashes, together with the common optimal support and exact vector; the program reconstructs every adjacency list exactly.

These checks support the explicit construction and arithmetic. The aggregation and explicit primal/dual arguments establish the universal statements. The exact value applies to every proper split seed and its specified single-arc augmentation; further additions require their own covering analysis. No counterexample or claim about all possible vertex-splitting constructions follows from this note.
