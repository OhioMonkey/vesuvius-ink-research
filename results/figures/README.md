# Charts for the report

**These show PHerc. 0846A scores.** Don't open this folder in a session that must stay blind to them.

| File | What it shows |
|---|---|
| `1-letters` | Number of training letters against AUC (steps 2 and 3) |
| `2-training-length` | Training length against AUC (step 3) |
| `3-false-ink` | False ink by training length and by letters. Lower is better |
| `before-after-*.jpg` | Typical runs, original against tuned and blended. CC BY-NC 4.0. Made by `scripts/make_before_after.py`, which needs the saved predictions on the Mac |
| `data.csv` | Every number behind the charts, one line per run, page and version |

- Each chart is a PNG and an SVG. **Every small mark is one seed, and no run is left out of the groups shown.** Large marks are averages.
- Remake them with `python scripts/make_figures.py` from the repo's main folder. It needs only matplotlib, numpy and the score files in `results/`.
- Not shown: the two 1447 overtraining checks, the wrong-label and no-letter side tests, and the 25% and 75% mixes. They are in [step 2](../step-02/README.md) and [step 3](../step-03/README.md).
- The 0846A panel in `1-letters` has 3 seeds, so it is only a hint.
