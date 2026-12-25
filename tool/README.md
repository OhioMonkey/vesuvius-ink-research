# The BoT tool
Give it an ink model, a flattened scroll page and a few labelled letters. It makes a **normally tuned model**, a **50/50 blend** with the original, and **ink pictures from all three**. If you hold back some letters, it also scores them.

## Try the example
You need Python 3.10 or newer, about 1.5 GB of disk space and 4 GB of free memory.
```bash
cd tool
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python bot.py example
```
The first run downloads Argus V3 (273 MB). After that it takes about a minute on a 16 GB M6 Mac. Open `bot-example-result/compare.png`.

**The example only shows that the tool works.** It trains for 20 tiny steps, so the three pictures look almost the same.

## Get the old-scroll practice pages (recommended)
Tuning on a few new letters can make a model forget what it learned from other scrolls. In all our tests, **half of the training came from old scrolls** to prevent that. Do the same:
```bash
python bot.py old-scrolls
```
This downloads 12 small labelled pieces from 3 old scrolls: about 250 MB, once, in a minute or two. If it stops halfway, run it again.

**If you skip this, our results may not apply to your run.** The tool still works, but it shows a warning.

## Use your own page
Make a folder:

| File | What it is |
|---|---|
| `layers/00.tif, 01.tif, ...` | The flattened page, one picture per layer, at least 17 layers, about 9 µm per pixel. `volume.npy` or `volume.zarr` also work (for Zarr: `pip install "zarr<3"`) |
| `ink.png` | White where you see ink |
| `train.png` | White over the papyrus you checked for training: letters **and** the blank papyrus around them |
| `test.png` (optional) | The same, for letters you hold back |

All pictures have the same width and height as the page.
```bash
python bot.py run --page MYPAGE --old old-scrolls --out MYRESULT
```

- **Hold back at least one letter.** Without `test.png`, the tool says it can't tell which version is best, and it gives no score.
- The tool ignores training papyrus within 23 pixels of held-back letters.
- **Check the layer order.** If the original's picture looks like noise, try `--reverse`.

| Option | What it does |
|---|---|
| `--model FILE` | Another starting model with the same network, such as Reader V3 |
| `--test-page FOLDER` | Score on a second page that has `ink.png` and `test.png` |
| `--old old-scrolls` | **Recommended.** Mix in the old-scroll practice pages. You can also give your own labelled pages from other scrolls |
| `--resume` | Go on with a stopped run: the same command plus `--resume`. Progress is saved every 50 steps |
| `--steps 500` | Training length. 500 is the default |
| `--whole-page` | Ink pictures of the whole page, not just the labelled part. Slow |
| `--rest 1` | Rest one second after each step, to keep a laptop cool |

## What you get
`compare.png`, `ink_original.png`, `ink_tuned.png`, `ink_blend.png`, `tuned.pth`, `blend50.pth` and `report.json`.

## Does it match our research runs?
**Yes, in the one full test we did** (25 December 2026, on a Mac). We repeated a saved [step 2](../results/step-02/README.md) run, `seed1_3_w058-to-w060`: same 3 letters, same seed number, 500 steps, scored on the other 1447 page. Before the run we decided that "about the same" means within 0.02 AUC, with both versions beating the original.

| | Tool: AUC | Saved run: AUC | Tool: false ink | Saved run: false ink |
|---|---|---|---|---|
| Original | 0.791 | 0.791 | 39.8% | 39.8% |
| Normal tuning | 0.822 | 0.817 | 30.8% | 32.0% |
| 50/50 blend | 0.812 | 0.811 | 33.3% | 34.1% |

This table scores both on the same window positions. The tool's own report, which places its windows slightly differently, said 0.784, 0.818 and 0.804. The runs can't be identical, because the tool draws its random patches in a different order and uses fewer old-scroll pages. One run can't prove it always matches.

## What to know first
- **Use `--old old-scrolls`.** Without old-scroll practice, our results may not apply.
- **The practice pages are a small part of what our tests used:** 12 pieces out of 7 GB, picked by a fixed rule from the same data.
- **Close scores mean nothing.** Changing only the random seed could move AUC by 0.02 in our tests. The tool says "too close to call" below that.
- **Moving the scoring windows alone can shift AUC by about 0.01.** Compare the three versions with each other, not with scores from other tools.
- **A full run takes about 45 minutes** on a 16 GB M6 Mac with short rests (`--rest 0.3`): 32 for training, 12 for the pictures.
- **It protects your computer.** On a Mac it handles one patch at a time, uses at most 4 GB on the GPU, and saves and stops if less than 1.5 GB of memory is free or the steps get 3 times slower. Apart from tiny rounding differences, the training maths is the same.
- **Ink pictures can show letters that aren't there.** Don't read text from them without an expert.

## Check it
`python test_bot.py` runs 17 checks with a made-up page in about a minute. No download needed. It can use up to 6 GB of memory.
