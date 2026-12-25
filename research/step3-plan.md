# Step 3 plan: does too much training make blending harmful?

> **LOCKED** on 24 December 2026, before any step 3 run. Matthias approved it the same day, with changes that are included here. Later changes go only in the list at the end. Nothing is rented. 0841 stays closed.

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
- **Letters:** 3, a "few". Each seed uses the same 3 letters at all four lengths. Every patch of papyrus around them has the same chance of being picked, whichever sheet it's on.
- **Seeds:** 8. That's 4 × 8 = **32 runs**.
- Each length is its own run, with step 2's learning-rate curve stretched to fit. Everything else stays as in step 2, including half of each batch from old scrolls.
- **At each length we score** the original, normal tuning and the 50/50 blend.
- **Drift:** the size of the weight change, divided by the size of the original's weights. In two step 2 runs I measured, it was about 1.4% and 1.7%.

### Is 8,000 steps really too long?
Checked first on the Pod, using **1447 only**, never 0846A:
- Train 8,000 steps with step 2's seed 1 and the same 3 letters, once in each direction (w058 to w060, and w060 to w058).
- **Passes** if normal tuning's average AUC is at least 0.010 lower than the same two runs at 500 steps, which averaged 0.8388.
- **If it fails,** no 0846A run starts. We save the files, terminate the Pod, and ask Matthias about a longer length and its new price.

## What we measure
**AUC on the expert-read page. Only this page decides the verdicts.** The second page is shown separately and can't change them. False ink is shown for both.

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
| **Wrong** | From 500 to 8,000 steps the blend clearly rises against the original, or the likely range rules out a fall of 0.010 or more |
| **Too close to call** | Anything else |

**The opposite possibility, judged separately:**

| Verdict | What must happen |
|---|---|
| **Confirmed** | From 500 to 8,000 steps, normal tuning clearly falls, and the blend clearly rises against normal tuning |
| **Not confirmed** | The blend clearly falls against normal tuning, or the likely range rules out a rise of 0.010 or more |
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

To save money, side tests and extra mixes are scored on the expert-read page only.

At 0.75 mm, 23–32% of the moved paint still lands on real ink, so these labels are mostly wrong, not completely wrong. Test labels are never moved.

## Runs, time and cost

| Part | Runs | Hours | Cost |
|---|---|---|---|
| Is 8,000 steps too long? (1447) | 2 | 0.7 | $0.41 |
| Main test | 32 | 4.5 | $2.61 |
| 25% and 75% mixes | 0 | 0.4 | $0.24 |
| Side tests | 12 | 1.2 | $0.69 |
| Setup, copying, checks | | 0.7 | $0.38 |
| **Total** | **46** | **about 7.5** | **about $4.33** |

This uses step 2's measured speed and price: 500 steps in 78 seconds, 23 seconds per scored map, and $0.577 an hour. The GPU is the same as in step 2, an RTX PRO 4000: $0.57 an hour plus about $0.007 for the disk, low stock at 3:19 PM on December 24. If it sells out, we show a new price first.

- **Order:** the 1447 check, then the main test, then side tests, then mixes. If money gets tight, the last parts are dropped, never the main test.
- **One Pod at a time.** If CodeBot has one for Tephra v1, we wait until it's terminated.
- **Time the first seed.** Stop and ask Matthias if the whole plan would pass $4.50. Never go over $5.
- The forgetting check on old scrolls isn't included. It would add about $0.36 per page and wouldn't fit safely.

## Pages (PHerc. 0846A)
All distances are in voxels; one is about 0.0094 mm.

- **Main test page:** the Chens' prize sheet. We score the 20 letters read by papyrologists on lines 2 and 3 (14 sure, 6 uncertain), and the checked papyrus nearest to them. The other 18 drawn letters are left out.
- **Second page, shown separately:** sheet `abf2_20261029c`, 14 letters by eye. No expert has approved them.
- **Training:** 20 letters, 6 from sheet A (`20260927134928`) and 14 from sheet B (`20261012073244`). Seeds share letters, because there aren't enough for separate sets.
- **Files:** [letters, masks, seeds and lengths](../configs/step-03/). The pages are too big for the repo, so it holds their fingerprints and the script that remakes them.
- **Layer order:** tested with the original model on the two training sheets only. "As cut" won on both: 0.797 against 0.733, and 0.793 against 0.691. The main test page faces the same way. The second page lies on the other side of the roll, so its layers are reversed. That comes from the geometry and the label catalogue, not from a test score.

### Known mistakes in the practice sheets
Jeff Chen warns of early experiments and "unfixed sheet switches" ([HercuLabels](https://github.com/Dreamskid/herculabels)).
- **Jumps:** neighbouring points should be about 20 voxels apart. Six sheets have jumps of 86 to 240, which suggests a tear or a switch. Our two training sheets and both test pages stay under 27. A smooth sheet can still be on the wrong layer, so this doesn't catch everything.
- **Same papyrus twice:** many practice sheets overlap the prize sheet. For one, 85% of its checked area is within 23 voxels. For our two training sheets it's 5% and 17%.
- **Sheets A and B disagree.** 27% of their checked area is within 23 voxels of each other. Where they are within 8 voxels, they never agree on ink: 0 of 227 ink points match. That area is small, but at least one sheet is wrong there.

**Rules:** drop a letter if any of its ink is within 23 voxels of a test page, or if more than 10% of its surroundings are marked as assumed. Where A and B share a strip, use only B's copy, because B has more letters there. Drop B's letter too if it's within 8 voxels of papyrus that A marks blank.

**Result:** 38 letters drawn, 18 dropped, **20 left**. Every reason is in `letters.json`. All used training papyrus is at least 25 voxels from the main test page, and A's is at least 25 from B's ([check](../configs/step-03/check_final.txt)). Dropping both copies of each shared strip would leave only about 13, so the 20 depends on trusting sheet B. These rules were set before any model saw the pages. A finer distance check then removed 2 more letters. That came after the layer-order test on sheets A and B, but used distances only, not scores.

## Smallest change we can show
Using step 2's noise with 3 letters, 8 seeds and the 20 letters of the expert page, for a change we'd catch 8 times out of 10:
- **Harm at one length:** 0.006 to 0.010 against the original, and 0.006 to 0.012 against normal.
- **Change between two lengths:** 0.009 to 0.014 against the original, and 0.008 to 0.017 against normal.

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

## Before any run
1. Write and test the run and analysis code against this plan, and commit it.
2. Check that no other Pod is running.
3. Show the GPU, price, time and total, and get Matthias's yes to rent.

---

## Later changes
All made on 24 December 2026, before any run and before any score existed. Matthias approved renting one Pod for up to $5, with these changes:
- **GPU:** an RTX A5000 if one is in stock, because it costs about half as much. Otherwise the RTX PRO 4000. The same card does all 46 runs.
- **Money:** stop and ask if the estimated total passes $5, instead of $4.50. This now covers the side tests and mixes too.
- **Blind:** nobody looks at a score until all 46 runs are done. The only thing shown earlier is "passed" or "failed" for the 1447 overtraining check.
- **Timed runs:** the two 1447 runs are also the two runs we time.

**After an independent review of the code** (same day, still before any run or score):
- **Distance:** 71 training pixels on sheet B, all labelled blank, were closer than 23 voxels to checked papyrus on the main test page. The closest was 13.4. The "at least 25" in the locked text was wrong for them. The hidden strips are now 2 pixels wider. Measured again on every pixel: none under 23, closest 24.6 ([check](../configs/step-03/check_strict.txt)).
- **Bottom edge:** a strip of the main test page (23,571 pixels of blank papyrus, 0.6%) would never have got a prediction. The 0846A pages now get empty space added after their last row and column, so every scored pixel gets one. 1447 is unchanged.
- **Order of the verdicts:** if a result fits two rows of a table, the first row that fits counts.
- **Failed runs:** a run that ends in invalid numbers is reported and never repeated. If it's a main run, the verdict is "cannot be judged".

**Added 24 December 2026, 5:45 PM Pacific,** at Matthias's request, before the Pod was rented and before any run or score. **The main verdict and its rules stay the same: AUC on the expert-read page.**
- **Extra measure, false ink at 80% recall:** set each model's cut-off so it finds 80% of the real ink, then count how much blank papyrus it wrongly marks as ink. Lower is better. The plan already showed the average. We now also show every seed, the differences between the original, normal tuning, the blend and halfway, and their 90% ranges.
  - It uses the predictions we already save, so it needs no extra GPU time.
  - It never decides a verdict. If it disagrees with AUC, we report both.
  - The cut-off is set using the test labels. That's fair for comparing models, but it isn't a cut-off someone could pick on an unread scroll.
  - Side tests and the 25% and 75% mixes get it as averages or single numbers only, as hints.
- **Weakness in the test letters:** the Chens trained their three models on 0846A sheets, including our practice sheets A and B. Those models made the image that the papyrologists read, and we score the letters they could read. So our test letters may be ones that models tuned on A and B find easy. No test letter is in our training ([sources](related-work.md)).
  - **"No harm" could be too optimistic.** Tuned models and blends may look too good against the original, so real harm could be hidden or look smaller. We'll say this next to any "no harm" or "Wrong" verdict.
  - Blend against normal tuning could lean towards normal tuning.
  - Short against long training should be affected least, because every length uses the same letters. It isn't guaranteed to be free of this problem.
  - The false ink measure uses the same letters, so it has the same weakness and doesn't fix it.
