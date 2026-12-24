# How a student could win at one narrow thing

**Honest answer:** we can't realistically beat the best general ink readers. We might beat *normal fine-tuning* when only a few letters are available. My guess is a 1 in 4 chance that blending beats both the unchanged model and normal fine-tuning.

**False ink** below means: the share of a blank page (0139 w053) marked as ink, at the setting where 80% of the real ink on another 0139 page (w047) is found. Lower is better.

## 1. The strongest models

Scores from different rows are **not** directly comparable. The authors used different settings, and even different answer keys: on 0841, Reader V5 is scored against [a sharper-scan model's map](https://github.com/DomRusso2/reader-v5/blob/main/BENCHMARKS.md), while Argus is scored against [the team's labels](https://huggingface.co/ruiconte/argus-v3).

| Model | Score and test | Training cost | Public? | Known weakness |
|---|---|---|---|---|
| [Reader V5](https://github.com/DomRusso2/reader-v5) | Mean AUC 0.858 on 5 pages of 0841 and 1447; V3 got 0.825 there | Not verified | Weights yes (non-commercial); training script not found in the repo | More false ink than V3: 8.8% vs 5.6% |
| [Argus V3](https://huggingface.co/ruiconte/argus-v3) | AUC 0.924, 0.837, 0.855 on 0841; 0.860, 0.791 on 1447 | 4 runs of 12,000 steps; dollars not verified | Weights yes (MIT), [code](https://github.com/ruiconte/ink-swarm) public, not run by us | Small gains on faint ink |
| [Reader V3](https://github.com/DomRusso2/reader-v3) | Own test: AUC 0.881, 0.826, 0.837 on 0841; false ink 5.5% | 50,000 more steps after v2; dollars not verified | Weights and settings yes (MIT) | One seed; faintest 1447 page unreadable |
| [Hecate](https://huggingface.co/scrollprize/hecate) (official) | In Reader V3's test: mean AUC 0.857 on 0841, 0.743 on 1447 | Not verified | Weights yes | False ink 57.6% in [that test](https://github.com/DomRusso2/reader-v3) |
| [ink_9um](https://huggingface.co/scrollprize/ink_9um) (official) | In Reader V3's test: mean AUC 0.776 on 0841 | [~5 h on an H100](https://scrollprize.org/tutorial5) | Weights, labels and settings yes | Checkpoints vary a lot |
| [Dense native](https://huggingface.co/Nieuwlaar/ink9um-dense-native) | AUC 0.955 on one 0139 title | ~$4 for two runs | Yes | One seed; compared with a model's map |
| [ScribblePU](https://github.com/DomRusso2/scribble-pu) | +0.079 on 0009B, against +0.082 with full labels | ~9 minutes on a 16 GB GPU | Yes (MIT) | One seed; more false ink than Reader V3 |
| [HercUeNet](https://github.com/jeff-j-chen/HercUeNet) | Won First Letters on 0846A | Two parts take 20–25 min; the third ~17 h per pass | Yes | Trained on most test scrolls |

## 2. The baseline to beat

**Argus V3, unchanged.** It is free, strong, never trained on 0841 or 1447, and shares its design with Reader V3.

**Second baseline:** normal fine-tuning of Argus V3 with the same letters.

**Reproduce it first, on 1447 only:**
1. Download Argus V3 and check its published SHA-256 code.
2. Get 1447 w058 and w060 with their labels.
3. Use the card's settings: 256 px tiles and 8 turned or flipped copies averaged.
4. Score AUC inside the checked area only.
5. **Pass:** we get [the card's](https://huggingface.co/ruiconte/argus-v3) 0.860 and 0.791 when rounded, or can explain the difference.

We don't run 0841 here. It stays closed until the final test.

## 3. Where big teams are weak

| Area | What we know | Chance for us |
|---|---|---|
| Very few labels | Strong models often get worse | **Best chance** |
| Low cost | Short fine-tunes cost well under $1 each (my estimate) | Good |
| Small GPUs | Reader V5 already runs on [8 GB](https://github.com/DomRusso2/reader-v5) | Weak |
| False letters | V5 traded more ink for more false ink | Good second choice |
| Depth offsets | V5 has built-in focus. [Wider depth shifts](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/31_wide_depth_jitter.md) in training didn't help | Weak |
| Untested scrolls | Few have human labels, so we can't score fairly | Hard for a beginner |

## 4. Five ways to improve, ranked

Costs are estimates at $0.284/h. "New" means letters from the target scroll.

| Rank | Change | Why it might work | Tried before? | Cheapest test | Cost | Quit if |
|---:|---|---|---|---|---:|---|
| 1 | **Mix weights:** 25, 50 or 75% new | [Kept old skills](https://arxiv.org/abs/2109.01903) in image models | Yes, on a 3D model: [the blend scored below normal tuning](https://github.com/Jonathan8520/vesuvius-3d-ink-labels/blob/main/docs/report.md) on the target scroll, but was safer elsewhere | Reuse finished fine-tunes; no new training | ~$1 | The best mix doesn't pass the seed bar on 1447 |
| 2 | **Train only the decoder** | Fewer parts can be damaged | [ScribblePU](https://github.com/DomRusso2/scribble-pu), one seed | 6 runs on 1447 | ~$2 | No better than change 1 |
| 3 | **ScribblePU loss** | Unmarked ink isn't taught as blank | Yes, one seed; not with target letters on Argus | 6 runs on 1447 | ~$2 | False ink rises over 1 point |
| 4 | **Average three seeds** that share one start | [Argus V3](https://huggingface.co/ruiconte/argus-v3) was made this way | Yes, but not with few letters | Reuse finished runs | ~$0.50 | No better than the middle seed |
| 5 | **More blank papyrus** in training | Teaches what is not ink | Partly, by [ScribblePU](https://github.com/DomRusso2/scribble-pu) | 6 runs on 1447 | ~$2 | Real ink found drops |

| Change | Chance of success (guess) | Cost | Usefulness |
|---|---|---|---|
| 1. Mix weights | Medium | Very low | High: easy for anyone to copy |
| 2. Decoder only | Medium | Low | Medium |
| 3. ScribblePU loss | Medium to low | Low | High |
| 4. Average seeds | Medium | Very low | Medium |
| 5. More blank | Low to medium | Low | High |

## 5. What "better" means, and 6. the plan

**These two parts now live in [step2-plan.md](step2-plan.md)**, so there is only one set of rules. The main changes:
- The bar comes from the spread between 5 seeds, not a fixed 0.01 or 0.02.
- We compare the original, normal tuning and the blend.
- 0841 stays closed until the final test.

## 7. What would make it good enough for a Progress Prize?

The [rules](https://scrollprize.org/prizes) favour early releases that people use, tested with numbers on public data. They discourage standalone evaluation tools. So we should release:
- A small tool: put in a model and a few traced letters, get a safely tuned model.
- Weights, code, settings and all seeds.
- Side-by-side pictures on 1447 and 0841, including failures.
- The blank-papyrus check.
- Proof that someone else used it. Ask one First Letters hunter to try it.

Awards run from $250 to $20,000. ScribblePU and Reader V4 together won [$1,000](https://scrollprize.org/winners). A small honest gain might fit the low end, but nothing is guaranteed. The 31 December deadline is too soon; aim for the end of January if the monthly prizes continue.

### Prize notes, 23 December 2026
From the [prize page](https://scrollprize.org/prizes), as pasted by Matthias:

| Prize | Fit for us now |
|---|---|
| **Progress Prizes**, $250–$20,000, monthly | **Best fit**, if the result becomes something people can use |
| First Letters, $50,000 per scroll | Maybe later. It needs 10 letters within 4 cm² on an eligible scroll |
| 3D Ink Detection, $150,000 | No. Argus V3 needs a page that is already found and flattened. This prize wants ink found straight from a raw 3D cube |
| PHerc. Paris. 4 title, $50,000 | No. A different problem |
| 2027 Grand Prize, $1 million in total | No. It means unrolling and reading a full scroll |

- **More scrolls:** for ink detection, they ask for before-and-after pictures on several different scrolls. Step 2 covers only 1447, so more scrolls would need a separate plan and Matthias's yes. 0841 stays closed until the final test.
- **License question, still open:** winners must release their method under a permissive license, but the [1447 labels](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces) are CC BY-NC (non-commercial). Ask the organizers whether models trained on them can be released. Not verified.
- **Best Submission of the Month:** $20,000, guaranteed every month.
- **Dates:** the next deadline is 31 December 2026. The page as pasted doesn't list January's.
