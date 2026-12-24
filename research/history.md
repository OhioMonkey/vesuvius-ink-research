# History: how people learned to read hidden ink

## Short version
Ink models began on broken pieces where the ink could be photographed. They then learned from their own best guesses inside closed scrolls. Today the hard part is reading a scroll the model has never seen.

| When | Who | Method and data | Result | Limits, or what failed |
|---|---|---|---|---|
| Apr 2023 | [EduceLab, Parsons et al.](https://arxiv.org/abs/2304.02084) | Matched infrared photos of open fragments to CT scans | Showed ink can be learned from X-ray data, and released the dataset | Needs pieces with visible ink. Closed scrolls have none |
| Jul 2023 | [Kaggle contest](https://scrollprize.org/winners) | Many teams trained on fragments with photo labels | $100,000 contest; first place: ryches | Fragments are not closed scrolls |
| Aug 2023 | [Quattrini et al.](https://arxiv.org/abs/2308.05070) | A new kind of 3D layer for ink detection | Reported it suits the task | Whether it works on closed scrolls: not verified |
| Aug 2023 | [Casey Handmer](https://scrollprize.org/firstletters) | Looked at the scan by eye | Found a "crackle" texture that looks like ink | Rare; most ink cannot be seen this way |
| Oct 2023 | [Luke Farritor](https://scrollprize.org/firstletters) | Labelled crackle, trained, found more, repeated | First word from a closed scroll; $40,000 | Started from a few dozen strokes |
| Oct 2023 | [Youssef Nader](https://scrollprize.org/firstletters) | Adapted a Kaggle model, labelled what it found, repeated | Same word, clearer; $10,000 | First image was weak. Fragment data was later dropped |
| Dec 2023 | [Nader, Farritor, Schilliger](https://scrollprize.org/grandprize) | TimeSformer plus two other model types | $700,000 Grand Prize: 4 passages, 85% of letters readable | One scroll |
| 2025 | [Scroll 5 (0172) paper](https://ceur-ws.org/Vol-4058/paper3.pdf) | Trained from scratch in rounds with corrected labels | Letters found rose 169 → 286 → 321 → 368 | The first count covers 8 segments, the later ones 15, so the first jump looks bigger than it is. Carefully traced labels beat filled-in guesses |
| Mar 2026 | [Surface-shape paper](https://arxiv.org/abs/2603.27698) | Used only surface shape; 3 papyri | Dice 0.890 at 0.34 µm | Fell to 0.467 at 10.88 µm |
| Jun 2026 | [PHerc. 1667 paper](https://arxiv.org/abs/2606.29085) | ResNet3D-50, five rounds of pseudo-labels | A whole rolled scroll unwrapped and read | The label test was judged by eye on a page with no reference labels |
| Summer 2026 | [ink_9um](https://huggingface.co/scrollprize/ink_9um) | Official model for ~9 µm scans, four scrolls | Free starting model | Released without scores; [checkpoints differ a lot](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/14_ink9um_scorecard.md) |
| Sep–Oct 2026 | [Reader v2](https://github.com/DomRusso2/reader-v2), [V3](https://github.com/DomRusso2/reader-v3) | 70 segments, labelled mostly by a sharper-scan model | Much better on new scrolls; $5,000 each | One training seed. Labels are model output, not human truth |
| Oct–Dec 2026 | [First Letters winners](https://scrollprize.org/winners) | Fine-tuned and combined several models | First letters in 0343, 0306B, 0211, 0846A, 0846B and 0358 | Scroll-specific work |
| Nov 2026 | [ScribblePU](https://github.com/DomRusso2/scribble-pu) | Learns from thin lines on sure ink | About 97% of the full-label gain from 0.73% of ink pixels | One seed, one fragment, lines drawn by a script |
| Nov–Dec 2026 | [Argus V3](https://huggingface.co/ruiconte/argus-v3) | Average of four Reader V3 fine-tunes | Beat Reader V3 on five unseen test segments | Gains on faint ink are small |
| 22 Dec 2026 | [Reader V5](https://github.com/DomRusso2/reader-v5) | Stays in 3D and finds the ink depth | Average AUC 0.858 vs V3's 0.825 on five unseen pages | More false ink than V3 on blank papyrus |

## What failed, and why it matters to you
- **More steps on the same labels.** Scores on unseen pixels fell ([inkbench](https://github.com/Alex55288/inkbench)).
- **Fine-tuning on a little data from one scroll.** AUC fell from 0.840 to about 0.80 ([Nieuwlaar](https://huggingface.co/Nieuwlaar/ink9um-dense-native)).
- **Averaging weights from different seeds.** It collapsed ([Nieuwlaar](https://huggingface.co/Nieuwlaar/ink9um-dense-native), [inkbench](https://github.com/Alex55288/inkbench)).
- **Fake ink pasted onto blank papyrus.** It made results worse ([inkbench](https://github.com/Alex55288/inkbench)).
- **Fine-tuning Reader v2 on a few letters from other scrolls.** On 0841 it scored 0.810 instead of 0.843 ([PR-48](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md)).
- **Adjusting to a new scroll with no labels.** One method lowered F1 by 0.041. Pseudo-labels helped Paris 4 but not 1667 ([khj1222](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/18_uda_design.md)).
