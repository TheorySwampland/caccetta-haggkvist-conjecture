# Repository Guide

Repository for AI mathematical-physics exploration.

## Research Unit

**Research unit** `research/<unit>/` is the workspace for one **exploration task**.

* Its architecture and content follow the needs of that exploration. A useful starting point is `ENTRY.md` as the exploration entry, `README.md` for orientation, `input/` for input material, `work/` for the evolving investigation, and `output/` for canonical result.

* Exploration tasks must not modify this `AGENTS.md`.

## Other Task

For other non-exploration tasks, read `AGENTS2.md`; exploration tasks and their subagents should not read it.

## Convention

* Naming
    * Prefer singular forms for section headings, file and directory names.

* Chat output
    * Surround display math blocks with blank lines for rendering compatibility.

* LaTeX
    * Prefer `pdfLaTeX` with `-synctex=1 -output-directory=.aux`.

* Python
    * Use `uv` for dependencies and `uv run <command>` for execution.

* Wolfram
    * Prefer file-based execution with `WolframKernel -script <file.wl>`.

* Lean
    * Manage toolchains with `elan`.
    * Share large local dependencies via `lake` overrides to save space.
