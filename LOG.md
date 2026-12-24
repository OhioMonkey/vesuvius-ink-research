# Research log

Newest entry last. Times are Pacific.

## 2026-12-23: Planning run 01

**Goal:** train a first ink detection model by following tutorial 5, spending $4 at most.

**Why this path:** 2.5D is the tutorial's basic route. It needs one 25 GB segment instead of the full dataset, which is hundreds of GB.

**What we did**
- Read the tutorial from "The dataset" through "Inference".
- Checked the Runpod balance, GPU prices and stock.
- Wrote the training config and the first two Pod scripts. None of them has been run yet.
- Made this repo.

**What we found**
- The tutorial says 20,000 iterations take about 1.5 hours on an H100. Our card will be slower; a speed test will show by how much.
- The tutorial segment has no validation mask. This run can show training loss and predicted ink images, but no accuracy on held-out data. Clear letters in areas without labels would be encouraging, but are not a measured score.

**What went wrong**
- Both chosen GPUs, RTX A4500 and RTX 4000 Ada, were sold out on Secure and Community Cloud.
- The PyTorch 2.8.0 template adds 50 GB of persistent storage we don't want. Plan: use its image directly instead.

**Proposed instead:** RTX A5000 (24 GB), about $0.284 an hour with a 100 GB disk.

**Next:** Matthias approves or rejects the RTX A5000 Pod.

## 2026-12-23: Run 01, renting the Pod and installing

**Approved:** Matthias said yes to the RTX A5000 at about $0.284 an hour.

**What we did**
- 9:19 PM: created Pod `vesuvius-run-01` (`u1ld143ea9gw2o`, data center CA-MTL-1): 1x RTX A5000 24 GB, 9 vCPUs, 50 GB RAM, 100 GB container disk, no persistent storage, no Jupyter.
- Started the code install and the dataset download side by side, in separate tmux sessions, to save paid time.
- Tutorial code version: villa commit `61a1a0bdab1d43d57ea4982777254d52e16b697d`.
- Wrote the speed test, training and copy scripts.

**What went wrong**
- My first connection command failed because zsh treated a saved command as one word. Fixed with `scripts/pod.sh`.
- `uv sync --extra models` failed: `Could NOT find SQLite3`. The tutorial doesn't mention that the code now builds C++ parts needing system libraries. Fix: run the repo's own `volume-cartographer/scripts/install_build_deps.sh minimal-build` first. Added to `scripts/01_setup_pod.sh`.

**Update, about 9:30 PM**
- The library fix worked: the SQLite3 error is gone. The install then failed at a later step, compiling `vc-object-store`, because the Pod ran out of memory (99 out-of-memory kills). Not fixed yet. To try: `CMAKE_BUILD_PARALLEL_LEVEL=4 uv sync --extra models`.
- Both problems are already reported in villa (open PRs #2984 and #2861), so no new issue was drafted. Details: `research/missing-system-libraries.md`.
- 9:30 PM: the second install attempt and the download had both failed. Cause: the C++ build saw the host's 96 cores and started too many compile jobs, which hit the Pod's 50 GB memory limit (99 processes killed), including the download (exit code 137). Fix: limit the build to 6 jobs and resume the download. Memory use dropped to about 9 GB. Five empty, half-written files were deleted so they would download again.
- Added a second download pass, because training on missing chunks could go wrong without an error.

**Lesson:** on a rented Pod, check the real CPU and memory limits, not what `nproc` says.

## 2026-12-23, 9:45 PM: third install failure, CUDA target

- **Happened:** with the 6-job cap there were no new out-of-memory kills, but the build failed later, in `vc-reader`: `identifier "__match_any_sync" is undefined`.
- **Why:** the compiler targets an old GPU type by default, and that type lacks this function.
- **Fix being tried:** `export CUDAARCHS=86`, the type our RTX A5000 uses, plus deleting the failed `vc_reader` build folder. The build settings now show 86. Not yet confirmed.
- **Fallback:** the villa README's CPU-only switch, `VC_READER_ENABLE_CUDA=OFF`.
- The download kept running: 20.4 GB so far.

**9:48 PM, limits from Matthias:** if the A5000 fix fails, switch straight to the CPU-only build. If the install isn't working by 10:15 PM, copy the logs to the Mac and terminate the Pod. Once it works, save the built packages and setup script on the Mac so the next Pod can skip compiling. `scripts/setup_watch.sh` handles the switch, the time limit and starting the speed test. The download was at 21.2 GB, moving at about 22 MB/s.
