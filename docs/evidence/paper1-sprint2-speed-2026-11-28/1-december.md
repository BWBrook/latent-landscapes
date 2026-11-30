# Almost every exact site evaluation came from a rejected inner step

PBS 885905 finished on Monday 30 November at 04:37 Hobart time with exit status 0. All 62 one-core benchmark jobs finished successfully. Together they used 148.33 core-hours of elapsed time and the development ledger charged 148.35. The census had finished on Sunday at 05:02. The final dependency was the AMD pilot, which queued for 27 h 51 min. [Terminal results and receipt hashes](terminal-results.json)

## Reproduction of the saved corridor audit

On the original corridor-0, increased-heterogeneity, arm C dense/lean pair, source `4537394` reproduced all 726 saved calls from their original starting states. The 424 standard and 302 tight calls each reproduced the archived criterion and likelihood-ratio statistic W exactly. Eligibility, nuisance-bound contacts, set membership and recorded failures also agreed. The 8,139 distinct parameter vectors, counting duplicates once within each call, reproduced every archived fixed criterion exactly. An offline rerun of both native reducers and a check against the original checkpoint chain confirmed these results. The unfinished pair had 2,004 planned calls. The other 1,278 remain unevaluated. [Replay registration](registration.md) · [Original rehearsal verdict](../paper1-sprint2-rehearsal-2026-11-22/28-november.md)

Of 4,541,221 attempts to evaluate one site by summing over its raw arrival draws, **4,540,925 (99.9935%)** occurred on inner steps the solver subsequently rejected. The 296 accepted evaluations occurred across 82 saved calls, all at h > 7 and 5 < x ≤ 10. This supports the registered prediction about the range of accepted evaluations. Across all attempts, 71.32% exceeded even the proposed maximum cutoff of 40.

| Evaluator argument x | On accepted steps | On rejected steps |
| --- | ---: | ---: |
| 5 < x ≤ 30 | 296 | 1,176,748 |
| 30 < x ≤ 40 | 0 | 125,407 |
| x > 40 | 0 | 3,238,770 |

The production counter records 4,324,348 exact site evaluations in vectors that returned successfully. The census also counts sites entered before a vector failed. These counts locate work. Timing a candidate on the same calls is still necessary to measure a speedup. All 18 banks failed the registered accuracy rule for extending the cutoff, so the proposed faster evaluator had no eligible setting for that timing comparison. [Cutoff verdict](28-november.md) · [Full histogram](terminal-results.json)

## Matched 120-site pilot

| Processor | Math library | Fit elapsed time |
| --- | --- | ---: |
| Apple M4 | Accelerate | 19.94 min |
| AMD EPYC 7742 | OpenBLAS | 74.32 min |
| Intel Xeon E5-2680 v4 | OpenBLAS | 110.15 min |

All three runs resolved the same fit in 145 evaluation events. The 118 recorded numerical-source and configuration hashes and five input-file hashes agreed. Both cluster runs used one thread and the Haswell OpenBLAS kernel. They agreed exactly on W and all 32 interval upper endpoints. Against the M4 the largest differences were 1.36 × 10⁻¹² in W at shared coordinates and 2.97 × 10⁻¹² in endpoint h. These times describe one 120-site fit. [Platform receipts and comparisons](terminal-results.json)

## Qualification decision

On 1 December Barry retained the **17,000 one-core-hour ceiling** and requested Claude's review of cheaper evaluation of rejected steps. The current solver would require an estimated ceiling of 30,300–30,400 hours under the two rehearsal tail assumptions, and its longest pair exhausted three 48-hour segments. The fresh draw remains on hold. [Rehearsal cost assumptions](../paper1-sprint2-rehearsal-2026-11-22/28-november.md)

The review concerns the trial in `SpatialProfileCriterion._mode_branch` that evaluates the site likelihood and its derivatives before deciding whether to accept the step. Could a likelihood value or a conservative upper bound reject a trial early? Any proposal must account for floating-point rounding, the special acceptance rule near convergence and trial evaluation failures. A prospective test on the saved calls would have to show preserved decisions and measured end-to-end savings. [Trial acceptance branch](../../../src/latent_landscapes/spatial_profile.py)
