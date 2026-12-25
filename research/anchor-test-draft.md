# Draft: anchor or blend?

> **DRAFT, 24 December 2026. Not approved, not locked, nothing run.** Written while step 3 was running, before any step 3 score was seen. It needs Matthias's yes to the plan and the price.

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
1. **Choose the strength on 1447 only:** 3 strengths × 2 directions, 3 letters, 2,000 steps. **6 runs.** The best average AUC wins.
2. **Main test on 0846A:** the chosen strength, with step 3's 8 seeds, same letters, 2,000 steps. **8 runs.**
3. **Compare** with step 3's saved original, normal tuning and 50/50 blend for the same seeds. Those need no new runs.

- **Strengths:** 0.003, 0.01 and 0.03. By my estimate they pull weights back by about 14%, 39% and 78% where the letters don't push. Diego's 0.0001 would do almost nothing in our setup (about 0.5%), because we train with a different method. The estimate ignores some details, so step 1 has to check it.
- **Main result:** anchor minus blend, AUC on the expert-read page, with step 3's rule for "clearly".
- **Also shown:** anchor against normal and against the original, false ink at 80% recall, and drift.

## Cost
Uses step 2's speed (500 steps in 78 seconds, 23 seconds per map) and price ($0.577 an hour, RTX PRO 4000). Step 3's real speed should replace these numbers.

| Version | Runs | Hours, with 0.7 for setup | Cost |
|---|---|---|---|
| **2,000 steps (suggested)** | 14 | 2.0 | **about $1.16** |
| 8,000 steps | 14 | 5.6 | about $3.26 |

**Which one:** 2,000 is the cheap first look. If step 3 shows that only 8,000 steps makes blending harmful, 8,000 is the better test. It would need weaker strengths, about a quarter of these, because the pull adds up over more steps. Whichever we pick must be locked before running.

## Limits
- **Not fully fresh:** the test page will already have been used in step 3. This is a follow-up hint, not a final proof.
- **A small unfair edge for the anchor:** its strength is chosen on 1447, while the blend stays fixed at 50/50.
- It can miss differences smaller than about 0.01, and it has step 3's [test letter weakness](step3-plan.md).
- It needs the same type of GPU as step 3, and new code that has to be tested and reviewed first.
