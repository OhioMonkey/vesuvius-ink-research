# Step 1: Argus V3's two 1447 scores, reproduced

**Both match.** Run on Matthias's Mac on 2026-12-24 for $0.

| Page | Our AUC | Target | Difference | Allowed |
|---|---|---|---|---|
| w058 | **0.8598** | 0.860 | -0.0002 | 0.002 |
| w060 | **0.7914** | 0.791 | +0.0004 | 0.002 |

The card's other numbers, ours / card: balanced accuracy 0.779 / 0.779 and 0.679 / 0.680; Dice 0.666 / 0.666 and 0.558 / 0.558; blank papyrus marked as ink 25.5% / 25.4% and 39.8% / 39.8%.

- **Layer order:** the reversed order (`-rev`) is the right one, as the 1447 card says. The other order scores 0.480 and 0.509, which is about chance.
- **Settings:** 256 px tiles, 17 layers, batch 8, 8 turned or flipped copies, no depth shift. Argus's own code at commit `0adb666f1f6d079c74b36a5440538e144258cd18`.
- **One difference:** the Mac used 32-bit numbers. The original uses 16-bit (bf16), which that code only turns on for NVIDIA cards.
- **AUC method:** Argus's code samples 400,000 pixels. Using every checked pixel gives 0.8602 and 0.7908.
- **Pictures:** `*_vs_labels.png` has the prediction on top and the labels below. Large `.npy` maps stay in `~/scrolls/step-01/results`.
- **Files:** `scores.json` (scores, settings, versions), `packages.txt`, `run.log`, `SHA256SUMS`. Script: `scripts/step1_score.py`.

Credits: [Argus V3](https://huggingface.co/ruiconte/argus-v3) by ruiconte (MIT); [1447 surfaces and labels](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces) by YoussefMoNader (CC BY-NC 4.0).
