# Vesuvius ink research

Training ink detection models for the [Vesuvius Challenge](https://scrollprize.org), which reads burned Roman scrolls from X-ray scans.

**Status:** Run 01 is training: 20,000 iterations, started 10:14 PM on 2026-12-23, expected to end about 1:45 AM.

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

## Not stored here
The dataset, checkpoints (`.pth`) and full-size TIFFs are too big. They go in `~/scrolls/` on the Mac. Keys and tokens are never committed. A pre-commit check blocks common key formats and files over 10 MB; after a fresh clone, turn it on with `git config core.hooksPath .githooks`.
