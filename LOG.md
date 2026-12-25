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

## 2026-12-23, 9:58 PM: the segment is 92 GB, not 25 GB

- **Checked:** Hugging Face's own file list against the Pod's files, by name and size.
- **Found:** the whole folder is 147,785 files, 92.02 GB. The tutorial says about 25 GB. At 9:56 PM we had 50,009 files, 34.60 GB, with no wrong sizes and no extra or partial files.
- **Problem:** the 57.4 GB left won't fit. The disk was 50% full with 51 GB free.
- **What we need:** the config uses `volume_scale: 0`, so only the full-size image (67.4 GB) and the labels matter. The smaller copies, levels 1 to 5, are about 24 GB we can skip.
- **For training alone:** the labelled area plus a wide margin is about 9.9 GB, of which 5.6 GB was still missing.
- **Limits:** `scripts/download_watch.sh` stops the download if the disk passes 85%, and applies the 10:15 PM limit to it.
- **Waiting on Matthias:** which part to download.

## 2026-12-23, 10:02 PM: only download what we need, and a faster install

**Matthias decided:** training area and labels first; check every chunk before the speed test; predict a small area first; start the 20,000 iterations without asking if all of Run 01 stays under $4. The 10:15 PM limit stays for the install. For any other decision, wait 30 minutes, then save the files and terminate the Pod.

- **9:59 PM:** stopped the full download and started fetching two lists: training and labels (10.14 GB, 5.78 GB still to get), then the prediction area (3.28 GB more).
- **Prediction area:** rows 9216 to 17920, columns 14336 to 28672. It holds the labelled letters ΘΗ, Ν, ΓΕΙΝω and Π, plus unlabelled papyrus between and below them.
- **Install was too slow:** it would have missed 10:15 PM. Restarted it without two large packages the ink code doesn't import. Compiled work in `vc-reader` was kept.
- **Next, automatic:** import test, chunk check, speed test.

## 2026-12-23, 10:15 PM: setup works, training started

- **Install finished at 10:08 PM.** The A5000 setting (`CUDAARCHS=86`) worked, so the CPU-only fallback wasn't needed. PyTorch 2.12.1 sees the GPU, and the training and prediction code imports without the two skipped packages.
- **Chunk check passed.** The trainer found 2,710 patches, which read 3,534 image chunks. All exist, have the right size, open correctly and aren't blank. All 8,707 full-size label and mask files are right too.
- **What went wrong:** the first version of that check crashed because my script used the `zarr` library, which this project doesn't install. It now uses the trainer's own reader. Cost: about 4 minutes.
- **Speed test:** 1.607 iterations a second with batch size 2 and the tutorial's full patch size. Peak GPU memory reserved: 15.8 GB of 24 GB, so no settings had to be reduced.
- **Estimate:** about 3.6 hours and $1.03 for 20,000 iterations. All of Run 01: about $1.58.
- **Started training at 10:14 PM** in tmux with the unchanged tutorial settings, under the approval given earlier.
- **Saved for next time:** the compiled `vc-reader` package (46 MB) is on the Mac in `~/scrolls/build-cache/villa-61a1a0b/`. It installed and imported in a clean environment on the Pod. `scripts/01c_setup_from_saved.sh` uses it, but that full script hasn't been tried on a new Pod.
- **Next:** copy a checkpoint and previews every 5,000 iterations, then predict the small area.

## 2026-12-23, 11:08 PM: first checkpoint copied, no previews

- **Copied:** `ckpt_005000.pth` (1.13 GB) to `~/scrolls/run-01/checkpoints`. Its SHA-256 matches the Pod's copy.
- **Training:** no errors. Average loss went from 0.61 in the first 500 iterations to about 0.48 by iteration 4,500.
- **What went wrong:** the trainer saved no preview images. Cause, from its code (`training/train.py`): when a segment has no validation mask, it moves on before writing any previews. The tutorial says this segment should still get training previews.
- **Plan:** after training, make our own previews by predicting the small area with the saved checkpoints.

**11:12 PM:** Matthias approved making previews from the checkpoints after training. `scripts/05_predict.sh` is queued on the Pod and waits for training to end. It predicts one crop with the 5k, 10k, 15k and 20k checkpoints so we can compare them, then the whole small area with the final one. Not tested yet.

## 2026-12-23, 11:21 PM: the Run 01 model is named Tephra v0

*Added by the research session.*

- **Matthias decided:** the model from Run 01 is called **Tephra v0**.
- **What it is:** a practice model trained on one segment of PHerc. Paris. 4 (`w00_20231016151002`) with the tutorial's settings. Training was still running at the last update above.
- **Name check:** Hugging Face search showed no model, dataset or Space called Tephra. GitHub has 144 repos with "tephra" in the name. None of those I looked at is an ink detection or other released AI model, but some are AI apps. I didn't open all 144.
- **Unchanged:** the `run-01` folders, file names, configs and scripts.
- **Credit:** the Vesuvius Challenge [tutorial](https://scrollprize.org/tutorial5), [villa code](https://github.com/ScrollPrize/villa) and [scroll data](https://scrollprize.org/data).

## 2026-12-23, about midnight: 10,000 iterations

- Copied `ckpt_010000.pth` to the Mac; its SHA-256 matches the Pod's copy.
- No errors. Average loss over each 1,000 iterations: 0.59 at the start, 0.42 from 5,000, 0.30 from 8,000. This is only on the labelled training areas.

## 2026-12-24, about 12:50 AM: 15,000 iterations

- Copied `ckpt_015000.pth` to the Mac; its SHA-256 matches the Pod's copy.
- `scripts/finish_watch.sh` now waits for the final checkpoint and the predictions, then copies them.

## 2026-12-24, 2:20 AM: Run 01 finished

- **1:37 AM:** all 20,000 iterations done, no errors. Average loss over the last iterations: about 0.09.
- **What went wrong:** the first predictions were completely blank and took only seconds. Cause: I had skipped the small image copies, but the predictor reads level 3 to find where there is papyrus. Missing files read as blank, so it skipped everything. The chunk check only covered training. Fetched level 3 (1,634 files, 1.14 GB), checked sizes, and ran it again.
- **Lesson:** a missing file can look like blank papyrus. Check what each step reads, not just training.
- **Result:** clear letters. In the final area, 93% of labelled ink and 4% of labelled blank papyrus were marked as ink. These are training labels, so this is not a test score. Letter-like shapes also appear where there were no labels.
- **2:18 AM:** 31 files matched the Pod's checksums and opened. Terminated the Pod; no Pods are running. Cost: $1.40.
- **Full notes:** `results/run-01/notes.md`.

## 2026-12-24, about noon: step 1 prepared on the Mac, nothing rented

- **Pods:** none running, no saved volumes. A last small charge arrived, so Run 01's final cost is **$1.41**, not $1.40.
- **Real download:** about 1.1 GB for w058 and w060 (layers and labels) plus 273 MB for Argus V3. The test data takes 2.2 GB once built.
- **Saved Run 01 build:** not needed. The Argus scoring code only uses standard Python packages.
- **Checked on the Mac:** Argus V3's SHA-256 matches, all its weights load, and `prep_1447.py` works with zarr 2.18.7. Data is in `~/scrolls/step-01`.
- **Timing only, no scores yet:** 1,916 tiles, 8 copies each. The Mac takes 0.337 seconds per batch of 8, so about 11 minutes for everything.
- **GPUs:** every Runpod GPU under $0.50 an hour was sold out. Waiting for Matthias to choose the Mac or a Pod.

## 2026-12-24, 12:16 PM: step 1 matches

- **Why:** step 2 only makes sense if we can get the same scores as Argus V3's author.
- **Result:** w058 0.8598 (target 0.860), w060 0.7914 (target 0.791). Both are well within 0.002. Nothing was tuned.
- **Where:** on the Mac, $0, no Pod. All four scorings took about 12 minutes.
- **Details and pictures:** `results/step-01/`.

## 2026-12-24, afternoon: Mac froze, layer order confirmed, step 2 prepared

- **What went wrong:** the fine-tuning speed test froze Matthias's Mac, so there is no speed result. No more training on the Mac. Nothing from it was left running. Before the freeze it showed that the Mac and CPU gradients agree to 0.03%.
- **Layer order:** `prep_1447.py` only says the right order is the one that scores well, so we compared our maps with Argus's published pictures. Its "Argus V3" picture of w058 matches our reversed-layer map (0.86, against 0.31 for the other). Its "depth reversed" picture matches our stored-order map (0.93 against 0.60). w060, from the Argus V2 page, agrees (0.70 against 0.39, and 0.75 against 0.46). So 0.8598 and 0.7914 use the published order.
- **Letters:** 10 and 12, split and numbered in `configs/step-02/`. The strip near the other page is 4.8% and 5.8%, as measured before.
- **Repeatable seeds:** Argus's training code mixes in the clock. `scripts/step2_run.py` removes that.
- **Real download:** about 9.8 GB: 7.2 GB of old-scroll scans, 1.1 GB of their labels, 1.1 GB of 1447, and 0.3 GB for the model.
- **Tested on the Mac without any model:** hidden letters stay hidden, the left-out strip is unused, the same seed gives the same patches, tiles equal Argus's, and the analysis finds planted gains. **Not tested:** training itself, and speed on the Pod.
- **GPUs:** the A5000 came back at 12:27 PM, then sold out again.

## 2026-12-24, 12:37 PM: step 2 Pod rented

- **Matthias said yes** to one Pod, up to $10 in total. The A5000 was sold out, so it is an RTX PRO 4000 (24 GB) with a 50 GB disk, about $0.577 an hour. Pod `5diaq9312tf167`.
- **Safety net:** Runpod stops it at 5:00 AM on December 25, before it could cost $10.
- **Frozen before any run:** letter outlines and seed lists, commit `3ebea58`. The Pod's copies have the same SHA-256.
- **Small setup problem:** Ubuntu's Python refused `pip install`; allowed it with `PIP_BREAK_SYSTEM_PACKAGES=1`.
- **If a bug turns up partway:** stop, fix it, and restart all 30 runs. Bad scores are reported, never a reason to change settings.

## 2026-12-24, 1:03 PM: tiny test and baseline pass, 30 runs started

- **Data:** all 16,118 old-scroll blocks arrived, and none of the 9,853 blocks with checked papyrus is blank.
- **Tiny test, 16 of 16 checks:** it trains only on chosen letters. Flipping every hidden letter's labels doesn't change the trained model at all, but flipping a chosen letter's labels does. A 0% blend gives exactly the original's weights, pixels and score. The same seed repeats exactly.
- **Baseline on the Pod:** 0.8598 on w058 and 0.7914 on w060, the same as on the Mac to four decimals. Step 2's own score uses every checked pixel: 0.8602 and 0.7908.
- **Started:** all 30 runs, with `scripts/step2_run.py` (SHA-256 starts `cfd444a5`).

## 2026-12-24, 1:14 PM: first two runs timed

- 7.5 and 2.9 minutes, so about 5.2 minutes each on average. 500 training steps take 78 seconds; the rest is scoring six versions.
- **New estimate: about $2.04 in total**, ending around 3:45 PM. Under $10, so the other 28 runs continue.
- I looked only at the timing here, not the scores.

## 2026-12-24, 2:52 PM: step 2 finished, prediction half right

- **What happened:** all 30 runs finished at 2:50 PM with no errors and no restarts. No setting, letter or rule was changed after the runs started.
- **Few letters (1 and 3): blend beats normal.** Passes: +0.0059 against a bar of 0.0051, and above zero in 98.5% of letter redraws.
- **All letters: can't tell.** Normal beat the blend in all 5 seeds (+0.0044), but only in 90% of redraws. The rule needs 95%.
- **Training helps** from 1 letter, but at 1 letter only with the blend. Normal training on 1 letter made 7 of 10 runs worse than the original.
- **Blending is safer** at 1 letter only.
- **Noticed afterwards, not a locked test:** the blend's win comes from 1 letter. At 3 letters the two are tied.
- **Checks:** 282 files matched by SHA-256 and all 30 runs opened, then the Pod was terminated. No Pods are running. A second, exact AUC method agrees to 0.000002 on the 62 main maps.
- **Cost:** $1.27 by the account balance. A last charge of a few cents may still arrive, as it did after Run 01.
- **Details:** `results/step-02/`.

## 2026-12-24, late afternoon: Tephra v1 planned, Tephra v0 not scored on 1447

- **Tephra v1:** wrote `research/tephra-v1-plan.md`. Start from Argus V3, three stages, up to $15, first stage limit $3. Nothing rented or trained. Waiting for Matthias's yes.
- **Why Argus V3:** Reader V5 is probably stronger, but it trained on 0846A and its training code isn't public.
- **Tephra v0 on 1447:** checked the settings and did not score it. It learned from 2.4 µm scans with 64 layers. The 1447 pages are 8.64 µm with 24 layers, and no sharper public scan exists. A score would measure the wrong input, not the model.
- **Fairer test, not run:** the held-out area of 1667 page w029, which has a 2.4 µm scan.
- **Cost:** $0.

## 2026-12-24, 3:20 to 4:10 PM: Tephra v1 stage 1 starts

- **Matthias approved stage 1** ($3 limit, one Pod, at least 3 seeds, report all) and the Tephra v0 test on 1667 page w029.
- **Locked first** (commit `a03218f`): 1447 is the practice test. 0846B is the final test, used once. The pass bar is 0.005 AUC or 3 times the seed spread, whichever is larger. The plan explains why 0846B is fair even if it's the same roll as 0846A.
- **No clearly cleaner scroll found.** 0358 is the best backup.
- **Pod:** the RTX A5000 sold out, so we rented an RTX PRO 4000 (`qf0zxmevbmjqca`) at 3:36 PM. It stops by itself at 8:28 PM.
- **What went wrong:** the first login failed because the Runpod account has no saved key; I added the Mac's public key. The old scrolls downloaded too slowly one by one, so I restarted that part with all six at once (`scripts/tephra1_old_parallel.sh`, seed 1 for each scroll). This changed which random blocks were picked compared with the locked setup script. No training had started and no score had been seen.
- **Tiny test:** passed all 47 checks. Argus V3 scores as expected on 1447, the new pages line up and are the right way round, w029's held-out area never trains, and the same seed repeats exactly.
- **Training started** just before 4:00 PM. About 75 seconds per 500 steps.
- **Tephra v0 on w029:** scored on the Mac at low priority. Several first tries failed on missing Python packages. One of them, `vc_reader`, was replaced by the same formula in plain Python, and my reader matches Run 01's official output (correlation 0.99995). The safety stop ended the reversed-layers check once, when other apps used up the memory.

## 2026-12-24, 6:15 PM: Tephra v1 stage 1 did not pass

- **What happened:** all six runs finished at 5:55 PM and scoring at 6:03 PM, with no errors.
- **Result:** the averaged new-scroll model got 0.8253 AUC on 1447, against 0.8255 for Argus V3. The bar was +0.0060. It failed three of the four rules and passed the false ink rule.
- **New scrolls:** no gain shown over the control (-0.0015).
- **Likely reason, not proven:** Argus V3 had already learned most of what this data offers.
- **Stopped, as planned.** Stage 2 needs Matthias's yes. The final test, 0846B, is still unused, and this session hasn't opened BoT's 0846A results.
- **Tephra v0 on 1667 page w029:** 0.453 AUC forward and 0.596 reversed, against 0.887 for Argus V3. Not an even match, because Argus trained on other parts of 1667.
- **What went wrong:** the reversed v0 check ran out of memory room on the Mac twice, so it ran on the Pod.
- **Checks:** all 45 files matched by SHA-256, then the Pod was terminated. No Pods are running.
- **Cost:** $1.49 by the account balance. A last small charge may still arrive.
- **Details:** `results/tephra-1/` and `results/tephra-0-w029/`.

## 2026-12-24, 7:57 to 8:25 PM: step 3 starts

- **Matthias said to start step 3**, from the session he was talking to, and to use whatever is most cost effective.
- **Pod:** the RTX A5000 sold out as we asked for it, so we rented one RTX PRO 4000 (`um0guv6sh5bfjf`) at 7:57 PM, $0.57 an hour plus a 50 GB disk and a 20 GB `/workspace` disk. It stops by itself at 4:25 AM, which keeps the total under $5. A cheaper community RTX 3090 ($0.22 an hour) was in stock but was not rented.
- **Code:** the locked scripts at commit `6031e6d`, unchanged.
- **What went wrong:** the first copy to `/workspace` failed, because that disk doesn't allow changing file owners. Copying without owners worked. Nothing had run yet.
- **Setup:** finished at 8:11 PM. **Tiny test:** passed all 6 checks at about 8:13 PM.
- **Runs started** at 8:13 PM. The original model matches its published 1447 scores, and the repeat test gave identical weights. The copy loop runs on the Mac.
- **Blind:** no score has been looked at. Only "passed" or "failed" for the 1447 overtraining check will be shown before all 46 runs are done.

## 2026-12-25, 2:45 to 3:00 AM: step 3 finishes

- **All 46 runs finished** at about 2:40 AM, with no failed run and no stop. The run code's own count was $3.91.
- **Files:** a last copy, then SHA-256 of all 402 files on the Pod and on the Mac: identical. `step3_check_files.py`: 46 runs, 32 of 32 extra mixes, no problems.
- **Pod terminated** at 2:47 AM after the files were checked. `list-pods` shows none.
- **Cost:** $3.93 by the account balance, under the $5 limit. A last small charge may still arrive.
- **Analysis:** the locked `step3_analyse.py`, run once, unchanged. Prediction: **wrong**. Opposite: **confirmed**. No score was looked at before this.
- **Details:** `results/step-03/`.

## 2026-12-25: anchor test plan locked

- **Matthias asked** which open decision to take first, and agreed to the anchor test before any new Tephra v1 plan.
- **Plan:** `research/anchor-test-draft.md` became `research/anchor-test-plan.md`, locked. 2,000 steps, 14 runs, verdict rule and blind rule fixed in advance. The old file is a pointer.
- **Cost:** about $1.22 from step 3's measured speed (the draft said $1.16), limit $2.
- **Not done:** no code written, no Pod rented. Both wait for Matthias's yes.

## 2026-12-25, 12:35 PM: step 3 files checked by the Tephra session, scores not opened

- **Why:** Matthias asked what happened to step 3 and for its results.
- **Runpod:** no Pods, running or stopped. Step 3 cost $3.96 of its $5 limit.
- **Files:** all 46 runs are on the Mac in full, plus 32 of 32 extra mixes. All 402 files match the saved fingerprints and `step3_check_files.py` found no problems.
- **Analysis:** ran the locked script again. Its output is identical to `results/step-03/analysis.json`. The script, plan and letter files haven't changed since before the first run.
- **Still blind:** the output went to a file and was compared by fingerprint. This session did not read any 0846A score, so Tephra v1's final test on 0846B can still be called blind.

## 2026-12-25, 2:10 PM: step 3 exposure check, and a new Tephra v1 plan

- **ResearchBot said this session ran step 3's first analysis.** I searched the saved session logs. It ran at 2:47 AM in another Claude session (log `e705f10a`). That session also wrote the step 3 results page.
- **This session (log `4a4b9f28`)** ran the same script again at about 12:31 PM. The output went to a file, was compared and deleted. No step 3 result was shown here. I searched the log for every number in the step 3 result files, and the matches were Argus V3's known 1447 scores and one measurement unit.
- **Correction to my 12:35 PM entry:** it said this session "did not read any 0846A score". That was too strong. I read the locked step 3 plan, which has four scores of the unchanged Argus V3 on the two 0846A practice sheets, from the layer-order check made before any run.
- **Matthias's decision:** 0846B is not called a blind test, whatever the logs say.
- **New plan:** `research/tephra-v1-clean-labels-plan.md`. Planning only, $0. It has a free label check first, then one stage of about $1.50 with a $3 limit.
- **New final test:** no sealed scroll from another roll fits all the rules. The pick is five fragments labeled from infrared photos. 0841 would be stronger, but it's reserved for BoT.

## 2026-12-25, 2:15 PM: this session has now seen step 3's verdict

- **What went wrong:** my status update wrongly removed three lines from another session, about step 3 and the anchor test. When I printed the changes, step 3's headline verdict appeared in this session. I put the three lines back.
- **What was seen:** the verdict on Matthias's prediction and on the opposite, and the start of one sentence explaining it. No scores for single runs.
- **Timing:** the cleaner-labels plan was already written and committed (`77b8e0b`). Its recipe won't change because of this.
- **So:** the 2:10 PM entry's "no step 3 result was shown here" was true when written, but not any more. This session can't be called blind to 0846A.
