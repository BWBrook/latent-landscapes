# The screened solver passes the 51-fit acceptance replay

PBS **889462** finished at 15:13 Hobart time on 6 December 2026 with exit 0. Candidate `4299b052` passes the registered old-development acceptance checks and the cost conditions for the fresh qualification draw. The quantities below come from the terminal fit and probe outputs. [Recomputed numerical result and native accounting](reaccept-result.json) · [Original selections and tolerances](../paper1-sprint2-acceptance-2026-11-21/README.md) · [Candidate registration](allowance-registration.md)

| Check | Result |
| --- | --- |
| Non-regression fits | All 24 resolved and passed at all 12,460 registered locations. All 22,488 required eligibility comparisons agreed. |
| Largest absolute criterion shift against the frozen baseline | 1.54 × 10⁻⁸, with a limit of 10⁻⁶. |
| Largest absolute profile likelihood-ratio shift | 3.08 × 10⁻⁸, with a limit of 10⁻³. |
| Comparison to the accepted 21 November solver | Each of the 12,460 anchor rows and 480 free or null comparison rows matched exactly. |
| Replay of 27 historical failures | 25 resolved. Dense and lean searches on corridor-1, window-low, arm B reproduced their registered envelope-guard failures. |
| Inner solves | All 1,535,504 recorded fit branch solves converged. The candidate screened 589,819 rejected trials. |

The direct reconstruction used all 48 new fits and all 24 probe payloads. The three earlier lean fits were credited through their source, interpreter, frozen inputs and full fit, search and event records. Their native checks and charges belong to PBS 887757. The final scoring job and the independent local calculation agreed. The full probe receipts bind the per-location checkpoint hashes. The local reconstruction used each stored numerical probe directly. [Pricing fits and native comparison](allowance-verdict.md) · [Bulk receipt archives](../../bulk-receipts.sha256)

All 166 acceptance jobs have a terminal account. One dense arm C fit on corridor-2 reached the walltime limit in PBS 889339 and finished from its checkpoint in a further 3 h 24 min under PBS 889387. The acceptance replay consumed **729.20 native one-core hours** and the ledger charged **729.24 hours** after rounding. Every fit had a final receipt.

The registered fresh work projects to **11,740.38 one-core hours**. The prescribed cumulative ceiling is **52,831,729 core-seconds (14,675.48 hours)**. Across 442 settled development jobs, the external debit and the closeout reserve, the ledger already accounts for 1,858.94 hours. That leaves **12,816.54 hours at the transition**, 1,076.15 hours above the projection. The measured candidate uses the original numerical runtime. The new qualification histories use registered replicate 1 on the same nine fixed maps. [Measured price and sensitivity](allowance-verdict.md) · [Qualification design and gate](../paper1-sprint2-fresh-qualification-2026-11-21/campaign.md)
