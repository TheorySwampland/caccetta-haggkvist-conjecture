# Lesson

This file records lessons about runtime resource allocation and research orchestration.

The orchestrator can revise the guidance in this file at any time, but should not accumulate obsolete guidance.

* Compaction recovery:
    * Determine the current action from the human's latest instruction, the active goal, and the compact summary before selectively reading the relevant control slices and direct dependencies.
    * Avoid falling into an unproductive compaction-and-rereading loop. `research-log.md`, `task.md`, `requirements.md` and the ledgers can be very long; normally locate the latest relevant entry or current rows first, and expand backward only when a concrete dependency or scope question arises.

* Asynchronous writing orchestration:
    * The orchestrator (main agent) should focus primarily on coordination and scheduling.
    * The orchestrator should be patient and give subagents enough time to complete their writing tasks.
    * For longer writing tasks, the orchestrator should remind subagents to work in natural batches so that they make steady progress instead of getting caught in an unproductive compaction-and-deliberation loop before writing anything down.

* When selecting a new coherent batch, prefer a high-information problem that can form an independently reviewable closed loop.

* Avoid re-auditing an already reviewed result unless a concrete doubt appears. This matters especially after task pauses, resumptions, or context compaction.
