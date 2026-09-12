# Critical four-transversal exclusion for two covering weights

## Scope

Consider a loopless digraph on at most ten vertices, of directed girth at least four, whose outgoing adjacency matrix \(A\) is nonsingular and whose positive covering vector has exactly two values. Write those values as \(p/D<q/D\), with relatively prime positive integers \(p<q\), and suppose

\[
Ax=\mathbf 1,\qquad \tau=\sum_v x_v<\frac{10}{3}.
\]

Let the two class sizes be \(a,b\), and \(n=a+b\). The row domain consists of every subset with composition \((u,v)\) satisfying \(pu+qv=D\) and \(1\le u+v\le n-3\). Assume every selected row belongs to this domain; the minimum-order threshold core has this row-size bound by the strong-connectivity argument in [direction_core_search.md](direction_core_search.md). Owners may use every domain row avoiding themselves. The theorem below assumes that this complete row family has a transversal of cardinality four and no transversal of smaller cardinality. It excludes every graph in this scope. It does not exclude the spectra with minimum transversal at least five, arbitrary weights with more than two values, or graphs outside the minimum-order threshold reduction.

The minimum-order threshold argument in [direction_core.md](direction_core.md) supplies nonsingularity and a unique positive tight cover for the unrestricted threshold problem. It does not justify imposing minimum outdegree two at fixed girth. Singleton rows remain permitted throughout this argument.

The exact catalogue in [direction_spectrum_gate.md](direction_spectrum_gate.md) contains 127 spectra with minimum transversal four. This proof excludes all 127. Combined with its 121 exclusions by smaller transversals, 88 of the original 336 spectra remain. These are restricted catalogue exclusions, not an exclusion of every girth-four graph.

## The geometry forced by every transversal

A four-vertex transversal \(T\) meets the chosen outgoing row of every vertex. Thus \(G[T]\) has positive minimum outdegree. It contains a cycle, and girth at least four forces that cycle to span \(T\). Every additional arc within \(T\) would create a cycle of length at most three. Therefore \(G[T]\) is exactly a directed four-cycle.

All four-sets with the same low/high composition are transversals whenever one is: the complete row domain is invariant under permutations within the two weight classes. This conclusion concerns all such sets simultaneously; no cyclic order is imposed in advance.

Suppose the transversal composition is \(2+2\). If one class has at least three vertices, fix two vertices of the other class and vary the pair in the larger class. For either fixed vertex \(z\), let \(\delta\in\{0,1\}\) indicate its arc to the other fixed vertex. Its arc indicators to every varying pair sum to \(1-\delta\). Comparing pairs shows all these indicators equal a common \(\epsilon\in\{0,1\}\). Hence \(2\epsilon=1-\delta\), forcing \(\delta=1\). Both fixed vertices would point to each other. If both classes have size two, the entire graph is a four-cycle, whose tight singleton rows force all four weights to equal one. Thus composition \(2+2\) is impossible here.

Suppose the composition is \(3+1\), and call the three-vertex class \(V\). If \(|V|\ge4\), the singleton vertex has exactly one arc into every triple of \(V\). Comparing triples forces all its arc indicators on \(V\) equal, contradicting that their triple sum is one. Hence \(|V|=3\). The induced graph on \(V\) is a fixed directed path on three vertices. Every vertex in the other class closes this same path to a four-cycle, so the first two path vertices have singleton outgoing rows. Their common class weight is one. If this is the low class, the higher weight exceeds one and cannot occur in a positive tight row; every column occurs somewhere because \(A\) is nonsingular. If it is the high class, every other-class row contains the path's first vertex of weight one, so positivity forces that row to be its singleton. At least two such rows make \(A\) singular; one such row gives a four-cycle and equal weights. The reversed \(1+3\) composition is covered by exchanging the classes.

Finally, a one-class four-transversal must be its entire class. If that class contained five vertices, each of the five four-subsets would induce exactly four arcs. Every arc among the five vertices occurs in exactly three of those subsets, giving \(3e=20\), impossible. The only remaining possibility is an entire weight class of cardinality four.

## Return windows around the full class

Write this class as the directed cycle \(C=(0,1,2,3)\), with indices modulo four, and call the other class \(U\). Every vertex of \(U\) has at least one head in \(C\), since \(C\) is a transversal. For \(z\in U\), define

\[
I(z)=\{i\in C:i\to z\},\qquad B(z)=N^+(z)\cap C.
\]

If \(i\in I(z)\), then a path \(i\to z\to h\) permits only \(h\in\{i+1,i+2\}\): the other two choices close a digon or triangle. Consequently \(|I(z)|\le2\). If \(|I(z)|=2\), then for a unique \(h\),

\[
I(z)=\{h-2,h-1\},\qquad B(z)=\{h\}.
\]

If \(|B(z)|\ge3\), then \(I(z)=\varnothing\). Also, for distinct \(z,w\in U\), an arc \(z\to w\) requires

\[
I(z)\cap B(w)=\varnothing,
\]

since an element of the intersection would give a triangle. These conditions are necessary; no claim that they suffice for simultaneous row selection is needed.

Nonsingularity requires at least two selected row compositions. Indeed, if every row had composition \((u,v)\), a nonzero vector constant on each weight class could be chosen with class values \(\alpha,\beta\) satisfying \(u\alpha+v\beta=0\), giving a kernel vector of \(A\).

## The high class cannot be the four-cycle

Here \(b=4\), \(a\le6\), and every cycle row has composition \((t,1)\), so \(D=pt+q\). Since every available row hits the high class, any different composition must be \((t-jq,1+jp)\) for an integer \(j\ge1\). Thus \(t\ge q\). The cycle sends \(4t\) arcs to \(a\) outside vertices, each receiving at most two, so \(t\le a/2\).

If \(p=1\), the low-only composition \((t+q,0)\) has the same weight. Since \(t+q\le2t\le a\), this is an available row and contradicts that the high class is a transversal. In the catalogue its size is also at most \(a< a+1=n-3\), so the row-size bound does not remove it.

If \(p\ge2\), then \(3\le q\le t\le a/2\le3\), forcing \(a=6,t=q=3,p=2\). A row of the different composition has at least three cycle heads. Its owner is outside the cycle and receives no arc from the cycle. Hence the other five outside vertices would have to receive all twelve cycle-to-outside arcs, although their capacity is ten. This is impossible.

## The low class reduces to seven arithmetic cases

Here \(a=4\), \(b\le6\), and every cycle row has composition \((1,t)\), with \(D=p+qt\). A different row composition is \((1+jq,t-jp)\), \(j\ge1\). Therefore \(q\le3\) and \(t\ge p\). Every such different row has at least three cycle heads, so its outside owner receives no cycle arc. At least one such owner exists. Counting the \(4t\) cycle-to-outside arcs gives

\[
4t\le2(b-1),\qquad
\frac{4p+bq}{p+qt}<\frac{10}{3}.
\]

The integer conditions \(1\le p<q\le3\), \(\gcd(p,q)=1\), \(p\le t\le\lfloor(b-1)/2\rfloor\), \(b\le6\), and the displayed strict inequality leave exactly the following seven cases. The checker enumerates these integer ranges directly.

| \(b\) | \(p\) | \(q\) | \(t\) | \(D\) | \(\tau\) |
| --- | --- | --- | --- | --- | --- |
| 3 | 1 | 3 | 1 | 4 | \(13/4\) |
| 5 | 1 | 2 | 2 | 5 | \(14/5\) |
| 5 | 1 | 3 | 2 | 7 | \(19/7\) |
| 5 | 2 | 3 | 2 | 8 | \(23/8\) |
| 6 | 1 | 2 | 2 | 5 | \(16/5\) |
| 6 | 1 | 3 | 2 | 7 | \(22/7\) |
| 6 | 2 | 3 | 2 | 8 | \(13/4\) |

Call an outside owner *normal* if its row has one cycle head, and *alternative* otherwise. Each normal row has exactly \(t\) outside heads. Every alternative owner has zero cycle entries. An owner with two cycle entries cannot point to an alternative owner, because any set of at least three cycle heads intersects its pair of cycle entries.

### Three outside vertices

For \(b=3,t=1\), exactly one owner is alternative and the other two receive two cycle entries each. Their entry pairs partition the cycle, so their singleton cycle heads are opposite. A normal owner cannot point to the alternative owner, cannot point to the other normal owner by the triangle condition, and cannot point to itself. It therefore lacks its required outside head.

### Four owners with two cycle entries

The following count will be used repeatedly. Suppose four normal owners each have two cycle entries and the cycle sends two arcs from each vertex to these four owners. Let \(n_h\) count those whose unique cycle head is \(h\). Then

\[
n_{i+1}+n_{i+2}=2\quad(i\in\mathbb Z_4).
\]

An owner with head \(h\) can point among these four only to owners whose head is \(h\) or \(h+1\). There are \(n_h+n_{h+1}-1=1\) such other owners. It cannot supply two outside heads using this group alone.

For \(b=5,t=2\), the eight cycle-to-outside arcs force exactly one alternative owner and four normal owners with two entries each. The alternative owner is inaccessible from all four, so the preceding count is a contradiction.

For \(b=6,t=2\), if there are two alternative owners, the remaining four all have two entries and the same contradiction applies. There cannot be more than two alternatives. If there is exactly one alternative, the five normal owners have entry counts either \((2,2,2,2,0)\) or \((2,2,2,1,1)\).

In the first pattern, let \(z\) be the normal owner with zero entries and head \(j\). Each of the four double-entry owners would have to point to \(z\), in addition to its at most one permitted neighbor among the four. Thus every occupied head class \(h\) must satisfy \(j\in\{h,h+1\}\). The displayed equations give \(n_0=n_2\), \(n_1=n_3\), and \(n_0+n_1=2\). The occupied classes include either all four classes or two opposite classes. Their sets \(\{h,h+1\}\) have empty common intersection. This excludes that pattern.

### Three double entries and two single entries

Only \(b=6,t=2\) with one alternative owner and normal entry counts \((2,2,2,1,1)\) remains. If \(q=3\), the alternative owner has all four cycle heads, so no normal owner can point to it. The five normal owners then each have two outgoing neighbors among themselves. An oriented graph on five vertices has at most ten arcs, so this would be a tournament with positive minimum outdegree. Such a tournament contains a directed cycle, whose shortest instance is a triangle: a chord of a shortest cycle of length at least four shortens it. This is impossible.

The final case is \(p=1,q=2,D=5\). The alternative owner has exactly three cycle heads, omitting some \(j\in C\). A normal owner can point to it only if its cycle entries are contained in \(\{j\}\), so only a single-entry owner with entry \(j\) can do so.

Let \(n_h\) count the three double-entry owners with head \(h\), and let \(s_i\) count the two single-entry owners entered from \(i\). The cycle row sums give

\[
n_{i+1}+n_{i+2}+s_i=2,\qquad \sum_i n_i=3.
\]

Adding opposite equations yields \(s_0+s_2=s_1+s_3=1\). The single entries therefore occur at two distinct cycle vertices. At most one normal owner can point to the alternative. Consequently the induced graph on the five normal owners has at least nine arcs and positive minimum outdegree.

Every oriented graph on five vertices with these last two properties contains a triangle. To see this, take a shortest directed cycle, which exists by positive minimum outdegree. If its length is four, both unordered diagonal pairs are absent, allowing at most eight arcs in the entire graph. If its length is five, every non-cycle arc is a chord shortening that cycle, so there are only five arcs. Both contradict the count of nine. Thus the shortest cycle has length three. This excludes the final case and proves the theorem.

## Exact arithmetic and coverage check

The accompanying [checker](direction_spectrum_structure.py) binds this note, the frozen 336-spectrum catalogue, and the universal-transversal screen. It independently computes every size-four transversal composition from the available types, classifies all 127 critical spectra under the proof, and checks the seven-case arithmetic reduction. It also exhausts the small return-window configurations and all 6,144 oriented five-vertex graphs with at least nine arcs as finite controls for the final argument. These checks do not enumerate target graph row assignments or call a solver.

Run from the research unit:

```sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_spectrum_structure.py
```

The scope remains the complete two-value tight-row domains under the minimum-order threshold hypotheses. The proof does not conclude that all graphs of order at most ten have covering number at least \(10/3\), and does not replace the open constructive search over the remaining 88 spectra or more general weight patterns.
