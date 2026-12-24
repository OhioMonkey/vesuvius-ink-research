# Step 3 files (PHerc. 0846A)
Used by the [locked plan](../../research/step3-plan.md).

- `letters.json`: every letter, why any were dropped, the seeds, the lengths, and each seed's letter list.
- `*_letters.png`: number of the nearest used letter for each pixel (0 = not used). `*_leave_out.png`: hidden papyrus. `*_ink.png`: the drawn ink.
- `*_outlines.png`: the same, for people to look at.
- `prize` is the main test page, `abf2` the second page, `A` and `B` the training sheets.
- `page_sha256.json`: fingerprints of the cut pages, which are too big for the repo.
- Order to remake them: `final_letters.py`, `cut_pages.py`, `check_final.py`. They need the HercuLabels sheets (commit 8f8221d7) and pieces of the public 9.362 µm scan.

Labels: Jeff Chen and David Chen, through HercuLabels, CC BY-NC 4.0. Non-commercial, with credit.
