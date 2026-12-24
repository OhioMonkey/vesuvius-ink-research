# Step 2 check, by the research session

24 December 2026. I recalculated everything from the saved predictions with my own code. I rented nothing and didn't open 0841.

## Verdict
**The numbers are right, and "blending is safer with 1 letter" holds on both pages.** It means safer than normal training. It doesn't mean it always helps.

## 1. Recalculation
- All 180 saved maps (30 runs × 6 versions) give the same AUC as reported, within 0.000003. False ink agrees within 0.14 points.
- The locked rules give the same verdicts, with 10,000 letter redraws instead of 1,000:

| Locked question | Difference | Bar | Redraws above zero | Result |
|---|---|---|---|---|
| 1 and 3 letters: blend beats normal | +0.0059 | 0.0051 | 97.6% (reported 98.5%) | Passes |
| All letters: normal beats blend | +0.0044 | 0.0008 | 90.9% (reported 90.0%) | Can't tell |

### One letter, each page alone

| Test page | Blend minus normal | Bar | Redraws | Worst seed, blend / normal | False ink, blend / normal | Safer? |
|---|---|---|---|---|---|---|
| w058 | +0.0108 | 0.0052 | 99.9% | 0.858 / 0.842 | 22.7% / 25.2% | **Yes** |
| w060 | +0.0125 | 0.0111 | 98.4% | 0.789 / 0.764 | 35.5% / 38.3% | **Yes** |

- The blend beat normal training in 9 of 10 one-letter runs.
- Against the original, 3 of 10 blends were worse, by 0.002 at most. Normal training was worse in 7 of 10, by up to 0.027.
- **Weak spot:** on w058 alone, the one-letter blend doesn't clearly beat the *original*: +0.0048 against a bar of 0.0057, 91.6% of redraws. On w060 it does: +0.0133, bar 0.0118, 99.9%.
- The locked main test mixed 1 and 3 letters. Looking at 1 letter alone was partly an afterthought, so it needs a new test.

## 2. Bugs, leaks and fairness
**No bug or leaked test letter found.**
- Every run used the letters on the list frozen before the runs, and tested on the other page.
- Training pixels stay at least 23 voxels from the test page's checked area. I measured this again with my own copy.
- The run code changed once after the freeze, before any run: a memory fix that doesn't touch the training data or scoring.
- I ran one saved one-letter model again on the Mac over a full test page (seed 3, w060). The normal and blend maps both match the saved ones, with an average difference of 0.0004. The other 29 models weren't run again on a full page.
- Normal and blend come from the same training run and are scored by the same code, so that comparison is fair.

**Gaps in the design:**
1. **No zero-letter control.** Every run also trained on old scrolls for 500 steps. Part of any gain over the original could come from that, not from the letter. Blend against normal isn't affected.
2. **The blend isn't special.** Simply averaging the original's and the normal model's *maps* scores 0.8336 at 1 letter, against 0.8346 for the blend. That is too close to separate. The blend's advantage is that it needs one model, so it runs in half the time.
3. **One training recipe.** A gentler normal training might also be safe. Stopping at step 100 wasn't enough: the blend beat it by 0.0088 at 1 letter (an extra, not a locked test).
4. **"Safer" has no noise test** in the locked rule. The tables above add one.

## 3. Forgetting
**Not measured.** No version was scored on the old scrolls. Half of every batch came from old scrolls to limit forgetting, but that isn't proof.

All 30 trained models are saved, so this can be checked on the Mac for $0, with no training. The 10 one-letter runs need 21 scorings per page (original, 10 normal, 10 blend), about 75 minutes per page the size of 1447's, at the 3.5 minutes per scoring I measured.

## 4. Two ways to confirm the one-letter result
Neither scroll below is on [Argus V3's training list](https://huggingface.co/ruiconte/argus-v3). The labels come from [HercuLabels](https://github.com/Dreamskid/herculabels), which records who drew each one. Costs use step 2's real speed (3.6 minutes a run) and price ($0.577/hour).

### Option A, my pick: PHerc. 0846A
- **Train:** one letter at a time from Jeff and David Chen's hand-labelled practice sheets (14 of them).
- **Test:** their separate prize sheet. It has 20 letters read by papyrologists, 14 sure and 6 uncertain, and blank papyrus is marked too. Its top line isn't approved, so we leave that out.
- **Runs:** 20 different single letters plus 5 zero-letter controls = 25.
- **Cost:** about $1.20. Suggested limit: $3.
- **Time:** about 2 hours on the Pod. First we must cut the pages out of the scan on the Mac. Nobody here has timed that.
- **Good:** a new scroll, separate train and test pages, MIT-licensed labels, and four times as many letter draws per test page.
- **Risks:** Jeff Chen warns that the practice sheets were early work with some sheet mistakes. The labels were drawn while looking at another model's maps ("Studio"), so they favour ink that models can already see. We must check the distance between sheets.

### Option B: PHerc. 0306B and PHerc. 0343
- **Letters:** 16 on 0306B (9 sure) and 11 on 0343 (6 sure). Each takes one turn as the training letter. The far-away letters on the same page are the test.
- **Runs:** 27 plus 10 controls = 37.
- **Cost:** about $1.60. Suggested limit: $4.
- **Time:** about 3 hours on the Pod. Less preparation, because both flattened pages are already in the [public data](https://scrollprize.org/data).
- **Good:** two more scrolls.
- **Risks:** training and testing on the same page is weaker proof. Fewer sure letters. The 0306B hand labels carry the same warning from Jeff Chen. Argus trained on 0343P, and I haven't verified whether that is part of the same roll as 0343.

**For either:** lock the plan first, with one question (blend against normal at 1 letter), no peeking, and the same scoring rules.

## 5. Could this win a Progress Prize by 31 December?
**Possible, but a long shot. As it stands, no.** My guess is about 1 in 10 for a small award if we sent only this result. The [prize page](https://scrollprize.org/prizes) wants things people use to read scrolls, shown on several scrolls.

A fair comparison from the [winners page](https://scrollprize.org/winners): "various ink detection experiments" won $500 and "small quantitative improvements to ink detection via ensembling" won $250.

**Missing:**
1. The same result on a second scroll (option A).
2. A small, documented tool: give it a model, a page and one traced letter, get a safe blended model.
3. Before-and-after pictures on several scrolls, including failures.
4. The forgetting check.
5. A public repo. Ours is private.
6. An answer on licences. The method must be released under a permissive licence, and the 1447 labels are non-commercial. Ask on Discord. 0846A's MIT labels would help.
7. Someone else trying it.

**My advice:** do the free forgetting check and option A first. Submit by 31 December only if option A passes and the tool works. Otherwise wait for a later month. The page says entries are judged monthly, but it doesn't list January's deadline.

## Limits of this check
The per-page tests, the map averaging and the comparison with step 100 weren't locked beforehand. I didn't retrain anything. I read the label descriptions and letter lists for options A and B, but haven't opened the scans.
