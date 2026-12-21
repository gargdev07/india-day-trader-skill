# Portfolio strategy validation: decision and repair plan

Date: 2026-12-14

## Current evidence

The existing account replay covers 2020-07-01 through 2025-10-31, but is explicitly marked `ranking_valid: false`. Its fills are synthetic daily-open fills with assumed opening liquidity, and the report has no historical sector sources. Therefore these results are diagnostics, not a valid strategy leaderboard or a basis for enabling real orders.

| Candidate | Return | CAGR | Max drawdown | Fills | Rejected orders | Costs |
|---|---:|---:|---:|---:|---:|---:|
| mom2_plain@1 | 25.32% | 4.32% | 4.37% | 18 | 11,186 | ₹289.52 |
| mom2_high52@1 | 15.03% | 2.66% | 3.36% | 100 | 10,653 | ₹1,450.36 |
| mom2_lowvol@1 | 36.30% | 5.98% | 5.08% | 40 | 10,150 | ₹600.18 |
| ETF/cash benchmark | 113.50% | 15.28% | 13.10% | - | - | Excludes execution costs and dividends |

None of the three candidates beats the benchmark in this replay. A lower drawdown does not compensate for the large return shortfall without an explicitly chosen objective and risk budget.

## Why the result cannot yet be repaired by retuning

- Historical point-in-time sector classifications for 2020–2025 are absent locally. The replay assigns every name `UNKNOWN`; the shared 30% sector cap then groups unrelated companies together and rejects many otherwise eligible orders.
- The replay models fills at daily opens and estimates liquidity from daily volume. It does not establish realistic intraday execution, queue position, spread, or market impact.
- Local five-minute history is incomplete. A symbol-coverage check against prior candidate trades found files for 177/214 high52 symbols (82.7%), 112/163 lowvol symbols (68.7%), and 92/148 plain symbols (62.2%). These proportions do not guarantee complete date coverage and cannot support a complete account replay.
- The benchmark excludes dividends and execution fees, so even the comparison is not fully symmetric.

Changing a strategy's status to PASS or loosening a live risk limit would conceal these issues rather than fix them. No live execution should be enabled from these figures.

## Repair sequence

1. Keep the current three candidates and risk configuration frozen as the baseline.
2. Obtain auditable point-in-time industry membership/classifications for the full replay window, or explicitly run a separately labeled sensitivity analysis that removes the sector cap. Never call the latter production-equivalent.
3. Build a matched execution replay using complete intraday bars for every eligible symbol/date, with spread/slippage, fees/taxes, liquidity caps, corporate actions, and realistic order timing. If complete data cannot be obtained, mark that experiment incomplete.
4. Use a chronological train/validation/untouched holdout split. Select parameters only on training data; validate once on the later windows. Preserve strategy fingerprints and prior reports.
5. Compare each candidate against the same benchmark after all costs. Require enough independent trades, acceptable drawdown, no concentrated dependence on one symbol/regime, and stable results across walk-forward windows before paper promotion.
6. Paper trade only the candidates that pass those gates. Promote to real-money execution only after a separate operational and compliance review and explicit user decision.

## Decision

The current evidence rejects all three portfolio candidates versus the chosen benchmark, while also being too execution- and sector-data-limited to make a final strategy ranking. The right next action is to fix the historical inputs and replay validity, then redesign or retire candidates based on the valid holdout results. This report does not claim any strategy will be profitable.
