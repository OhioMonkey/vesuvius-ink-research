# Anchor test plan: anchor or blend?

> **LOCKED** on 25 December 2026, before any anchor run. **Waiting for Matthias's yes to the plan and the price.** Nothing is rented and no code is written yet. Later changes go only in the list at the end. 0841 stays closed, and 0846B is not used.
>
> The ideas, the strengths and the test were written on 24 December while step 3 was running, before any step 3 score was seen. The cost, the verdicts and the rules below were added on 25 December, after [step 3's results](../results/step-03/README.md) were seen.

## The two ideas
Both try to keep a tuned model close to its original.

| | Blend (ours) | L2 anchor (Diego Lescano's study) |
|---|---|---|
| When | After training | During training |
| How | Average the two models, half and half | Add a penalty that grows as the model moves away from the original |
| Like | Walking freely, then going halfway back | Walking with a rubber band tied to the start |
| What it pulls back | Every change by the same share | Mostly the changes the letters don't strongly ask for |
| Extra training | None | None, but someone must choose the band's strength, which takes test runs |
| Change it later? | Yes, any mix from the same run | No, a new strength needs a new run |

## What is known
- **[Diego's study](https://github.com/dlescanogithub/vesuvius-stos-9um-study) doesn't show that the anchor helped.** Phase 4 added it together with a lower learning rate, new targets, a new loss and more ([report](https://github.com/dlescanogithub/vesuvius-stos-9um-study/blob/main/reports/PHASE4_REPORT.md)). There is no run with only the anchor removed, and we found no blend with the original.
- **[Li and others, 2018](https://arxiv.org/abs/1802.01483)** (images): the anchor always beat ordinary tuning, and helped more when there was less training data.
- **[WiSE-FT](https://arxiv.org/abs/2109.01903)** (images): blending did better than several alternatives, including this kind of penalty, when the test images differed from the training ones.
- We haven't found this comparison for ink detection. The search was short.

## Question
With 3 letters and the same training, does an anchor do better or worse than a 50/50 blend?

## Test
1. **Choose the strength on 1447 only:** 3 strengths × 2 directions (w058 to w060, and back), 3 letters, 2,000 steps. **6 runs.** The strength with the best average AUC over the two directions wins. If two are within 0.0005, the weaker one wins.
2. **Main test on 0846A:** the chosen strength, with step 3's 8 seeds, the same 3 letters per seed, 2,000 steps. **8 runs.**
3. **Compare** with step 3's saved original, normal tuning and 50/50 blend for the same seeds. Those need no new runs.

- **Length: 2,000 steps.** In step 3 this is where the blend led normal tuning the most (+0.0147), so it is the hardest length for the anchor to match. Blending never became harmful, so the 8,000-step version is dropped.
- **Strengths:** 0.003, 0.01 and 0.03. By my estimate they pull weights back by about 14%, 39% and 78% where the letters don't push. Diego's 0.0001 would do almost nothing in our setup (about 0.5%), because we train with a different method. The estimate ignores some details, so step 1 has to check it.
- **Everything else is step 3's:** same starting model, letters, seeds, training settings, pages and scoring.
- **Also shown:** anchor against normal and against the original, false ink at 80% recall, drift, and all 14 runs, including the bad ones.

## Verdict, decided in advance
**Anchor minus blend, AUC on the expert-read page, 8 seeds. Only this decides.** "Clearly" is step 3's rule: the average is beyond 0.67 × the spread between seeds, and it keeps its direction in at least 95% of 1,000 letter redraws.

| Verdict | What must happen |
|---|---|
| **Anchor is better** | Anchor minus blend is clearly above zero |
| **Blend is better** | Anchor minus blend is clearly below zero |
| **Too close to call** | Anything else. The likely range (90%) is shown |

The second page is shown separately and can't change the verdict.

## Rules
- **Blind:** during the runs, only "strength chosen" is shown, not a score. Scores are looked at when all 14 runs are done.
- **Strength choice is final** once made on 1447. No 0846A score can change it.
- **One Pod at a time**, one RTX PRO 4000, the same type as step 3. If it is sold out, we show a new price first.
- **Money limit: $2.** If the run's own estimate passes $2, it stops and we ask Matthias.
- **Before renting:** the anchor code is written, tested on the Mac, and passes a tiny test on the Pod (strength 0 gives exactly step 3's normal run for the same seed; a huge strength leaves the model unchanged).
- **A run with NaN values** is kept and reported as failed.

## Cost
Uses step 3's measured speed on the same GPU: 2,000 steps train in 294 seconds, a full 0846A run took 381 seconds, a 1447 run about 335 seconds, at about $0.58 an hour with disks.

| Part | Runs | Hours | Cost |
|---|---|---|---|
| Choose the strength (1447) | 6 | 0.6 | $0.32 |
| Main test (0846A) | 8 | 0.85 | $0.49 |
| Setup, tiny test, copying, checks | | 0.7 | $0.41 |
| **Total** | **14** | **about 2.1** | **about $1.22** |

The draft said $1.16, from step 2's speed.

## Limits
- **Not fully fresh:** the test page will already have been used in step 3. This is a follow-up hint, not a final proof.
- **A small unfair edge for the anchor:** its strength is chosen on 1447, while the blend stays fixed at 50/50.
- It can miss differences smaller than about 0.01, and it has step 3's [test letter weakness](step3-plan.md).
- It needs the same type of GPU as step 3, and new code that has to be tested and reviewed first.
- **The blend's scores are already known.** Step 3 showed them before this plan was locked. The strengths and the test were written before that, and the verdict rule is fixed here.

## Changes after locking
None.
