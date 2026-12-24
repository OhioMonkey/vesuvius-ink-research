# Start here

**Status, 23 December 2026**
- **Step 1 is approved, up to $2.** It waits until Run 01 is finished and its Pod is terminated. Then Matthias sees the price and says yes before anything is rented.
- **Step 2 is waiting for a yes.** Nothing has been trained or spent on this idea yet. Run 01 is separate and has its own $4 limit.

> **Question: how many labeled letters does an ink model need before training on a new scroll helps, and is blending safer when there are only a few?**

**Matthias's prediction, written before any runs:** blending wins with 1 to 3 letters. Normal training wins with more.

## Has anyone measured this by number of letters? Partly.

| Who | Letters tested | Result | How ours differs |
|---|---|---|---|
| [stichos](https://github.com/lucaswiman/stichos/blob/experiments/EXPERIMENTS.md), the closest | 1, 3, 10 and about 50–100 | 1 letter was unreliable. 3 helped in all 7 areas. 10 gave most of the gain | Its letters came from another model's map, not a person. Weak starting model, Scroll 1 only, no blending in that test |
| [Lilian Devarieux](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md) (PR-41) | 0, 6–7 and 13 | Tiny gain in finding ink; letter shapes got worse | Older starting model, one 5-letter test page, no blending |
| [khj1222](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/15_loso_cross_scroll.md) | Counted area, not letters | Half the labels kept 89% of the gain | Older starting model, no blending |

**What still looks new:** a strong model, letters checked by a person, and original, normal and blend compared at each letter count. I found nobody who did that, but I can't prove nobody has.

## Earlier checks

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
The bar comes from the spread between 5 seeds, not a fixed number. Each seed also picks different letters. Full rules: [step2-plan.md](step2-plan.md).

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

## The plan

| Step | What | Runs | GPU hours | Cost | Approved? |
|---|---|---:|---:|---:|---|
| 1 | Reproduce Argus V3's two 1447 scores: 0.860 and 0.791 | 0 | 2–5 | Up to $2 | **Yes, after Run 01** |
| 2, full | 1, 3, 6 and all letters | 40 | 12–20 | $3.40–5.70 | No |
| 2, smaller | 1, 3 and all letters | 30 | 10–16 | $2.80–4.50 | No |
| 3 | One final test on 0841, planned after step 2 | – | – | – | No |

Hours and costs are my estimates at $0.284 an hour. **I suggest the smaller step 2**, because the full one could pass $5. It keeps all 5 seeds. If the winner changes between 3 letters and all, we can add 6 letters for about $1.

**0841 stays closed** until the final test.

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
