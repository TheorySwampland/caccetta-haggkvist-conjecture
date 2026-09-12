# Packing-aware suppression selection

This is the single evidence-driven correction of [the frozen suppression diagnostic](direction_suppression.md), recorded before its execution. The original standard-library construction completed all 1,390 independent subsets in 0.212884 seconds. Every one of its seven selected graphs has inherited mass equal to actual girth and retains that many pairwise disjoint rows from the old dual packing. Those rows supply an exact dual certificate, so all seven optima equal their girths. No LP or support optimizer has run.

The original score rewarded surplus in rows that carry zero dual weight. The correction targets this measured failure on precisely the same parent and independent-set domain:

* For each independent set, reconstruct the same shortcut and compute its actual girth \(h\).
* Enumerate size-\(h\) subfamilies of the surviving old packing owners until a pairwise-disjoint outgoing-row family is found or all such subfamilies have been checked.
* A found family is a retained explicit dual witness proving full-graph cover at least \(h\). Reject that set for this particular full-graph improvement question. If no family exists, retain eligibility for ordinary covering evaluation.
* Among eligible sets, use the original per-girth inherited-mass, total-surplus, lexicographic score. Record every tested set and each rejection witness.
* Retain the same 20,000 completed-set and 60-second limits, one worker, no changed parent or set ordering. A limit means incomplete. At most seven eligible winners proceed to the already bounded exact primal/dual stage, unless explicit certificates settle them first.

The filter is necessary for improving the parent's **full-graph gap one**. It does not test all possible dual certificates, and it does not exclude improvement after deleting different row demands and obtaining a higher actual girth. Passing does not predict a gain. Even a complete rejection of this finite domain would not exclude the suppression operator on other parents.

The planned PPL runner was written but not executed: its work became unnecessary for the original winners before launch. A static reviewer found a timeout-accounting issue in that unused runner; it has not supplied a result or certificate. If an eligible winner requires it, fix and review that issue before any launch. The supplemental component rule proposed before LP execution is to retain all cyclic strong components of a positive terminal support; it has not yet been exercised.
