# Start here

**Your question is already partly answered.** A better one is:

> **How can we teach a strong ink model a few letters from a new scroll without making it worse?**

## 10 things to know
1. **Ink models read scans, not Greek.** They mark tiny spots of likely ink. People read the letters ([Grand Prize](https://scrollprize.org/grandprize)).
2. **Start from a free trained model.** Short fine-tunes take minutes ([khj1222](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/15_loso_cross_scroll.md)).
3. **A few labels helped a weaker model a lot.** Half of one Paris 4 segment's labels kept 89% of the gain (same source).
4. **A few labels can hurt a strong model.** One fell from AUC 0.840 to about 0.80 ([Nieuwlaar](https://huggingface.co/Nieuwlaar/ink9um-dense-native)). AUC measures how well ink is told from blank: 0.5 is guessing, 1.0 is perfect.
5. **0009B and 0500P2 are not new to the best models.** Reader v2 trained on both ([source](https://github.com/DomRusso2/reader-v2)).
6. **0841 and 1447 are new** to Reader V3, V5 and Argus V3 ([V5](https://github.com/DomRusso2/reader-v5), [Argus](https://huggingface.co/ruiconte/argus-v3)).
7. **0841 has only 18 labelled letters**, and two of its segments nearly touch ([PR-39](https://github.com/liliandevarieux/vesuvius-841/blob/main/PREREGISTRATIONS.md)). Small gains there can be luck.
8. **Unmarked doesn't mean blank.** Treating it as blank can ruin training ([ScribblePU](https://github.com/DomRusso2/scribble-pu)).
9. **Use at least 3 seeds** (repeat runs with different random starts). Two official seeds differed by 0.22 F1 on one region ([docs/14](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/14_ink9um_scorecard.md)).
10. **Prizes favour useful tools**, not standalone tests ([rules](https://scrollprize.org/prizes)).

## Top angle: safe few-letter tuning
Fine-tune Argus V3 on a few letters. Then mix the new weights with the original ones, so it learns a little and forgets less.

- **Beat:** unchanged Argus V3 *and* normal fine-tuning.
- **Win:** at least 0.02 higher AUC, in all 3 seeds, with at most 1 point more false ink on blank papyrus.
- **Honest odds:** about 1 in 3, my guess. We can't realistically beat the best models at general reading.

## First experiment
**Can letters from the same scroll help Argus V3 at all?**

1. Reproduce Argus V3's published scores. No training yet.
2. Fine-tune on 1447 page w058 and test on w060. Then swap.
3. Use 3 seeds each way: 6 short runs, about $2.
4. Test weight mixes of 25%, 50% and 75%.
5. **If nothing gains 0.01 AUC, stop** and switch to "fewer false letters".

## 4-week plan
| Week | Goal |
|---|---|
| 1 | Finish Run 01 and reproduce the Argus scores |
| 2 | Run the first experiment |
| 3 | Try the mixes and only 3 letters, then lock one recipe |
| 4 | Test once on hidden 0841, then share everything |

Estimated total: 27–36 GPU hours, or $8–10. Keep $15 aside. Full rules are in [how-we-win.md](how-we-win.md).

## 5 questions for the Discord
1. Has anyone mixed a fine-tuned Reader V3 or Argus V3 with its original weights, using letters from the target scroll?
2. Which scrolls were used to train Hecate and ink_canonical_2um?
3. Are 1447 w058 and w060 far enough apart to train on one and test on the other?
4. Are there more human-checked letters for 0841 or 1447, or checked blank areas?
5. If you hunt for first letters, would a "trace 3 letters, get a safely tuned model" tool help you?

## The other files
[history](history.md) · [training guide](training-guide.md) · [data](data.md) · [mistakes](mistakes.md) · [angles](angles.md) · [how we win](how-we-win.md)
