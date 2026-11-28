# Nine-dataset qualification rehearsal

The [28 November result](28-november.md) records the scorer's exit 2, eight complete verdicts, the unfinished corridor-0 comparison and the cost floor above the authorised ceiling. The [23 November update](23-november.md) records the gradient decision, bound-stencil counts, integration screen and continuations. The 22 November launch assessment follows.

At 17:02 Hobart time on 22 November, all nine gradient jobs had finished. All nine failed the registered gradient check. Eleven paired audits and one integration screen were running. PBS **883097** will run the scorer after the workers finish and send completion or abort mail. The full dataset verdicts and the fresh-panel resource decision await those results. [Native launch record](launch.json) · [Correspondence 3648](../../correspondence/thread-0087.md)

## What the gradients show

Each dataset contributed four free optima (dense and lean, standard and tight). The audit compared five gradient components at two step sizes at each optimum. All 36 large-step detection-SD comparisons failed. The other 324 component comparisons passed. All nine worker processes exited zero and produced complete receipts. Their total PBS walltime was 1,663 one-core seconds.

The smaller step was 30% of the larger. Across the 36 optima, the smaller detection-SD discrepancy was 8.85–9.20% of the larger discrepancy. Second-order truncation predicts 9%. Four of five Arm A datasets had a large-step discrepancy of 7.41–8.46 × 10⁻⁵. The connected-2 window-low Arm A case had a smaller discrepancy of 2.54 × 10⁻⁵ and the same step-size dependence. The table gives the largest absolute discrepancy across all nine datasets. [Per-dataset results, timings and receipt hashes](gradients.json)

| Comparison | Largest absolute discrepancy | Outside the registered tolerance |
| --- | ---: | ---: |
| Larger step, detection SD | 8.46 × 10⁻⁵ | 36 / 36 |
| Smaller step, detection SD | 7.61 × 10⁻⁶ | 0 / 36 |
| Both steps, four other coordinates | 4.69 × 10⁻⁷ | 0 / 288 |
| Richardson extrapolation, all five coordinates (diagnostic) | 1.46 × 10⁻⁷ | 0 / 180 |

The audit perturbs the free parameters and reoptimises the latent mode at each trial. The fitter differentiates site contributions at fixed latent predictors and includes the mode response. This gives the numerical reference a different calculation path. For every component we reconstructed both finite differences from saved objective values, checked their stencil direction and step, and reapplied the original tolerance. All 180 coarse/fine pairs used matching directions. Extrapolation used the squared ratio of the two actual steps. [Audit implementation](../../../scripts/audit_sprint2_pair.py) · [Fitter implementation](../../../src/latent_landscapes/spatial_profile.py)

The nine failures remain recorded. For a future qualification, we recommend Claude’s proposed change to compare against the extrapolated reference at the existing absolute and relative tolerance, retain both raw stencils, and specify a common inward direction if either step would cross a bound. Claude has the proposal for independent review.

## Paired-audit time and restart

The historical projection uses 24 archived replays with 12,460 timed calls. One estimate applies the pooled rate to all calls. The other applies rates specific to the spatial standard, spatial tight, exposure and constant views. These are projections of individual worker time. [Reproduction script](pair-projection.py) · [Projection results](pair-projection.json)

| Old pairs | Above 40 h, pooled / by view | Above 48 h, pooled / by view | Maximum hours, pooled / by view |
| --- | ---: | ---: | ---: |
| 168 dense/lean | 3 / 8 | 0 / 0 | 40.80 / 41.95 |
| 50 independent-bank | 0 / 0 | 0 / 0 | 37.78 / 37.35 |

For the 11 selected rehearsal pairs, the estimates total 304–312 one-core hours. The longest projects to 40.26 hours. Actual time on the historical timing runs ranged from 0.49 to 1.87 times the view-specific prediction. The longest rehearsal pair would finish around Tuesday morning, 24 November Hobart time, if it tracks that projection and finishes in one segment.

The eight dense/lean projections over 40 hours triggered the registered checkpoint condition. Two deliberate process kills on a small numerical pair, after 5 and 13 of its 16 ordered calls, reproduced the uninterrupted scientific outputs and saved starts across both sides and all four views. All 11 native pairs subsequently wrote checkpoints, with 108 calls saved in total at the recorded time. The one selected screen completed a level of 16,384 draws per point per stream. That level was indeterminate and the screen continued. [Checkpoint test](../../../tests/test_sprint2_pair.py) · [Native job and screen evidence](launch.json)

## Run identity and reconciliation

Commit `1df7cba` froze the cohort, the two prospective audit corrections and both predictions before rehearsal outcomes. Harness `5318f56` implements the common-location rule on the verified exact union, reports the old and new reduced-family near-root decisions, and runs the full ordered pair probes. The nine datasets use all 21 required historical fit roles from accepted numerical source `432bb6e`. The binder checked the historical observations, fit and search receipts, evaluation streams, bank identity and runtime. [Registration and cohort](registration.md) · [Packet builder and scorer](../../../scripts/prepare_qualification_rehearsal.py)

PBS 883060 bound the packet. The 21 workers are 883064–883066 and 883079–883096. When the scorer was released, 883065 had already completed and the other 20 jobs were registered as native after-any dependencies. On notification, verify the scorer’s packet hash, its nine completeness flags, both results for the near-root rule, the screen history, every failure reason, actual seconds per call by view and terminal PBS time. Missing worker evidence can be recovered under the registered segment limits. The scorer writes its first assessment to `score-1.json`.

The rehearsal runs under the existing ledger. The scheduler reports a 48-hour normal-queue walltime and a default PBS project. A remaining institutional CPU-hour balance was not available from those records. The full-panel ceiling and allocation comparison follow the measured rehearsal. The fresh draw, training and validation remain held.

The private bulk archive contains the native manifests, nine raw gradient receipts, first screen level, dependency records, harness bundle and verification scripts. After restoring it at the repository root, run `.venv/bin/python artifacts/sprint2/rehearsal-20261122/operations/check-gradients.py` from a checkout with the frozen audit source. [Archive SHA-256](../../bulk-receipts.sha256)
