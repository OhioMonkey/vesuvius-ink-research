# Step 2 plan: how many letters are enough?

**Approved by Matthias and locked on 23 December 2026, before any runs.** Everything above "Later changes" stays as it is. Any change goes at the bottom with a date and a reason.

## Question
> **How many labeled letters does an ink model need before training on a new scroll helps, and is blending safer when there are only a few?**

## Matthias's prediction
> **Blending wins with 1 to 3 letters. Normal training wins with more.**

## Who came before us
**[stichos](https://github.com/lucaswiman/stichos/blob/experiments/EXPERIMENTS.md), by lucaswiman**, tested 1, 3, 10 and about 50–100 letters first. One letter was unreliable, three helped in all 7 areas, and ten gave most of the gain. We are not the first to measure this by number of letters.

**[Lilian Devarieux](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md)** (PR-39 to PR-41) compared 0, 6–7 and 13 real letters on 0841. Finding ink improved a little, but letter shapes got worse. That work also showed how to write down a test before running it.

**[Jonathan8520](https://github.com/Jonathan8520/vesuvius-3d-ink-labels/blob/main/docs/report.md)** tested a 50/50 blend on a new scroll with a 3D model and many labels. Normal training gained more there; the blend was a little safer on 0841.

| | stichos | Lilian Devarieux | Us |
|---|---|---|---|
| Starting model | Weak, trained briefly | ink_9um | Argus V3, a strong public model |
| Letters come from | Another model's map | People | People |
| Letters tested | 1, 3, 10, 50–100 | 0, 6–7, 13 | 0, 1, 3, all (about 10–12) |
| Test | Other half of the same 3 cm area, Scroll 1 | Another page of 0841 | Another page of 1447 |
| What gets trained | About 35,000 numbers | The model | The whole model |
| 50/50 blend compared | Not in this test | Not in this test | Yes, at every letter count |

## The three versions
- **Original:** Argus V3, unchanged.
- **Normal:** Argus V3 after a short training on the chosen letters.
- **Blend (main test): exactly 50% original and 50% normal.** It needs no extra training.

**Extras:** we also report 25% and 75% normal. They can't replace the main test, and we never pick the best one using the test page.

## The 30 runs
- **Letters:** 1, 3 and all.
- **Directions:** train on w058 and test on w060, then swap.
- **Seeds:** 5 (numbers 1 to 5).
- 3 × 2 × 5 = **30 training runs**, on 1447 only.
- **Limit: $5**, with setup. I estimate 10–16 GPU hours, or $2.80–4.50 at $0.284 an hour. We time the first two runs, and stop to ask if the total would pass $5.

## Before we start
1. Step 1 must match [Argus V3's card](https://huggingface.co/ruiconte/argus-v3): AUC 0.860 on w058 and 0.791 on w060, each within 0.002. If not, we stop and ask Matthias.
2. Matthias must say yes to the Pod price.
3. The letter outlines and each seed's letter lists must be on GitHub.

## How letters are picked
1. We outline and number every letter. By eye I count about 10 on w058 and 12 on w060 ([picture](measurements/1447-letters.png)). We ask someone who reads Greek to check.
2. Each seed shuffles the letters in its own order.
3. We train on the first 1, the first 3, then all. The 3 letters always include the 1.
4. Normal and blend always use the same letters.
5. With "all", every seed uses the same letters. Only the training randomness changes.

**Letters we didn't pick are hidden, not called blank.** Each chosen letter comes with the checked papyrus nearest to it. The rest is ignored.

## Training settings
- 500 steps. The step-500 model is the one we judge.
- 256 px patches, 17 layers, batch 8, bf16.
- SGD, learning rate 0.00025, 50 warm-up steps.
- BCE loss with label smoothing 0.5, plus Dice. Depth order is never flipped.
- Half of each batch comes from 1447. The other half comes from old scrolls 0009B, 0500P2 and 0343P, in equal shares, using [Reader v2's labels](https://huggingface.co/datasets/domenicor046/reader-v2-labels).
- **Nothing comes from 0841.**
- Training pixels within 23 voxels of the other page's checked area are left out.
- We also save steps 100 and 250, as extras only.
- Argus's [training code](https://github.com/ruiconte/ink-swarm/blob/main/train.py) mixes the clock into its random numbers. We remove that, so a seed can be repeated.

## Scoring
- All versions use the same code: 256 px tiles, 8 turned or flipped copies averaged, checked area only.
- **Main score:** AUC.
- **False ink:** the share of checked blank papyrus on the test page marked as ink, at the setting where 80% of real ink is found.

## What counts as a real gain
1. For each seed, average the gain over both directions. That gives 5 numbers.
2. **Bar = 0.95 × their standard deviation** (a one-sided 95% test for 5 runs).
3. The average gain must be above the bar.
4. It must also stay above zero in at least 95% of 1,000 random redraws of the test letters.

**"Training helps" at N letters:** normal or the 50/50 blend beats the original by this rule, at N and at every larger count we test.

**"Blending is safer" at N letters:** its worst seed is better than normal's worst seed, *and* its average false ink is no higher.

## How we judge the prediction
- **Few letters:** blend minus normal, averaged over 1 and 3 letters.
- **More letters:** normal minus blend, with all letters.

| Result | Verdict |
|---|---|
| Both differences pass the gain rule | Right |
| Only one passes | Half right |
| A difference passes in the opposite direction | That half is wrong |
| A difference doesn't pass either way | Can't tell |

We publish the result either way.

## Limits
- 1447 is one scroll, and its two pages are neighbouring layers. The answer may not fit other scrolls.
- There are only about 10–12 test letters each way.
- We can't see where between 3 and about 10 letters a change happens. Adding 6 letters would need 10 more runs and a new yes.
- Before any 0841 test, we still need a check with letters in the wrong place.

---

## Later changes
None yet.

**24 December 2026, added by the runs session, before any runs:**
- **Money limit:** Matthias raised it from $5 to $10. We stop and ask if the estimate after two runs goes over $10.
- **Letters:** outlined as 10 on w058 and 12 on w060, as planned ([pictures and seed lists](../configs/step-02/)). A Greek reader hasn't checked them yet.
- **Details the plan didn't set:** Argus's own learning-rate curve (falls to zero by step 500), and a random 30% of the old-scroll pages, like Argus. AUC uses every checked pixel. The step 1 match uses Argus's 400,000-pixel sample.
