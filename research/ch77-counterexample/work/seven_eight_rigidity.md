# Seven-eight switch rigidity

The graph \(C_{78}(1,\ldots,7)\) is the only graph of directed girth at least twelve in the following family: retain steps \(1,\ldots,6\) at every vertex, and choose the seventh step independently to be either seven or eight. Every nonempty set of switches to step eight creates a simple directed cycle of length exactly eleven.

This is an analytic exclusion of one restricted family on 78 vertices. It neither excludes general CH77 graphs nor supplies a counterexample to the mother conjecture. No external graph-theoretic theorem or exhaustive computation is needed for the proof.

## Family and claim

Let \(F\subseteq\mathbb Z_{78}\), and write \(f:\mathbb Z\to\{0,1\}\) for its indicator extended with period 78. The graph \(D(F)\) has vertices \(\mathbb Z_{78}\) and outgoing neighbors

\[
u+1,u+2,\ldots,u+6,
\quad u+7+f(u)\pmod{78}.
\]

These are seven distinct vertices different from \(u\), so every graph in the family is simple, loopless, and has exact outdegree seven.

**Claim.** If \(F\ne\varnothing\), then \(D(F)\) contains a simple directed eleven-cycle.

For comparison, \(F=\varnothing\) gives the usual circulant of girth twelve. At most eleven steps of size at most seven advance by at most 77, so cannot form a directed cycle modulo 78. Eleven steps of size seven followed by one step of size one give a twelve-cycle.

## Reachable interval on the integer lift

Use the integer lift in which each edge advances by its positive step size. Define the largest-step map

\[
T(v)=v+7+f(v).
\]

This map is nondecreasing, since

\[
T(v+1)-T(v)=1+f(v+1)-f(v)\in\{0,1,2\}.
\]

For an integer starting vertex \(u\), let \(R_k(u)\) be the set of integer endpoints reachable in exactly \(k\) lifted steps. Write \([a,b]_{\mathbb Z}\) for an interval of integers.

**Reachability lemma.** For every \(k\ge1\), with \(b_k=T^k(u)\),

\[
\max R_k(u)=b_k,
\qquad
[u+k,b_k-2]_{\mathbb Z}\cup\{b_k\}\subseteq R_k(u).
\tag{1}
\]

Moreover,

\[
f(T^{k-1}(u))=0
\quad\Longrightarrow\quad
b_k-1\in R_k(u).
\tag{2}
\]

For the maximum assertion, suppose \(b=\max R_k(u)\). Every next endpoint from \(v\in R_k(u)\) is at most \(T(v)\le T(b)\), while the largest step from \(b\) reaches \(T(b)\). Starting with \(R_0(u)=\{u\}\), induction therefore gives \(\max R_k(u)=T^k(u)\).

For the interval assertion, the case \(k=1\) follows directly from the allowed steps: they are either \(1,\ldots,7\), or \(1,\ldots,6,8\). Suppose it holds at \(k\), and set \(a=u+k\), \(b=b_k\). Steps \(1,\ldots,6\) from the reachable interval \([a,b-2]_{\mathbb Z}\) cover

\[
[a+1,b+4]_{\mathbb Z}.
\]

The same six steps from the reachable maximum \(b\) cover \([b+1,b+6]_{\mathbb Z}\). These intervals overlap, so together they cover every integer in \([a+1,b+6]_{\mathbb Z}\). Here the first interval is nonempty because \(b\ge u+7k\), hence \(b-a\ge6k\).

The next maximum is \(T(b)=b+7+f(b)\). When \(f(b)=0\), the interval just obtained extends through this maximum minus one; when \(f(b)=1\), it extends through this maximum minus two. In both cases the maximum itself is reachable by the largest step. This proves (1) and (2) at \(k+1\).

The lemma gives necessary reachability information. It does not assert that the possible missing endpoint \(b_k-1\) is actually missing whenever the last largest step is eight.

## Eleven-step window

Define

\[
C(u)=\sum_{i=0}^{10} f(T^i(u)).
\]

Along the eleven largest steps from \(u\), each step advances seven plus its indicator value, so

\[
T^{11}(u)=u+77+C(u).
\tag{3}
\]

An eleven-step path from \(u\) to \(u+78\) exists in each of the following cases:

* If \(C(u)=1\), its endpoint is the maximum in (3), which is reachable.
* If \(C(u)\ge3\), then \(u+78\le T^{11}(u)-2\), so it lies in the reachable interval in (1).
* If \(C(u)=2\) and \(f(T^{10}(u))=0\), then \(u+78=T^{11}(u)-1\), which is reachable by (2).

Every such lifted path gives a simple directed eleven-cycle in \(D(F)\). Its steps are positive and their total is 78. Thus its intermediate lifted vertices lie strictly between \(u\) and \(u+78\), and its eleven vertices before the final endpoint have distinct residues modulo 78.

Consequently, if there is no directed eleven-cycle, every integer \(u\) must satisfy

\[
C(u)\in\{0,2\},
\qquad
C(u)=2\ \Longrightarrow\ f(T^{10}(u))=1.
\tag{4}
\]

## Contradiction from three shifted windows

Suppose \(F\ne\varnothing\), choose \(u\) with \(f(u)=1\), and assume there is no eleven-cycle. Put

\[
a_i=f(T^i(u))\qquad(i\ge0).
\]

The first eleven-term window has \(a_0=1\), so (4) forces its sum to be two and its final entry \(a_{10}\) to be one. Hence

\[
a_0=a_{10}=1,
\qquad a_1=\cdots=a_9=0.
\]

The window starting at \(T(u)\) has sum

\[
C(T(u))=a_1+\cdots+a_{11}=1+a_{11}.
\]

Condition (4) rules out sum one, so \(a_{11}=1\). The next window has

\[
C(T^2(u))=a_2+\cdots+a_{12}=2+a_{12}.
\]

If \(a_{12}=1\), its sum is three, contradicting (4). If \(a_{12}=0\), its sum is two but its last entry is zero, again contradicting (4). This proves the claim.

The argument also localizes a witness: for any switched vertex \(u\in F\), at least one of the three starting points \(u,T(u),T^2(u)\), reduced modulo 78, admits an eleven-step lifted path advancing exactly 78.

## Scope of the consequence

The proof covers every one of the \(2^{78}-1\) nonempty choices of \(F\), without a density, periodicity, or row-location restriction. A SAT search for girth at least twelve within this precise nonempty-switch family is therefore analytically excluded, regardless of whether a bounded solver run returns UNKNOWN.

The result uses both the fixed six short steps and the choice between seven and eight for the remaining step. It does not cover arbitrary replacement targets, removal of some of the six fixed short steps, different vertex counts, or general degree-seven digraphs.

A small direct reachability check tested all 78 singleton choices of \(F\), the full set, the even residues, the set \(\{0,\ldots,6\}\), and 150 deterministically sampled nonempty choices, for 231 cases in total. The sample used Python 3.13.2's `random.Random(20260911)`, choosing each size by `randrange(1, 79)` and then choosing that many elements by `sample(range(78), size)`. Exact sets of lifted endpoints checked the interval inclusions and found an eleven-step return from one of the three indicated starts in every case. These checks support implementation-level interpretation of the proof; the unrestricted finite-family conclusion follows from the argument above, not from this sample.
