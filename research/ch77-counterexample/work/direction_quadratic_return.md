# Quadratic short return

The full admissible coefficient pool in the [quadratic common-image source](direction_quadratic_image.md) always has actual directed girth two. Sparse coefficients behave differently: the precise first-eligible Sidon-triple rule specified in that note has arbitrarily large actual girth along suitable primes. This existence statement adapts the complex-conjugation and Chebotarev argument already used in the [quadratic interval source](direction_quadratic_interval.md). Nevertheless, a quotient by identical outgoing rows, together with Shen's published girth theorem, excludes the full weighted counterexample gate for the resulting \(A=\{1,2,3\}\) subfamily.

The results below also give exact one-map and mixed-map restrictions through length three. Other coefficient sets and retained state families remain outside the final quotient exclusion. No prime, coefficient set, graph, or composition polynomial was generated or scanned; no numerical control, solver, model, or LP was run. All old notes remain unchanged.

## Inherited state and return test

Use the same notation as the common-image note. For an odd prime \(p\), let \(\chi\) be the quadratic character, with \(\chi(0)=0\), and put

\[
s=\chi(-1),\qquad \varepsilon=-s,\qquad m=\frac{p-1}{2},
\]

\[
H=\{x:\chi(x-1)=\varepsilon\},
\qquad
E=\{a\ne0:\chi(a)=\varepsilon,\ \chi(1-4a)=-1\}.
\tag{1}
\]

For a nonempty \(A\subseteq E\), define every outgoing arc by

\[
x\longrightarrow f_a(x)=ax^2+1
\qquad(x\in H,\ a\in A).
\tag{2}
\]

This is a loopless graph on \(m\) vertices with exact outdegree \(r=|A|\). The earlier note proves that each \(f_a\) maps \(\mathbb F_p^\times\) onto the common set \(H\), and in particular preserves \(H\). All outgoing demands remain part of the ordinary cover \(\tau\).

Every fixed point in \(\mathbb F_p\) of a nonempty mixed composition already lies in \(H\). Indeed, \(f_a(0)=1\), and \(f_a(x)\ne0\) for nonzero \(x\), since \(\chi(-1/a)=-1\). Thus zero cannot return. A returning nonzero point is the image, under the last map, of a nonzero point, so belongs to \(H\). Consequently the exact mixed-return test may use the full-field polynomial:

\[
g(D)>L
\quad\Longleftrightarrow\quad
\gcd\bigl(F_w(X)-X,X^p-X\bigr)=1
\quad(1\le |w|\le L),
\tag{3}
\]

where \(F_w=f_{a_\ell}\circ\cdots\circ f_{a_1}\) for \(w=(a_1,\ldots,a_\ell)\). This is equivalent to the previous \(H\)-root polynomial test, with no enlarged graph or omitted membership condition.

The mixed-word principle itself is inherited. The affine quarantine note uses affine fixed-point sets and additive sumsets; the projective-action note uses invertible matrix products and their fixed lines. Those criteria do not reduce the degree-four and degree-eight returns in (2) to affine or matrix discriminants. The earlier quadratic interval exclusion applies to common circular rows, including consecutive multiplicative coefficient sets after the relabeling proved in the common-image note. It is not an obstruction for every coefficient set considered here.

## One map

The substitution \(z=ax\) conjugates \(f_a\) to

\[
q_a(z)=z^2+a.
\tag{4}
\]

Superscripts on maps in this section denote iteration. Its fixed-point polynomial \(z^2-z+a\) has no root because \(a\in E\). The identity

\[
q_a^2(z)-z=(z^2-z+a)(z^2+z+a+1)
\tag{5}
\]

therefore gives an exact monochromatic digon criterion:

\[
f_a\text{ has a directed two-cycle}
\quad\Longleftrightarrow\quad
\chi(-4a-3)=1.
\tag{6}
\]

The zero-discriminant case cannot occur in \(E\): if \(-4a-3=0\), then \(1-4a=4\), a square. Thus a necessary condition for any digon-free coefficient set is

\[
A\subseteq E_2,
\qquad
E_2=\{a\in E:\chi(-4a-3)=-1\}.
\tag{7}
\]

It is not sufficient, because it tests no mixed pair.

For length three, the exact quotient is

\[
\begin{aligned}
\Phi_{3,a}(z)
={}&\frac{q_a^3(z)-z}{q_a(z)-z}\\
={}&z^6+z^5+(3a+1)z^4+(2a+1)z^3\\
&+(3a^2+3a+1)z^2+(a+1)^2z
+a^3+2a^2+a+1.
\end{aligned}
\tag{8}
\]

The polynomial identity in (8) may be checked by multiplying by \(z^2-z+a\). Since that factor has no rational root, a rational root of \(\Phi_{3,a}\) is precisely a point of exact period three. In particular,

\[
f_a\text{ has no directed three-cycle}
\quad\Longleftrightarrow\quad
\gcd(\Phi_{3,a}(z),z^p-z)=1.
\tag{9}
\]

A smaller exact formulation uses the orbit trace. For a root \(t\) of

\[
t^2+t+a+2=0,
\]

put

\[
C_{a,t}(z)=z^3-tz^2+(a-1-t)z-(at+a+1).
\tag{10}
\]

The following identities hold over the field containing \(t\):

\[
\Phi_{3,a}=C_{a,t}C_{a,-1-t},
\qquad
z+q_a(z)+q_a^2(z)-t=(z+t)C_{a,t}(z).
\tag{11}
\]

Thus a rational period-three point has rational orbit trace, and conversely any rational root of one of the rational cubics in (10) gives such a point. Equivalently, there is a monochromatic three-cycle exactly when

\[
\exists t\in\mathbb F_p:\quad
t^2+t+a+2=0,\qquad
\gcd(C_{a,t}(z),z^p-z)\ne1.
\tag{12}
\]

In particular \(\chi(-4a-7)=-1\) excludes a monochromatic three-cycle. A square or zero trace discriminant alone does not establish a cycle; the cubic root condition remains. When the trace roots coincide, use the single value of \(t\); (11) and (12) still apply. The only odd characteristic below five is harmless here: \(E\) is empty at \(p=3\).

For the first coefficient in the committed rule, one immediate restriction is available. If \(p\ge47\) and \(p\equiv11\pmod{12}\), then \(1\in E\), because \(\varepsilon=1\) and \(\chi(-3)=-1\); hence the rule chooses \(a_1=1\). By (6) and quadratic reciprocity,

\[
p\bmod7\in\{1,2,4\}
\quad\Longrightarrow\quad g(D)=2.
\tag{13}
\]

Here \(\chi(-7)=(p/7)\), and \(p\ne7\). Thus any surviving member in this congruence class must have residue \(3,5\), or \(6\) modulo seven. This tests one coefficient only; it does not establish the absence of other short returns.

## Mixed pair and triangle

For \(a,b\in E\), a two-step return using \(a\) and then \(b\) is a root of

\[
P_{a,b}(X)
=f_b(f_a(X))-X
=a^2bX^4+2abX^2-X+b+1.
\tag{14}
\]

Every rational root lies in \(H\) by the preceding argument. The intermediate vertex differs from the initial one because individual maps have no fixed points. Thus (14) gives an actual digon, and

\[
D\text{ has no digon}
\quad\Longleftrightarrow\quad
A\subseteq E_2\quad\text{and}\quad
\gcd(P_{a,b}(X),X^p-X)=1
\quad(a<b\text{ in }A).
\tag{15}
\]

The order \(a<b\) merely selects one representative. Existence of a root for \(P_{a,b}\) is equivalent to existence for \(P_{b,a}\): move the starting vertex once around the same digon. Equivalently, its coefficients have the exact vertex parametrization

\[
a=\frac{y-1}{x^2},\qquad
b=\frac{x-1}{y^2},\qquad
x,y\in H,\quad x\ne y.
\tag{16}
\]

All three-step returns can also be checked with one representative per cyclic word class. For each unordered pair \(a<b\), the two mixed two-label tests are

\[
\gcd\bigl(f_b\circ f_a\circ f_a(X)-X,X^p-X\bigr)=1,
\]

\[
\gcd\bigl(f_b\circ f_b\circ f_a(X)-X,X^p-X\bigr)=1.
\tag{17}
\]

For each unordered triple \(a<b<c\), the two three-label tests are

\[
\gcd\bigl(f_c\circ f_b\circ f_a(X)-X,X^p-X\bigr)=1,
\]

\[
\gcd\bigl(f_b\circ f_c\circ f_a(X)-X,X^p-X\bigr)=1.
\tag{18}
\]

Together, (9), (17), and (18) are necessary and sufficient for absence of directed triangles. Cyclic rotation preserves existence of a fixed point even for noninvertible maps: applying the first map moves a fixed point to one for the rotated composition, and the remaining maps return it. Every three-step closed walk in a loopless graph has three distinct vertices, since a repeated vertex would force a loop at one of the three steps. These tests therefore concern actual triangles, without needing a prior digon-free assumption.

Combining (15) with (9), (17), and (18) is a complete coefficient condition for \(g(D)>3\). For a three-element \(A\), it consists of three quadratic-discriminant tests and three distinct-pair quartic tests for digons, then three monochromatic degree-six tests, six two-label degree-eight tests, and two three-label degree-eight tests for triangles. No polynomial in this list was computationally constructed or evaluated. Avoiding the monochromatic tests alone, or invoking the Sidon incidence property, omits necessary mixed-word conditions.

## Full-pool obstruction

The common-image note established

\[
|E|=\frac{p-2+s}{4},
\qquad
K:=|H\cap(-H)|=\frac{p-s-2+2\chi(2)}4.
\tag{19}
\]

For any \(A\subseteq E\), opposite vertices \(x,-x\in H\) have identical outgoing rows. Looplessness consequently forbids either arc between them. There are \(K/2\) such unordered missing pairs.

Let \(d\) count unordered vertex pairs carrying both arcs, and let \(q\) count unordered pairs carrying neither arc. Counting arcs gives the exact identity

\[
d-q=mr-\binom m2,
\qquad q\ge\frac K2.
\tag{20}
\]

Now take the full coefficient pool \(A=E\).

* If \(s=1\), then \(r=m/2\), so \(d\ge(m+K)/2>0\).
* If \(s=-1\), then \(r=(m-1)/2\), so \(d=q\ge K/2\). For \(p\ge7\), \(K=(p-1+2\chi(2))/4\ge(p-3)/4>0\).

The first case includes \(p=5\); the second covers every remaining prime \(p\ge5\). Therefore

\[
\boxed{g(D(H,E))=2\qquad\text{for every prime }p\ge5.}
\tag{21}
\]

At \(p=3\), the pool is empty and there is no positive-outdegree graph of this specification. More generally, a digon-free subset must obey the elementary bound obtained from (20),

\[
r\le\frac{m-1}{2}-\frac{K}{2m}.
\tag{22}
\]

This is a full-pool obstruction and a necessary degree bound. It does not exclude every sparse admissible subset or every first-eligible Sidon triple.

## Arbitrary girth for the exact committed rule

For every integer \(L\ge1\), infinitely many primes \(p\ge47\) have all of the following properties:

\[
p\equiv23\pmod{24},\qquad
A_{\mathrm{first}}(p)=\{1,2,3\},\qquad
g\bigl(D(H,A_{\mathrm{first}}(p))\bigr)>L.
\tag{23}
\]

Here \(A_{\mathrm{first}}(p)\) is exactly the first-eligible coefficient rule in the committed common-image note. Thus no fixed universal girth bound, including a necessary digon or triangle, holds for that precise rule.

To prove this, fix the integer coefficient set \(A_0=\{1,2,3\}\). For every real \(x\) and every \(a\in A_0\),

\[
f_a(x)-x
=a\left(x-\frac1{2a}\right)^2+1-\frac1{4a}>0.
\tag{24}
\]

Hence no mixed return polynomial \(F_w(X)-X\), with \(1\le|w|\le L\), has a real root. This is the same real-monotone-return observation used in the earlier quadratic interval note, applied to the present maps.

There is a small integrality adjustment because these polynomials are not monic. Every \(F_w\) is even, so \(F_w(X)-X\) has coefficient \(-1\) at \(X\) and is primitive in \(\mathbb Z[X]\). Define their finite product \(P\), and let \(R\) be the product of its distinct primitive irreducible factors with positive leading coefficients. Gauss's lemma gives

\[
R\mid P\mid R^M\qquad\text{in }\mathbb Z[X]
\tag{25}
\]

for some positive integer \(M\). Put \(c=\operatorname{lc}(R)>0\) and \(d=\deg R\). The scaled polynomial

\[
S(Y)=c^{d-1}R(Y/c)
\tag{26}
\]

is monic with integer coefficients. It is squarefree, has no real root, and has the same splitting field as \(R\). For primes not dividing \(c\), its roots correspond to those of \(R\) by \(Y=cX\). Equations (25) ensure that \(P\) and \(R\) have the same root set after reduction. These are finite mathematical definitions; no polynomial product, factorization, or scaling was executed.

Let \(\mathcal K\subseteq\mathbb C\) be the compositum of the splitting field of \(S\) with

\[
\mathbb Q(i,\zeta_3,\sqrt2,\sqrt3),
\tag{27}
\]

where the square roots are positive real numbers. Complex conjugation \(\kappa\) is an element of the finite Galois group of \(\mathcal K/\mathbb Q\). It fixes no root of \(S\), inverts \(i\) and \(\zeta_3\), and fixes \(\sqrt2\) and \(\sqrt3\). These restrictions coexist because they describe one actual automorphism of the compositum; there is no separate compatibility assumption.

Chebotarev gives infinitely many unramified primes whose Frobenius class is the conjugacy class of \(\kappa\). Exclude primes at most \(47\) and those dividing \(c\operatorname{disc}(S)\). Frobenius then has no fixed root of \(S\), so the Frobenius factorization correspondence gives no linear factor modulo \(p\). By (25) and (26), every mixed return polynomial through length \(L\) is rootless over \(\mathbb F_p\).

The restrictions to the abelian quadratic and cyclotomic subfields are constant on a conjugacy class. They give

\[
p\equiv3\pmod4,\qquad p\equiv2\pmod3,
\qquad \chi(2)=\chi(3)=1.
\tag{28}
\]

In particular \(p\equiv11\pmod{12}\), and the supplementary quadratic-character law refines this to \(p\equiv23\pmod{24}\). Here \(\varepsilon=1\), so all of \(1,2,3\) have the required coefficient character. Rootlessness of the length-one polynomials means that each \(1-4a\), for \(a=1,2,3\), is nonsquare. Thus \(A_0\subseteq E\), and (3) proves \(g>L\) on the actual common-image graph.

It remains to identify the deterministic coefficient rule, rather than replace it. Since \(1,2,3\in E\), its first choice is \(a_1=1\), and its second is \(a_2=2\). The forbidden linear values for the third choice are

\[
\{1/2,2,1,4\},
\]

and its forbidden square values are \(\{1,2,4\}\). The value \(3\) avoids the first set, and \(3^2=9\) avoids the second set whenever \(p>9\); all relevant nonzero cleared differences have absolute value at most eight. The rule therefore chooses \(a_3=3\). This proves the equality in (23). It also verifies the six ordered ratios are distinct, as required by the previously proved Sidon construction.

The common-image note now supplies noninterval rows and the strict cover bound for this very graph. Since \(s=-1\) and \(\chi(2)=1\) on these primes,

\[
\boxed{\frac{3p-5}{24}\le\tau(D)<\frac{p-1}{6},
\qquad g(D)>L.}
\tag{29}
\]

These simultaneous inequalities do not imply \(\tau(D)\le g(D)-1\). For a mother-counterexample, the lower bound in (29) already requires

\[
g(D)\ge1+\frac{3p-5}{24}.
\tag{30}
\]

The existence proof supplies no upper bound on a suitable prime that establishes (30), no exact \(g(D)\) at any numerical prime, and no numerical cover value. Absolute girth and strict gain over uniform weights therefore do not decide the counterexample gate by themselves. The next argument excludes that gate for this subfamily through a separate structural bound.

## Twin quotient exclusion

The same-outgoing-row lifting argument already appears in [vertex splitting](vertex_split.md) and [circulant split classification](circulant_split_classification.md). Its application here combines the arithmetic collision restriction with the original graph's cover lower bound.

Let a finite loopless digraph be partitioned into blocks such that all vertices within a block have identical original outgoing neighborhoods. Define a quotient arc between blocks whenever an original arc joins them. This quotient is loopless: an arc within one block would, by equality of its outgoing rows, force a loop at its head.

The quotient preserves actual directed girth. An original cycle projects to a quotient closed walk, proving that the quotient girth is no larger. Conversely, take a simple quotient cycle. For each of its arcs, choose one original target in the next block. That target can be used as the next source because every vertex in its block has the same entire outgoing row. These choices produce an original cycle of the same length, with distinct vertices because its blocks are distinct. Thus

\[
g(D)=g(D/{\sim}).
\tag{31}
\]

Apply this to \(D=D(H,\{1,2,3\})\), assuming

\[
p\ge47,\qquad p\equiv23\pmod{24},\qquad
\{1,2,3\}\subseteq E.
\tag{32}
\]

The blocks are the nonempty fibers of \(x\mapsto x^2\) on \(H\), of size one or two. Their outgoing rows are identical by (2). The quotient has vertex set \(T=H^2\) and arcs

\[
t\longrightarrow(at+1)^2\qquad(a=1,2,3).
\tag{33}
\]

It is loopless, has the same actual girth as \(D\), and has order

\[
N=|T|=\frac{3p-5}{8}\ge17.
\tag{34}
\]

It remains to verify that its three labels give three distinct outgoing heads. For \(a\ne b\) and \(t\ne0\), a collision is equivalent to

\[
(a-b)t\bigl((a+b)t+2\bigr)=0.
\]

The only possible collision inputs are consequently

\[
-\frac23,\qquad -\frac12,\qquad -\frac25.
\tag{35}
\]

Here \(\chi(-1)=-1\) and \(\chi(2)=\chi(3)=1\), so the first two are nonsquares and cannot lie in \(T\). If \(g(D)\ge3\), the coefficient \(3\) has no monochromatic digon. Equation (6) forces \(\chi(-15)=-1\), and therefore \(\chi(5)=1\). The third value in (35) is then also a nonsquare. Thus, whenever \(g(D)\ge3\), the quotient is exactly three-outregular.

Shen's published theorem bounds the girth of a digraph of order \(N\) and minimum outdegree at least \(r\) by

\[
\max\{\lceil N/r\rceil,2r-2\}.
\tag{36}
\]

This external theorem is already used and credited in the [local turn-dynamics note](direction_independent_source.md). In the present quotient, \(r=3\) and \(N\ge17\), so (31) and (36) give

\[
g(D)\le\left\lceil\frac N3\right\rceil.
\tag{37}
\]

The complete original \(H\)-graph has the already proved cover lower bound \(\tau(D)\ge |T|/3=N/3\). Thus (37) implies \(g(D)\le\lceil\tau(D)\rceil\). If instead \(g(D)=2\), the same conclusion follows directly from \(\tau(D)\ge17/3\). In both cases,

\[
\boxed{\tau(D)>g(D)-1\qquad\text{under (32).}}
\tag{38}
\]

There is a uniform numerical margin in this exclusion. Writing \(p=24k+23\) gives \(N=9k+8\) and \(\lceil N/3\rceil=3k+3=(p+1)/8\). Consequently, including the case \(g(D)=2\),

\[
\boxed{
g(D)\le\frac{p+1}{8},\qquad
\tau(D)-g(D)+1\ge\frac23.
}
\tag{39}
\]

In particular, an integer target \(g(D)>L\) requires \(p\ge8L+7\). This is a necessary lower bound on the prime, not an upper bound supplied by the existence proof.

This rules out the full weighted counterexample gate for every member of the arbitrary-girth subfamily (23), despite its noninterval rows and strict uniform-cover gain. Complete positive rational expansion of all original vertices cannot bypass that full-cover exclusion. The arbitrary-girth existence theorem remains valid, because the bound in (37) grows with the prime.

The proof concerns the full \(H\)-graph with these three coefficients and congruences. It does not assert the same degree or cover comparison for arbitrary induced state restrictions, other coefficient sets, or other first-eligible triples. Later deletion of arcs from a clone expansion is also outside this conclusion, because it can raise girth. Those cases need their own quotient degree and full-cover analysis.

## Source and review

The current exploration entry, the committed common-image note, and the full earlier quadratic interval note were read before development. A targeted comparison with the affine quarantine and projective-action notes distinguished their composition criteria from the present noninvertible quadratic returns. The shared-image definition, incidence theorem, and cover bounds are credited to the existing common-image note. The real-return and complex-conjugation strategy is credited to the existing quadratic interval note. The exact-rule specialization in (23) adapts that strategy; it is not a new arithmetic-dynamics mechanism.

The external inputs for (23) are Frobenius factorization, Frobenius restriction to quadratic/cyclotomic subfields, and Chebotarev. The statements in [J. S. Milne, *Algebraic Number Theory*, version 3.08, 2020-07-19](https://www.jmilne.org/math/CourseNotes/ANTc.pdf), §8, Corollary 8.22, Theorem 8.23, Theorem 8.31, and Examples 8.18–19 and 8.34 were consulted online on 2026-09-13. The monic reduction (26) makes the stated factorization theorem applicable. Milne refers to his class-field-theory notes for the proof of Chebotarev; that proof was not reconstructed here.

For (36), the parent verified the indexed primary publisher abstract of [Jian Shen, *On the girth of digraphs*, Discrete Mathematics 211 (2000), 167–181, DOI 10.1016/S0012-365X(99)00323-4](https://www.sciencedirect.com/science/article/pii/S0012365X99003234) on 2026-09-13. Its full proof was not consulted. This note inherits that published theorem with the same source limitation as the local turn-dynamics note. The twin quotient and collision argument were proposed by the parent together with `/root/reset_reduction_review` and independently checked for this exact triple.

The independent reviewer `/root/fresh_source_third/quadratic_short_return` confirmed the full-pool digon count, one-map factors, orbit-trace identities, exact first-eligible specialization, cyclotomic and real-quadratic compatibility, primitive-polynomial monic reduction, and final twin quotient exclusion. Its own independent reviewer checked the one-map period-three algebra and the quotient argument. The parent independently checked the first-eligible coefficient exclusions and the primary source statements. The primary reviewer then read the complete revised note, including the uniform two-thirds gap, complete-expansion scope, source credit and notation repairs, and accepted it without further correction. Only this review-status sentence was changed after that final reading.
