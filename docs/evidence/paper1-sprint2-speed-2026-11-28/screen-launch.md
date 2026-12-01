# Native comparison of the rejected-trial screen

Candidate `7a152d4` is running under the comparison frozen in `902dc4e`. All 72 focused solver and evaluator tests passed. The local comparison harness also detected a one-ULP change in a fixed criterion, reversed timing order and a change of CPU between the paired runs. The full-pair harness detected a one-ULP change in W and rejected a pre-existing checkpoint. [Decision and selections](screen-registration.md)

| PBS job | What its email covers |
| --- | --- |
| **887409** | All 18 bank comparisons, 8,139 fixed-vector checks and 32 same-core X/Z timings. An initial scientific failure prevents the follow-on measurements. |
| **887434** | The final measurement status after the full corridor audit, 40 pricing probes across ten other audit pairs and three lean fits have finished or skipped. Native accounting supplies the final price when the measurements are complete. |

All 58 numerical workers in the initial stage started. At the 14:31 Hobart check on 1 December, one had finished successfully, 57 were running and 26 jobs were waiting on dependencies. The first completed timing, PBS 887385, used one Intel core for both executions of archived call 424. Its criterion, W, eligibility, contacts, membership and failures matched X and the archive exactly. The weighted speed ratio requires the full timing sample. [Native launch summary](screen-launch.json)

The 60 initial jobs reserve at most 160.5 one-core hours. The 24 conditional jobs reserve up to 612.15 additional one-core hours, including three 48-hour slots for the longest audit and each pricing fit. Each follow-on numerical run requires a passing initial verdict. The fresh qualification ceiling is 17,000 one-core hours and awaits measured pricing. [Evidence archive checksums](../../bulk-receipts.sha256)
