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
python bot.py run --page MYPAGE --out MYRESULT
```

- **Hold back at least one letter.** Without `test.png`, the tool says it can't tell which version is best, and it gives no score.
- The tool ignores training papyrus within 23 pixels of held-back letters.
- **Check the layer order.** If the original's picture looks like noise, try `--reverse`.

| Option | What it does |
|---|---|
| `--model FILE` | Another starting model with the same network, such as Reader V3 |
| `--test-page FOLDER` | Score on a second page that has `ink.png` and `test.png` |
| `--old FOLDER` | Mix in a labelled page from another scroll. Can be repeated |
| `--steps 500` | Training length. 500 is the default |
| `--whole-page` | Ink pictures of the whole page, not just the labelled part. Slow |
| `--rest 1` | Rest one second after each step, to keep a laptop cool |

## What you get
`compare.png`, `ink_original.png`, `ink_tuned.png`, `ink_blend.png`, `tuned.pth`, `blend50.pth` and `report.json`.

## What to know first
- **Without `--old`, this isn't exactly what we tested.** Our runs took half of each batch from old scrolls. Without that, the model may forget more.
- **Close scores mean nothing.** Changing only the random seed could move AUC by 0.02 in our tests. The tool says "too close to call" below that.
- **Moving the scoring windows alone can shift AUC by about 0.01.** Compare the three versions with each other, not with scores from other tools.
- **A full 500-step run hasn't been tested with this tool.** From the example's speed, we expect roughly 30 minutes of training on a 16 GB M6 Mac, plus the pictures. Our 76 research runs used other code with the same recipe, on a rented GPU.
- **It protects your computer.** On a Mac it handles one patch at a time, uses at most 4 GB on the GPU, and stops if less than 1.5 GB of memory is free. Apart from tiny rounding differences, the training maths is the same.
- **Ink pictures can show letters that aren't there.** Don't read text from them without an expert.

## Check it
`python test_bot.py` runs 13 checks with a made-up page in about a minute. No download needed. It can use up to 6 GB of memory.
