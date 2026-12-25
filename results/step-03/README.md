# Step 3: does too much training make blending harmful?

**All 46 runs finished on 25 December 2026. The prediction is wrong, and the opposite is confirmed.** The rules were [locked before any run](../../research/step3-plan.md). No score was looked at until all 46 runs were done, and nothing was changed after seeing scores.

> **Prediction:** With long training, blending the tuned model with its original becomes harmful, because averaging stops working.

| Question | Verdict | Why |
|---|---|---|
| The prediction | **Wrong** | From 500 to 8,000 steps the blend's gain over the original changed by -0.0044. The likely range is -0.0092 to +0.0003, which rules out a fall of 0.010 or more |
| The opposite: long training hurts normal tuning, and blending protects against it | **Confirmed** | From 500 to 8,000 steps normal tuning clearly fell (-0.0168), and the blend clearly rose against normal tuning (+0.0125) |

Only the expert-read page decides the verdicts. "Wrong" passed narrowly: the lower end of the range is -0.0092, and the rule's line is -0.010.

## Average scores on the expert-read page
AUC, averaged over 8 seeds, 3 training letters. The original Argus V3 scores 0.7955 here, with 37.4% false ink. Bold means the gain is clear by the locked rule.

| Steps | Normal: gain | Blend: gain | Blend against normal | Blend against halfway | Normal: false ink | Blend: false ink | Drift |
|---|---|---|---|---|---|---|---|
| 100 | **+0.0176** | **+0.0108** | **-0.0069** | **+0.0020** | 33.9% | 35.2% | 0.002 |
| 500 | **+0.0283** | **+0.0253** | -0.0030 | **+0.0112** | 31.9% | 32.3% | 0.012 |
| 2,000 | +0.0113 | **+0.0260** | **+0.0147** | **+0.0204** | 37.0% | 33.0% | 0.028 |
| 8,000 | +0.0114 | **+0.0209** | +0.0095 | **+0.0152** | 36.9% | 34.5% | 0.050 |

- **Normal tuning peaks at 500 steps** and then loses more than half its gain. Its false ink goes back to almost the original's.
- **The blend keeps its gain.** At 8,000 steps it is still clearly better than the original (+0.0209, all 8 seeds above zero) and clearly above halfway (all 8 seeds).
- **Averaging did not break.** Drift grew with every longer length, but the blend beat the average of its two parents in all 32 main runs.
- **Runs worse than the original:** normal tuning 3 of 32 (one each at 500, 2,000 and 8,000 steps), blend 1 of 32 (seed 6 at 500 steps, by 0.002).

## The second page
Shown only; it can't change the verdicts. The original scores 0.6780 there. Gains are small at every length (blend +0.002 to +0.014), and nothing changes clearly from 500 to 8,000 steps. By the same rules this page alone would say "wrong" for the prediction and "too close to call" for the opposite.

## Was 8,000 steps too long? (1447)
The check passed, so the 0846A runs went ahead. Trained on w058 and tested on w060: normal 0.7953, blend 0.8015 (original 0.7908). Trained on w060 and tested on w058: normal 0.8478, blend 0.8641 (original 0.8602).

## Side tests: hints only
2,000 steps, 3 seeds, expert-read page, no verdicts. The same seeds in the main test scored 0.8169 (normal) and 0.8331 (blend).

| Test | Normal AUC | Blend AUC |
|---|---|---|
| 1 letter | 0.7941 | 0.8095 |
| 10 letters | 0.8298 | 0.8260 |
| Wrong labels (moved 0.75 mm) | 0.7180 | 0.7968 |
| No letters (old scrolls only) | 0.8098 | 0.8032 |

- With wrong labels, normal tuning fell far below the original (0.7955), and the blend ended about level with it.
- With 10 letters, normal tuning and the blend are about equal.

**Blend mixes** (gain over the original, average of 8 seeds):

| Steps | 25% tuned | 50% tuned | 75% tuned |
|---|---|---|---|
| 100 | +0.0058 | +0.0108 | +0.0147 |
| 500 | +0.0154 | +0.0253 | +0.0298 |
| 2,000 | +0.0164 | +0.0260 | +0.0258 |
| 8,000 | +0.0127 | +0.0209 | +0.0212 |

## What this doesn't show
- **One scroll, one starting model.** All main runs tune Argus V3 on PHerc. 0846A with 3 letters.
- **8,000 steps is the longest length tested.** The blend's gain fell slightly from 2,000 to 8,000 steps (not clearly), so a fall at much longer lengths isn't ruled out.
- **Side tests have 3 seeds** and no verdicts.
- 0846B was not used. 0841 stayed closed.

## Files
- [Every run](all_runs.md), also as `all_runs.json`.
- `analysis.json`: the locked analysis, with per-seed numbers, bars and redraws.
- `tiny_test.json`, `repeat_test.json`, `overtraining_check.json`, `original.json`, `setup.log`, `run.log`, `packages.txt`.
- `SHA256SUMS`: all 402 result files. The Mac copy matched the Pod before the Pod was terminated. Weights and score maps are on the Mac in `~/scrolls/step-03/runs` (8.1 GB), not in this repo.

## Cost
$3.93 of the $5 limit, by the balance ($25.8094 to $21.8782). One RTX PRO 4000 Pod for about 6.8 hours. A last small charge may still arrive.
