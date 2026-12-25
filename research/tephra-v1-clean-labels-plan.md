# Tephra v1: cleaner-labels plan

**Written 25 December 2026 by the Tephra session. PLAN ONLY.** Nothing is rented or trained, and it cost $0. Every step below needs Matthias's yes. It replaces stages 2 and 3 of the [old plan](tephra-v1-plan.md), which stopped when [stage 1 didn't pass](../results/tephra-1/README.md).

## Short answer
- **Question:** if we change only the labels, from model-made to human-made, does Argus V3 get better?
- **First a free check on the Mac.** If the two kinds of label barely differ, better labels can't help, and we stop at $0.
- **Then one training stage:** about $1.50, limit $3.
- **My guess: about a 15% chance it passes.** Stage 1 already used hand labels from 1667 and Paris 4 for a quarter of its training, and didn't improve.
- **New final test:** five papyrus fragments from other rolls, labeled from infrared photos. No sealed scroll fits all our rules.

## Why labels might matter
- Argus V3's own training labels are [another model's ink maps](https://huggingface.co/datasets/domenicor046/reader-v2-labels). Their author says the letters are "blobby" and carry that model's mistakes.
- Reader V5 added hand labels and improved a lot, but its design changed too, so that proves little.
- **Against it:** stage 1. It added hand labels on *new* pages, though. It never replaced the bad labels on the *old* ones, which is what this plan tests.

## Step 0: free check on the Mac ($0, no training)
1. Take papyrus from Argus's old scrolls that has both a human label and a model-made one.
2. Line them up, and look at pictures of every page.
3. Count how much human-drawn ink the model labels miss, and how much human-checked blank they call ink.
4. Check licences, the direction of the layers, and that nothing overlaps a test page.

**Go on only if all three are true:**
- The model labels miss at least 15% of the human ink, or call at least 5% of the checked blank ink.
- At least 3 old scrolls have usable human labels, with at least 100 mm² of human ink outside scroll 0172.
- Every page used lines up by eye.

These limits are my choice, set before measuring anything.

### Human labels we could use
From [vincentl065's label set](https://huggingface.co/datasets/vincentl065/herculaneum-ink-labels) (CC BY-NC 4.0), counting only entries marked as human-made or from infrared photos. I added up the areas from its public list and haven't checked the labels themselves.

| Scroll | Entries | Sure ink | Note |
|---|---|---|---|
| 0172 | 88 | 1,878 mm² | By far the most, so it must be capped |
| 0139 | 24 | 341 mm² | About a third is on pages Argus trained on |
| 0500P2 | 6 | 89 mm² | About half comes from an infrared photo |
| 0814 | 3 | 11 mm² | Very little |
| 0009B | 1 | 2.5 mm² | Too little to matter |
| 0343P | 2 | 2.1 mm² | Too little to matter |

**The weak point:** only 0172, 0139 and 0500P2 have a useful amount. Hand-approved Studio labels exist for 0009B and 0814, but a model helped draw them, so they stay out.

## Step 1: the training stage
**Six runs from Argus V3.** Only the labels differ.

| | Human labels (3 runs) | Control (3 runs) |
|---|---|---|
| **Papyrus and patches** | The same | The same |
| **Half of each batch** | Human labels | Model-made labels for the same spots |
| **Other half** | Argus's old mix | Argus's old mix |

- **Control labels** come from the team's ink maps with the same rule Argus's labels used: 128 and up is ink, 64 and below is blank. A page without such a map is left out of both groups.
- **Both groups learn only from spots where both labels give an answer**, so neither sees more papyrus.
- **Scrolls get equal chances** in the human half, so 0172 can't take over.
- **Seeds:** 4, 5 and 6, the same in both groups. Stage 1 used 1, 2 and 3.
- **Everything else as in stage 1:** 8,000 steps, batch 8, 256 px, 17 layers, learning rate 0.00025, last step used.
- **Never in training:** 1447, 0841, 0846A, 0846B, 0306B, and all six fragments of the final test set below.
- **Tiny test first.** No trained model is scored until all six runs are done. Every run is reported.

### Cost
| | |
|---|---|
| **Expected** | **About $1.50.** Stage 1 had the same six runs and cost $1.49 |
| **Hard limit** | **$3** |
| **GPU** | RTX PRO 4000, $0.57 an hour plus about 1 cent for disk on 24 December. Price checked and shown again before renting |
| **Time** | About 2.5 hours |

### Pass rule
**1447 stays the practice test.** The candidate is the average of the three human-label runs. **All five must be true:**
1. It beats Argus V3 by at least **0.005 AUC or 3 times the spread between seeds**, whichever is larger.
2. That gain is above zero in at least 95% of 1,000 letter redraws.
3. The three normal runs also beat Argus V3 on average.
4. Its false ink isn't higher than Argus V3's.
5. **It beats the averaged control** by the same bar and in 95% of redraws. Otherwise the labels didn't do the work.

- **If it fails:** Tephra v1 ends there. We publish the result and don't try another recipe on 1447, because repeated tries would sooner or later pass by luck.
- **If it passes:** the weights are locked, their fingerprint goes on GitHub, and only then comes the final test.
- **What it can miss:** in stage 1 the likely range was about 0.006 either way, so a small real gain would look like a failure.

## Step 2: the final test
### 0846B is no longer the final test
**We don't call 0846B a blind test.** It may be the same roll as 0846A, where step 3 was scored. This session also saw step 3's headline verdict by accident, just after this plan was written. We can show it as an extra, with that warning, but it decides nothing.

### Is there a sealed scroll from another roll?
**Not one that fits all our rules.** I checked the public label sets on 25 December:

| Scroll | Why not |
|---|---|
| **0841** | The best one: hand labels, sealed, a different roll, and Argus never trained on it. **But it's reserved for BoT** |
| 0306B | A different roll, but only about 10 letters. They were traced from an image that ink models made, and one of those models learned from our practice scroll 1447. The other big set carries a warning from its own author |
| 0358 | The ink was proposed by models, Reader V3 among them, and little blank was checked |
| 0343 | May be the same roll as 0343P, which Argus trained on |
| 0211 | A model's own output |
| 1447 | Our practice test |

### My pick: five infrared fragments
Pieces that broke off other rolls. Their ink shows in **infrared photos**, so no model helped draw the labels.

| Fragment | Sure ink | Sure blank |
|---|---|---|
| PHerc. Paris 2 Fr 47 | 56 mm² | 143 mm² |
| PHerc. Paris 2 Fr 143 | 177 mm² | 511 mm² |
| PHerc. Paris 1 Fr 34 | 33 mm² | 146 mm² |
| PHerc. Paris 1 Fr 39 | 48 mm² | 289 mm² |
| PHerc. 51 Cr 4 Fr 8 | 45 mm² | 252 mm² |

- **A sixth, PHerc. 1667 Cr 1 Fr 3, is left out.** It's from scroll 1667, which one Argus run trained on. We use it only to set up the scoring.
- **Not in the published training lists** of Argus V3, Reader V3, Reader v2 or ink_9um. Reader V5 trained on labels from this set, so it can't be a rival here.
- **Much more to score** than 0846B or 1447, with blank checked over most of each piece.

**The big limit:** these are opened fragments, not sealed scrolls. The label set shrank finer scans down to 9.4 µm, so they aren't native scans like the ones Argus is meant for. A win would show that Tephra v1 reads ink better on papyrus from other rolls. It would **not** prove that it reads sealed scrolls better.

### Rules for the final test
- **First, with Argus V3 only, on the 1667 fragment:** it must reach at least 0.65 AUC. If it can't read that, fragments don't suit this kind of model and we need another test. This is done in step 0.
- **Used once,** on Argus V3 and the locked Tephra v1, scored the same way. We also show the averaged control, which decides nothing.
- **Tephra v1 wins only if** the average gain over the five is at least the stage's bar, it's above zero in 95% of 1,000 redraws of small papyrus squares, and at least 4 of the 5 fragments improve.
- **Known already:** I've seen the label pictures of w074 (0306B) and two fragments, to judge them. No model has been scored on any fragment by us.

### The stronger choice, if Matthias wants it
**0841**, after BoT has finished with it. It's a real sealed scroll, so a win would mean more. It has only about 18 letters, and many people have tested on it. It would mean lifting his rule that 0841 is only for BoT.

## Not verified yet
- Whether the team's ink maps cover all the human-labeled spots. Step 0 checks this.
- The fragments' original scan settings, and which way their layers run.
- The full training history of each older model. I only have their published lists.
- Whether any human label was drawn while looking at Argus or Reader maps.

**Credit:** Argus V3 by ruiconte (MIT), Reader V3 and reader-v2-labels by Domenico Russo (MIT), herculaneum-ink-labels by vincentl065 and its sources (CC BY-NC 4.0), scans by the Vesuvius Challenge (CC BY-NC 4.0).
