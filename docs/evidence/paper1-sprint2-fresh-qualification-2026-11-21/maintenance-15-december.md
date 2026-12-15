# Qualification recovery after the December outage

The 7 December shutdown interrupted 158 fits and stopped the dispatcher. At 15:43 Hobart time on 15 December, the recovered dispatcher held its exclusive lock and all 159 current workers had written fresh search checkpoints. PBS 891068 retained its end and abort mail settings. The primary qualification verdict is pending. [Recomputed counts and ledger](maintenance-15-december.json) · [Original draw](launch-6-december.md)

## What survived

All 18 arrival banks and 207 histories had completed. The 486 planned fit roles accounted for 77 resolved fits, two terminal scientific failures, 158 interrupted first attempts and 249 unstarted fits. The 79 terminal fit receipts retained their original results. All 158 interruptions had PBS exit `-20` and lacked a terminal fit receipt. For the 154 with a recorded start time, adding the reported walltime places the stops between 09:08 and 09:13 on 7 December.

The interrupted jobs used **532.90 one-core hours**. All had written search checkpoints, and 27 had begun the numerical audit. The archived directories contain 25,031 search operations and 2,529 audit rows. Each saved identity header matched its original digest after archival.

## Recorded deviations

I submitted two second attempts before the remaining first attempts to test recovery in search and in the audit. This departed from the [registered admission order](campaign.md). Both workers, PBS 891828 and 891829, refused their old checkpoints because the operating-system kernel had changed. The jobs consumed 69 ledger seconds including rounding. They count against the three-admission limit, leaving one attempt each and two each for the other 156 affected fits.

The checkpoint identity includes the kernel. The new workers matched the accepted source, interpreter, package versions, container and shared input hashes. I archived the incompatible progress and returned all 158 unfinished tasks to the original dispatcher for clean starts on the same inputs. The dispatcher again prioritises first attempts. No partial fit supplies a scientific result. The archived attempts and original charges remain available for review.

The replacement login node required a different Python installation for job submission. The scientific workers use the frozen numerical source `4299b052` and the original image. Before production restarted, **11,962.31 one-core hours** remained under the cumulative **14,675.48-hour** ceiling. The original full-panel forecast was 11,740.38 hours. The comparison gives a budget check, with eventual cost dependent on the remaining fits and paired audits. [Budget and pricing](../paper1-sprint2-speed-2026-11-28/allowance-verdict.md) · [Private recovery evidence](../../bulk-receipts.sha256)
