# Tephra v1 plan

**Written 24 December 2026 by the runs session. Stage 1 approved by Matthias the same day, with a $3 limit and his rules built in below. This version was locked before any stage 1 training.** Stages 2 and 3 each need their own yes.

**Result, 24 December, 6:10 PM: stage 1 did not pass, so we stopped.** The averaged model scored the same as Argus V3. See [the results](../results/tephra-1/README.md). The plan below is unchanged.

**Update, 25 December: 0846B is no longer the final test, and we don't call it blind.** Stages 2 and 3 are replaced by the [cleaner-labels plan](tephra-v1-clean-labels-plan.md), which hasn't been approved to run.

**Goal:** the strongest ink model we can make for up to **$15**, in three stages. We stop as soon as a stage doesn't beat the model we started from.

## Short answer
- **Start from Argus V3.** It's the strongest open model that never trained on 0841, 0846A or 1447.
- **Stage 1 costs about $1.60, limit $3.** It tests whether adding hand-made labels from two more scrolls helps.
- **Expect a small gain.** Beating Argus V3 by a little is possible. Beating Reader V5 is unlikely.
- **What you could call yours:** the Tephra v1 fine-tune, the training mix, the tests and the results. Not the starting model or its design.

## 1. Which model to start from
AUC says how well a model ranks ink above blank papyrus: 0.5 is guessing, 1.0 is perfect. Each group's scores come from its own test code, so **only compare numbers inside the same column**.

| Model | 1447, w058 / w060 (Argus's test) | 1447, w058 / w060 (Reader V5's test) | License on the weights | Trained on our test scrolls? | Start from it? |
|---|---|---|---|---|---|
| [Argus V3](https://huggingface.co/ruiconte/argus-v3) | **0.860 / 0.791** (we got the same) | not tested | MIT | No | **Yes** |
| [Reader V3](https://huggingface.co/domenicor046/reader-v3) | 0.856 / 0.776 | 0.852 / 0.766 | MIT | No | Backup. Argus V3 is built from it |
| [Reader V5](https://huggingface.co/domenicor046/reader-v5) | not tested | **0.883 / 0.823** | CC BY-NC 4.0 | **Yes, 0846A** | No |
| [Reader V4](https://huggingface.co/domenicor046/reader-v4) | not tested | not tested | MIT | Uses V3's data | No. Its author calls it about equal to V3 |
| [ink_9um](https://huggingface.co/scrollprize/ink_9um) (official) | not tested | not tested | MIT | No | No. Reader V3's test gave it 0.776 on 0841, well below the Readers |
| [Hecate](https://huggingface.co/scrollprize/hecate) (official) | not tested | not tested | MIT | Full list not published | No. 0.743 average on 1447 in Reader V3's test, with a lot of false ink |
| [Studio](https://huggingface.co/paranke/vesuvius-studio-multiscroll-cpt-20261023) | not tested | not tested | CC BY-NC 4.0 | **Yes, 0841** | No |

**Reader V5 is probably stronger than Argus V3.** On its own test it beats Reader V3 by 0.031 and 0.057, while Argus V3 beats Reader V3 by 0.004 and 0.015 on its own. We can't start from it: it trained on 0846A, and its GitHub has no training code. We use it as a rival to compare against.

**From scratch?** No. The official training takes about [5 hours on an H100](https://scrollprize.org/tutorial5), about $22 at today's $4.39 an hour, and its result scores well below Argus V3.

### Can you build on it and publish?
- **Argus V3 is MIT:** you may change and publish it if you keep its copyright and license notice.
- **The scans are [CC BY-NC 4.0](https://vesuvius-challenge-open-data.s3.amazonaws.com/LICENSE.txt)**, and so are many labels. That means credit, and no commercial use.
- **My suggestion:** code under MIT, Tephra v1's weights under CC BY-NC 4.0, as Reader V5 did.
- **Prizes:** non-commercial is fine for the 3D Ink Detection Prize. Other prizes ask for a "permissive" open-source method ([rules](https://scrollprize.org/prizes)). Whether non-commercial weights count there is **not verified**, so ask on Discord first.

### Credit line for every release
> Tephra v1 is fine-tuned from **Argus V3** by ruiconte (MIT), which is built from **Reader V3** by Domenico Russo (MIT). The network design is **ink_9um** by the Vesuvius Challenge team. Labels: reader-v2-labels by Domenico Russo and the Vesuvius Challenge team, plus every other label set we use. Scans: Vesuvius Challenge (CC BY-NC 4.0).

## 2. Improvements, ranked by gain per dollar
The gains are **my guesses** on 1447, based on the evidence listed.

| Rank | Improvement | Extra cost | Guess | Evidence |
|---|---|---|---|---|
| 1 | **Averaging** | About $0 | +0.005 to +0.01 | Reading three depths and averaging adds [about 0.01](https://huggingface.co/ruiconte/argus-v3). Argus V1's average beat [every single run](https://github.com/ruiconte/ink-swarm) in it. Only average runs with the same start: mixing different seeds from scratch [collapsed](https://github.com/Alex55288/inkbench) |
| 2 | **More scrolls** | About $1.60 | 0 to +0.01 | Argus's run with four extra scan sets is what lifted w058 from 0.854 to 0.860. Studio gained [0.011](https://huggingface.co/paranke/vesuvius-studio-multiscroll-cpt-20261023) (a different score, AP) on an unseen scroll after adding twelve scroll groups |
| 3 | **Cleaner labels** | About $1 to $2 | 0 to +0.015, very unsure | Argus learned from another model's ink maps, mistakes included. Reader V5 added hand labels and improved, but its design changed too. Reader V4's thinner labels gave no clear gain |
| 4 | **Longer training** | $3 or more | About 0 | More steps on the same labels [made scores worse](https://github.com/Alex55288/inkbench), and official models often [peaked early](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/14_ink9um_scorecard.md). Larger tiles are different: they helped [Reader V3](https://github.com/DomRusso2/reader-v3), so stage 2 tests them |

Reading three depths helps Argus V3 too. We always score both models the same way, so it can't make Tephra look better than it is.

## 3. Data
**Never in training:** 1447, 0841, 0846A and **0846B**. 0846B is Tephra v1's final test (section 5).

| Data | Scrolls | Labeled segments | Full size | What we'd download |
|---|---|---|---|---|
| Argus's old mix ([list](https://huggingface.co/datasets/domenicor046/reader-v2-labels)) | 0139, 0814, 0500P2, 0009B, 0343P, 0172 | 70 | 76.2 GB | About 16 GB (a random share) |
| Official hand labels, 1667 | 1667 | 6 | 91.2 GB | 8.3 GB |
| Official hand labels, Paris 4 | Paris 4 | 4 of 8 | 125.7 GB for all 8 | 6.3 GB |
| **Stage 1 total** | **8 scrolls** | **80** | | **About 31 GB, plus 1.4 GB of labels and weights** |

- Sizes come from the public file lists. The last column counts only blocks near labels, except the 16 GB, which I scaled up from step 2.
- **The whole official 9 µm recipe:** 4 scrolls, 24 segments plus 5 native copies, 25 different pieces in all. Its volumes are 263.7 GB at the needed level. Blocks near labels are about 33 GB, plus up to 5.7 GB for the native copies.
- **Not fully new to Argus:** one of its four runs already used 1667 and Paris 4, with labels made by a model. We'd use the hand labels.
- **For stage 2:** hand-corrected Studio labels for 0009B and 0814, and small label sets for 0343 and 0358, from [HercuLabels](https://github.com/Dreamskid/herculabels). Before using them I must check quality, licenses and overlap with test pages.

## 4. Stages
Same settings as step 2 and Argus V3 unless stated: batch 8, learning rate 0.00025, 17 layers, depth never flipped. Speed is measured: 500 steps at 256 px took 78 seconds on the RTX PRO 4000. Larger tiles are estimated from that.

| | Stage 1: more scrolls | Stage 2: cleaner labels, larger tiles | Stage 3: full size |
|---|---|---|---|
| **Runs** | 3 with the new scrolls, 3 without (control) | 3 with cleaner labels at 256 px, 3 more at 384 px | 8 with the best recipe, then averaged |
| **Steps per run** | 8,000 | 8,000 | 12,000 |
| **GPU** | RTX PRO 4000, 24 GB | Same | Same |
| **Hours** | About 2.8 | About 4.1 | About 5 to 10 |
| **Expected cost** | **About $1.60** | **About $2.40** | **About $3 to $6** |
| **Hard limit** | **$3** | **$5** | **$7** |
| **Average 1447 AUC, my guess** (Argus V3: 0.826) | 0.825 to 0.835 | 0.825 to 0.84 | 0.83 to 0.845 |
| **Chance it passes, my guess** | About 40% | About 35% if stage 1 passed | About 40% if stage 2 passed |

- The limits add up to $15. If everything runs, I expect about $7 to $10.
- Prices today: RTX PRO 4000 $0.57 an hour, plus about 1 cent for a 60 GB disk. The RTX A5000 is $0.27, and we'd take it if it's in stock.
- Each stage needs its own yes from Matthias, with the price shown again.
- We time the first run, and stop if the estimate passes that stage's limit.

### Stage 1 exactly
- **Six runs from Argus V3:** seeds 1, 2 and 3, each with the new scrolls and again without them (control). Both use the same seeds.
- **New mix:** 8 scrolls with equal chances, so a quarter of the patches come from 1667 and Paris 4. **Control:** the 6 old scrolls with equal chances.
- **New pages:** 1667 w013, w018, w023, w028, w029, w031 and Paris 4 w00, w02, w03, w09. They are converted to look like 9 µm scans with Argus's own converter. w029's held-out area never trains.
- **Old pages:** a 20% share of Argus's 70 pages, picked with seed 1.
- **Settings:** 8,000 steps, batch 8, 256 px, 17 layers, learning rate 0.00025 with a 100-step warm-up, falling to 0. The last step is used, never a "best" step.
- **Code:** `scripts/tephra1_setup.sh`, `scripts/tephra1_run.py`, `scripts/tephra1_analyse.py`. Label files are fixed by `configs/tephra-1/SHA256SUMS`.
- **No trained model is scored on 1447 until all six runs are finished.**

### Pass rule
**1447 is the practice test.** We use it to decide at every stage, so it can't also be the final proof.

We test both versions:
- **Normal:** each of the 3 new-mix runs alone. Every seed is reported.
- **Averaged:** the average of those 3 runs' weights. **This is the one candidate**, named in advance, so we can't pick the luckier version afterwards.

**Stage 1 passes only if all four are true:**
1. **Big enough:** the averaged model beats Argus V3 by at least the bar. The bar is the larger of **0.005** average AUC and **3 times the spread between seeds** in stage 1.
2. **Not just a few letters:** the gain is above zero in at least 95% of 1,000 letter redraws.
3. **Not only from averaging:** the normal runs also beat Argus V3 on average.
4. **No extra false ink:** the averaged model's false ink, averaged over both pages, isn't higher than Argus V3's.

**Where 0.005 comes from:** in step 2, five seeds of the same training spread by about 0.0017 AUC. Three times that is 0.005. The spread in stage 1 is measured within each mix over all six runs, and it can only raise the bar.

**Did the new scrolls help?** The averaged new mix must beat the averaged control by the same bar and in 95% of redraws. This is reported separately. If stage 1 passes but the control does just as well, extra training did the work, not the new scrolls.

**If it fails, we stop**, explain why and publish the bad result. There is then no Tephra v1 yet. Later stages use the same rule and must also beat the last stage's model.

## 5. Tests
| Test | Used when | Models |
|---|---|---|
| **1447**, w058 and w060: practice test | After each stage | Argus V3, Tephra v1, and Reader V5 as a rival |
| **0846B**: final test | **Once, at the very end** | Argus V3 and the finished Tephra v1 |

0841 and 0846A aren't used for Tephra v1. The research session (BoT) needs them.

### The final test: PHerc. 0846B
- **Main score:** VSkinox's page, with 167 ink strokes and 190 "surely blank" strokes, all drawn by hand (CC BY-NC 4.0). It has the most checked blank papyrus of the 0846B sets.
- **Shown separately:** the Chens' two hand-labeled sheets (MIT). Jeff Chen later wrote that he didn't think he had labels for these sheets, so they don't decide the result.
- **Argus V3 didn't train on it:** its training list has 0139, 0814, 0500P2, 0009B, 0343P and 0172, plus 1667 and Paris 4 in one run. **Tephra v1 won't either.**
- **Final claim:** Tephra v1 is better only if it beats Argus V3 by at least the stage 1 bar and in 95% of stroke redraws.

**Why it's still fair if 0846A and 0846B are the same roll.** The names suggest they are. I found no source that confirms or rules it out, so I assume they are.
- **Nothing leaks through training.** A shared roll is a problem when a model trains on one part and is tested on the other. Neither Argus V3 nor Tephra v1 trains on either part. BoT does train on 0846A, but its models stay separate and never go into Tephra.
- **Both models face the same page**, so an easy or hard roll affects both.
- **The remaining risk is us.** BoT's 0846A results could hint at what works on this roll. So the recipe is locked first (next section).
- **What we can't claim:** 0846A and 0846B together don't count as two independent scrolls.

**One weakness:** VSkinox could see other models' ink maps while drawing, and those models aren't named. If Reader V3 was one of them, the labels could lean toward its family. Argus V3 and Tephra v1 both come from it, so this affects both.

### Recipe lock against BoT's 0846A results
- **The recipe in this plan is locked now**, before BoT has run anything on 0846A: the starting model, all three stages, their settings and the pass rule.
- **Choices still open** are stage 2's exact label files and tile size. They are decided only with quality checks, licenses and held-out pieces of training scrolls.
- **This session won't open BoT's 0846A results** until Tephra v1's final weights are chosen and their fingerprint is on GitHub.
- If a result is seen by accident, or the recipe must change after that, the log says so and the final test is no longer called blind.

### Is there a cleaner scroll?
Not that I found. I checked every scroll in the [HercuLabels](https://github.com/Dreamskid/herculabels) catalogue that Argus V3 didn't train on:

| Scroll | Problem |
|---|---|
| 0306B | A different roll by number, with lots of checked blank. But Jeff Chen, who made the labels, warns against using them for 3D work: early tests with unfixed jumps between sheets |
| 0343 | Hand-drawn strokes, MIT. But Argus trained on 0343**P**, which may be the same roll |
| 0358 | A different roll by number. But the ink was proposed by Studio and Reader V3 and only accepted by eye, and little blank is checked. **Best backup** |
| 0211 | One small page of a model's own output, with no checked blank |

If better labels appear before the end, we can switch, but only before anyone has scored 0846B.

### Tephra v0 can't be scored fairly on 1447
I checked the settings and didn't run it.

| | Tephra v0 learned from | 1447 pages |
|---|---|---|
| Voxel size | 2.4 µm | 8.64 µm, 3.6 times coarser |
| Layers it reads | 64 | Only 24 exist |
| Papyrus thickness covered | About 0.15 mm | About 0.21 mm |
| Width of one 256 px tile | About 0.6 mm | About 2.2 mm |

- **Why it isn't fair:** strokes would look 3.6 times smaller than anything Tephra learned, and 40 of its 64 layers would be missing. Enlarging the scan would only invent detail. A low score would show the wrong input, not how good Tephra is.
- **No sharper scan exists:** the public 1447 scans are 8.64 and 8.14 µm.
- **A fairer test, being run now:** the held-out area of **1667 page w029**, which has a 2.4 µm scan. Tephra v0 never saw 1667 and would read the sharp scan, while Argus V3 would read the same spot at 9.6 µm. Argus trained on other parts of 1667, which helps it. Tephra v1 would have that same advantage.

## 6. Rules
- No test page in training, and no setting chosen on a test page.
- The code gets a tiny test first, like step 2. If a bug turns up, we fix it and restart that stage.
- Training never runs on the Mac.
- Every run is reported, including bad ones. Results are copied and checked before a Pod is terminated.
- Data lists, seeds and this plan are locked on GitHub before stage 1 starts.
- Only one Pod at a time across all sessions. We check with Runpod right before renting.

## 7. Not verified yet
- Reader V5's score with our own scoring code.
- Quality of the stage 2 labels, and whether 0846A and 0846B are the same roll (section 5).
- Time for a 31 GB download, and the exact speed at 384 px.
- Whether non-commercial weights fit the Progress Prize rules.
