# How a student could win at one narrow thing

**Honest answer:** we can't realistically beat the best general ink readers. We might beat *normal fine-tuning* when only a few letters are available. My guess is a 1 in 3 chance of a real gain over the unchanged model.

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

**Reproduce it first:**
1. Download Argus V3 and check its published SHA-256 code.
2. Get the same five native segments: 0841 (3) and 1447 (w058, w060).
3. Use the card's settings: 256 px tiles and 8 turned or flipped copies averaged.
4. Resample the 0841 labels onto the 9.366 µm scan, as the card describes. This step is easy to get wrong.
5. Score AUC inside the checked area only.
6. **Pass:** each segment is within 0.01 AUC of [the card](https://huggingface.co/ruiconte/argus-v3). Otherwise fix the setup before training. The 0.01 limit is my choice.

The three 0841 scores will be visible here. That's fine: they are already public, and we make no choices from them.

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
| 1 | **Mix weights:** 25, 50 or 75% new | [Kept old skills](https://arxiv.org/abs/2109.01903) in image models | Half-and-half by [ScribblePU](https://github.com/DomRusso2/scribble-pu), without target letters | Reuse finished fine-tunes; no new training | ~$1 | Best mix gains under 0.01 AUC on 1447 |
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

## 5. What "better" means (fixed before we run anything)

**Main score:** mean AUC over the unseen test segments.

We win only if **all** of these are true on 0841:
1. The average of 3 seeds beats unchanged Argus V3 by **at least 0.02 AUC**.
2. **All 3 seeds** beat it.
3. It also beats normal fine-tuning.
4. False ink on blank papyrus rises by **no more than 1 point**.
5. When we redraw the test letters at random 1,000 times, at least 95% of the redraws still show a gain.

**Why 0.02?** Three seeds of a similar fine-tune differed by 0.010–0.013 on the average of the three 0841 segments ([PR-48](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md)). A smaller gain could be luck.

**Extra luck check:** train once with the letter shapes moved onto blank papyrus. That should *not* help.

**Limit:** 13 test letters can support only a careful claim.

## 6. Four-week plan

**Fixed split**
- **Practice:** 1447. Train on w058 and test on w060, then swap.
- **Hidden final:** 0841. Train on segment B (5 letters), test on w00 and segment A (13 letters). Mask the small area where B passes close to w00. Don't train on w00 or A for this test, because they nearly touch each other.
- **Blank test:** 0139 w053, the page Reader V3 used.

| Week | Do | GPU hours | Stop or go |
|---|---|---:|---|
| 1 | Finish Run 01. Reproduce the five Argus V3 scores. Write the plan and rules in GitHub with a date | 6–8 | Go if scores match within 0.01 |
| 2 | **Can letters help at all?** Normal fine-tune with all ~9 letters: 2 directions × 3 seeds = 6 runs. Save at 0, 100, 250, 500, 1,000 steps | 6–8 | See below |
| 3 | Test the weight mixes on those runs. Then repeat with only 3 letters (6 runs), and one moved-letters check. Choose **one** recipe and lock it | 9–12 | Go if the locked recipe gains 0.01 or more on 1447 |
| 4 | Run the locked recipe on 0841 with 3 seeds, **once**. Make pictures, write up, release | 6–8 | Report the result, good or bad |

**Week 2 decision:** if every checkpoint *and* every weight mix gains less than 0.01, stop. Switch to "fewer false letters" and publish the short negative result.

**Total:** about 27–36 GPU hours, or $8–10. Keep $15 aside for mistakes. A new Pod needs your OK first.

**One change at a time:** weeks 2 and 3 change only the mix, then only the number of letters. ScribblePU and decoder-only wait for a second project.

## 7. What would make it good enough for a Progress Prize?

The [rules](https://scrollprize.org/prizes) favour early releases that people use, tested with numbers on public data. They discourage standalone evaluation tools. So we should release:
- A small tool: put in a model and a few traced letters, get a safely tuned model.
- Weights, code, settings and all seeds.
- Side-by-side pictures on 1447 and 0841, including failures.
- The blank-papyrus check.
- Proof that someone else used it. Ask one First Letters hunter to try it.

Awards run from $250 to $20,000. ScribblePU and Reader V4 together won [$1,000](https://scrollprize.org/winners). A small honest gain might fit the low end, but nothing is guaranteed. The 31 December deadline is too soon; aim for the end of January if the monthly prizes continue.
