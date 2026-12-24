# Vesuvius ink research

Training ink detection models for the [Vesuvius Challenge](https://scrollprize.org), which reads burned Roman scrolls from X-ray scans.

**Status:** Step 2 is finished: 30 runs on how many labeled letters a model needs. The prediction was half right. See [the results](results/step-02/README.md).

Run 01 is finished and worked: clear letters for $1.41. See [the notes](results/run-01/notes.md) and [the comparison picture](previews/run-01/previews_compared.png).

| Where | What |
|---|---|
| [LOG.md](LOG.md) | Dated research log: what we tried, why, what happened, what went wrong |
| [COMMANDS.md](COMMANDS.md) | Commands that were run |
| [COSTS.md](COSTS.md) | Prices and money spent |
| `configs/` | Training settings |
| `scripts/` | Setup, training and inference scripts |
| `logs/`, `previews/`, `results/` | Output from each run |

## Run 01
The basic 2.5D path from [tutorial 5](https://scrollprize.org/tutorial5) on one segment, `w00_20231016151002` (PHerc. Paris. 4, Scroll 1). Budget: $4.

## Tephra v0
**Tephra v0** is the name of the model from Run 01. Tephra is the ash and rock a volcano throws out.

- **What it is:** a practice model, for learning how training works. It isn't meant to beat other models.
- **Training:** one segment of PHerc. Paris. 4 (`w00_20231016151002`), with the tutorial's settings. Only the data folder path is different. The final version will be the 20,000-iteration checkpoint.
- **Not tested for accuracy:** the segment has no held-out test area, so this run can't give a score. We also don't know if it works on other scrolls.
- **File names:** folders and files still say `run-01` and `ink_tutorial`, so nothing breaks.

**Credit:** Tephra v0 is built on the Vesuvius Challenge's work: their [ink detection tutorial](https://scrollprize.org/tutorial5), their [villa code](https://github.com/ScrollPrize/villa) (MIT license) and their [scroll data and labels](https://scrollprize.org/data) (CC BY-NC 4.0 unless noted otherwise). Before publishing anything, check their "How to Cite" section for the right citation.

## Not stored here
The dataset, checkpoints (`.pth`) and full-size TIFFs are too big. They go in `~/scrolls/` on the Mac. Keys and tokens are never committed. A pre-commit check blocks common key formats and files over 10 MB; after a fresh clone, turn it on with `git config core.hooksPath .githooks`.
