# Related work: two community projects, checked 24 December 2026

Checked before renting the step 3 Pod. The locked [plan](step3-plan.md) was not changed.

**Answer: neither one is a reason to stop step 3.** The first one led to a new limit we must report with our results.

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
