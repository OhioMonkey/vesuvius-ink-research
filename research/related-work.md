# Related work: community projects, checked 24 December 2026

Projects 1 and 2 were checked before the step 3 Pod was rented, and 3 and 4 after its runs had started. The verdict rules in the [plan](step3-plan.md) did not change.

**Answer: none of them is a reason to stop step 3.** The first one led to a new limit we must report with our results.

## 1. Jonathan8520: 3D labels and a half-and-half blend on 0846A
**Credit:** Jonathan8520, who says the work was directed by them and made with Claude. [Repo](https://github.com/Jonathan8520/vesuvius-3d-ink-labels) · [report](https://github.com/Jonathan8520/vesuvius-3d-ink-labels/blob/main/docs/report.md)

**What they did:** trained a 3D ink model on automatic 0846A labels, then blended it half and half with its original (WiSE-FT). One run, one seed.

| Test | Tuned, against the original | Half-and-half blend, against the original |
|---|---|---|
| 0846B | +7.9 points | +6.1 |
| 0841 | −1.1 | −0.5 |
| 1447 | +1.2 | +1.0 |

These are published AUC points. We did not open or score 0841.

**The correction** ([16 December commit](https://github.com/Jonathan8520/vesuvius-3d-ink-labels/commit/7cbc71116dbdd9c26bf079d882c4f825cc064bf1)): their labels came from a map made by three of the Chens' models. Those models had trained on two of the three 0841 test pieces and on 1447 w060. So the 0841 and 1447 results are not independent of the labels. 0846B was not in that training set, so their main result stands.

**Not verified:** the Discord post itself. We can't open Discord, so this comes from the repo, which has the same correction on the same date.

## 2. brak: 44 Fine-Tunes of reader-v3
**Credit:** brak (name from Discord; we didn't find it on the site). [Site](https://vesuvius-loss-explorer.web.app/)

**What it is:** reader-v3 and 43 tuned versions, compared as pictures. It mostly changes the loss, the rule that tells a model how wrong it is.
- Most runs are 3,000 steps. We found no accuracy scores in the site's data.
- It shows 10 letters from a held-out scroll, which it doesn't name, and the Chens' 0846A prize sheet.
- It says over 95% of the prize sheet was unseen. Three small training boxes from another surface touched a spot near the middle.
- Some runs average weights within one training run. We found none that blends a tuned model with its original, so it doesn't answer our question.

**For step 3:** we use none of its models, labels or pictures. One useful warning: it repeats a run with another seed to show normal training noise. We already use 8 seeds.

## 3. Diego Lescano: adapting stos to 9 µm scans with an L2 anchor
**Credit:** Diego Lescano. [Repo](https://github.com/dlescanogithub/vesuvius-stos-9um-study) · [Phase 4 report](https://github.com/dlescanogithub/vesuvius-stos-9um-study/blob/main/reports/PHASE4_REPORT.md)

**It is the right project.** From Phase 4 on, training adds a penalty for moving away from the original `stos` model: "L2 anchor `1e-4 * ||theta - theta_pretrained||^2`".
- **Reported result:** AUC went from 0.677 to 0.702 on the page with human labels, against the original with the same 2x upsampling. It also rose on two pages checked against another model's map.
- **The study says so itself:** no new letters became readable, the background stayed high, and the tests are small.
- **What it can't tell us:** the anchor came in together with several other changes, so its own effect isn't known.
- **Care:** it trained on parts of 1447 and 0841, so its model can't be tested fairly on those.

Comparison with blending, and a small test we could run: [locked plan](anchor-test-plan.md).

## 4. Reader V5, and the OneSheet benchmark
**Credit:** Reader V5 by [Domenico Russo](https://github.com/DomRusso2/reader-v5). Benchmark by Pray Apostel in [OneSheet](https://github.com/praysimanjuntak/onesheet/blob/main/docs/ink.md#reader-v5).

Average over 4 scrolls and 8 windows, as published:

| Model | False ink at 80% recall | AUC |
|---|---|---|
| Reader V3 | 19.99% | 0.886 |
| Rectina M6 | 17.31% | 0.898 |
| Argus V3 (ours to start from) | 17.16% | 0.896 |
| **Reader V5** | **14.78%** | **0.912** |

- **Best on average, but not everywhere.** Against Argus V3 it won 2 scrolls and lost 2, so the benchmark doesn't call it better than Argus V3.
- I matched the averages in the table to the benchmark's published results file. I didn't rerun it.
- These numbers can't be compared with ours: other windows and another way of averaging.
- **Important for us:** Reader V5 [trained on Jeff Chen's 0846A labels](https://github.com/DomRusso2/reader-v5#training-data). It doesn't say which sheets. So it can't be a fair starting model for our 0846A tests. It lists 1447, 0841 and 0846B as never used.
- **Step 3 isn't affected,** because we start from Argus V3.

## Who made our 0846A labels?

| Our page | Who drew the letters | What they looked at |
|---|---|---|
| Practice sheets A and B | Jeff Chen and David Chen, by hand | Maps from Studio, Priyank Aranke's model |
| Main test page (prize sheet) | Jeff Chen and David Chen, by hand. We score only the 20 letters on the two lines the papyrology team read | Studio maps |
| Second page | Jeff Chen and David Chen, by hand | Studio maps |

Sources: [HercuLabels](https://github.com/Dreamskid/herculabels), which quotes Jeff Chen on Discord (22 December), and the [Chens' repo](https://github.com/jeff-j-chen/HercUeNet). We use none of Jonathan8520's automatic labels.

One detail is less certain. In the [prize post](https://scrollprize.substack.com/p/both-halves-of-pherc-846-give-up), Jeff Chen says the labels were developed "iteratively, pointing my best models at segments". That may mean more models than Studio helped.

## Does the same problem affect us?
**Not in the same way.**
- Our starting model, Argus V3, doesn't list 0846A in its [training data](https://huggingface.co/ruiconte/argus-v3), and says 1447 and 0841 were never used.
- Studio's published training data has no 0846A either. One of the models that helped make its labels has unpublished training data.
- The Chens kept the prize sheet out of their own training. Our own check also keeps practice papyrus at least 23 voxels away from it.

**But there is a weaker link, and it's new to us:**
1. The Chens trained their three models on 0846A sheets, including [our practice sheets A and B](https://github.com/jeff-j-chen/HercUeNet/blob/d671acd057aebccd4c1783fe0fff94fba914a422/utils/mix6.py).
2. Those models made the prize image that the papyrology team read.
3. We score the letters they could read.

So our test letters may be ones that a model tuned on A and B finds easy. No test letter leaks into training, but tuned models could look a little too good against the original.

**What that means for each result:**
- **Short against long training:** least affected, because every run uses the same practice sheets and test letters.
- **Blend against the original:** harm could look smaller than it is. A "no harm" result needs this warning.
- **Blend against normal tuning:** could lean towards normal tuning.

We can't measure the size of this from what we have. It goes in the limits of the step 3 report.
