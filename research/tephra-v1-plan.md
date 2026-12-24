# Tephra v1 plan

**Written 24 December 2026 by the runs session. Not approved yet: nothing is rented and nothing has been trained.**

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
**Never in training:** 1447, 0841 and 0846A. I also leave out **0846B**, because its name suggests it's part of the same roll as 0846A (not verified).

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

### Pass rule, the same for every stage
1. Before scoring, we name **one** candidate: the average of that stage's new runs. In stage 2 we choose between 256 and 384 px using held-out pieces of training scrolls, never 1447.
2. We score it once on 1447 against Argus V3, with step 1's scoring.
3. **It passes if** its average AUC gain over both pages stays above zero in at least 95% of 1,000 letter redraws, and its false ink is no higher.
4. From stage 2 on, it must also score higher than the last stage's model.
5. **If it fails, we stop**, keep the last model that passed, and publish the bad result too. If stage 1 fails, there is no Tephra v1 yet.

In step 2, a gain of 0.004 was too small for this test to confirm, and 0.009 was enough. So a real but tiny gain could still fail.

## 5. Final comparison
| Test | Used when | Models |
|---|---|---|
| **1447**, w058 and w060 | After each stage | Argus V3, Tephra v1, and Reader V5 as a rival |
| **0846A** prize sheet | Once, at the end | Argus V3, Tephra v1. Reader V5 trained on this scroll, so it can't be compared fairly |
| **0841** | Closed. Once at most, only with a separate yes | Argus V3, Tephra v1 |

1447 gets looked at up to three times, and we already used it in step 2. That makes it a bit less independent, which is why 0846A waits until the end. Its page still has to be prepared.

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
- **A fairer test:** the held-out area of **1667 page w029**, which has a 2.4 µm scan. Tephra v0 never saw 1667 and would read the sharp scan, while Argus V3 would read the same spot at 9.6 µm. Argus trained on other parts of 1667, which helps it. Tephra v1 would have that same advantage.

## 6. Rules
- No test page in training, and no setting chosen on a test page.
- The code gets a tiny test first, like step 2. If a bug turns up, we fix it and restart that stage.
- Training never runs on the Mac.
- Every run is reported, including bad ones. Results are copied and checked before a Pod is terminated.
- Data lists, seeds and this plan are locked on GitHub before stage 1 starts.

## 7. Not verified yet
- Reader V5's score with our own scoring code.
- Quality of the stage 2 labels, and whether 0846A and 0846B are the same roll.
- Time for a 31 GB download, and the exact speed at 384 px.
- Whether non-commercial weights fit the Progress Prize rules.
