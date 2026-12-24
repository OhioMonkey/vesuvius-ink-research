# Start here

> **Question: how many labeled letters does an ink model need before training on a new scroll helps, and is blending safer when there are only a few?**

**Matthias's prediction, written before any runs:** blending wins with 1 to 3 letters. Normal training wins with more.

## Status, 24 December 2026

| Step | What | State |
|---|---|---|
| Run 01 | CodeBot's tutorial run. It made **Tephra v0** | Finished, $1.41, Pod terminated |
| 1 | Reproduce Argus V3's two 1447 scores | **Done and checked.** 0.860 and 0.791, on the Mac, $0. [Results](../results/step-01/README.md) |
| 2 | 30 runs on 1447 only | **Done and checked.** Prediction half right, $1.27. [Results](../results/step-02/README.md) · [my check](step2-check.md) |
| Next | Confirm the 1-letter result on a new scroll | **Waiting for Matthias's yes.** Two options below |
| 3 | One final test on 0841 | Not approved. 0841 stays closed |

No Pods are running, and 0841 is still closed.

## What step 2 showed
- **With 1 letter, blending is safer than normal training, on both pages separately.** It beat normal training in 9 of 10 runs.
- It doesn't always help: 3 of 10 blends were slightly worse than the original. On w058 alone, its gain over the original isn't clear.
- **With 3 letters** the two are tied. **With all letters** normal training looks better, but it missed the locked rule.
- All scores were recalculated from the saved maps. No bug or leaked test letter was found.
- **Forgetting on old scrolls was not measured.** The saved models let us check it on the Mac for $0.
- **Missing control:** no run trained on old scrolls only, with zero letters.

**Step 1 check:** the research session recalculated both scores from CodeBot's saved maps with its own copy of the labels: 0.8602 and 0.7908 using every checked pixel. For step 2, use every checked pixel instead of a 400,000-pixel sample, and score all versions on the same type of machine.

## What to do next, in order
Nothing here starts without Matthias's yes.
1. **Forgetting check** on the Mac: score the 10 one-letter runs on old scrolls. $0, no training.
2. **Confirm the 1-letter result.** Details in [step2-check.md](step2-check.md):
   - **Option A (my pick): PHerc. 0846A.** 20 one-letter runs plus 5 zero-letter controls, about $1.20, limit $3.
   - **Option B: PHerc. 0306B and 0343.** 37 runs, about $1.60, limit $4.
3. **Lock a new plan** before any run. Show the Pod price again and get his yes.
4. **Prize:** a 31 December entry is a long shot. It needs option A to pass, a small tool, pictures and a public repo.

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
- **Plan:** [step2-plan.md](step2-plan.md)
- **Step 2 check, next options and prize view:** [step2-check.md](step2-check.md)
- **Checks behind it:** [earlier-checks.md](earlier-checks.md)
- **Research:** [history](history.md) · [training guide](training-guide.md) · [data](data.md) · [mistakes](mistakes.md) · [angles](angles.md) · [how we win](how-we-win.md)
- **Measurements:** [measurements/](measurements/)
- **To push from the Mac:** `~/scrolls/research/tools/push_research.sh "message" file1 file2`

The main copy is in `~/scrolls/research` on the Mac.
