# Research log

Newest entry last. Times are Pacific.

## 2026-12-23: Planning run 01

**Goal:** train a first ink detection model by following tutorial 5, spending $4 at most.

**Why this path:** 2.5D is the tutorial's basic route. It needs one 25 GB segment instead of the full dataset, which is hundreds of GB.

**What we did**
- Read the tutorial from "The dataset" through "Inference".
- Checked the Runpod balance, GPU prices and stock.
- Wrote the training config and the first two Pod scripts. None of them has been run yet.
- Made this repo.

**What we found**
- The tutorial says 20,000 iterations take about 1.5 hours on an H100. Our card will be slower; a speed test will show by how much.
- The tutorial segment has no validation mask. This run can show training loss and predicted ink images, but no accuracy on held-out data. Clear letters in areas without labels would be encouraging, but are not a measured score.

**What went wrong**
- Both chosen GPUs, RTX A4500 and RTX 4000 Ada, were sold out on Secure and Community Cloud.
- The PyTorch 2.8.0 template adds 50 GB of persistent storage we don't want. Plan: use its image directly instead.

**Proposed instead:** RTX A5000 (24 GB), about $0.284 an hour with a 100 GB disk.

**Next:** Matthias approves or rejects the RTX A5000 Pod.
