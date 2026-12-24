# Research angles

## Has your question already been answered?

> "How little labeled ink from a new scroll does a pretrained model need before it can start reading it?"

**Partly, yes. I would not use it as written.**

| Who | What they found | What's still open |
|---|---|---|
| [khj1222](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/15_loso_cross_scroll.md) | On Paris 4, 50% of one segment's labels kept 89% of the gain; 13.5% kept 56% | One scroll, older starting model |
| [ScribblePU](https://github.com/DomRusso2/scribble-pu) | Lines on 0.73% of ink pixels gave 97% of the full gain | One seed, one fragment, a weak starting model |
| [Lilian Devarieux, PR-39 to PR-41](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md) | On 0841, training on 6–7 of its letters scored only 0.0075 AUC higher than training on other scrolls. Letters stayed blobs | Older starting model; tiny test |
| [Nieuwlaar](https://huggingface.co/Nieuwlaar/ink9um-dense-native) | A few labels from one scroll made a good model worse | Didn't keep the old training mix |

**Also found later:** [stichos](https://github.com/lucaswiman/stichos/blob/experiments/EXPERIMENTS.md) tested 1, 3, 10 and about 50–100 letters on Scroll 1 with a weak model. Three helped in all 7 areas; one was unreliable. We now test this with a strong model and blending: [step2-plan.md](step2-plan.md).

**The pattern:** weak models gain from a few labels. Strong models can lose. So the better question is:

> **"How can we teach a strong ink model a few letters from a new scroll without making it worse?"**

## Ranking

Costs are **my estimates**, using $0.284 an hour for our A5000 and up to one hour per fine-tune. Chances are my guesses.

| Rank | Angle | GPU hours | Cost | Difficulty | Chance of a useful result |
|---:|---|---:|---:|---|---|
| 1 | Safe few-letter tuning, now joined with angle 3 | See [plan](step2-plan.md) | See plan | Medium | About 1 in 4 for a gain |
| 2 | Fewer false letters | 25–40 | $7–12 | Medium | About 1 in 3 |
| 3 | Letters-needed curve for a strong model | 40–60 | $12–17 | Medium | Good for an answer, low for a prize |
| 4 | Which letters to label first | 40–60 | $12–17 | Medium | About 1 in 5 |
| 5 | A small, fast model | 60–100 | $17–29 | Hard | About 1 in 5 |

## 1. Safe few-letter tuning (top pick)
- **Idea:** fine-tune for a few minutes, then mix the new weights with the original ones. For example, 25% new and 75% original.
- **Gap:** I found no test on a flat-page reader with only a few target letters, several seeds, and the original, tuned and blended versions compared.
- **Closest work:** [Jonathan8520](https://github.com/Jonathan8520/vesuvius-3d-ink-labels/blob/main/docs/report.md) blended a 3D model tuned on the target scroll. The blend gained 6.1 points there, normal tuning 7.9. ScribblePU mixed half-and-half with Reader V3, but used letters from other scrolls ([README](https://github.com/DomRusso2/scribble-pu)). A 3D ink project tried weight mixing with [mixed results](https://github.com/andreBurnt/stos-9um-3d-ink). The idea comes from [WiSE-FT](https://arxiv.org/abs/2109.01903).
- **Experiment:** practise on 1447, then one final test on 0841.
- **Baselines:** the unchanged Argus V3, and normal fine-tuning.
- **Measure:** AUC on unseen segments, and false ink on blank papyrus.
- **What could go wrong:** no gain even with all letters; too few test letters; 9 µm scans may simply not show enough.

## 2. Fewer false letters
- **Gap:** Reader V5 finds more ink but marks 8.8% of a blank test page, against 5.6% for V3 ([V5 benchmarks](https://github.com/DomRusso2/reader-v5/blob/main/BENCHMARKS.md)).
- **Closest work:** ScribblePU can train on checked blank papyrus. An image-based filter was tried and [removed real ink](https://github.com/slchicoineau-creator/probeguide).
- **Experiment:** short fine-tune with extra cracks, seams and blank areas.
- **Baseline:** Argus V3 at the same share of real ink found.
- **Measure:** false ink when 80% of real ink is found.
- **What could go wrong:** faint real ink disappears too. Checked blank areas are scarce.

## 3. Letters-needed curve for a strong model
- **Gap:** no curve for Reader V3 or Argus V3 with several seeds and several choices of letters.
- **Closest work:** the table above.
- **Experiment:** 0, 1, 3 and 9 letters from 1447; three choices of letters each.
- **Baseline:** 0 letters.
- **Measure:** AUC gain with an uncertainty range.
- **What could go wrong:** a flat line. It may also count as standalone analysis, which the [prize rules](https://scrollprize.org/prizes) discourage.

## 4. Which letters to label first
- **Gap:** at about 20% of the labels, the choice of area changed F1 by up to 0.037. Picking areas where the model was unsure didn't help ([docs/20](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/20_annotation_targeting.md)).
- **Experiment:** compare clear letters, faint letters and random letters.
- **Baseline:** average of several random choices.
- **Measure:** gain per labelled letter.
- **What could go wrong:** the difference is close to the 0.03 noise level, so it needs many runs.

## 5. A small, fast model
- **Gap:** faster search on cheap computers.
- **Closest work:** [a 5.5M-parameter model](https://github.com/EhimenNathan/vesuvius-ink-generalization) scored 0.753 on 0841, 0.901 on 0009B and 0.875 on 0500P2.
- **Experiment:** teach a small model to copy Argus V3.
- **Baseline:** that small model, and Argus V3.
- **Measure:** AUC, seconds per cm² and memory.
- **What could go wrong:** Reader V3 already reads a page region in [14 seconds](https://github.com/DomRusso2/reader-v3), so few people may need it.

## The case against my top pick
1. **The evidence leans against a big gain.** After training on two neighbouring sheets, v8-in still got slightly worse on the third 1447 sheet ([dataset card](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces)).
2. **Mixing may only undo damage.** The best mix could be 0% new, meaning "don't fine-tune".
3. **The final test is tiny:** 18 letters in all of 0841, and only 13 in our test part.
4. **Better AUC may not mean readable letters.** That already happened on 0841 ([issue 1907](https://github.com/ScrollPrize/villa/issues/1907)).
5. **The field moves fast.** Reader V5 came out yesterday, 22 December.

**Why I still pick it:** it's cheap, the first test can end it for about $3, and even "leave strong models alone unless you have X" helps people hunting for first letters.
