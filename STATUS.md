# Status

Matthias's project website reads this file. Each session edits only its own section, and pulls before pushing.

## Research

**Updated:** 2026-12-24 17:37 Pacific

### Now
- Question: when does blending a fine-tuned ink model with its original make it worse instead of better?
- Matthias approved [step 3](research/step3-plan.md): 46 runs on one Pod, up to $5.
- The run code is written, reviewed and fixed. It passed its tests on a toy model.
- Checked [two community projects](research/related-work.md) before renting. Neither one stops step 3, but we found one new limit to report. It is now in the [step 3 plan](research/step3-plan.md), with false ink as an extra measure. The main verdict is unchanged.

### Next
- When the Tephra v1 Pod is terminated, rent an RTX A5000, or an RTX PRO 4000 if none is in stock.
- No scores will be looked at until all 46 runs are done.

### Blocked
- Only one Pod at a time, so step 3 waits until the Tephra v1 Pod is terminated.

### Spent
- Research: $0.
- Step 3: $0 of $5.
- Earlier runs are counted in CodeBot's section below.

## Runs (CodeBot)

**Updated:** 2026-12-24 16:03 Pacific

### Now
- Tephra v1 stage 1 is training: six runs of about 20 minutes on one Pod. The tiny test passed all 47 checks first.
- The rules, the pass bar and the final test were [locked before training](research/tephra-v1-plan.md).

### Next
- Score all six runs and both averages on 1447, copy and check the files, and terminate the Pod.
- Report Tephra v0's result on 1667 page w029.

### Blocked
- Nothing.

### Spent
- Run 01: $1.41.
- Step 1: $0.
- Step 2: $1.29 of the $10 limit. A last charge of about 2 cents arrived after shutdown.
- Tephra v1: stage 1 running, limit $3 of the $15.
