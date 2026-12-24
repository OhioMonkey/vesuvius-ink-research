# Start here

**Status, 23 December 2026: plan ready, waiting for Matthias's yes.** Nothing has been trained or spent on this angle.

> **Question: can blending help a strong ink model learn a few letters from a new scroll without making it worse?**

**My updated advice: a careful yes, but only to the cheap first test (about $3).** The new search made the idea weaker. Someone has already blended weights this way, and on the new scroll the blend scored *lower* than normal fine-tuning.

## Your 5 checks

### 1. Did Argus V3 or Reader V3 train on 1447 or 0841? No.
- **Reader V3:** neither scroll is in its [training settings](https://github.com/DomRusso2/reader-v3/blob/main/train_config.json) or its [list of 70 labelled segments](https://huggingface.co/datasets/domenicor046/reader-v2-labels). I checked both.
- **Argus V3:** its author says both were [never used for training or selection](https://huggingface.co/ruiconte/argus-v3). It started from Reader V3 and used the same 70 segments. I couldn't check its training logs, because I didn't find them published.
- **Small warning:** both scrolls are popular tests, so people already know which models do well on them.

### 2. Do w058 and w060 touch? Almost nowhere, and not at the checked letters.
I measured the [published surfaces](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces):

| | Distance |
|---|---|
| Typical gap between the pages | 26 voxels (0.23 mm) |
| Closest points anywhere | Under 1 voxel, so the traced pages meet in rare spots |
| Closest checked areas | 14 voxels (0.12 mm) |

They are neighbouring layers, not far-apart pages. The model reads 17 layers at a time, so a few inputs could overlap. **Fix:** leave out training pixels within 23 voxels of the other page's checked area. That removes about 5%. [Numbers](measurements/1447-distance.txt)

### 3. What counts as a real gain?
We compare three things on the same pixels:
- **A. Original:** unchanged Argus V3
- **B. Normal:** fine-tuned Argus V3
- **C. Blend:** part A, part B

Use **5 seeds**, not 3. Then **bar = 0.95 × the spread (standard deviation) of the gain between seeds**. This is a standard one-sided 95% test for 5 runs.

- C must beat A by more than its bar, *and* beat B by more than its bar.
- The gain must also survive redrawing the test letters at random: at least 95% of redraws stay above zero. Seeds alone don't show whether we got lucky with the letters.
- False ink on blank papyrus must not rise by more than its own seed bar.

For scale: a similar fine-tune had a seed spread of about 0.005 to 0.007 AUC ([PR-48](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md)). That would put the bar near 0.005 to 0.006. We'll use our own number.

### 4. Is 0841 enough for the final test? Only for a big gain.
- It has **18 checked letters**: 7, 6 and 5. We'd train on 5 and test on **13**, because two pages nearly touch and must stay together.
- My rough estimate: 13 letters can reliably show a gain of about **0.03 AUC**, but not 0.01. This comes from only three data points.
- **Locked rule:** no 0841 scores, maps or tuning until the end. We choose the blend on 1447 only. My old plan reproduced 0841 scores in week 1; I removed that.
- **To be open:** I've already seen the 0841 label shapes and other people's published scores.
- **Possible extra test:** 0846B has [140 traced letters](https://github.com/daviddemeij/pherc0846b-wsmv3-herculabels), but only 26 are confirmed or verified. They were also traced over Reader V3's own maps, so they favour similar models. Useful as support, not as the main test.

### 5. Has anyone tried blending? Yes.

| Who | What they did | Result |
|---|---|---|
| [Jonathan8520](https://github.com/Jonathan8520/vesuvius-3d-ink-labels/blob/main/docs/report.md) | **Closest to ours.** 3D model tuned on 0846A, half-and-half blend, tested on 0846B | Normal +7.9 points, blend +6.1. The blend was safer on 0841 |
| [andreBurnt](https://github.com/andreBurnt/stos-9um-3d-ink) | Half-and-half blend of a 3D model | Didn't replace the normal version |
| [greenbrettmichael](https://github.com/greenbrettmichael/vesuvius-3d-ink) | 35/65 blends of tuned Argus V3 and Reader V3 | Used in their system. I found no test of the blend alone |
| [ScribblePU](https://github.com/DomRusso2/scribble-pu) | Half-and-half blend with Reader V3 | Less false ink than full tuning |
| [Argus V3](https://huggingface.co/ruiconte/argus-v3) | Average of 4 fine-tunes | Beat Reader V3 on five pages |
| [inkbench](https://github.com/Alex55288/inkbench) | Average of checkpoints from one run | Average precision 0.79 → 0.85 |

**What still looks new:** a flat-page reader, only a few letters from the target scroll, several seeds, and all three versions compared. I found nobody who did all four, but I can't prove nobody has.

## The plan, if you say yes

| Step | What | GPU hours | Cost |
|---|---|---:|---:|
| 1 | Reproduce Argus V3 on **1447 only**: 0.860 and 0.791 | 4–6 | $1–2 |
| 2 | Tune on one 1447 page and test on the other, both ways, 5 seeds: 10 runs. Blend at 25, 50 and 75% | 8–10 | $2–3 |
| 3 | Only if step 2 passes: repeat with 3 letters, plus one check with letters in the wrong place | 10–12 | $3–4 |
| 4 | Lock everything. Test once on 0841 with 5 seeds | 6–8 | about $2 |

**Total:** 28–36 hours, $8–11. Costs are my estimates at $0.284 an hour. Keep $15 aside.

**How we pick the blend:** choose the best amount in one direction (w058 → w060) and score it in the other, then swap. That way we don't grade the blend on the page that picked it.

**Stop after step 2 if:**
- **Neither B nor C beats A:** letters don't help. Switch to "fewer false letters".
- **B beats C:** blending isn't needed for the new scroll. Tell the community, and don't open 0841 for this idea.

**My guess:** about 1 in 4 that the blend wins everything. Before this search I said 1 in 3.

## Basics to remember
1. **AUC** measures how well ink is told from blank: 0.5 is guessing, 1.0 is perfect.
2. **A seed** is the random start of a run. Different seeds give different scores.
3. **Unmarked papyrus isn't always blank.** Treating it as blank can ruin training ([ScribblePU](https://github.com/DomRusso2/scribble-pu)).
4. **0009B and 0500P2 aren't new** to Reader V3 or Argus V3 ([labels](https://huggingface.co/datasets/domenicor046/reader-v2-labels)).
5. **Prizes favour useful tools**, not standalone tests ([rules](https://scrollprize.org/prizes)).

## 5 questions for the Discord
1. Has anyone compared original, tuned and blended Reader V3 or Argus V3 on a new scroll?
2. How were the 1447 labels for w058 and w060 made, and did any ink model help draw them?
3. Are there more human-checked letters for 0841, or letters traced without looking at a model's map?
4. Which scrolls were used to train Hecate and ink_canonical_2um?
5. Would a "trace a few letters, get a safely tuned model" tool help you?

## The other files
[history](history.md) · [training guide](training-guide.md) · [data](data.md) · [mistakes](mistakes.md) · [angles](angles.md) · [how we win](how-we-win.md)
