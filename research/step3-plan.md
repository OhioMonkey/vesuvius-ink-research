# Step 3 plan: does too much training make blending harmful?

> **PROPOSED, NOT LOCKED.** 24 December 2026. It locks when Matthias says yes and the "Before locking" list is done. Nothing is rented, and no step 3 runs have been done. 0841 stays closed.

## Question
When does blending a fine-tuned ink detection model with its original make it worse instead of better?

## Matthias's prediction
**Written 24 December 2026, before any step 3 runs:**
> "Too much training makes blending hurt the most. The longer the model trains on a few letters, the further it drifts from the original, so averaging the two stops working."

**He made it after seeing step 2's main results.** The [exploratory look](blend-harm-exploratory.md) at harmful blends had not been reported to him yet. Step 2 didn't test longer training: it used 500 steps, with extra scores at 100 and 250.

**The opposite possibility:** longer training hurts normal tuning even more. Then blending looks better next to normal tuning, not worse.

Both can be true at once: the blend can fall below the original and still beat normal tuning. So we judge them separately.

## Main test: training length
- **Lengths:** 100, 500, 2,000 and 8,000 steps. Step 2 used 500, so these run from a fifth of it to 16 times it.
- **Letters:** 3, a "few". Each seed uses the same 3 letters at all four lengths.
- **Seeds:** 8. That's 4 × 8 = **32 runs**.
- Each length is its own run, with step 2's learning-rate curve stretched to fit. Everything else stays as in step 2, including half of each batch from old scrolls.
- **At each length we score** the original, normal tuning and the 50/50 blend.
- **Drift:** the size of the weight change, divided by the size of the original's weights. In two step 2 runs I measured, it was about 1.4% and 1.7%.

## What we measure
AUC, averaged over the two test pages. Each page is also shown alone, with false ink.

| Name | Meaning |
|---|---|
| **Against the original** | Blend minus original. Below zero is harmful |
| **Against normal** | Blend minus normal tuning. Below zero is harmful |
| **Against halfway** | Blend minus the average score of its two parents. Below zero means averaging itself stopped working |

The third one matters. A blend can be bad just because the tuned model is bad. The prediction says the *averaging* breaks. In step 2 the blend beat halfway in all 30 runs.

## Verdicts, decided in advance
**"Clearly"** means step 2's rule, for 8 seeds: the average is beyond 0.67 × the spread between seeds, and it keeps its direction in at least 95% of 1,000 letter redraws.

| Verdict | What must happen |
|---|---|
| **Right** | All three: (1) from 500 to 8,000 steps, the blend clearly falls against the original; (2) at 8,000 it is clearly worse than the original; (3) at 8,000 it is clearly below halfway. Average drift must also grow with each longer length |
| **Partly right** | (1) and (2) happen, but not (3), or drift doesn't keep growing. Long training made the blend harmful, but not because averaging broke |
| **Wrong** | From 500 to 8,000 steps the blend clearly rises against the original, or the likely range rules out a fall of 0.008 or more |
| **Too close to call** | Anything else |

**The opposite possibility, judged separately:**

| Verdict | What must happen |
|---|---|
| **Confirmed** | From 500 to 8,000 steps, normal tuning clearly falls, and the blend clearly rises against normal tuning |
| **Not confirmed** | The blend clearly falls against normal tuning, or the likely range rules out a rise of 0.008 or more |
| **Too close to call** | Anything else |

"Likely range" means the 90% range, using whichever is wider: seeds or letter redraws.

**"The most" can't be proven here.** The main test shows whether long training hurts blending. Comparing it with other causes rests on small side tests, so that part can only be a hint.

## Smaller side tests
All at 2,000 steps, with 3 seeds, compared with the same seeds in the main test. Hints only, with no verdicts.

| Test | Change | Runs |
|---|---|---|
| Fewer letters | 1 instead of 3 | 3 |
| More letters | 10 instead of 3 | 3 |
| Wrong labels | The 3 training letters are moved 0.75 mm sideways | 3 |
| No letters | Old scrolls only, to see what that training does alone | 3 |
| Blend mix | 25% and 75%, scored for the 32 main runs | 0 |

At 0.75 mm, 23–32% of the moved paint still lands on real ink, so these labels are mostly wrong, not completely wrong. Test labels are never moved.

## Runs, time and cost

| Part | Runs | Hours | Cost |
|---|---|---|---|
| Main test | 32 | 4.5 | $2.60 |
| 25% and 75% mixes | 0 | 0.8 | $0.47 |
| Side tests | 12 | 1.4 | $0.78 |
| Setup, copying, checks | | 0.7 | $0.40 |
| **Total** | **44** | **about 7.4** | **about $4.25** |

This uses step 2's measured speed and price: 500 steps in 78 seconds, 23 seconds per scored map, and $0.577 an hour. The GPU is the same as in step 2, an RTX PRO 4000: $0.57 an hour plus about $0.007 for the disk, low stock at 3:19 PM on December 24. If it sells out, we show a new price first.

- **Order:** main test first, then side tests, then mixes. If money gets tight, the last parts are dropped, never the main test.
- **Time the first seed.** Stop and ask Matthias if the whole plan would pass $4.50. Never go over $5.
- The forgetting check on old scrolls isn't included. It would add about $0.36 per page and wouldn't fit safely.

## Pages (PHerc. 0846A)
- **Test page 1:** the Chens' prize sheet, lines 2 and 3: 20 letters read by papyrologists. Line 1 isn't approved, so it's left out.
- **Test page 2:** sheet `abf2_20261029c`: 15 shapes. It isn't near the other sheets. No expert has approved them, so the result is always shown separately too.
- **Training:** letters from sheets `20260927134928` and `20261012073244`. Seeds can share letters, because there aren't enough for separate sets.

### Known mistakes in the practice sheets
Jeff Chen warns of early experiments and "unfixed sheet switches" ([HercuLabels](https://github.com/Dreamskid/herculabels)).
- **Jumps:** neighbouring points should be about 20 voxels apart. Six sheets have jumps of 86 to 240, which suggests a tear or a switch. Our two training sheets and both test pages stay under 27. A smooth sheet can still be on the wrong layer, so this doesn't catch everything.
- **Same papyrus twice:** many practice sheets overlap the prize sheet. For one, 85% of its checked area is within 23 voxels. For our two training sheets it's 5% and 16%.

**Rules:** use only the smooth sheets. Drop any letter within 23 voxels of a test page. Use each piece of papyrus once. Drop letters in areas the authors marked as assumed.

**So far:** of 45 shapes on the two training sheets, 23 pass the first three rules. The "assumed" areas still have to be removed by hand. Every dropped letter and its reason will be listed before any run.

## Smallest change we can show
Using step 2's noise with 3 letters, for a change we'd catch 8 times out of 10:
- **Harm at one length:** 0.006 to 0.008 against the original.
- **Change between two lengths:** 0.008 to 0.012 against the original, and 0.008 to 0.013 against normal.

Long training may be noisier than step 2, so the real limits could be worse. This test is for big effects.

## Labels and what we may publish
- **1447 labels:** [CC BY-NC 4.0](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces). Share with credit, not for commercial use.
- **0846A labels:** MIT in the [authors' repo](https://github.com/jeff-j-chen/HercUeNet), but the converted HercuLabels files are CC BY-NC 4.0. We use those, so we follow the stricter one.
- **We can publish** our own code, scores and write-up, with credit. Label images, or files made from them, keep the non-commercial licence.
- **Not verified:** whether tuned weights may be released under a permissive licence, which a [Progress Prize](https://scrollprize.org/prizes) asks for. Ask the organizers. This isn't legal advice.

## Limits
- One scroll. Its labels were drawn while looking at another model's maps, so they favour ink that models can already see.
- Drift and training length grow together, so this test can't prove drift is the cause.
- With 3 letters, 8,000 steps repeats the same patches many times. That's the point, but real users may never train that long.

## Before locking
1. Matthias's yes to this plan.
2. The final letter list, with at least 10 clean letters and the reason for each one dropped.
3. Cut the pages out of the scan. Check the layer order on a practice sheet, never on a test page.
4. Commit the seeds, letter lists and code.
5. Show the GPU, price, time and total again, and get his yes to rent.

---

## Later changes
None yet.
