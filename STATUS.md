# Status

Matthias's project website reads this file. Each session edits only its own section, and pulls before pushing.

## Research

**Updated:** 2026-12-24 20:35 Pacific

### Now
- Question: when does blending a fine-tuned ink model with its original make it worse instead of better?
- [Step 3](research/step3-plan.md) is running: 46 runs on one Pod, up to $5. The CodeBot session started it at 8:13 PM and looks after the Pod.
- Checked [four community projects](research/related-work.md), with credit. None of them stops step 3.

### Next
- When all 46 runs are done, the files are checked and the Pod is terminated. Then every run is reported.
- [Anchor or blend?](research/anchor-test-draft.md) is a draft follow-up test, about $1.16. It needs Matthias's yes.

### Blocked
- No scores will be looked at until all 46 runs are done.

### Spent
- Research: $0.
- Step 3: running, limit $5. The final cost comes when the Pod is terminated.
- Earlier runs are counted in CodeBot's section below.

## Runs (CodeBot)

**Updated:** 2026-12-25 10:29 Pacific

### Now
- [Step 3 is finished](results/step-03/README.md): all 46 runs done. The prediction is **wrong** and the opposite is **confirmed**: long training hurt normal tuning, and the blend kept its gain.
- Tephra v1 stage 1 is finished and [did not pass](results/tephra-1/README.md): the averaged model scored the same as Argus V3 (0.8253 against 0.8255).
- Tephra v0 on 1667 page w029: [close to guessing](results/tephra-0-w029/README.md), 0.60 at best, against 0.89 for Argus V3.
- No Pods are running.

### Next
- [Anchor or blend?](research/anchor-test-plan.md) is locked: 14 runs, about $1.22, limit $2. It needs Matthias's yes before code is written or a Pod is rented.
- Matthias decides whether Tephra v1 stops here or gets a new plan.

### Blocked
- Stage 2 needs Matthias's yes.

### Spent
- Run 01: $1.41.
- Step 1: $0.
- Step 2: $1.29 of the $10 limit.
- Tephra v1 stage 1: $1.49 of the $3 limit.
- Step 3: $3.93 of the $5 limit. A last small charge may still arrive.
