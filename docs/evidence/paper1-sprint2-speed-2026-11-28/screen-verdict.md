# The rejected-trial screen fails the site-bound check

PBS **887434** finished at 16:23:47 Hobart time on 1 December 2026. Its exit code 0 records a completed workflow. The scientific decision came from **887409**, which exited 2 after all 18 development banks failed the registered floating-point inequality. The fresh draw remains on hold. [Registration and decision rule](screen-registration.md) · [Numerical results and receipt hashes](screen-results.json)

## What passed

Candidate `7a152d4` reproduced all **8,139** fixed-vector criteria from 726 saved calls bit for bit. On the 32 paired probes it also reproduced the baseline criterion, likelihood-ratio statistic W, eligibility, contacts, membership and recorded failures. Both versions ran on the same pinned core in counterbalanced order. The population-weighted elapsed-time ratio was **6.22×** on the registered slower half of this corridor pair’s calls (threshold 1.8×), and **4.77×** across all quartiles. The corresponding CPU ratios were 5.67× and 4.40×. The raw-site evaluation counter for successfully evaluated vectors fell from 205,323 to 32 across the 32 probes. [Paired timing and exactness results](screen-results.json)

## Where the bound failed

The test allowed the site upper bound to fall below the frozen evaluator by at most 4 ε × max(1, |ℓ|), where ε is float64 machine epsilon. All 18 banks passed the underlying checks on arrival counts, category masses, emissions and the observation calendar.

| Evaluator path | Input grid | Finite comparisons | Bound shortfalls beyond tolerance | Largest scaled shortfall |
| --- | --- | ---: | ---: | ---: |
| Production dispatch | Ordinary | 721,872 | 0 | 2.0 ε |
| Production dispatch | Extreme tail | 31,104 | 2,128 | 8.5 ε |
| Forced raw sum | Ordinary | 721,872 | 50 | 8.0 ε |
| Forced raw sum | Extreme tail | 31,104 | 2,394 | 8.5 ε |

Each path also returned numerical-domain rejections at 20,736 tail inputs after trying both the full evaluator and its value-only form. Every finite reference had a finite bound. Every ordinary reference returned a full tuple. The two paths share the raw calculation wherever production already selects it, so the rows count path comparisons and overlap. [Counts by path and bank](screen-results.json)

The largest scaled discrepancy arose at arm C site `master_003_site_3` on bank `corridor-1-r1`, with log hazard 350, h = 1.5 and detection SD zero. Its observation has probability effectively one. Aggregating sixteen blocks of 8,192 unit weights and a final block of seven, then subtracting log(131,079), reproduces the old evaluator’s **+1.77636 × 10⁻¹⁵**. The candidate sums seven category masses and returns **−1.11022 × 10⁻¹⁶**. The gap is **1.88738 × 10⁻¹⁵**.

An ordinary input isolates the same issue at h = 1, where arrival time drops out of the prey exposure. At arm B site `master_042_site_0` on bank `connected-0-r0`, log hazard and detection SD are both zero. A 100-digit calculation puts the raw reference about 1.2 × 10⁻¹⁵ above the common mathematical value and the candidate bound about 1.3 × 10⁻¹⁶ below it. The default series and the bound agree exactly at this input. [Reconstructed witnesses and pinned inputs](screen-roundoff.json)

## Qualification decision

The full corridor audit and the cross-panel pricing measurements skipped after the bank failure. Eight of nine old rehearsal datasets have complete verdicts. The candidate has no measured panel price. The **17,000 one-core-hour ceiling** stands and the 51-fit acceptance replay, fresh panel, training and validation have not started under this candidate.

For independent review, Codex proposes an explicit upward rounding allowance in the site bound. Its size should follow from the arithmetic of the raw sums, their normalisation and the category calculation. A new candidate would face the original four-epsilon test, exact replay and timing threshold before pricing. The 1 December verdict remains a failure.

All 84 scheduler accounts closed, using 37.02 one-core hours in total. Codex checked all 63 returned file hashes and reproduced the replay, initial decision and final decision receipts byte for byte from their inputs. [Receipt archive checksums](../../bulk-receipts.sha256)
