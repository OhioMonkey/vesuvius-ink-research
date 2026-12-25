# Start here

> **Question since 24 December 2026: when does blending a fine-tuned ink detection model with its original make it worse instead of better?**

**Matthias's prediction** (24 December, after seeing step 2's main results, before any new runs): too much training makes blending hurt the most, because the model drifts too far from the original.

**The old question, kept on record:** how many labeled letters does an ink model need before training on a new scroll helps, and is blending safer when there are only a few? Its prediction was half right. See the [locked plan](step2-plan.md), [results](../results/step-02/README.md) and [check](step2-check.md).

## Status, 24 December 2026

| Step | What | State |
|---|---|---|
| Run 01 | CodeBot's tutorial run. It made **Tephra v0** | Finished, $1.41, Pod terminated |
| 1 | Reproduce Argus V3's two 1447 scores | **Done and checked.** 0.860 and 0.791, on the Mac, $0. [Results](../results/step-01/README.md) |
| 2 | 30 runs on 1447 only | **Done and checked.** Prediction half right, $1.27. [Results](../results/step-02/README.md) · [my check](step2-check.md) |
| 3 | Training length and harmful blends, on PHerc. 0846A | **Locked and approved, no runs yet.** 46 runs, limit $5. The code is written and reviewed. Waiting for the Tephra Pod to finish. [Plan](step3-plan.md) |
| Later | One final test on 0841 | Not approved. 0841 stays closed |

No Pods are running, and 0841 is still closed.

**Related work, checked before renting:** [Jonathan8520 and brak](related-work.md). Neither stops step 3. **New limit to report:** the experts read the test letters from a map made by models trained on our practice sheets, so tuned models may look a little too good against the original.

## What step 2 showed
- **With 1 letter, blending is safer than normal training, on both pages separately.** It beat normal training in 9 of 10 runs.
- It doesn't always help: 3 of 10 blends were slightly worse than the original. On w058 alone, its gain over the original isn't clear.
- **With 3 letters** the two are tied. **With all letters** normal training looks better, but it missed the locked rule.
- All scores were recalculated from the saved maps. No bug or leaked test letter was found.
- **Forgetting on old scrolls was not measured.** The saved models let us check it on the Mac for $0.
- **Missing control:** no run trained on old scrolls only, with zero letters.

**Step 1 check:** the research session recalculated both scores from CodeBot's saved maps with its own copy of the labels: 0.8602 and 0.7908 using every checked pixel. For step 2, use every checked pixel instead of a 400,000-pixel sample, and score all versions on the same type of machine.

## First look at harmful blends (exploratory)
Made from step 2's saved predictions, after the question changed, so it can't confirm anything. [Every run](blend-harm-exploratory.md).
- No blend was worse than both the original and normal tuning.
- Worse than the original: only with 1 letter, and never clearly.
- Worse than normal tuning: mostly with more letters, when normal tuning worked well.

## What to do next, in order
**Matthias approved the [step 3 plan](step3-plan.md) on 24 December 2026, with these changes:**
- The expert-read page (the prize sheet) alone decides the verdict. The second page is shown separately.
- The longest training must really overtrain. Check that on 1447 only, never on 0846A.
- If fewer than 20 training shapes are left after removing overlaps, tell him before locking. **Exactly 20 are left.**
- Save the exact letters, lengths and seeds before any runs.
- Go easy on the Mac, because other sessions use it. No training on it.
- Only one Pod at a time. CodeBot may be using one for Tephra v1, so wait until it's terminated.

**Steps:**
1. ~~Prepare the letters and pages, and lock the plan.~~ **Done.** Letters, masks, seeds and scripts: `configs/step-03`. Cut pages, on this Mac only: `~/scrolls/step-03/data`.
2. ~~Matthias's yes to rent.~~ **Done**, for one Pod and up to $5. His extra rules are under "Later changes" in the plan.
3. ~~Get the code reviewed (`scripts/step3_*`), and fix what the review finds.~~ **Done.** The fixes are listed at the end of the plan.
4. Wait until CodeBot's Tephra Pod is terminated. Then rent an RTX A5000, or an RTX PRO 4000 if none is in stock.
5. Results are copied to `~/scrolls/step-03/runs`. **Don't look at any score until all 46 runs are done.** Then run `step3_check_files.py`, terminate the Pod, and run `step3_analyse.py`.

**Once step 3 is running, without touching it** (Matthias, 24 December):
- Check whether [Diego's stos study](https://github.com/dlescanogithub/vesuvius-stos-9um-study) is the work on adapting stos with an L2 anchor. Matthias isn't sure it's the same project. Compare that idea with blending, and draft a small follow-up test with its cost. **Don't run it.**
- Check the [Reader V5 benchmark](https://github.com/praysimanjuntak/onesheet/blob/main/docs/ink.md#reader-v5) and credit it in [related work](related-work.md).

The older idea of confirming the 1-letter result on 0846A is **paused**.

Matthias also decides whether to post the [Discord draft](discord-draft.md). Never post it for him.

## Rules from Matthias
- Rent nothing without his yes to the price. No training on the Mac: a speed test froze it. Never touch CodeBot's Pod.
- Don't score, map or tune on 0841.
- The main blend is 50/50. 25% and 75% are extras. Never choose a blend using the test page.
- Don't edit the locked part of the plan (locked in commit `d31a027`). Add dated notes under "Later changes".
- Other Claude sessions share this repo. Stage only your own files, by name. Never use `git add -A`. Never delete or rewrite another session's files. Pull before you push. If anything conflicts, stop and ask him.
- When something important changes, update the Research section of [STATUS.md](../STATUS.md) (now, next, blocked, spent) and push it. Pull first. His project website reads that file.
- Use simple words, link sources, and write "not verified" when you can't confirm something.

## Step 1 details
**Target:** AUC **0.860** on w058 and **0.791** on w060, each within 0.002 ([Argus card](https://huggingface.co/ruiconte/argus-v3)).

It needs only standard Python packages, not the C++ build that slowed down Run 01. I estimate 1–3 GPU hours, under $1. CodeBot has since run step 1 on the Mac; its own notes are in [results/step-01](../results/step-01/README.md).

```bash
git clone https://github.com/ruiconte/ink-swarm && cd ink-swarm
git checkout 0adb666f1f6d079c74b36a5440538e144258cd18
pip install torch numpy zarr numcodecs scipy pillow requests safetensors
# download argus-v3.pth (273 MB) from huggingface.co/ruiconte/argus-v3, then:
sha256sum argus-v3.pth   # must be 2d887d2bffaadcefae1507bea269e04e1e79c47a6320cce6071d701b4089bbe3
python prep_1447.py w058 w060
python seg_eval.py --tta 8 --patch 256 --offs 0 \
  --segs pherc1447-w058-native,pherc1447-w058-native-rev,pherc1447-w060-native,pherc1447-w060-native-rev \
  argus3=argus-v3.pth
```

- The script makes both layer orders. The right one scores far above 0.5. The [1447 card](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces) says its models read the layers reversed.
- The code may need an older zarr version (below 3). Check this first, on the Mac.
- Data version used so far: 1447 dataset `7e4d9187`, Argus V3 `dc8eaad6`, Reader v2 labels `112fe71e`.

## What we know
- **Others came first.** [stichos](https://github.com/lucaswiman/stichos/blob/experiments/EXPERIMENTS.md) tested 1, 3, 10 and more letters. [Lilian Devarieux](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md) tested 0, 6–7 and 13. We add a strong model, letters from people, and a 50/50 blend at every count. The [plan](step2-plan.md) compares all three.
- **1447 is clean for Argus V3**, according to its author and its label list. So is 0841.
- **w058 and w060 are neighbouring layers**, typically 0.23 mm apart. We leave out about 5% of the training pixels to keep them separate.
- **Letters:** about 10 on w058 and 12 on w060, by eye. 0841 has 18.
- **Three checks are still open:** the Greek letter count, how the 1447 labels were made, and Argus's training logs.

- **Tephra v0 is the Run 01 model.** It's a practice model trained on one segment of PHerc. Paris. 4 with the settings from the Vesuvius Challenge [tutorial](https://scrollprize.org/tutorial5), using their [code](https://github.com/ScrollPrize/villa) and [data](https://scrollprize.org/data). **Steps 1 and 2 don't use it.** They use Argus V3. Its folder is still called `run-01`.

## Files
- **Step 3 plan (locked):** [step3-plan.md](step3-plan.md)
- **Step 2 plan (locked):** [step2-plan.md](step2-plan.md)
- **Harmful blends, exploratory:** [blend-harm-exploratory.md](blend-harm-exploratory.md)
- **Step 2 check, next options and prize view:** [step2-check.md](step2-check.md)
- **Checks behind it:** [earlier-checks.md](earlier-checks.md)
- **Research:** [history](history.md) · [training guide](training-guide.md) · [data](data.md) · [mistakes](mistakes.md) · [angles](angles.md) · [how we win](how-we-win.md)
- **Measurements:** [measurements/](measurements/)
- **To push from the Mac:** `~/scrolls/research/tools/push_research.sh "message" file1 file2`

The main copy is in `~/scrolls/research` on the Mac.
