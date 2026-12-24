# Step 2: how many letters are enough?

**All 30 runs finished on 24 December 2026. The prediction is half right.** The rules were [locked before any run](../../research/step2-plan.md), and nothing was changed after seeing scores.

> **Prediction:** Blending wins with 1 to 3 letters. Normal training wins with more.

| Half | Result | Average difference in AUC | Bar | Redraws above zero (needs 95%) |
|---|---|---|---|---|
| Few letters: blend beats normal | **Passes** | +0.0059 | 0.0051 | 98.5% |
| All letters: normal beats blend | **Can't tell** | +0.0044 | 0.0008 | 90.0% |

With all letters, normal beat the blend in all 5 seeds. But it depended too much on which test letters were counted, so it fails the locked rule.

## Average scores
AUC is averaged over both pages and 5 seeds. The original Argus V3 scores 0.8255, with 32.6% false ink.

| Letters | Normal: gain | Real gain? | Blend: gain | Real gain? | Normal: false ink | Blend: false ink | Is blending safer? |
|---|---|---|---|---|---|---|---|
| 1 | -0.0026 | No | **+0.0090** | Yes | 31.7% | 29.0% | **Yes** |
| 3 | **+0.0141** | Yes | **+0.0143** | Yes | 28.5% | 28.8% | No |
| All | **+0.0212** | Yes | **+0.0168** | Yes | 26.1% | 27.8% | No |

- **How many letters are needed?** By the locked rule, training helps from 1 letter, but at 1 letter only with the blend.
- **Is blending safer?** Only at 1 letter. At 3 letters its worst seed was better, but its false ink was slightly higher (28.8% against 28.5%).

## Every run
[All 30 runs, including the bad ones](all_runs.md). Runs that ended up worse than the original:

| Letters | Normal | Blend |
|---|---|---|
| 1 | 7 of 10 | 3 of 10 |
| 3 | 2 of 10 | 0 of 10 |
| All | 0 of 10 | 0 of 10 |

## Noticed afterwards
These were not locked tests, so treat them as hints.
- **The blend's win comes from 1 letter.** There it leads by 0.0117. At 3 letters the two are tied (0.0002).
- **Which letter you get matters a lot.** Normal training on one letter ranged from -0.027 to +0.032 on w060.

## Extras
Average AUC. These can't replace the main test.

| Letters | 25% normal | 50% (main) | 75% normal | Normal | Stopped at step 100 | Stopped at step 250 |
|---|---|---|---|---|---|---|
| 1 | 0.8332 | 0.8346 | 0.8306 | 0.8229 | 0.8258 | 0.8219 |
| 3 | 0.8348 | 0.8398 | 0.8412 | 0.8396 | 0.8343 | 0.8389 |
| All | 0.8356 | 0.8423 | 0.8459 | 0.8467 | 0.8410 | 0.8439 |

## Limits
- One scroll, and its two pages are neighbouring layers. The answer may not fit other scrolls.
- Only 10 and 12 letters, outlined by eye. A Greek reader hasn't checked them.
- The gains are small. The maps look similar to the original's, and higher AUC doesn't prove the letters are easier to read.
- With all letters, seeds only change the training randomness, so those 5 scores are naturally close together.
- 0841 was not used.

## Checks
- Baseline on the same Pod: 0.8598 and 0.7914, matching Argus V3. The tiny test passed 16 of 16.
- All 282 files on the Mac matched the Pod by SHA-256, and all 30 runs opened, before the Pod was terminated.
- The original, normal and blend AUCs (62 maps) were recalculated with a second, exact method: the biggest difference was 0.000002. The extras were not recalculated.

## Files
`analysis.json` (locked analysis), `all_runs.json` and `all_runs.md` (every run), `seed1_maps_*.png` (seed 1, chosen because it is the first), logs, `packages.txt`, `SHA256SUMS`. The trained models and full maps (5.1 GB) stay on the Mac in `~/scrolls/step-02/runs`.

Credits: [Argus V3](https://huggingface.co/ruiconte/argus-v3) by ruiconte (MIT); [1447 surfaces and labels](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces) by YoussefMoNader (CC BY-NC 4.0); [Reader v2 labels](https://huggingface.co/datasets/domenicor046/reader-v2-labels) by domenicor046.
