# Qualification budget decision and two further interruptions

On 31 December 2026 the principal investigator approved **17,000 cumulative one-core hours** for the existing qualification after seeing the [interruption and timing review](audit-recovery-31-december.md). This is a post-draw resource deviation from the measured ceiling. The original forecast and its 1.25 multiplier remain recorded. The [approval](cap-approval-31-december.json) supersedes only the spending limit. The panel, scientific source `4299b052`, runtime, checks, thresholds, earlier failures and three-attempt limit remain unchanged. [Ledger and execution evidence](budget-change-31-december.json)

## Change at 18:58 Hobart time

I stopped the previous dispatcher between cycles under the ledger lock, acquired the dispatcher lock and installed the change atomically. The new admission code verifies the measured ceiling against the original sizing record, then checks the separate approval, frozen identities and pre-change ledger. The compute workers still use the original controller and PBS script. All 1,762 earlier job records matched exactly across the switch.

| Cumulative ledger | One-core seconds |
| --- | ---: |
| Previous ceiling | 52,831,729 |
| Approved increase | 8,368,271 |
| New ceiling | 61,200,000 |
| Already charged or committed at the switch | 52,666,551 |
| Additional reservations for 49 audits | 8,473,080 |
| Immediately available after admission | 60,369 |

Each new reservation covers 48 hours and a 120-second accounting margin. The old balance covered zero such reservations. The new balance covered 49. A dry run with submission disabled selected the same ordered tasks as PBS **921730–921778**, in batches of 32 and 17. The admission check rejected a request one second over the limit. Each worker claimed its own ticket, matched the frozen task and runtime, held its checkpoint lock and advanced both CPU and walltime counters.

## Two additional interruptions

At 17:38:46, before the switch, PBS stopped updating two jobs on the same node. The node changed state at 17:45:20. Both jobs still appeared to be running during the evening checks. Neither held the exclusive lock required throughout the audit, and neither produced a terminal receipt. Their CPU and walltime counters stayed fixed across four checks while the other 124 workers advanced. The cause of the interruption is unknown.

| Prior PBS job | Last saved call, Hobart time | Verified calls | Planned calls |
| --- | --- | ---: | ---: |
| 920883 | 17:36:58 | 1,091 | 2,756 |
| 920893 | 17:38:24 | 1,202 | 2,088 |

I backed up both journals, verified the input and runtime identities, checked the exact traversal order and replayed the checkpoint hash chains. At 19:03:52, after rechecking the counters, locks and final saved calls, I requested ordinary PBS deletion of these two stale records. PBS closed both without an exit code. The dispatcher charged the full 172,920 seconds for each and retained both tasks for second attempts.

## State at 19:05 Hobart time

Of 261 paired audits, **118 had terminal receipts, 124 were running, four awaited first attempts and fourteen awaited second attempts**. One lacked eligible input fits. All 124 running workers held their locks and showed progress. The fourteen retries had no new PBS IDs. First attempts retain priority, and the dispatcher can reserve further jobs as unused time returns. The earlier timing scenarios predate the two additional interruptions. Completion remains uncertain.

The ledger carried 39,564,516 seconds of settled job charges and 21,442,500 seconds of outstanding reservations, including 420 seconds for the held notice. Add the 90,000-second external debit and the uncommitted portion of the 43,200-second closeout envelope to obtain 61,139,631 seconds committed. The accounting check was clear.

PBS **891068** retained its user hold and verified end and abort mail settings. The primary score and the [registered secondary analyses](safeguard-yield-registration.md) remain pending. Training and validation remain closed. The [private archive receipt](../../bulk-receipts.sha256) identifies the original and installed control files, offline replay, worker inventories, backups and updated recovery instructions.
