# Earlier checks, 23 December 2026

Moved from START-HERE.md. The current plan is in [step2-plan.md](step2-plan.md); where they differ, the plan wins.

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

