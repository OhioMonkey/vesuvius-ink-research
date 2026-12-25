# Tephra v0 on 1667 page w029

**Finished 24 December 2026.** Tephra v0 is the model from Run 01. This is the held-out area of a scroll it never saw.

## Short answer
**Tephra v0 doesn't read this scroll usefully.** Its best score is close to guessing, and Argus V3 is far better.

| Model | AUC, all held-out | False ink | AUC, far from Argus's training area | False ink |
|---|---|---|---|---|
| Tephra v0, layers forward | 0.453 | 86.8% | 0.612 | 75.2% |
| Tephra v0, layers reversed | 0.596 | 70.8% | 0.633 | 71.1% |
| Argus V3 | **0.887** | **20.8%** | **0.873** | **22.7%** |

0.5 is guessing. False ink is the share of blank papyrus marked as ink when 80% of the real ink is found. "Far" means more than 384 pixels from the area Argus could train on.

## This is not an even match
- **Argus V3 trained on other parts of 1667.** Tephra v0 never saw this scroll.
- **They read different scans of the same spot:** Tephra v0 the sharp 2.4 µm scan, Argus V3 a version pooled to 9.6 µm.
- Tephra v0 is a small first model, made for $1.41.

## Checks
- We ran both layer directions because the right one wasn't known in advance.
- The forward result was made twice, on the Mac and on the Pod. They agree to within 0.001 at every pixel.
- One missing package, `vc_reader`, was replaced by the same formula in plain Python. It matches Run 01's official output (correlation 0.99995).
- The Mac ran low on memory during the reversed check, so it ran on the stage 1 Pod.

Numbers: `report.json`. The `_pod` scripts are the versions used on the Pod.
