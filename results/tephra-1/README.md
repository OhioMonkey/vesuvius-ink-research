# Tephra v1, stage 1: did not pass

**Finished 24 December 2026.** Cost $1.49 of the $3 limit. The Pod is terminated.

## Short answer
- **There is no Tephra v1 yet.** The averaged model scored the same as Argus V3: 0.8253 against 0.8255.
- **The new scrolls (1667 and Paris 4) didn't show a gain.** The control runs without them did just as well.
- **Stage 2 has not started.** Under the plan, we stop here.

## Every run
AUC says how well a model ranks ink above blank: 0.5 is guessing, 1.0 is perfect. False ink is the share of blank papyrus marked as ink when 80% of the real ink is found. Both are averages of pages w058 and w060 of scroll 1447.

| Model | AUC | Change from Argus V3 | False ink |
|---|---|---|---|
| **Argus V3** (start) | **0.8255** | | **32.6%** |
| New scrolls, seed 1 | 0.8248 | -0.0007 | 32.9% |
| New scrolls, seed 2 | 0.8256 | +0.0001 | 32.0% |
| New scrolls, seed 3 | 0.8239 | -0.0016 | 32.6% |
| **New scrolls, averaged** (the candidate) | **0.8253** | **-0.0002** | **32.3%** |
| Control, seed 1 | 0.8234 | -0.0021 | 34.3% |
| Control, seed 2 | 0.8288 | +0.0033 | 33.3% |
| Control, seed 3 | 0.8253 | -0.0002 | 33.7% |
| Control, averaged | 0.8268 | +0.0013 | 33.6% |

Scores for each page are in `analysis.json`.

## The locked pass rule
| Rule | Needed | Got | Result |
|---|---|---|---|
| 1. Big enough | +0.0060 (3 times the seed spread of 0.0020) | -0.0002 | **Fail** |
| 2. Holds in letter redraws | 95% | 46% | **Fail** |
| 3. Normal runs beat Argus V3 on average | Above 0 | -0.0007 | **Fail** |
| 4. No extra false ink | 32.6% or less | 32.3% | Pass |

**Did the new scrolls help?** Not shown: new minus control is -0.0015, above zero in 38% of redraws.

## Why it failed
- **What we know:** 8,000 more steps moved the scores by less than the difference between lucky and unlucky seeds. Averaging didn't fix that.
- **Not just bad luck with letters:** the candidate's likely range is -0.0062 to +0.0058, and the bar was +0.0060. A small gain below the bar is still possible. This range was worked out afterwards and only covers these two pages.
- **Likely reason, not proven:** Argus V3 had already learned most of what this data offers. It trained on all 6 old scrolls, and one of its four runs used 1667 and Paris 4.

## Noticed afterwards, not proof
- The new-scroll models marked less blank papyrus as ink than the control (32.3% against 33.6%). No rule for this was set in advance.
- An extra blend, half the averaged model and half Argus V3, got 0.8275 (+0.0020) and 32.0% false ink. It was above zero in 90% of redraws. It's under the bar and wasn't the candidate, so it doesn't count as a pass.

## Checks
- The tiny test passed 47 of 47 checks before training, and all six runs finished without errors.
- All 45 output files matched the Pod by SHA-256, and every map and loss file has valid numbers.
- The training script on the Pod is the locked one. The analysis script is unchanged since the lock.
- **One change from the locked setup:** the old scrolls were downloaded side by side with a separate seed each, so the random blocks differ from what the locked script would pick. This was before any training or score.
- 0846B has not been scored. **Update, 25 December:** it is no longer the final test, and we don't call it blind.

## Files
Model weights and maps are on the Mac in `~/scrolls/tephra-v1/runs` (1.3 GB, not on GitHub). `SHA256SUMS` has their fingerprints.

**Credit:** fine-tuned from [Argus V3](https://huggingface.co/ruiconte/argus-v3) by ruiconte (MIT), built from Reader V3 by Domenico Russo (MIT). Scans: Vesuvius Challenge (CC BY-NC 4.0).
