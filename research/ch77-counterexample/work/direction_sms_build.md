# Directed SMS build

The isolated macOS ARM64 build completed on 2026-09-13. This record establishes source and build provenance only; no SMS solver, CaDiCaL solver, graph model, mathematical test, or canonicalization was executed by the build agent. Compiler configuration probes ran as part of compilation. There are no live build handles.

The complete machine receipt is [direction_sms_build.json](direction_sms_build.json). It embeds every exact patch, the build recipe, compiler and link flags, source hashes, dependency pins, and complete build logs, including the initial failed compile.

## Executable

* Path: `/private/tmp/ch77-sms-build.chuU62/prefix/bin/smsg`.
* SHA-256: `3c1b16413fe8e244122852f74ba0f8ccce3162340ae4ee7d54492a7d2fa64b66`.
* Static inspection: Mach-O ARM64, with Boost program_options and graph resolved by its private `LC_RPATH`; the remaining runtime libraries are macOS libc++ and libSystem.
* Maximum build concurrency: two jobs. CMake and all compiled dependencies use the private temporary prefix; no global installation occurred.
* Scope: built `smsg`, its static SMS library, and `libcadical.a`; did not build the standalone CaDiCaL or mobical programs or the additional shared SMS target.

## Pin

| Component | Pinned source |
|---|---|
| SMS | `63958bd09a871e484c59270a1d0f22d482dc5770` |
| Adapted CaDiCaL submodule | `b023aaf059babf867a7fdfc5fb342d52ffbccb25` |
| CMake wheel | `3.31.10`, `py3-none-macosx_10_10_universal2` |
| Boost program_options 1.89.0 | `27f927694547277f845ae855e80b96be252f826c` |
| Boost graph 1.89.0 | `54a94911e68dccf5812b32d018566566700499f3` |
| Boost headers | Local Sage 1.89.0 header tree, privately copied; 15,946 files individually hashed and an exact header archive staged |
| Compiler | Apple Clang 21.0.0, macOS SDK 26.5, ARM64 |

The CaDiCaL pin comes from the exact SMS Git tree. Every tracked non-submodule file in the untouched SMS inspection tree was independently matched to its Git blob. The two Boost tag pins were resolved with `git ls-remote`; source archives and the CMake wheel have recorded SHA-256 hashes. The CMake wheel hash agrees with its PyPI metadata. Dependency downloads and the complete header manifest are under `/private/tmp/ch77-sms-build.chuU62/download/`.

## Patch

Every patch passed independent source review by `/root/reset_reduction_review` before application; root authorization was recorded. The untouched source inspection tree was preserved.

1. `0001-directed-partition-bounds.patch` guards three partition writes that can reach index `n`, and changes six copy destinations from `&vertices[index]` to `vertices.begin() + index`. The relevant indices are bounded by `n`; dropping the nonexistent end sentinel preserves every valid partition marker. This repairs the directed checker without changing its ordering or clause rule.
2. `0002-export-sat-model.patch` exports all signed variable assignments after a SAT return in the selected single-model mode. It captures `vars()`, requires `val(i)` to equal exactly `i` or `-i`, and writes one `SMS_MODEL [...]` line only after all values validate. Unexpected values produce `SMS_MODEL_ERROR` and exit 1. Every exported target model must be checked against the full supplied CNF and witnesses before acceptance; the all-graphs control ends with status 20 and does not exercise export.
3. `0003-include-stream.patch` adds `<iostream>` and `<sstream>` to `useful.h`, which uses `cout` and `ostringstream`. It resolves the initial Apple libc++ compile failure and contains no algorithm change.

The first compile failed with undefined stream-template errors; its full log remains in the JSON. The second compile completed. Upstream signedness, typedef-linkage, deprecated `char_traits`, CMake Boost-version metadata, and duplicate static-library link warnings remain recorded.

## Reproduction

The exact self-contained shell recipe is embedded in the JSON as `build.command_recipe.content` and is also staged at `/private/tmp/ch77-sms-build.chuU62/build-recipe.sh`. Its shell syntax check passed. It verifies all staged archives, applies all three patches before compilation, limits builds to two jobs, copies the completed executable into the private prefix, and performs only static file/link/hash inspection. The recipe has not been replayed as a second build.

```sh
/private/tmp/ch77-sms-build.chuU62/build-recipe.sh \
    /private/tmp/ch77-sms-build.chuU62/download \
    <new-absolute-build-directory>
```

The build directory must not already exist. The build recipe requires the staged dependency archives, including the precise local Boost header archive, plus `uv` and the recorded Apple compiler environment. Temporary files are not a durable binary distribution: preserve the staged dependency directory to reproduce the precise local header input after temporary cleanup. The JSON retains all recipe and patch text, hashes, and logs, but does not embed the large dependency archives. Binary bit identity across different paths or toolchains is not claimed.

## Acceptance boundary

A successful compile does not validate solver reasoning, model export, directed minimality, or graph canonicity. The parent must select and execute its frozen control protocol before research use. The binary embeds the private library path, so moving the executable alone is insufficient. This note reports build completion only and makes no new CH result or search-exhaustion claim.
