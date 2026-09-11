# CH77 counterexample exploration

The target is a complete counterexample to the Caccetta–Häggkvist conjecture, initially a 77-vertex simple digraph of exact outdegree 7 and directed girth at least 12. The full mandate is in [ENTRY.md](ENTRY.md), with exact acceptance conditions in [input/statement.md](input/statement.md).

The exploration is active. No counterexample has been established. Restricted exclusions and unsuccessful searches will be recorded with their actual scope.

## Workspace

* `input/` contains fixed source snapshots; ongoing research leaves them unchanged.
* `work/` contains reproducible code, derivation, experiment and intermediate graph data.
* `output/` contains reviewed findings and the current research assessment, when available.

## Environment

Run commands from this directory. Python is pinned to CPython 3.13.2 and managed with `uv`; the initial project has no third-party Python dependency. The shell's default Python bytecode and `uv` cache directories are outside the writable workspace, so use writable temporary cache directories:

```sh
export UV_CACHE_DIR=/private/tmp/ch77-uv-cache
export PYTHONPYCACHEPREFIX=/private/tmp/ch77-pycache
uv sync --locked
uv run work/baseline.py --output-dir work/baseline
```

The baseline generator writes three comparison objects, none a counterexample: the degree-7 circulants on 77 and 78 vertices, and the graph obtained by deleting vertex 0 from the latter. The deleted graph has minimum outdegree 6; its `target_r` metadata does not change its actual degree.

## Coordination

Research material and commits are confined to this unit. Parallel contributors own separate files; the research lead reviews shared interfaces and stages explicit paths after inspecting both working-tree and staged diffs. No repository-wide staging or unrelated changes are included.
