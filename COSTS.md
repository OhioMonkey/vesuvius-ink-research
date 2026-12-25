# Costs

**Limit for run 01: $4. Final cost: $1.41.**

Prices seen on 2026-12-23 (Secure Cloud, On-Demand). Disk is 100 GB at $0.10/GB/month, about $0.014/hour.

| GPU | GPU $/hour | With disk | In stock |
|---|---|---|---|
| RTX A4500 (first choice) | 0.25 | 0.264 | No |
| RTX 4000 Ada (backup) | 0.28 | 0.294 | No |
| RTX A5000 (proposed) | 0.27 | 0.284 | Low |

| Date | What | Cost |
|---|---|---|
| 2026-12-23 | Planning; starting balance $10 | $0 |
| 2026-12-23 9:19 PM | RTX A5000 Pod started, $0.27/hour + disk | running |
| 2026-12-23 10:14 PM | Setup finished, 55 minutes | about $0.26 so far |
| 2026-12-23 10:14 PM | Estimate for all of Run 01, with 1 hour for prediction and copying | about $1.58 |
| 2026-12-23 11:08 PM | Training at 5,240 of 20,000 iterations | about $0.52 so far |
| 2026-12-24 2:18 AM | Pod terminated after about 5 hours. Balance $10.00 to $8.60 | **$1.40 total** |
| 2026-12-24 noon | Balance now $8.5855: a last small charge arrived after shutdown | **Run 01 is $1.41** |
| 2026-12-24 noon | Step 1 prepared on the Mac | $0 |
| 2026-12-24 12:37 PM | Step 2 Pod started: RTX PRO 4000, about $0.577/hour with a 50 GB disk. Balance $28.5855 | running |
| 2026-12-24 2:52 PM | Step 2 Pod terminated after about 2.2 hours. Balance $27.3194. A last charge of a few cents may still arrive | **Step 2 is $1.27** of the $10 limit |
| 2026-12-24 3:20 PM | Step 2's last charge arrived. Balance $27.2969 | **Step 2 is $1.29** |
| 2026-12-24 3:36 PM | Tephra v1 stage 1 Pod `qf0zxmevbmjqca` started: RTX PRO 4000, $0.57/hour plus a 70 GB disk. Stops by itself at 8:28 PM. The cheaper RTX A5000 sold out as we asked for it | running, limit $3 |
| 2026-12-24 6:10 PM | Tephra v1 stage 1 Pod terminated after about 2.6 hours, Tephra v0 test included. Balance $25.8101. A last small charge may still arrive | **Stage 1 is $1.49** of the $3 limit |
| 2026-12-24 7:57 PM | Step 3 Pod `um0guv6sh5bfjf` started: RTX PRO 4000, $0.57/hour plus disks (about $0.58). Balance $25.8094. Stops by itself at 4:25 AM. The cheaper RTX A5000 sold out as we asked for it | running, limit $5 |
| 2026-12-25 2:47 AM | Step 3 Pod terminated after about 6.8 hours, all 46 runs done. Balance $21.8782. A last small charge may still arrive | **Step 3 is $3.93** of the $5 limit |
