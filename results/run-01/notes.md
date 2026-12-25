# Run 01 notes

**It worked.** Our first ink model shows clear Greek letters. That includes shapes in places where it had no labels.

## What we did
- Followed the basic 2.5D path in [tutorial 5](https://scrollprize.org/tutorial5) with one piece of Scroll 1, `w00_20231016151002`.
- Trained for 20,000 iterations on a rented RTX A5000, 10:14 PM to 1:37 AM (December 23 to 24, 2026).
- Used the finished model on a small area: rows 9216 to 17920, columns 14336 to 28672. We didn't run the full segment.

## Settings
The tutorial's own settings, unchanged: patch size 64 x 256 x 256, batch size 2, learning rate 0.01, fp16. Exact file: `configs/ink_tutorial.json`.

## Results
| Iterations | Labelled ink marked as ink | Labelled blank wrongly marked as ink |
|---|---|---|
| 5,000 | 82% | 39% |
| 10,000 | 77% | 4% |
| 15,000 | 95% | 8% |
| 20,000 | 93% | 4% |

- Measured on the preview crop, counting a pixel as ink when the model says over 50%.
- **This is not a test score.** The model trained on these same labels. This segment has no held-out area to test on.
- At 5,000 iterations the picture is mostly papyrus texture. By 10,000 the letters are easy to see.
- The labelled letters come out clearly. To the left of the labelled ΘΗ, where there were no labels, there are shapes that look like Ν and Ο. More letter-like shapes appear in the row below. An expert hasn't checked them.
- There are still false specks, and some unlabelled shapes are too broken to read.
- Average training loss fell from 0.59 to about 0.09.

Best pictures: `previews/previews_compared.png` and `previews/area_020000_labels.png` (red outlines are the labels).

## Cost
**$1.40** of the $4 limit, from the Runpod balance ($10.00 to $8.60) right after shutdown. A last small charge arrived later, so the final cost is **$1.41**. The Pod ran for about 5 hours. It is terminated and no Pods are running.

## What went wrong
1. **Missing libraries.** The tutorial doesn't mention the C++ libraries its code now needs.
2. **Out of memory.** The build started too many jobs and killed the download too. Capping it fixed that.
3. **Wrong GPU type.** One package was being built for a very old GPU. Fixed with `CUDAARCHS=86`.
4. **Slow build.** We skipped two big packages that this training doesn't use.
5. **92 GB, not 25 GB.** The tutorial's size is out of date. We downloaded only the parts we needed.
6. **No previews from the trainer.** It skips them when there is no held-out area. We made our own from the checkpoints.
7. **Blank predictions (Claude's mistake).** The first pictures were all black, because Claude had skipped a small copy of the image (level 3) that the predictor uses to find papyrus. The model was fine. After fetching it, the predictions worked. This cost only a few minutes.
8. **Disk went slightly over 85%,** to 86%, after that last fetch. Nothing was affected.

## Files
In `~/scrolls/run-01`: `checkpoints/` (5k, 10k, 15k, 20k), `configs/`, `logs/`, `previews/`, `predictions/`. All were checked against the Pod's copies and open correctly.

## Ideas for next time
- Use `scripts/01c_setup_from_saved.sh` to skip compiling. It hasn't been tried on a new Pod yet.
- Hold back some labelled letters as a test area, so we get a real score.
