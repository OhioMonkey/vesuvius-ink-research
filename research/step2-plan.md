# Step 2 plan: how many letters are enough?

**Written 23 December 2026, before any runs. Not approved yet.** If this plan changes later, we add a dated note and keep the old text.

## Question
> **How many labeled letters does an ink model need before training on a new scroll helps, and is blending safer when there are only a few?**

## Matthias's prediction (locked before any runs)
> **Blending wins with 1 to 3 letters. Normal training wins with more.**

## The three versions
- **Original:** Argus V3, unchanged.
- **Normal:** Argus V3 after a short training on the chosen letters.
- **Blend:** part original, part normal. It needs no extra training.

## The runs

| | Full version | Smaller version (my pick) |
|---|---|---|
| Letters | 1, 3, 6, all | 1, 3, all |
| Directions | w058 → w060, and w060 → w058 | Same |
| Seeds | 5 | 5 |
| **Training runs** | **40** | **30** |
| GPU hours, with setup | 12–20 | 10–16 |
| Cost at $0.284 an hour | $3.40–5.70 | $2.80–4.50 |

"All" means about 10 letters on w058 and 12 on w060. That's my count by eye from [this picture](measurements/1447-letters.png). Some letters touch or are broken, so someone who reads Greek should check it.

**Where the time comes from:** I assume 15–25 minutes per run, scoring included. [HercUeNet](https://github.com/jeff-j-chen/HercUeNet) needed about 25 minutes for 1,000 bigger steps on a GPU it doesn't name. We time the first two runs. If the total would pass $5, we stop and ask.

## How letters are picked
1. Before any run, we outline every letter and give it a number.
2. Each seed shuffles the letters in its own order.
3. We train on the first 1, then the first 3, then the first 6, then all. So the 3 letters always include the 1.
4. Normal and blend always use the same letters.
5. The lists are saved to GitHub before training.

With "all", every seed uses the same letters. Only the training randomness changes there.

**Letters we didn't pick are hidden, not called blank.** Each letter comes with the checked papyrus nearest to it. The rest is ignored. Otherwise we would teach the model that real ink is blank.

## Settings that stay the same
- 500 training steps, 256 px patches, batch 8, learning rate 0.00025.
- Half the examples come from old scrolls. **None come from 0841.**
- Training pixels within 23 voxels of the other page's checked area are left out.
- We also save steps 100 and 250. They only show whether stopping early works as well as blending. They can't change the main result.
- Argus's [training code](https://github.com/ruiconte/ink-swarm/blob/main/train.py) mixes the clock into its random numbers. We must remove that, or a seed can't be repeated.

## Picking the blend
We try 25%, 50% and 75% normal. The best amount in one direction is scored in the other direction, then we swap. We use one amount for all letter counts.

## What counts as a real gain
1. For each seed, average the gain over both directions. That gives 5 numbers.
2. **Bar = 0.95 × their standard deviation** (a one-sided 95% test).
3. The average gain must be above the bar.
4. It must also stay above zero in at least 95% of random redraws of the test letters.

**"Training helps" at N letters** means normal or blend beats the original by this rule, at N and at every larger count we test.

**"Blending is safer"** means both of these are true:
- Its worst seed is better than normal's worst seed.
- It doesn't mark more blank papyrus as ink.

## How we judge the prediction

| Result | Verdict |
|---|---|
| Blend beats normal at 1–3 letters (averaged), and normal beats blend at 6 and all (averaged) | Right |
| Only one half is true | Half right |
| Either half is clearly reversed | That half is wrong |
| The difference is under the bar | Can't tell |

The smaller version uses "all" alone for "more".

## Limits
- 1447 is one scroll, and its two pages are neighbouring layers. The answer may not fit other scrolls.
- There are only about 10–12 test letters each way.
- Without 6 letters, the smaller version can't show where between 3 and 10 the change happens. If the winner does change, 10 more runs can fill that in for about $1.
- Before any 0841 test, we still need the check with letters in the wrong place.
