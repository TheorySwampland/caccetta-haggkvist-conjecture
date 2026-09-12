# A feasible finite relaxation of the port trace gate

An explicit rational Gram assignment passes a finite semidefinite relaxation of the 144-state port trace gate. It satisfies all eleven required zero traces, the exact Frobenius norm, power-norm bounds derived from every stated singular value, the Gram inner-product consequences of the common Perron projector, and contraction on both power spans. This is a limitation of the specified relaxation. It is not a transition matrix, a feasible singular-spectrum realization, or a port wiring, and it does not exclude the port family.

The input is the frozen [projective-block proposal](direction_alternative.md) and its [complete data](direction_alternative.json). The proposed normalized matrix is \(T=PS\), where \(P\) is a row permutation and \(T\) is doubly stochastic. Its singular values are \(1\) with multiplicity eight, \(1/\sqrt{27}\) with multiplicity 36, and \(1/8\) with multiplicity 100. Therefore

\[
\|T\|_{\mathrm{op}}=1,\qquad
\|T\|_F^2=\frac{523}{48}.
\]

The graph target requires \(\operatorname{tr}(T^k)=0\) for \(1\le k\le11\). The full fixed-spectrum moment problem remains unresolved by this calculation.

## Necessary Gram constraint

Use the real Hilbert–Schmidt inner product \(\langle A,B\rangle=\operatorname{tr}(A^{\mathsf T}B)\), and put

\[
U=\frac{J_{144}}{144},\qquad
F_i=T^i,\qquad B_i=(T^{\mathsf T})^i,\qquad 1\le i\le11.
\]

Doubly stochasticity gives \(TU=UT=T^{\mathsf T}U=UT^{\mathsf T}=U\). Thus \(U\) has squared norm one and inner product one with \(I\) and with every \(F_i,B_i\). The trace requirements give \(\langle I,F_i\rangle=\langle I,B_i\rangle=0\).

Write \(\tau_k=\operatorname{tr}(T^k)\). The adjoint pairings satisfy

\[
\langle F_i,B_j\rangle=\tau_{i+j},
\qquad
\langle F_i,F_j\rangle=\langle B_i,B_j\rangle.
\]

In particular, the first pairing must be zero when \(i+j\le11\). For the remaining pairings through order 22, nonnegative entries of \(T\) require \(\tau_k\ge0\), but their values are not prescribed by the girth target. All ordinary Gram entries are also nonnegative for an actual nonnegative \(T\).

Let \(G\) denote the Gram matrix of \(I,F_1,\ldots,F_{11}\). Left multiplication by \(T\) is a contraction in the Hilbert–Schmidt norm. Consequently the matrix

\[
H=\left(G_{ij}-G_{i+1,j+1}\right)_{0\le i,j\le10}
\]

is positive semidefinite. The analogous backward-chain matrix must be positive semidefinite as well. This is a condition on arbitrary linear combinations of powers, stronger than merely requiring decreasing power norms.

Finally, repeated Schatten–Hölder gives

\[
\|T^i\|_F^2
\le \left(\|T\|_{\mathcal S_{2i}}^{\,i}\right)^2
=\sum_a\sigma_a(T)^{2i}
=8+\frac{36}{27^i}+\frac{100}{64^i}.
\]

The common \(U\) component also requires \(\|T^i\|_F^2\ge1\). These spectral bounds and the exact \(i=1\) value are included in the relaxation.

## Explicit feasible assignment

Choose the as-yet-unspecified trace values to be

\[
\tau_k=
\begin{cases}
0,&1\le k\le11,\\
1,&12\le k\le22.
\end{cases}
\]

Define

\[
d_1=\frac{475}{48},\qquad
d_i=7-\frac{i-2}{10}\quad(2\le i\le11).
\]

The residual Gram matrix \(M\), indexed by \(I-U,F_1-U,\ldots,F_{11}-U,B_1-U,\ldots,B_{11}-U\), is specified by

\[
\begin{aligned}
M_{00}&=143,\\
M_{0,F_i}=M_{0,B_i}&=-1,\\
M_{F_i,F_j}=M_{B_i,B_j}&=d_i\,\delta_{ij},\\
M_{F_i,B_j}&=
\begin{cases}
-1,&i+j\le11,\\
0,&i+j\ge12.
\end{cases}
\end{aligned}
\]

Symmetry specifies the remaining entries. Exact rational \(LDL^{\mathsf T}\) factorization has 23 strictly positive pivots. The checker independently reconstructs every entry from its computed factors. Thus \(M\) is positive definite. Adding an orthogonal unit vector \(U\) gives the full positive-definite Gram matrix on \(U,I,F_i,B_i\). Its ordinary entries are all nonnegative, with exactly the required trace and adjoint pairings.

The resulting power squared norms are \(1+d_i\). At \(i=1\) this is exactly \(523/48\). For \(i\ge2\), these norms are at most eight, hence below the displayed spectral upper bounds, and they are greater than one.

Both power chains have the same Gram matrix \(G\), whose entries are

\[
G_{00}=144,\qquad G_{0i}=0,\qquad
G_{ij}=1+d_i\delta_{ij}\quad(i,j\ge1).
\]

Its contraction difference \(H\) has upper-left entry \(6389/48\), first-row off-diagonal entries \(-1\), and a diagonal lower-right block with entries \(139/48,1/10,\ldots,1/10\), where \(1/10\) occurs nine times. Its Schur complement is

\[
\frac{6389}{48}-\frac{48}{139}-90>0.
\]

This proves \(H\) positive definite directly; the checker also verifies its exact \(LDL^{\mathsf T}\) reconstruction. The adjoint consistency identities between the two known chains hold because their cross-pairings depend only on \(i+j\).

## Scope and stopping gate

This assignment is a feasible point of exactly the finite Gram relaxation described above. The symbols \(I,U,F_i,B_i\) here denote Gram vectors. Their names do not certify that they are matrices with those products.

In particular, the calculation does not impose:

* A common finite-dimensional multiplication operator realizing both chains as powers of a single matrix and its transpose.
* The complete mixed-product identities involving words such as \(T^{\mathsf T}T\), beyond the stated pairings and contraction conditions.
* An entrywise nonnegative matrix realization with \(I\) represented by the actual identity and \(U\) by the actual constant projector.
* Exact singular-spectrum realization, the determinant, or the stronger port-specific equation \(T^{\mathsf T}T=S^{\mathsf T}S\).
* The discrete requirement that \(T\) be a row permutation of the fixed local transition matrix \(S\).

The separate forward and backward contraction inequalities do not assert the existence of one contraction realizing both prescribed chains. Likewise, choosing \(\tau_{12}=1\) does not assert \(T^{12}=U\): no such vector identity or norm value is imposed.

Thus the singular spectrum is used through exact, explicitly listed norm consequences; the full spectrum itself is not realized. The eleven moments plus these consequences cannot exclude the family through this relaxation. A stronger calculation must retain additional product or port geometry. The exact type-cycle reachability analysis being developed separately is a more direct next gate than enlarging this computation into an unstructured numerical scan. No target wiring search is justified by this feasible Gram point.

## Reproduction

[port_moment.py](port_moment.py) constructs the witness deterministically with rational arithmetic, checks both positive-definite factorizations and their reconstructions, and verifies every declared moment and norm constraint. [port_moment.json](port_moment.json) retains the complete rational matrices, positive pivots, bounds, and source/input hashes. The diagnostic took 0.022818 seconds. It made no solver call, numerical optimization, or wiring trial.

Run from the research unit:

~~~sh
UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/port_moment.py
~~~

This batch ends with a verified feasible relaxation and an explicit realization gap, not a new graph or an exclusion.
