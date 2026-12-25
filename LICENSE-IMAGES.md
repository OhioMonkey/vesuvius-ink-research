# Licence for pictures and data

**The [MIT licence](LICENSE) covers our code, charts and text. It does not cover pictures or files made from scroll scans or ink labels.** Those are **[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): share with credit, not for commercial use.**

| Files | Made from |
|---|---|
| `configs/step-02/*.png`, `research/measurements/*.png` | 1447 labels by [YoussefMoNader](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces); `labels.png` also shows Vesuvius Challenge labels |
| `configs/step-03/*.png` | 0846A labels by Jeff Chen and David Chen, through [HercuLabels](https://github.com/Dreamskid/herculabels) |
| `tool/example/` | 1447 scan and labels, as above |
| `tool/old-scrolls/*/volume.npy` (downloaded by the tool, not stored here) | Vesuvius Challenge scans |
| `results/figures/before-after-*.jpg` | Both sets of labels, and Vesuvius Challenge scans |
| `results/step-01/*.png`, `results/step-02/*.png` | 1447 labels and scan |
| `previews/` | [Vesuvius Challenge](https://scrollprize.org/data) scans and labels |

`tool/ink_model.py` and the marked parts of `tool/bot.py` come from [ink-swarm](https://github.com/ruiconte/ink-swarm) by ruiconte, under its own [MIT licence](tool/LICENSE-ink-swarm).

The label masks in `tool/old-scrolls/` come from [reader-v2-labels](https://huggingface.co/datasets/domenicor046/reader-v2-labels) by domenicor046, under the MIT licence. We cut out small pieces.

**Not settled:** whether models tuned on non-commercial labels can be released under a permissive licence. We haven't released any tuned weights.
