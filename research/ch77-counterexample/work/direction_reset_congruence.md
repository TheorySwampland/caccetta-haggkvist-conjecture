# Reset age deterministic quotient

The full reset age construction in [direction_reset_age.md](direction_reset_age.md) has an exact rigidity property: every deterministic quotient that retains the tag is obtained by forgetting a fixed set of age coordinates. Forgetting one coordinate gives a nontrivial loopless quotient, but its directed girth is eleven. Every nontrivial quotient in this class contains a directed eleven-cycle, so none preserves girth twelve.

This is an analytic classification of a specified quotient class. It does not exclude arbitrary induced supports, nondeterministic quotient relations, quotients that identify different tags, or a changed transition rule. No graph instance, solver, or parameter search is used.

## Definition

The original state space and seven maps are

\[
V=\{(t,x):t\in\mathbb Z_{12},\ x\in\mathbb Z_{13}^{12},\ x_t=0\},
\qquad
T_i(t,x)=(u,y),\quad u=t+i\pmod {12},
\]

\[
y_u=0,\qquad y_k=x_k+1\pmod {13}\quad(k\ne u),
\qquad 0\le i\le6.
\]

A tag-retaining congruence is an equivalence relation \(\sim\) on all of \(V\) satisfying

\[
(t,x)\sim(u,y)\Longrightarrow t=u,
\qquad
a\sim b\Longrightarrow T_i(a)\sim T_i(b)\quad(0\le i\le6).
\]

The induced quotient maps are therefore well-defined on equivalence classes. For \(J\subseteq\mathbb Z_{12}\), let \(E_J\) denote equality of the tag and of every age coordinate outside \(J\). Thus \(E_J\) forgets exactly the coordinates in \(J\).

## Classification

**Theorem.** Every tag-retaining congruence is \(E_J\) for a unique subset \(J\subseteq\mathbb Z_{12}\).

Each \(E_J\) is a congruence: coordinates outside \(J\) undergo the same increment or reset in two equivalent inputs. The reverse implication follows from two control observations.

Fix a coordinate \(j\). The eleven tags other than \(j\) have a directed cyclic order using \(T_1\) at every move except the jump from \(j-1\) to \(j+1\), which uses \(T_2\). Call this tag cycle \(C_j\). Its transition word never resets coordinate \(j\).

**Isolation.** Suppose equivalent states \((t,x)\sim(t,y)\) differ at coordinate \(j\), with \(\delta=y_j-x_j\ne0\). Necessarily \(t\ne j\), since the current coordinate is zero in both states. Traverse \(C_j\) once starting at \(t\). Every other coordinate is reset, so the two resulting states are equivalent and differ only at coordinate \(j\), by the same \(\delta\).

**Control with one untouched coordinate.** Suppose an equivalent pair differs only at \(j\), by \(\delta\), and has current tag different from \(j\). Fix any target \((u,z)\) with \(u\ne j\). First move along \(C_j\) to the successor of \(u\) on that cycle, and enumerate the subsequent tags as

\[
v_0,v_1,\ldots,v_{10}=u.
\]

Let \(a_j\) be the first state's age at \(j\) after this preliminary route. For \(0\le h<10\), choose \(\ell_h\in\{1,\ldots,13\}\) such that

\[
\ell_h\equiv z_{v_h}-z_{v_{h+1}}\pmod {13}.
\]

Wait \(q\) steps at \(v_0\), using \(T_0^q\). Then, for each \(h\), move from \(v_h\) to \(v_{h+1}\) on \(C_j\) and wait \(\ell_h-1\) further steps at the new tag. The final age at \(v_h\) is

\[
\sum_{r=h}^{9}\ell_r\equiv z_{v_h}-z_u=z_{v_h}\pmod {13}.
\]

These ages do not depend on \(q\): the initial wait resets \(v_0\) on each step, and every other coordinate outside \(j\) is subsequently reset. The final age at \(j\) is

\[
a_j+q+\sum_{h=0}^{9}\ell_h\pmod {13}.
\]

Choose \(q\in\{0,\ldots,12\}\) to make this age equal \(z_j\). The two states then map respectively to \((u,z)\) and \((u,z+\delta e_j)\). Congruence invariance gives

\[
(u,z)\sim(u,z+\delta e_j)
\]

for every target with \(u\ne j\). Since thirteen is prime and \(\delta\ne0\), repeated use of this equivalence identifies all thirteen possible ages at \(j\). At tag \(j\), that age is already fixed to zero. Consequently \(E_{\{j\}}\subseteq\sim\).

Now let \(J\) consist of all coordinates at which some equivalent pair differs. The observations prove \(E_{\{j\}}\subseteq\sim\) for every \(j\in J\). Changing those coordinates one at a time proves \(E_J\subseteq\sim\). The definition of \(J\) gives the reverse inclusion. Uniqueness follows because a noncurrent age can vary freely. This proves the theorem.

The prime modulus is used at the step from one nonzero difference \(\delta\) to all thirteen possible ages. No classification for a composite modulus is asserted here.

## Cycle loss

Fix a forgotten coordinate \(j\). Write the tags on \(C_j\) as \(c_0,c_1,\ldots,c_{10}\), in forward order. At current tag \(c_0\), assign

\[
x_{c_0}=0,\qquad x_{c_h}=11-h\quad(1\le h\le10),
\]

and choose \(x_j\) arbitrarily. Traversing \(C_j\) once restores every coordinate other than \(j\); the untouched coordinate \(j\) increases by eleven. The endpoints are \(E_{\{j\}}\)-equivalent. The eleven intermediate tags are distinct, so the quotient contains a simple directed eleven-cycle. The cycle stays simple after any further tag-retaining quotient.

If only \(j\) is forgotten, a word of length \(k<11\) leaves at least one of the eleven retained coordinates unreset. That age increases by \(k\not\equiv0\pmod {13}\), preventing a return in the quotient. Therefore

\[
g(V/E_{\{j\}})=11.
\]

In particular, this quotient is loopless and disproves a stronger possible claim that every nontrivial congruence creates a loop. The actual rigidity statement is that every nontrivial congruence lowers the girth to at most eleven.

## Quotient parameter

Let \(S=\mathbb Z_{12}\setminus J\) be the set of retained coordinates and write \(s=|S|\). For \(s\ge1\), the quotient order is

\[
|V/E_J|=s\,13^{s-1}+(12-s)13^s.
\]

The first term counts current tags in \(S\), which fix one retained age to zero. The second counts tags outside \(S\). For \(s=0\), there are twelve quotient states. Every quotient has seven distinct outgoing destinations, since their tags remain distinct.

The quotient is loopless exactly when \(s\ge2\). Indeed, every \(T_0\) step then changes at least one retained noncurrent coordinate, and each other map changes the tag. For \(s=1\), the state at the sole retained tag has a \(T_0\) loop; for \(s=0\), every state does.

There is also an exact girth formula. For \(s\ge2\), let \(d_1,\ldots,d_s\) be the positive cyclic gaps between consecutive tags in \(S\), summing to twelve. Then

\[
g(V/E_J)=
\begin{cases}
s,&\max_h d_h\le6,\\
s+1,&\max_h d_h>6.
\end{cases}
\]

To prove it, observe that any return of length between one and twelve must reset every retained coordinate, because an unreset age changes by a nonzero residue modulo thirteen. Hence its projected tag walk must visit every tag in \(S\), and its length is at least \(s\). If every gap is at most six, following the cyclic order of \(S\) gives an \(s\)-step word. Assign retained ages from their last-reset times to obtain a quotient return, with distinct tags ensuring a simple cycle.

If a gap exceeds six, it is the unique such gap. Insert one forgotten tag into it to split the gap into two positive parts at most six. This gives an \((s+1)\)-cycle by the same last-reset assignment. An \(s\)-step return would have to visit each retained tag exactly once and no other tag. However, the complement of the large gap is an interval of width at most five containing \(S\). Every allowed edge between distinct tags of \(S\) moves strictly forward in that interval, because a backward displacement has residue at least seven. Those edges cannot form a cycle, so the girth is \(s+1\).

For \(s\ge7\), the largest possible gap is \(13-s\le6\), and the girth is therefore exactly \(s\). In particular, preserving girth at least eleven permits only the identity quotient or deletion of one coordinate; preserving girth twelve permits only the identity quotient.

## Scope

The classification concerns equivalence relations on the complete original state space that retain tags and make all seven labeled transition maps descend deterministically. It settles this particular compression correction. It does not assert that every coarsening has this property, and it does not transfer to a proper induced support where transition labels may be lost. Arbitrary support selection, cover reoptimization, nondeterministic quotients, and changed update mechanisms remain separate questions.

The result provides no CH counterexample. It replaces the earlier isolated failed coarse record with an exact explanation of why this entire deterministic tag-retaining quotient class cannot compress the girth-twelve construction while keeping its girth.

An independent contributor checked the isolation and transport words, the use of primality, the congruence classification, the explicit eleven-cycle, the order count, and the complete quotient girth formula. These checks were symbolic; no finite graph was materialized.


The separate [support theorem](direction_reset_support.md) studies arbitrary vertex and arc deletion instead of congruences. It closes ordinary subgraphs in a broader reset family and gives a separately limited weighted exclusion. Those results do not extend the congruence classification to tag-identifying quotients.
