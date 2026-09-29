# Partial-cycle attempt

Date: 2026-09-13. Status: `INCOMPLETE`.

The [control phase](direction_partial_cycle_controls.json) was accepted. The first CH77 target run then stopped when its native checker reached the 32 MiB reason-log limit. It returned an error before completing the target sequence. The static comparison input was prepared, but its solver was not run.

The [final acceptance record](direction_partial_cycle_accept.json) reports `accepted: false` because the target sequence has no completed aggregate receipt. This attempt establishes no counterexample, target exclusion or completed performance comparison. Batch 2 ended with the full research objective unresolved.

## Record

* [Protocol](direction_partial_cycle_run.md), [controller](direction_partial_cycle_run.py), [native checker](direction_partial_cycle.cpp) and [independent acceptor](direction_partial_cycle_accept.py).
* [Build record](direction_partial_cycle_build.json), [source freeze](direction_partial_cycle_freeze.json), [control acceptance](direction_partial_cycle_controls.json) and [final acceptance](direction_partial_cycle_accept.json).
* [Raw artifact archive](direction_partial_cycle_artifact.tar.gz): all 48 original files, including the inventory, runtime error, control output, target input and emitted reasons.

The archive preserves every file byte-for-byte; each file was checked against the original, and the original inventory matches. No research program was rerun during this closeout. The source freeze retains the historical absolute paths and tool hashes.

To restore the original artifact directory, run from this `work/` directory:

```sh
tar -xzf direction_partial_cycle_artifact.tar.gz
```
