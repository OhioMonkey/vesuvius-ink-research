# Training on one 24 GB GPU with little money

**Short answer:** don't start from zero. Take a strong free model, fine-tune it for a short time, keep old scrolls in the mix, and stop early. First check that the unchanged model isn't already better.

- **Fine-tuning**: continuing to train a finished model on new examples.
- **AUC**: how well a model ranks ink above blank. 0.5 is guessing, 1.0 is perfect.
- **F1**: one score that combines missed ink and false ink. Higher is better.

## Tested on scrolls

### Fine-tune or start from scratch?
**Fine-tune.**
- One labelled Paris 4 segment raised F1 from 0.496 to 0.822 on seven others, in about 7 minutes per run on an RTX 5090 ([khj1222, docs/15](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/15_loso_cross_scroll.md)).
- The same idea gained only 0.104 on 1667 ([docs/18](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/18_uda_design.md)).
- The full ink_9um training takes about 5 hours on an H100, a much faster card ([tutorial](https://scrollprize.org/tutorial5)).

**But strong models can get worse:**

| Start | New labels | Result |
|---|---|---|
| [ink_9um average](https://huggingface.co/Nieuwlaar/ink9um-dense-native) | Few labels, one scroll | AUC 0.840 → about 0.80 |
| [Reader v2](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md) (PR-48) | Letters from other scrolls | 0841 AUC 0.843 → 0.810 |
| [v8-in](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces) | Two neighbouring sheets of 1447 | AUC 0.862 → 0.845 and 0.810 → 0.803 |

### Settings people really used

| Setting | [ink_9um](https://raw.githubusercontent.com/ScrollPrize/villa/merge-ink-pipelines/ink-detection/configs/aligned21_hybrid_3d2d.json), from scratch | [HercUeNet](https://github.com/jeff-j-chen/HercUeNet), Reader V3 fine-tune | [Argus V3](https://huggingface.co/ruiconte/argus-v3), Reader V3 fine-tune |
|---|---|---|---|
| Patch (layers × height × width) | 17 × 128 × 128 | 384 px | 256 px |
| Batch | 64 | 14 | 8 |
| Optimizer | SGD | SGD | SGD |
| Learning rate | 0.01 | 0.003 | 0.00025 or 0.0005 |
| Steps | 78,125 | stopped at 1,000 | 12,000 |
| Mixed precision | fp16 | fp16 | not stated on the card |
| Time | [~5 h on H100](https://scrollprize.org/tutorial5) | ~25 min, one GPU | not stated on the card |

HercUeNet asks for about 20 GB of GPU memory, so it should fit in 24 GB. It also asks for about 64 GB of normal memory. **Our current Pod has 50 GB**, so that recipe might not fit as is.

### Which layers to freeze?
"Freezing" means a part of the model can't change.
- ScribblePU froze Reader V3's encoder (30.2M numbers) and trained only the decoder (4.3M) in 6.9 minutes. Mixed half and half with the original, it added much less false ink than full tuning: 7.5% against 11.5%. Plain V3 had 5.5% ([ScribblePU](https://github.com/DomRusso2/scribble-pu)).
- It still scored lower than plain V3 on a 0841 window.
- I found no test with several seeds that compares freezing choices on scrolls.

### Early stopping
- Models trained without the target scroll peaked at 10,000–20,000 steps and were worse at 75,000 ([docs/15](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/15_loso_cross_scroll.md)).
- Fine-tuning peaks much sooner: 2,500 steps in that work, 500–1,000 in [HercUeNet](https://github.com/jeff-j-chen/HercUeNet).
- With fewer labels, overfitting starts earlier ([docs/15](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/15_loso_cross_scroll.md)).
- **Do this:** save at 0, 100, 250, 500 and 1,000 steps. Choose on a practice segment, never on the final test.

### Keep old scrolls in the mix
- HercUeNet drew about 43% of its examples from the target scroll, the rest from others ([recipe](https://github.com/jeff-j-chen/HercUeNet)).
- ScribblePU used one old example for each new one ([Exam 2](https://github.com/DomRusso2/scribble-pu)).

### Labels
- **Label only what you're sure of.** The tutorial advises careful labelling ([tutorial](https://scrollprize.org/tutorial5)).
- **Don't call unmarked papyrus "blank".** With thin lines, the normal loss lowered the score by 0.069. ScribblePU raised it by 0.079 ([Exam 2](https://github.com/DomRusso2/scribble-pu)).
- **Pseudo-labels** (the model's guesses used as labels) can help. The 1667 team used them with expert checking ([paper](https://arxiv.org/abs/2606.29085)). One automatic round gave about +0.02 AUC ([issue 1907](https://github.com/ScrollPrize/villa/issues/1907)), but they gave nothing reliable on 1667 in [another test](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/18_uda_design.md).

### Augmentation
This means changing training pictures a little, for example by flipping them.
- The 1667 model used flips, rotation, small size changes, blur and hidden patches ([paper, Supplementary Table 3](https://arxiv.org/abs/2606.29085)).
- Bigger random depth shifts didn't fix depth problems ([docs/31](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/31_wide_depth_jitter.md)).
- Argus never flips the depth order in training ([card](https://huggingface.co/ruiconte/argus-v3)).

### Free gains without training
- Averaging three depth windows (−2, 0, +2) adds about one AUC point ([Argus V3](https://huggingface.co/ruiconte/argus-v3)).
- Averaging checkpoints from **one** run raised average precision from 0.79 to 0.85. Averaging weights from **different seeds** collapsed ([inkbench](https://github.com/Alex55288/inkbench)).

## General advice, not proven on scrolls
- Full fine-tuning can damage good features when new data looks different. Training the last layer first can help ([Kumar et al.](https://arxiv.org/abs/2202.10054)).
- Tuning only some layers can match or beat tuning all of them. Which layers depends on what changed ([Lee et al.](https://arxiv.org/abs/2210.11466)).
- Mixing the old and new weights kept more of the old skill in image models ([WiSE-FT](https://arxiv.org/abs/2109.01903)).
- If memory runs out, halve the batch and add up two batches before each update.

## Saving money
Prices on the [Runpod page](https://www.runpod.io/pricing) on 23 December 2026: RTX A5000 $0.27/h, RTX 3090 $0.50/h, RTX 4090 $0.89/h. All have 24 GB. Prices change.

1. Prepare labels and test the code on the Mac first.
2. Do a 100-step speed test before any long run.
3. Don't build on 2.4 µm data if 9 µm data answers the question. It's far larger.
4. Copy results off, then stop the Pod. An idle Pod still costs money.
5. Write down when you'll quit before you start.

**First recipe to try (my suggestion, not a proven best):** Argus V3, 256 px patches, batch 8, fp16, SGD at 0.00025, half new and half old examples, at most 1,000 steps, 3 seeds.
