# Rounding allowance passes both local bank checks and enters native replay

The two complete witness banks passed on candidate `4299b05` after registration at `e6b7190`. Across the two evaluator paths, all 167,328 finite comparisons had a bound at least as high as the reference. Another 4,608 extreme-tail controls returned the registered domain rejection. All 75 focussed likelihood and solver tests passed. The larger effective site tolerance is a recorded deviation following the failure of `7a152d4` in PBS 887434. [Registered deviation and arithmetic review](allowance-registration.md) · [Per-bank counts, witness values and source hashes](allowance-launch.json)

| Development bank | Local elapsed time | Bound minus reference at the previous failure |
| --- | ---: | ---: |
| connected-0-r0, ordinary h = 1 input | 12.22 min | +3.4053 × 10⁻¹¹ |
| corridor-1-r1, log-hazard 350 input | 11.30 min | +1.4550 × 10⁻¹¹ |

At 23:15 Hobart time on 1 December, PBS had started all 58 initial computational workers. The 26 other jobs were waiting on their registered dependencies. Both decision jobs have end and abort notifications.

| PBS job | What its notice means |
| --- | --- |
| **887733** | The initial decision combines 18 bank checks, the 8,139 fixed-vector criteria, exact outcomes on 32 paired probes and the 1.8× slow-probe timing threshold. A non-pass skips the conditional measurements. |
| **887757** | The final notice covers the initial decision and every conditional branch. A pass at the initial stage releases the complete corridor audit and the pricing measurements. The final receipt and terminal PBS accounts determine which work finished. |

The 84 jobs request at most 772.65 one-core hours under the existing development ledger. The fresh-panel ceiling is 17,000 hours. Its price awaits the measured comparison. The 51-fit acceptance replay, qualification draw, training and validation still await their registered prerequisites. [Native launch and dependency evidence](allowance-launch.json) · [Private evidence archive checksums](../../bulk-receipts.sha256)
