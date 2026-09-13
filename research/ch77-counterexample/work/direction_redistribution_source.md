# Positive redistribution source

A complete finite source from conservative resource redistribution has exact directed girth, but its full outgoing cover cannot meet the Caccetta–Häggkvist counterexample gate. The entire family below is excluded analytically. Its four-coordinate case has an explicit positive dual of mass \(1024/315>3\).

The source was conceived after reading [ENTRY.md](../ENTRY.md), before consulting the earlier construction catalogue. Semantic comparison then identified the same composition state set in [the earlier resource-transfer source](direction_construction_input.md), with different complete updates, and an established [majority return representation](direction_majority.md). No mathematical novelty or literature-priority claim is made. No graph was generated, and no model, optimizer, parameter scan, or verification program was executed. No neighboring construction or experiment is selected.

## Construction

Fix integers \(d\ge3\) and \(N>d(d-2)\). The resource total is \(N\), while the graph order is denoted by \(n\). Set

\[
V_{d,N}=\left\{x=(x_1,\ldots,x_d)\in\mathbb Z_{\ge0}^d:\sum_{i=1}^d x_i=N\right\},
\qquad
n=\binom{N+d-1}{d-1}.
\tag{1}
\]

For every state \(x\), every donor \(j\in\{1,\ldots,d\}\), and every tuple of positive integers \((a_i)_{i\ne j}\) satisfying \(S=\sum_{i\ne j}a_i\le x_j\), include the arc \(x\to y\) defined by

\[
y_j=x_j-S,
\qquad
y_i=x_i+a_i\quad(i\ne j).
\tag{2}
\]

These are all the outgoing choices. Each edge strictly decreases exactly one coordinate and strictly increases every other coordinate. Its difference vector identifies the donor and every gift, so different choices cannot produce duplicate arcs. There are no loops. The reverse difference has at least two negative coordinates because \(d\ge3\), so there are no digons.

This rule does not prescribe a cyclic recipient or an order in which donors act. Every donor that can afford positive gifts to all other coordinates is available.

## Degree

For a fixed donor \(j\), the number of positive \((d-1)\)-tuples with sum at most \(x_j\) is \(\binom{x_j}{d-1}\). Thus

\[
d^+(x)=\sum_{j=1}^d\binom{x_j}{d-1},
\tag{3}
\]

where a binomial coefficient is zero when its nonnegative upper argument is smaller than its lower argument. The bound \(N>d(d-2)\) guarantees some coordinate at least \(d-1\), hence positive outdegree at every state.

Write \(N=qd+s\), with \(0\le s<d\). The discrete difference of \(\binom{k}{d-1}\) is \(\binom{k}{d-2}\), which is nondecreasing in \(k\). Balancing two coordinates that differ by at least two therefore does not increase (3). The exact minimum outdegree is

\[
r=(d-s)\binom q{d-1}+s\binom{q+1}{d-1}\ge1.
\tag{4}
\]

For a fixed target \(y\) and donor \(j\), a predecessor is determined by independently choosing

\[
0\le x_i\le y_i-1\quad(i\ne j),
\qquad
x_j=N-\sum_{i\ne j}x_i.
\]

The forced donor coordinate satisfies \(x_j\ge y_j+d-1\), so these are exactly the predecessors with donor \(j\). Consequently

\[
d^-(y)=\sum_{j=1}^d\prod_{i\ne j}y_i=e_{d-1}(y_1,\ldots,y_d),
\tag{5}
\]

where \(e_k\) denotes the elementary symmetric polynomial of degree \(k\).

The unweighted ratio \(n/r\) is not competitive with the required threshold \(d-1\): the covering obstruction below already proves \(n/r>d-1\), because the uniform weights \(1/r\) are a feasible cover. In the four-coordinate case there is a larger elementary gap, \(n/r>16\). Indeed, at a balanced composition every coordinate \(b\) satisfies \(b-1\le N/4\) and \(\binom b3\le(b-1)^3/6\), giving \(r\le N^3/96\), whereas \(n=\binom{N+3}3>N^3/6\).

## Girth

Every nonempty closed walk must use each coordinate as a donor. If coordinate \(i\) were never a donor, every edge of the walk would strictly increase it, preventing a return. Each edge has only one donor, so every such walk has length at least \(d\).

For the converse, start from the staircase

\[
b=(d-1,d-2,\ldots,1,0),
\qquad
\sum_i b_i=\frac{d(d-1)}2.
\]

Use donors \(1,2,\ldots,d\), in that order, each giving one unit to every other coordinate. Immediately before donor \(j\) acts, its coordinate is \(d-j+(j-1)=d-1\), so the move is legal. Every coordinate gives \(d-1\) units once and receives one unit \(d-1\) times, returning to the initial state after \(d\) moves. The intermediate states are distinct: before the return, the zero coordinate advances through distinct positions.

The admitted parameter range contains this cycle, since

\[
d(d-2)-\frac{d(d-1)}2=\frac{d(d-3)}2\ge0.
\]

Choose any fixed nonnegative integer surplus vector of total \(N-d(d-1)/2\) and add it to every staircase-cycle state. This translation preserves every difference vector, distinctness, and legality: no donor has less resource than before. It produces a directed \(d\)-cycle in \(V_{d,N}\). Therefore

\[
g(D_{d,N})=d.
\tag{6}
\]

## Cover

Retain every state and every row demand, and define

\[
\tau(D)=\min\left\{\sum_{v\in V}z_v:z_v\ge0,\quad
\sum_{u\in N^+(v)}z_u\ge1\text{ for every }v\in V\right\}.
\tag{7}
\]

A nonnegative dual assignment \(\lambda_v\) is feasible when

\[
\sum_{v\in N^-(u)}\lambda_v\le1\quad\text{for every target }u.
\tag{8}
\]

Its total is a lower bound on \(\tau\). The intended full-source fractional gate at the actual girth (6) would require \(\tau\le d-1\).

### Three-coordinate case

Every finite oriented graph with a feasible cover has cover strictly greater than two. To see this quantitatively, let \(z\) be any feasible cover and \(T=\sum_v z_v>0\). Multiplying each row constraint by its own \(z_v\), and using the absence of loops and digons, gives

\[
T\le\sum_{vu\in E}z_vz_u
\le\frac{T^2-\sum_vz_v^2}{2}
\le\frac{n-1}{2n}T^2.
\]

Hence

\[
\tau(D_{3,N})\ge\frac{2n}{n-1}>2=g(D_{3,N})-1.
\tag{9}
\]

### Four-coordinate case

Give each row \(x\) the positive integer weight

\[
w(x)=\prod_{i=1}^4(x_i+1).
\]

The total is

\[
Z=\sum_{x\in V_{4,N}}w(x)=\binom{N+7}{7},
\tag{10}
\]

because \(\sum_{k\ge0}(k+1)t^k=(1-t)^{-2}\), and the four-coordinate generating function is \((1-t)^{-8}\).

For a fixed target \(y\), summing over the predecessor boxes used in (5) gives the exact incoming weighted sum

\[
Q(y)=\sum_{x\in N^-(y)}w(x)
=\frac1{24}\sum_{j=1}^4(N+2y_j+9)\prod_{i\ne j}y_i(y_i+1).
\tag{11}
\]

For completeness, for a recipient coordinate with \(y_i>0\), the sum of weights \(x_i+1\) over \(0\le x_i<y_i\) is \(y_i(y_i+1)/2\), and its weighted mean of \(x_i\) is \(2(y_i-1)/3\). Thus the corresponding weighted mean of the donor factor \(x_j+1=N+1-\sum_{i\ne j}x_i\) is \((N+2y_j+9)/3\), proving the donor term of (11). When a recipient has \(y_i=0\), that donor box is empty and both sides contribute zero.

The needed polynomial bound is

\[
F(t)=\sum_{j=1}^4(1+2t_j)\prod_{i\ne j}t_i^2
\le\frac3{2048}
\quad\text{when }t_i\ge0,\ \sum_i t_i=1.
\tag{12}
\]

Here is a complete maximum argument. In terms of elementary symmetric polynomials,

\[
F=e_3(t)^2-2e_2(t)e_4(t)+2e_3(t)e_4(t).
\]

Write the four coordinates as \(a,b,c,e\), and set

\[
a+b=u,\qquad c+e=v=1-u,\qquad p=ce,\qquad q=ab.
\]

Substitution of \(e_2=p+q+uv\), \(e_3=qv+pu\), and \(e_4=pq\) gives

\[
F=(v^2-2pu)q^2-2p^2v q+p^2u^2.
\tag{13}
\]

If \(v>0\), then \(p\le v^2/4\), so

\[
v^2-2pu\ge v^2(1-u/2)>0.
\]

Holding \(c,e,a+b\) fixed therefore makes \(F\) strictly convex as a function of \(q\in[0,u^2/4]\). At an interior maximum, two distinct positive coordinates would give \(0<q<u^2/4\), contradicting this strict convexity. An interior maximum must consequently have all four coordinates equal. At that point \(F=3/2048\). On the boundary, \(F\) reduces to the square of the product of the other three coordinates, and is at most \(1/729<3/2048\). This proves (12).

To transfer (12) to the integer column sum, put

\[
A_i=y_i+\frac12,\qquad S=N+2,\qquad t_i=A_i/S.
\]

Then \(\sum_i t_i=1\), \(y_i(y_i+1)\le A_i^2\), and \(N+2y_j+9=S+2A_j+6\). Equations (11) and (12) imply

\[
\begin{aligned}
Q(y)
&\le\frac{S^7}{24}\left[F(t)+\frac6S e_3(t_1^2,t_2^2,t_3^2,t_4^2)\right]\\
&\le\frac{S^7}{24}\left(1+\frac6S\right)\frac3{2048}\\
&=\frac{(N+8)(N+2)^6}{16384}.
\end{aligned}
\tag{14}
\]

The second inequality uses \(e_3(t_1^2,\ldots,t_4^2)\le F(t)\).

The remaining comparison with (10) is elementary:

\[
\prod_{k=1}^7(N+k)\ge(N+8)(N+2)^6.
\tag{15}
\]

Indeed, \((N+1)(N+7)\ge(N+2)^2\) and \((N+4)(N+6)\ge(N+2)(N+8)\); the three remaining factors \(N+2,N+3,N+5\) have product at least \((N+2)^3\). Combining (10), (14), and (15) yields

\[
Q(y)\le\frac{315}{1024}Z<\frac Z3.
\tag{16}
\]

Consequently the explicit positive assignment

\[
\lambda_x=\frac{1024}{315\binom{N+7}{7}}\prod_{i=1}^4(x_i+1)
\tag{17}
\]

is feasible for every column in (8). Its mass is \(1024/315\), so

\[
\tau(D_{4,N})\ge\frac{1024}{315}
=3+\frac{79}{315}>3=g(D_{4,N})-1.
\tag{18}
\]

### Higher-coordinate case

For \(d\ge5\), the elementary symmetric mean inequality applied to (5) gives

\[
d^-(y)=e_{d-1}(y)\le d\left(\frac Nd\right)^{d-1}
=\frac{N^{d-1}}{d^{d-2}}.
\]

Thus the constant dual weight \(d^{d-2}/N^{d-1}\) is feasible, and

\[
\tau(D_{d,N})\ge\binom{N+d-1}{d-1}\frac{d^{d-2}}{N^{d-1}}
>\frac{d^{d-2}}{(d-1)!}.
\tag{19}
\]

The last bound exceeds \(d-1\) for every \(d\ge5\). At \(d=5\) it is \(125/24>4\). To check all larger values, normalize the bound by \(d-1\); its successive ratio is

\[
\left(1-\frac1d\right)\left(1+\frac1d\right)^{d-1}
\ge\left(1-\frac1d\right)\left(2-\frac1d\right)>1
\quad(d\ge3).
\]

This proves \(\tau(D_{d,N})>g(D_{d,N})-1\) throughout the remaining range.

## Semantic comparison

The earlier [conservative resource-transfer source](direction_construction_input.md) uses the same weak compositions, but its complete update is \(x\to x-me_i+me_{i-1}\), with cyclic indices and arbitrary \(1\le m\le x_i\). It changes exactly two coordinates, has a fixed recipient for each donor, and has equal in- and outdegree \(N\). The present rule (2) changes every coordinate and sends independent positive gifts to all other coordinates. For \(d\ge3\), the two sources have disjoint arc sets on their shared state set.

The earlier proof uses pairwise disjoint outgoing neighborhoods of pure states. That certificate does not transfer here: every fully positive composition is an outneighbor of every pure state \(Ne_j\). The new exclusion instead depends on (9), the positive weighted certificate (17), and the uniform higher-dimensional certificate (19).

The return mechanism has an existing majority-order representation. To handle ties exactly, fix one strict total order of the state set. For each coordinate \(i\), make two total orders that first sort by coordinate \(x_i\), and break ties by this fixed order and its reverse, respectively. For an ordered pair of distinct states, let \(p\) be the number of strict coordinate increases, \(q\) the number of strict decreases, and \(z\) the number of equal coordinates. Equal resource totals imply \(p,q\ge1\), while \(p+q+z=d\).

A strict increase receives two forward votes, a strict decrease receives zero, and a tie receives one. The number of votes is therefore

\[
2p+z=d+p-q.
\]

At least \(2d-2\) votes among the \(2d\) orders is equivalent to \(p-q\ge d-2\). Since \(p\le d-q\) and \(q\ge1\), this happens exactly when \(q=1\), \(p=d-1\), and \(z=0\). The complete \((2d-2)\)-of-\(2d\) majority output is therefore exactly (2), including all tie cases.

This is a complete composition input within an established order-based return mechanism, rather than a new representation theorem. It differs from the missing-input issue identified in [the coalition-order note](direction_coalition_order.md): no desired child graph or unspecified order oracle is assumed here.

## Scope and review

The full family satisfies \(g=d\) and \(\tau>d-1\). This excludes the stated fractional-cover gate and every positive integer vertex expansion that retains all states and all corresponding edge bundles: normalizing its clone multiplicities by its minimum outdegree would otherwise give a full feasible cover of mass at most \(d-1\). Such a full expansion preserves the base girth.

This argument does not exclude arbitrary induced state restrictions, which remove row demands, or arbitrary deletion of gift arcs, which can change the actual girth. No state restriction or gift thinning is proposed or searched here. The result does not exclude all majority digraphs and does not settle the mother conjecture.

The four-coordinate weighted column identity, polynomial maximum, finite shift, and factor comparison received independent analytic checks by `/root/proof_parallel_source/dirichlet_dual_inequality`; the polynomial step also received a separate check within that review. The root independently checked the pair-product expansion and finite column bound before requesting this note. This is a complete negative diagnosis of one independently conceived construction source, with no counterexample or selected computational continuation.
