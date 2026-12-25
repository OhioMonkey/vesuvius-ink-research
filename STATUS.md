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

**Updated:** 2026-12-24 18:10 Pacific

### Now
- Tephra v1 stage 1 is finished and [did not pass](results/tephra-1/README.md): the averaged model scored the same as Argus V3 (0.8253 against 0.8255).
- Tephra v0 on 1667 page w029: [close to guessing](results/tephra-0-w029/README.md), 0.60 at best, against 0.89 for Argus V3.
- No Pods are running.

### Next
- Matthias decides whether Tephra v1 stops here or gets a new plan.

### Blocked
- Stage 2 needs Matthias's yes.

### Spent
- Run 01: $1.41.
- Step 1: $0.
- Step 2: $1.29 of the $10 limit.
- Tephra v1 stage 1: $1.49 of the $3 limit. A last small charge may still arrive.
