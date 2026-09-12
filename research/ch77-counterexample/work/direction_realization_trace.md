# A restricted certificate from the unfinished realization run

The single 81-branch Boolean search returned UNKNOWN after 30.028585 seconds. A separate complete DRAT check of a strengthened input now excludes 43 of those branches. This is a new restricted certificate; the original search status remains UNKNOWN.

The [combined accounting](direction_realization_combined.json) joins these 43 exclusions with the 33 from the [five-transversal inequality](direction_realization_structure.md). Their overlap is 15, so 61 of the preceding 81 spectra are excluded and 20 remain. Fourteen remaining values are below three, three equal three, and three lie strictly between three and \(10/3\). This does not exclude other optimal-weight branches or establish an improved graph.

## The original diagnostic

The reviewed [Boolean formula](direction_realization.md) has 90 free arc variables and 81 spectrum selectors, numbered 91 through 171. It imposes exact internal weighted row sums and no digons or directed triangles. A realization of any branch extends to a model with only that selector true, by setting all outside arcs false.

The [terminal record](direction_realization_target.json) retains the exact input metadata and binary digests. The only solver output is `c UNKNOWN`, with return code zero and no external timeout. There is no candidate graph. Its partial binary trace contains 1,591,299 complete records: 730,042 additions and 861,257 deletions. There are 43 unit records, all additions of negative selector literals, and no empty-clause record. The input formula itself has no unit clause.

The CNF and partial trace are retained losslessly as [compressed input](direction_realization_target.cnf.gz) and [compressed trace](direction_realization_target.drat.gz). The [archive manifest](direction_realization_archive.json) preserves their original lengths and SHA-256 digests as well as the compressed-file digests. Both complete decompression round trips were checked before the raw copies were moved to Trash. The original terminal report was not rewritten.

## Why the unit list is insufficient

The [primary DRAT specification](https://github.com/marijnheule/drat-trim/blob/2e3b2dc0ecf938addbd779d42877b6ed69d9a985/README.md) permits RAT additions that preserve satisfiability without preserving every satisfying assignment. A negative selector unit in a syntactically valid trace is therefore not automatically an entailed branch exclusion.

For a concrete control, start with \(F=(s\lor t)\). Adding \(t\) is RAT because no clause contains \(\neg t\). Adding \(\neg s\) is then RAT: its only required resolvent is the already-present unit \(t\). Nevertheless, the original formula has a model with \(s\) true. Merely checking the trace prefix would not prove \(F\models\neg s\).

Adding an assumption can also invalidate earlier RAT steps. In this example, strengthening the original input by \(s\) makes the second addition invalid. Thus the entire altered proof must be checked against the altered input; no monotonicity of RAT validity is assumed.

## Exact strengthened formula

Let \(S\) be the 43 selectors whose negations occur as added unit clauses. Construct

\[
F_S=F\land\bigvee_{s\in S}s.
\]

The [certificate constructor](direction_realization_trace.py) copies the complete original CNF body, increases its header clause count from 274,260 to 274,261, and appends exactly that positive selector disjunction. It copies the complete original binary trace and appends the two bytes `61 00`, encoding addition of the empty clause. The [certificate record](direction_realization_trace.json) stores the selector list, exact reconstruction recipes and both resulting byte hashes.

This construction does not itself prove anything. It supplies a candidate refutation of \(F_S\), which must pass a full independent checker. If it passes, \(F_S\) is unsatisfiable. Therefore no realization of any selected spectrum can exist: such a graph would extend to a model of \(F\) with its one selected selector true, and would also satisfy the added disjunction. Multiple true selectors in the original representation do not weaken this converse.

## Checked outcome and coverage

The one bounded certificate attempt passed DRAT-trim in 15.023260 wall seconds, within its separate 120-second limit. The [complete checker log](direction_realization_trace.log) reports verification of the strengthened formula and all 42,543,348 proof bytes. Its retained core uses 61,735 input clauses and 246,875 lemmas. No SAT solver was invoked for this step.

The 43 excluded spectra are recorded by immutable original indices in the certificate. Twenty-eight are new relative to the five-transversal theorem. Nine of the twelve preceding benchmark-only spectra are excluded; the three remaining benchmark-only indices are 204, 246 and 261.

The twenty remaining indices are

    91, 103, 115, 161, 168, 188, 194, 204, 212, 218,
    246, 251, 261, 262, 296, 297, 318, 322, 323, 327

Their raw labeled row-choice products sum to 308,428,105,724,533,241,472. This count supplies neither realizability nor a solver-work lower bound. The [combined checker](direction_realization_combined.py) preserves the preceding stages and verifies the overlap, new exclusions and exact remaining threshold groups.

The uniform optimal-core branch is separately excluded by the elementary [neighborhood proof](direction_uniform.md). Consequently, a strict improvement at order at most ten must still have either one of the twenty unresolved two-value core spectra or at least three distinct optimal values. No claim of completeness for those remaining possibilities is made.

The fixed search and this certificate extraction are complete. Their results do not select another run on the twenty survivors, a third weight value, a larger order, or an alternative encoding. The overall construction objective and the renewed direction assessment remain separate from this bounded catalogue result.

## Reproduction

The original target runner is intentionally guarded against a second invocation. To recheck the existing restricted certificate, import `prepare()` from [direction_realization_trace.py](direction_realization_trace.py), which accepts the compressed originals, and write its two returned byte strings to temporary files. Run DRAT-trim on those exact files with a bounded checker time and compare their hashes with the saved certificate record. This reconstructs and checks evidence already produced; it does not start another graph search.
