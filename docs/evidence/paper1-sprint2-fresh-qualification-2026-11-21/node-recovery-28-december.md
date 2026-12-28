# Six interrupted fits resumed on 28 December 2026

PBS deleted six jobs with exit `-20` after two compute nodes failed. By 18:33 Hobart time all six replacements were running and had saved new work. The remaining **480 of 486 fit roles** had matching terminal receipts. Of these, 478 resolved. The [two scientific failures recorded by 15 December](maintenance-15-december.md) still stand. They are the dense and lean fits for the same base dataset. The qualification verdict is pending.

## What stopped

The last recorded dispatch state on 18 December was 480 terminal fits and six active workers. The last ledger update preceded the 19 December login-host reboot by about three minutes. On 28 December the dispatcher was absent, its lock was free and neither a score nor an intervention notice existed. The only remaining live allocation was the held notification. The original process could not survive the reboot to handle the later worker exits.

PBS recorded two deletions on 23 December and four on 28 December, Hobart time. The six fits last saved progress on 15–17 December. The deletion times do not measure runtime. All 18 bank and 207 history receipts survived. Of the 158 fits interrupted on 7 December, 156 had since resolved. The other two were among these six. Fourteen separate allocations ended at the 48-hour limit with exit 271. All 14 affected fits later resolved.

## Recovery

| Deleted job | Replacement | Attempt of three | Saved work at restart | At 18:33 |
| --- | --- | --- | --- | --- |
| 891920 | 920290 | 2 | 41 search operations | 97 |
| 891921 | 920291 | 2 | 47 search operations | 103 |
| 891922 | 920292 | 2 | 41 search operations | 78 |
| 891923 | 920293 | 2 | 45 search operations | 92 |
| 901798 | 920294 | 3 | 111 audit rows | 112 |
| 912828 | 920295 | 3 | 78 audit rows | 80 |

I checked the frozen panel, source `4299b052`, six checkpoint identities, 174 distinct input files and the 899 saved checkpoint payloads before restarting the original dispatcher at 18:04 Hobart time. The six replacements used the original task digests. All 694 prior search operations and 189 audit rows matched their pre-restart hashes. For both audit restarts, the evaluation stream matched the saved stage and previous attempt byte for byte. [Counts and checkpoint positions](node-recovery-28-december.json)

## Cost and next check

The 889 terminal allocations since launch matched the frozen accounting rule. PBS omitted walltime for the six deleted jobs. The ledger therefore retains all **288.20 one-core hours** reserved for them, including margins. This is a conservative charge. By restart, fit charges including earlier interruptions totalled **6,370.15 hours**, against an [original estimate](../paper1-sprint2-speed-2026-11-28/allowance-verdict.md) of 3,403.79.

Before the six new reservations, **6,359.65 hours** remained under the unchanged cumulative ceiling of 14,675.48 hours. The new reservations temporarily reduced the available balance to 6,071.45 hours. The original estimate for all 261 paired audits was 8,187.77 hours, with a faster scenario of 6,226.39. The actual cost depends on eligible pairs, time per probe and remaining fit work. The panel could reach the spending limit before all checks finish. The registered dispatcher protects the closeout reserve and records missing work for the scorer.

PBS **891068** retained its user hold and verified end and abort email. On notification, reconcile the accounts and check the bound index and primary verdict before the [two registered secondary analyses](safeguard-yield-registration.md). Training and validation remain closed. [Recovery records and verification script](../../bulk-receipts.sha256)
