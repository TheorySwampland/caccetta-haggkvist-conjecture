# A sufficient strict-gain test for block reflection

The [reflection transport test](direction_switch.md) gives a necessary way to destroy an old optimal dual. For an invertible parent with suitable strict positivity, the same algebra gives a sufficient certificate of a strict cover decrease. This is an analytic construction criterion, not a claim that the fixed converse calibration satisfies it or that a qualifying non-converse parent has been found.

Let \(A\) be an invertible nonnegative zero-one adjacency, and let \(S\) be the symmetric involution from the block-reflection construction, so that \(S\mathbf1=\mathbf1\) and \(A'=SAS\) is another zero-one adjacency with the same girth. Assume

\[
x=A^{-1}\mathbf1>0,\qquad
y=A^{-\mathsf T}\mathbf1\ge0.
\]

These are tight primal and dual certificates of the same objective, hence certify \(\tau(A)=\mathbf1^{\mathsf T}x=\mathbf1^{\mathsf T}y\). Suppose further that

\[
z=Sx>0,\qquad (Sy)_i<0
\]

for some coordinate \(i\). Define \(d=(A')^{-1}e_i\). Then

\[
A'z=\mathbf1,\qquad A'd=e_i,\qquad
\mathbf1^{\mathsf T}d=(Sy)_i<0.
\]

In particular \(d\) has a negative coordinate. The rational quantity

\[
\varepsilon=\frac12\min_{j:d_j<0}\frac{z_j}{-d_j}>0
\]

gives a strictly positive feasible cover \(z+\varepsilon d\) of \(A'\), because

\[
A'(z+\varepsilon d)=\mathbf1+\varepsilon e_i\ge\mathbf1.
\]

Its objective is

\[
\tau(A)+\varepsilon(Sy)_i<\tau(A).
\]

Thus the switch has a certified strict full-row covering gain while preserving actual girth. The displayed feasible vector gives the quantitative improvement without an LP call. It need not be optimal. If its rational mass reaches the actual-girth counterexample threshold, the usual independent expansion and graph acceptance remain necessary.

Strict positivity of \(Sx\) is material: a negative component of the transported dual alone does not guarantee a feasible improving direction when some primal coordinate is already zero. Invertibility and the tight-parent hypotheses are also explicit. The sixteen-vertex converse calibration has duplicate rows and zero optimal coordinates, so it is not an example for this criterion. No new graph or parameter search was run for the lemma.

There is also an immediate dimension check before looking for such a parent. If the independent reflected block \(X\) is larger than its complement \(Y\), then the block \(C\) has a nonzero kernel vector \(v\), and \(A(v,0)=(0,Cv)=0\). Thus invertibility requires \(|X|\le|Y|\). The calibration's split \(12+4\) already fails this necessary condition.
