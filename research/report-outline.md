# Report outline and facts

For a 2-page report on **BoT: Blend or Tune**. Matthias writes the text. This page holds only the plan and the facts, with sources. About 700–800 words fit beside two charts.

## Outline

| Part | Space | What to cover |
|---|---|---|
| 1. Title and main finding | 3 lines | What you tested and the one thing a reader should remember |
| 2. The problem | 1/4 page | Someone has a new scroll and only a few labelled letters. Should they tune the model, blend it, or leave it alone? |
| 3. What you did | 1/4 page | One starting model, two scrolls, 76 runs, rules locked before the runs. Explain "blend" in one sentence |
| 4. Letters | 1/4 page + chart 1 | Results with 1, 3 and all letters |
| 5. Training length | 1/3 page + chart 2 | Your prediction, that it was wrong, and what happened instead |
| 6. False ink | 1/6 page | Chart 3 if it fits. If not, two numbers and a link |
| 7. What someone should do | 3–4 lines | Practical advice, only as strong as the evidence |
| 8. Limits | 1/4 page | See below. Don't shrink this part |
| 9. Credits and links | small print | See below |

**Questions only you can answer:** Why did you pick this question? What did you expect, and what surprised you? What would you test next?

## Facts

### Setup
- **Starting model:** Argus V3, by ruiconte. Its author says it never trained on 1447. 0846A isn't in its training list.
- **Normal tuning:** keep training Argus V3 on a few letters. Half of each batch comes from old scrolls.
- **Blend:** the average of the original's and the tuned model's weights, half and half. No extra training. The idea is WiSE-FT (Wortsman and others), not ours.
- **Step 2:** PHerc. 1447, 30 runs: 1, 3 or all letters, 5 seeds, both directions between two pages, 500 steps.
- **Step 3:** PHerc. 0846A, 46 runs: 32 main runs (100, 500, 2,000 and 8,000 steps, 8 seeds, 3 letters), 12 side tests, and 2 checks on 1447.
- **AUC:** how well a model ranks ink above blank papyrus. 0.5 is guessing, 1 is perfect.
- **False ink:** the blank papyrus marked as ink when the model finds 80% of the real ink.
- **Cost:** step 1 $0, step 2 $1.29, step 3 $3.96. Total **$5.25** ([costs](../COSTS.md), [log](../LOG.md)).

### Letters (step 2, 1447, average of both pages)
Original: 0.8255 AUC, 32.6% false ink. [Source](../results/step-02/README.md)

| Letters | Normal | Blend | Normal false ink | Blend false ink | Runs worse than the original: normal / blend |
|---|---|---|---|---|---|
| 1 | -0.0026 | **+0.0090** | 31.7% | 29.0% | 7 of 10 / 3 of 10 |
| 3 | +0.0141 | +0.0143 | 28.5% | 28.8% | 2 of 10 / 0 of 10 |
| All (10 or 12) | **+0.0212** | +0.0168 | 26.1% | 27.8% | 0 of 10 / 0 of 10 |

- With 1 letter, the blend beat normal tuning in 9 of 10 runs.
- **Your first prediction** (blending wins with 1–3 letters, normal wins with more) was **half right**. The first half passed. The second couldn't be decided.

### Training length (step 3, 0846A main page, 8 seeds)
Original: 0.7955 AUC, 37.4% false ink. [Source](../results/step-03/README.md)

| Steps | Normal | Blend | Normal false ink | Blend false ink |
|---|---|---|---|---|
| 100 | +0.0176 | +0.0108 | 33.9% | 35.2% |
| 500 | +0.0283 | +0.0253 | 31.9% | 32.3% |
| 2,000 | +0.0113 | +0.0260 | 37.0% | 33.0% |
| 8,000 | +0.0114 | +0.0209 | 36.9% | 34.5% |

- **Your second prediction** (too much training makes blending harmful) was **wrong by the locked rules, but narrowly**. From 500 to 8,000 steps the blend fell 0.0044 (90% range -0.0093 to +0.0004). The rule needed a fall of 0.010 to be ruled out. Leaving out one of two seeds would make it "too close to call".
- At 8,000 steps the blend was still 0.0209 better than the original, and it beat the average of its two parents in all 32 main runs.
- **The opposite was confirmed:** normal tuning fell 0.0168, and the blend gained 0.0125 on it.
- **Hint, not in the plan:** from 2,000 to 8,000 steps the blend fell clearly, by 0.0051.
- **Don't say the blend always wins.** At 100 steps normal tuning was clearly better, and at 500 they were about equal. The best average of all was normal tuning at 500 steps.
- **Bad runs:** normal tuning fell below the original in 3 of 32 runs, all seed 6, by up to 0.052. The blend did once, by 0.002.
- **Wrong labels** (hint, 3 seeds): normal tuning dropped to 0.7180, the blend stayed at 0.7968, about the original's level.

### Second page (step 3, shown only)
- Original: 0.6780 AUC, 61.6% false ink. No change from 500 to 8,000 steps was clear.
- False ink hardly improved. At 8,000 steps the blend averaged 62.3%, slightly worse than the original.

## Limits to include
1. **Two scrolls and one starting model.** Other scrolls or models may behave differently.
2. **Few test letters:** 10 and 12 on 1447, 20 on the 0846A main page.
3. **The 1447 letters were counted by eye.** No Greek reader has checked them.
4. **The 0846A test letters may favour tuned models.** The experts read a map made by models trained on our practice sheets. Gains over the original could look too big, and "no harm" could be too optimistic. The size is unknown ([why](related-work.md#does-the-same-problem-affect-us)).
5. **The gains are small.** Nobody has read a new letter because of this. Higher AUC doesn't prove the text is easier to read.
6. **8,000 steps was the longest test.** The blend was already falling, so harm after longer training isn't ruled out.
7. **"What hurts the most" wasn't tested properly.** Side tests have 3 seeds.
8. **Forgetting wasn't measured.** We don't know if tuning made the model worse on old scrolls.
9. **Others came first** on some of this: Jonathan8520 blended half and half on 0846A, and stichos and Lilian Devarieux tested letter counts.

## Credits

| What | Who | Licence |
|---|---|---|
| Scans | [Vesuvius Challenge](https://scrollprize.org/data) (citation below) | CC BY-NC 4.0 |
| Starting model and training code | ruiconte: [Argus V3](https://huggingface.co/ruiconte/argus-v3), [ink-swarm](https://github.com/ruiconte/ink-swarm) | MIT |
| 1447 pages and ink labels | [YoussefMoNader](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces) | CC BY-NC 4.0 |
| 0846A labels | Jeff Chen and David Chen ([HercUeNet](https://github.com/jeff-j-chen/HercUeNet)), through [HercuLabels](https://github.com/Dreamskid/herculabels) | MIT at the source; the converted files we used are CC BY-NC 4.0 |
| 0846A letter readings | The papyrology team ([announcement](https://scrollprize.substack.com/p/both-halves-of-pherc-846-give-up)) | |
| Old-scroll labels | [domenicor046](https://huggingface.co/datasets/domenicor046/reader-v2-labels) | MIT |
| The blending idea | [WiSE-FT](https://arxiv.org/abs/2109.01903), Wortsman and others | |
| Related projects | Jonathan8520, brak, Diego Lescano, Domenico Russo, Pray Apostel ([details](related-work.md)); [stichos](https://github.com/lucaswiman/stichos/blob/experiments/EXPERIMENTS.md); [Lilian Devarieux](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md) | |
| Code and analysis | Written and run by Claude (Anthropic), directed by you. Say this openly | |

**Citation the [data page](https://scrollprize.org/data) asks for** (newer scans, which fits both 1447 and 0846A):
> Giorgio Angelotti, Stephen Parsons, Sean Johnson, Elian Rafael Dal Prà, Johannes Rudolph, Paul Tafforeau, Alessandro Mirone, Paul Henderson, Hendrik Schilling, Forrest McDonald, David Josey, Youssef Nader, C. Seth Parker, W. Brent Seales. Vesuvius Challenge - CT Scans of Herculaneum Papyri. Vesuvius Challenge.

Leave Tephra out. It is a separate project, and its last test didn't pass.
