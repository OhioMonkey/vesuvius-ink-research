# BoT: Blend or Tune
**You have a new scroll and only a few labelled letters. Should you tune an ink model on them, blend it with the original, or leave it alone?**

**[Read the 2-page report (PDF)](report/BoT-report.pdf)**

We tested this with 76 training runs on two Herculaneum scrolls, PHerc. 1447 and PHerc. 0846A. This repo has the results, including the bad runs, and a [small tool](tool/README.md) to try it yourself.

- **Normal tuning:** keep training a finished model on your letters.
- **Blend:** average the tuned model with the original, half and half. It needs no extra training. The idea is [WiSE-FT](https://arxiv.org/abs/2109.01903), not ours.

## What we found
Starting model: [Argus V3](https://huggingface.co/ruiconte/argus-v3). Numbers are the average change in AUC against it. Higher is better.

**Letters** (1447, both pages, 500 steps, 10 runs per row)

| Letters | Normal tuning | Blend | Runs worse than the original: normal / blend |
|---|---|---|---|
| 1 | -0.003 | **+0.009** | 7 of 10 / 3 of 10 |
| 3 | +0.014 | +0.014 | 2 of 10 / 0 of 10 |
| All (10 or 12) | **+0.021** | +0.017 | 0 of 10 / 0 of 10 |

**Training length** (0846A main page, 3 letters, 8 runs per row)

| Steps | Normal tuning | Blend | False ink: normal / blend (original 37.4%) |
|---|---|---|---|
| 100 | **+0.018** | +0.011 | 33.9% / 35.2% |
| 500 | **+0.028** | +0.025 | 31.9% / 32.3% |
| 2,000 | +0.011 | **+0.026** | 37.0% / 33.0% |
| 8,000 | +0.011 | **+0.021** | 36.9% / 34.5% |

Bold is the higher average, not always a clear win.

- **The best average on the main 0846A page was short normal tuning (500 steps), not the blend.** The two were too close to separate there.
- **The blend is safer when things go wrong:** with a single letter, or with too much training.
- **Our prediction was wrong, but narrowly.** We expected long training to make the blend worse than the original. At 8,000 steps it was still better. It had started to slip, though, so longer training could still do harm.
- **On the second 0846A page, changes were small,** and false ink hardly improved.

![Training length](results/figures/2-training-length.png)

More: [letters chart](results/figures/1-letters.png) · [false ink chart](results/figures/3-false-ink.png) · [step 2 results](results/step-02/README.md) · [step 3 results and correction](results/step-03/README.md)

## What to do with this
A starting point, not a rule:
1. **One letter:** use the blend.
2. **Three letters or more:** tune briefly, around 500 steps. The blend is a good backup.
3. **Always hold back some letters and compare.** Sometimes the original is best.

## Before and after
Typical runs, not the best ones: for each page, the seed closest to the average with 3 letters and 500 steps. **The changes are small, and tuning didn't make new words readable.**

![0846A](results/figures/before-after-0846a.jpg)
![1447 w058](results/figures/before-after-1447-w058.jpg)

[The other 1447 page](results/figures/before-after-1447-w060.jpg)

## Try the tool
```bash
cd tool
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python bot.py example
```
It downloads Argus V3 (273 MB) the first time.

For your own page, get the old-scroll practice pages first (250 MB, once). **All our tests used old-scroll practice, so without it our results may not apply.**
```bash
python bot.py old-scrolls
python bot.py run --page MYPAGE --old old-scrolls --out MYRESULT
```
[How to make the page folder](tool/README.md#use-your-own-page).

## Limits
- Two scrolls, one starting model and few test letters.
- The 1447 letters were counted by eye. No Greek reader has checked them.
- **The 0846A test letters may favour tuned models.** Experts read them from a map made by models trained on our practice sheets, so gains over the original could look too big ([details](research/related-work.md#does-the-same-problem-affect-us)).
- We didn't measure how much the models forget about old scrolls.

## How we worked
The [step 2](research/step2-plan.md) and [step 3](research/step3-plan.md) rules were locked before their runs, and the git history shows the dates. Steps 1 to 3 cost $5.25. The code was written and run by Claude (Anthropic), directed by Matthias.

## Credits
- **Scans:** Vesuvius Challenge. Giorgio Angelotti, Stephen Parsons, Sean Johnson, Elian Rafael Dal Prà, Johannes Rudolph, Paul Tafforeau, Alessandro Mirone, Paul Henderson, Hendrik Schilling, Forrest McDonald, David Josey, Youssef Nader, C. Seth Parker, W. Brent Seales. [Vesuvius Challenge - CT Scans of Herculaneum Papyri](https://scrollprize.org/data).
- **Model and training code:** ruiconte, [Argus V3](https://huggingface.co/ruiconte/argus-v3) and [ink-swarm](https://github.com/ruiconte/ink-swarm).
- **1447 pages and labels:** [YoussefMoNader](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces).
- **0846A labels:** Jeff Chen and David Chen ([HercUeNet](https://github.com/jeff-j-chen/HercUeNet)), through [HercuLabels](https://github.com/Dreamskid/herculabels). The papyrology team read the letters.
- **Old-scroll labels:** [domenicor046](https://huggingface.co/datasets/domenicor046/reader-v2-labels).
- **Others who worked on this before us:** Jonathan8520, stichos, Lilian Devarieux and more, in [related work](research/related-work.md) and [START-HERE](research/START-HERE.md).

## Licence
Our code is [MIT](LICENSE). **Label and scroll pictures are not: they are CC BY-NC 4.0, for non-commercial use with credit** ([list](LICENSE-IMAGES.md)).

## What's in here
| Where | What |
|---|---|
| [report/](report/BoT-report.pdf) | The 2-page report |
| [tool/](tool/README.md) | The tool and its example |
| [results/](results/) | Every run, charts and pictures |
| [research/](research/START-HERE.md) | Plans, checks and background |
| [LOG.md](LOG.md), [COSTS.md](COSTS.md), [COMMANDS.md](COMMANDS.md) | What happened, what it cost, what was run |
| `scripts/`, `configs/` | Code and settings of the runs |

**Tephra** is a separate practice project in the same repo. [Tephra v0](results/run-01/notes.md) came from the Vesuvius Challenge [tutorial](https://scrollprize.org/tutorial5), with their [code](https://github.com/ScrollPrize/villa) (MIT) and data. [Tephra v1's first stage](results/tephra-1/README.md) didn't pass its test.

After a fresh clone, turn on the check that blocks keys and big files: `git config core.hooksPath .githooks`.
