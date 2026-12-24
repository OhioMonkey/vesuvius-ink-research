# Missing system libraries when installing the tutorial 5 code

Checked 2026-12-23, about 9:30 PM Pacific. Villa commit `61a1a0bdab1d43d57ea4982777254d52e16b697d` (latest `main` at the time).

**Status:** the missing-library error is fixed. The full install has not succeeded yet: it now stops later, out of memory.

## Setup

- Pod image: `runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404` (Ubuntu 24.04.3)
- Pod: RTX A5000, 50 GB RAM limit, about 7.65 CPUs allowed, but the machine reports 96
- Command: `uv sync --extra models` in `villa/vesuvius`

## Problem 1: missing library (fixed)

```
CMake Error at
/usr/share/cmake-3.28/Modules/FindPackageHandleStandardArgs.cmake:230
(message):
  Could NOT find SQLite3 (missing: SQLite3_INCLUDE_DIR SQLite3_LIBRARY)
  (Required is at least version "3.37")
...
*** CMake configuration failed
help: `vc-object-store` was included because `vesuvius[models]` depends
      on `vc-object-store`
```

**Cause:** the command also compiles C++ packages. They need system libraries that `uv` can't install and tutorial 5 doesn't mention.

**Fix:** run this first, from the folder containing `villa`:

```bash
bash villa/volume-cartographer/scripts/install_build_deps.sh minimal-build
```

On the second attempt the SQLite3 error was gone and compiling started.

## Problem 2: out of memory (not fixed yet)

The second attempt failed while compiling `vc-object-store`, around step 118 of 241:

```
c++: fatal error: Killed signal terminated program cc1plus
*** CMake build failed
```

The Pod's memory counters show 99 out-of-memory kills. Likely cause: the build starts too many compilers at once because it sees 96 CPUs.

**To try, not tested by us:** `CMAKE_BUILD_PARALLEL_LEVEL=4 uv sync --extra models`. The author of PR #2984 hit the same kind of failure with 32 GB and finished with this setting.

### Update, 9:36 PM: fixed by capping the build at 6 jobs

**Cause confirmed:** the build started too many compile jobs at once, because it saw the host's 96 cores instead of the roughly 8 CPUs our Pod is allowed. It hit the 50 GB memory limit. The dataset download running beside it was killed too (exit code 137).

**Fix used on the third attempt:**

```bash
export CMAKE_BUILD_PARALLEL_LEVEL=6 UV_CONCURRENT_BUILDS=1 MAKEFLAGS=-j6
uv sync --extra models
```

**Result so far:** two reads showed about 9 GB and 18 GB of memory in use, and the out-of-memory count has stayed at 99, so nothing new was killed. The install was still running at this check, so a complete install is not confirmed yet.

## Already reported in ScrollPrize/villa?

Yes, both problems. Neither fix is in the tutorial on `main` yet.

- [#2984](https://github.com/ScrollPrize/villa/pull/2984), open: adds the library list (including SQLite) and the memory tip to tutorial 5. The project's review bot recommends merging.
- [#2861](https://github.com/ScrollPrize/villa/pull/2861), open: reports the same SQLite3 error and fixes the package list used by the project's automated tests.
- [#2569](https://github.com/ScrollPrize/villa/pull/2569), closed unmerged: an earlier tutorial fix using the same install script as ours. A bot closed it after 28 days without a merge.
- [#2131](https://github.com/ScrollPrize/villa/pull/2131), closed unmerged: an earlier tutorial note about the C++ build.

**Decision:** no issue drafted, since it would be a duplicate. Nothing was posted.

## Problem 3: old CUDA target (fix not confirmed yet)

`vc-reader` failed with `identifier "__match_any_sync" is undefined`. The compiler targets an old GPU type by default. Trying `export CUDAARCHS=86` for the RTX A5000. Fallback, from the villa README: build with `VC_READER_ENABLE_CUDA=OFF`.

## Problem 4: compiling packages we don't need (fix not confirmed yet)

At 9:59 PM about 320 of 918 build steps were done after 14 minutes. Two of the three C++ packages, `volume-cartographer` and `vc-object-store`, aren't imported anywhere in villa's `ink_detection` folder. Trying without them:

```bash
uv sync --extra models --no-install-package volume-cartographer --no-install-package vc-object-store
uv run --no-sync python ...    # plain "uv run" would build them again
```

## Problem 5: the download is 92 GB, not 25 GB

The tutorial says the segment `w00_20231016151002` is about 25 GB. Hugging Face's file list, checked 2026-12-23, says **147,785 files, 92.02 GB**:

| Part | Size | Needed for our run? |
|---|---|---|
| Full-size image (level 0) | 67.4 GB | Only the pieces around the labels and the prediction area |
| Smaller copies (levels 1 to 5) | about 23.9 GB | No, the config uses `volume_scale: 0` |
| Published prediction (`preds/`) | 0.4 GB | No |
| Labels, masks and geometry | about 0.2 GB | Yes |

The full folder doesn't fit on a 100 GB disk with the software installed. For training plus one small prediction area we need about 13.4 GB.

**Careful:** training code can read a missing image chunk as blank without an error. Compare file names and sizes with Hugging Face's list first (`scripts/list_remote.py`, `scripts/check_patches.py`).

## Result, 10:08 PM: the install works

Problems 2, 3 and 4 are fixed. The full recipe is in `scripts/01_setup_pod.sh`: the system libraries, a cap on build jobs, `CUDAARCHS=86`, and skipping the two unneeded packages. The final install ran with 8 jobs, because only one package was left to build. PyTorch sees the RTX A5000, and the 2.5D training and prediction code imports correctly.

**Correction to problem 5 (2026-12-24):** prediction also needs level 3 of the image (1.14 GB), even at full size. `infer.py` uses it to find papyrus. Without it, the output is completely blank, with only a warning in the log. Training doesn't need it.
