# Development rehearsal update, 23 November 2026

PBS 883097 will score the nine development datasets after the paired audits finish. At 10:53 AEDT on Monday, all 11 pairs were running and had saved 7,225 of 25,138 ordered, one-sided evaluations. The nine gradients and the integration screen had finished. The two corridor-0 comparisons were still in their first spatial view after about 18 hours. [Frozen task identities](launch.json) · [Registered checks](registration.md)

## Gradient reference at a bound

Decision 3649 accepts a Richardson-extrapolated numerical gradient for the fresh qualification. Choose the direction using the larger step. Use that direction for both second-order stencils, with the actual step ratio in the extrapolation. Compare the result to the fitter's gradient at the registered absolute and relative tolerance. Record both raw differences and their reoptimised objective evaluations. A missing stencil makes the check indeterminate. Fresh audit and reducer `1379c55` implement this decision. [Reviewed decision](../../correspondence/thread-0087.md) · [Audit](../../../scripts/audit_sprint2_pair.py) · [Reducer](../../../scripts/summarise_sprint2_qualification.py)

The nine raw receipts and their 18 accepted fit parents gave the following counts. Directions matched across both step sizes in all 180 comparisons. The maxima are absolute differences between the extrapolation and the fitter's gradient.

| Stencil | Comparisons | Coordinate at the bound | Maximum absolute difference |
| --- | ---: | --- | ---: |
| Central | 160 | Includes all 36 detection-SD comparisons | 1.45 × 10⁻⁷ |
| Forward | 8 | `log(h)` at 0 | 3.53 × 10⁻⁸ |
| Backward | 12 | `log(σ)` at `log(1.5)` | 3.28 × 10⁻⁸ |

Reconstructing the prospective check from the saved objective evaluations satisfied the tolerance in all 180 cases. Tests also exercised points where the smaller step alone would permit a central stencil, omitted evaluations, and an injected gradient error that had to fail. All nine original rehearsal gradients retain their registered failure, with 36 of 360 raw differences outside tolerance. [Registered results](gradients.json) · [Boundary tests](../../../tests/test_sprint2_pair.py)

## Integration screen

PBS 883066 took 2 h 49 min. The lean-fit receipt and 29 output hashes verified. The screen reached the registered maximum of 262,144 draws per anchor and stream after five levels. Both branch-ownership checks and the final doubling check passed. All four Pareto estimates exceeded the 0.5 limit (0.513–0.734). The two likelihood-ratio change estimates had uncertainty half-widths of 0.177 and 0.333 against a required 0.01. The screen has a complete **indeterminate** descriptive result. [Screen protocol](../../paper1-sprint2-entry-2026-11-06.md)

## Completion time and resumption

Two estimates transfer each running pair's observed standard-view pace to its remaining coordinates. They use the measured tight-to-standard ratios on matched coordinates from the three pairs that were furthest through the tight view. The slower estimate also allows the recent pace to replace the whole-job average where costs increased. Reduced views use the observed bank comparison or the historical probe rates. Both estimates preserve the four-view inventory and both audit sides.

| Monday's projection | Faster pace | Slower pace |
| --- | ---: | ---: |
| One-core hours for all 11 pairs | 568 | 699 |
| Pairs exceeding 48 h | 6 | 7 |
| Pairs exceeding 96 h | 1 | 2 |
| Slowest pair, corridor-0 increased heterogeneity C, dense/lean | 102.5 h | 134.0 h |
| Expected finish with immediate resumption, Hobart time | Thu 26 Nov, 23:20 | Sat 28 Nov, 06:53 |

These scenarios supersede the 22 November Tuesday estimate. The costs of later coordinates and the wait between allocations can move the finish outside this range.

PBS jobs 883265–883286 supply the two remaining 48-hour slots for each of the 11 pairs. Each waits for its own predecessor. A completed pair verifies its saved receipt on a later slot and exits. An interrupted pair resumes its ordered checkpoints. An independent read of the native queue confirmed all 22 links, one core per job, the original 21 worker identities, and 33 live dependencies on the original scorer. Its temporary user hold was released. End/abort mail remains on 883097 and the continuation jobs have abort mail only. The direct checks, native graph, screen payload, per-pair timing inputs and reproduction scripts are in the 23 November rehearsal archive. [Bulk checksums](../../bulk-receipts.sha256)

Decision 3650 authorises 1.25 times the full fresh-packet projection, up to 17,000 one-core hours. Prior charges carry forward in the same ledger. The calculation uses terminal per-view timings, including the productive segments of interrupted pairs. Receipt-only continuation slots count once as rehearsal charges. Final scoring, failure explanations and measured costs are pending. [Sizing method](sizing-method.md) · [Campaign controller and runbook](../paper1-sprint2-fresh-qualification-2026-11-21/campaign.md)
