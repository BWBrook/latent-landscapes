# Twelve interrupted paired audits on 30–31 December 2026

At 15:13 Hobart time on 31 December, the original dispatcher had **twelve verified audits waiting for a second attempt**. None had a replacement PBS job ID. The other 82 running audits had advancing resource counters and held the expected checkpoint locks. The launcher remained active throughout. The qualification verdict is pending. [Counts, per-job positions and timing scenarios](audit-recovery-31-december.json)

## What happened

Each incident involved four workers on a single compute node. The three incidents involved different nodes. The evidence establishes the points at which PBS deleted jobs or stopped updating them. It does not establish the underlying hardware, software or staffing cause.

| Hobart time | Original PBS jobs | Event | Saved calls |
| --- | --- | --- | ---: |
| 30 Dec 07:01 | 920787, 920789, 920791, 920957 | PBS deleted the jobs with exit −20 | 178 |
| 30 Dec 20:40 | 920757, 921192, 921409, 921416 | CPU and walltime counters froze together | 2,241 |
| 31 Dec 02:57 | 920852, 920861, 920862, 920882 | PBS deleted the jobs with exit −20 | 2,703 |

The four stale entries continued to show as running for more than 18 hours. Their latest checkpoints were unchanged, the audit processes no longer held their locks and none had a terminal receipt. All 82 controls held locks and advanced their walltime counters. I backed up all twelve journals and verified the original task, runtime, inputs, exact traversal order and hash chain of **5,122 calls**. I then rechecked the four stale records individually and used ordinary PBS deletion on those IDs only. PBS returned terminal records without an exit status. The dispatcher reconciled them at 15:12:53. Every other ledger entry remained identical across the intervention.

All six [28 December restarts](node-recovery-28-december.md) resolved. The panel now has 484 resolved fits and the two existing scientific failures on one base dataset. The failures prevent one gradient check and one paired audit. The other 206 gradient checks and all nine integration screens have terminal receipts. Of the 260 paired audits with usable inputs, 110 have terminal receipts, 82 are running, 56 await their first attempt and twelve await retries. These counts describe execution. The scorer will assess the scientific results.

## What the queue can fund

Under the [registered policy](campaign.md), unstarted work takes precedence over retries. An offline replay of the frozen admission function placed the twelve retries in positions 57–68 at the snapshot. Each has two admissions left. The dispatcher checks for released capacity every two minutes. It retains the original inputs and can resume each audit from its saved calls.

Eight jobs had no reported walltime and four lacked exit status. Their full reservations remain charged, **576.40 one-core hours** in total. The ledger had 18.56 hours free to reserve. A new job requires 48 hours plus a 120-second margin. The running jobs will return unused time as they settle. Subtracting their already reported usage leaves at most **2,264.81 hours** of new computation at the [fixed 14,675.48-hour ceiling](../paper1-sprint2-speed-2026-11-28/allowance-verdict.md), including work still to be done inside those running jobs. The closeout reserve stays protected.

## Timing sensitivity

The saved progress and exact union grids left 266,770 calls across 150 paired audits at the inventory. I compared three ways of predicting the cost and replayed the registered queue order under each. These operational scenarios were calculated after the interruptions. They have no role in the scientific gate.

| Timing assumption | Work remaining in core-hours | Shortfall in core-hours | Unfinished pairs at the current cap |
| --- | ---: | ---: | ---: |
| Use completed timings by arm and view | 2,682.40 | 417.59 | 37 |
| Adjust each started pair by its own measured pace | 3,106.74 | 841.93 | 43 |
| Also adjust unstarted pairs by the median running pace in their arm | 3,216.86 | 952.05 | 47 |

The first calculation uses total probe seconds divided by calls in each arm and each of the four views. It draws on 48 completed pairs in arm A, 54 in B and only eight in C. Finishers can be faster than pending cases. The second calculation scales each started pair's remaining work by the ratio of measured to projected time between its first and latest saved calls. The third applies the median of these factors among active jobs in the relevant arm to each unstarted pair. Work on later views may run at a different relative speed.

The queue calculation uses the first-attempt rule, the 48-hour segments, the three-attempt limit, an assumed minute of setup per new slot and immediate starts when funded. It assumes no further node losses. **None of the twelve retries was admitted in any of the three current-cap scenarios.** In a separate comparison at 17,000 cumulative hours, all twelve restarted and all remaining pairs finished in each scenario. These are estimates. The operational limit has not changed.

PBS **891068** retains the verified end and abort email. Reconcile the native ledger, any resource stop, the frozen index and the primary score on notification. The [two registered safeguard analyses](safeguard-yield-registration.md) follow the primary score. Training and validation remain closed. [Private archive checksum](../../bulk-receipts.sha256)
