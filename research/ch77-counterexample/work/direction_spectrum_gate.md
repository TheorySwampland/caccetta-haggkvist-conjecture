# Universal transversals of the two-weight row domains

The exact transversal screen excludes 121 of the 336 frozen spectra, leaving 215. Of those, 127 have a universal four-vertex transversal that must induce a directed four-cycle in every girth-four realization. This is a necessary structural reduction, not a new graph or an existence result. No target solver, graph enumeration, or target row-subset enumeration is used.

## Scope inherited from the catalogue

The [frozen catalogue](direction_core_search.md) concerns an unrestricted minimum-order graph meeting the strict threshold \(\tau<10/3\), girth at least four, and order at most ten, **whose unique optimal cover has exactly two values**. It does not cover all two-valued feasible covers or prove that restriction to a two-weight family commutes with support reduction. Uniform optima and optima with at least three values remain outside this branch.

A spectrum has \(a\) low-weight columns, \(b\) high-weight columns, primitive weights \(p<q\), and demand \(D\). Its available tight row types are

\[
\mathcal F=\{(u,v):pu+qv=D,\ 0\le u\le a,\ 0\le v\le b,\ 1\le u+v\le a+b-3\}.
\]

The existing strong-core proof justifies the row-size bound. Every subset of each available type remains an available row, with only the owner's own column forbidden. No incidence template, row ownership, adjacency or graph symmetry is fixed in this screen.

## Exact class-count formula

Let \(T\) contain \(s\) low and \(t\) high columns. A row of type \((u,v)\) disjoint from \(T\) exists exactly when

\[
u\le a-s,\qquad v\le b-t.
\]

Consequently the universal row family's transversal number is exactly

\[
h=\min\{s+t:\text{for every }(u,v)\in\mathcal F,
\ u>a-s\text{ or }v>b-t\}.
\]

This uses all row subsets, not a sampled or selected incidence system. Owner exclusions do not create a missing case: a disjoint row automatically omits every owner in \(T\), and every available row is eligible for some owner since its size is strictly below \(a+b\).

The checker evaluates the same formula through an omitted-column frontier. If \(U\) low columns are omitted, the largest number of high columns that can be omitted without containing an available row is

\[
V_{\max}(U)=\min\bigl(\{b\}\cup\{v-1:(u,v)\in\mathcal F,\ u\le U\}\bigr).
\]

A value \(-1\) means no permissible high count for that \(U\). Then

\[
h=a+b-\max_{0\le U\le a,\ V_{\max}(U)\ge0}
\bigl(U+V_{\max}(U)\bigr).
\]

Each result retains the full frontier, every minimizing class composition, and one explicit canonical transversal. A separate full class-count loop checks the frontier answer. Thus both minimality and a witness are available without expanding target row subsets.

## Cycle implication and the critical case

Every outgoing row of any realization meets a universal transversal \(T\). In particular, each vertex of \(T\) has an outneighbor in \(T\), so the induced graph on \(T\) contains a directed cycle of length at most \(|T|\). Therefore \(h\le3\) excludes every girth-at-least-four realization of the entire row domain. This implication does not require distinct rows, full rank, positive duality, or any completion outside \(T\).

When \(|T|=4\), a girth-four realization must have a directed four-cycle spanning \(T\). Every extra induced arc would create a loop, digon or directed triangle, so the induced graph is exactly that cycle. The row at each cycle owner must intersect \(T\) in the singleton containing its successor.

An explicit universal \(T\) is already necessary for all graphs in the given row domain; choosing a canonical such set does not select a favorable graph. With one vertex fixed as the first position, all \(3!=6\) directed cyclic orders must be retained. Reversal is not identified. Other minimum transversals can impose additional simultaneous restrictions, but no such follow-through is inserted into this recorded screen. The critical-cycle analysis is coordinated separately with the row-obstruction investigation.

The converse fails: \(h\ge4\) supplies no realization, and \(h\) need not be the transversal number of the particular rows eventually chosen by a graph. Selecting fewer rows can create smaller transversals and further obstructions.

## Exact result and remaining domain

The [checker](direction_spectrum_gate.py) reads the unchanged [336-spectrum data](direction_core_search.json), verifies its frozen source bindings, and writes [the result](direction_spectrum_gate.json).

| Universal transversal number | Spectra | Sum of raw labeled row-choice products |
| --- | ---: | ---: |
| 2 | 27 | 974,650,386,549,379,410 |
| 3 | 94 | 10,057,452,190,822,789,912 |
| 4 | 127 | 76,435,205,507,387,708,566 |
| 5 | 60 | 295,226,275,828,659,325,386 |
| 6 | 23 | 525,621,930,825,611,881,097 |
| 7 | 5 | 139,322,442,710,316,140,730 |

The 121 excluded spectra account for 11,032,102,577,372,169,322 of the former 1,047,637,957,449,347,225,101 raw row assignments. The 215 surviving spectra retain 1,036,605,854,871,975,055,779 assignments, so this screen removes about 1.05% of that raw domain. These products count independent row choices before simultaneous girth, rank and duality tests; they are not feasible-graph counts or lower bounds on a search algorithm's work.

All 22 spectra with \(3<\tau<10/3\) survive; their raw domains still total 8,336,102,275,048,768,452 assignments. The other 193 surviving spectra have \(\tau\le3\). Thus the cheap screen produces rigorous exclusions and critical-cycle structure, while leaving the benchmark-improvement branch unresolved. The remaining count is not a reason to start an automatic target solve; the next concrete decision should use the critical-transversal consequences or another reviewed domain reduction.

## Control and reproduction

The arithmetic calibration checks all 255 nonempty families of class-count types on two low and two high columns against their explicit four-column subset families, testing all sixteen transversal masks per family. This small calibration is the only place where the new checker expands row subsets. The directed four-cycle with singleton row types \((1,0),(0,1)\) is a positive critical control: its universal transversal number is four and its induced graph is exactly the required cycle. The family with type \((1,1)\) has transversal number two and checks the exclusion endpoint.

From the research-unit directory:

~~~sh
env UV_CACHE_DIR=/private/tmp/ch77-uv-cache PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache uv run python work/direction_spectrum_gate.py
~~~

The result binds this note, the checker, and the frozen catalogue source/data by SHA-256. Regenerated mathematical fields must agree; elapsed time may differ. No previous source, canonical report or target solver run is changed.
