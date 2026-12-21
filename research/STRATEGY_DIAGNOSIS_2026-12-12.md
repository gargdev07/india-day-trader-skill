# Strategy diagnosis - 13 Dec 2026

## Summary

Most existing strategies do not produce enough persistent gross edge to survive Indian execution costs. A positive development average is insufficient when the rule fails stability, concentration, causality, or holdout checks. The evidence does not support parameter-tweaking weak strategies until they look profitable.

## Completed strategy recheck

The completed revision sweep used the local validated dataset and current strategy simulator (engine v6); it fetched no additional market history. It recorded a fresh development revision for all 47 strategies with prior development/reference evidence (E00405-E00472), plus 21 validation revisions for strategies that cleared the performance gates. The append-only experiment registry verifies intact at 472 records. Four other registered definitions lack prior development/reference evidence and remain untested or not testable with available data. Prior approval statuses were not changed.

| Family | Current evidence | Disposition |
| --- | --- | --- |
| Cash breakouts: `breakout_20d`, `bull_flag` | About 5,000-14,000 trades per version; net R about -0.05 and profit factor 0.86-0.88. v1 fails price-scale invariance because its Rs 50 filter reads split-adjusted prices. Pre-registered v2 uses the as-traded close and passes that audit, but stays unprofitable. | Keep rejected. The defect is localized to v1; v2 does not show an edge. |
| Cash trend, reversal, momentum | `high52_trend@2` +0.13 R but fails positive-year stability and PBO; `lowvol_momentum` +0.16 R but fails PBO; `momentum_12_1@2/@3` +0.18 R but fail PBO. Oversold and oversold-bounce v2 variants are slightly positive in development but fail bootstrap/PBO; oversold-bounce also fails 2x cost stress. | Keep rejected. Positive averages do not clear robustness gates. |
| Index futures | `fut_tsmom` -0.34 R / PF 0.44; `fut_donchian` -0.23 R / PF 0.65; `fut_basis_carry` -0.18 R / PF 0.65. Positive turn-of-month, volatility-breakout and basis-reversion results fail bootstrap/PBO or neighbour tests. | Keep rejected. |
| Options | Most tested rules are negative after costs. `opt_bull_put_spread` is +0.05 R and passes the current validation rerun, but its recorded holdout failed. | Keep rejected. The validation result does not override the failed holdout. |
| Monthly equity momentum v2 | `mom2_plain` +1.2769 R / PF 3.325 (326 trades); `mom2_lowvol` +1.0262 R / PF 3.278 (347); `mom2_high52` +0.2405 R / PF 1.737 (708). All three passed current engine v6 development and validation. `mom2_residual` also passes current validation (+0.1764 R; 855 trades), but its recorded holdout failed. | Keep only the first three in isolated paper shadow. Their old holdout evidence is secondary, not clean unseen proof. Keep residual rejected. |

R has different definitions across stop-based and no-stop portfolio strategies. Compare within each family; R is not account percentage return.

## Why the other strategies failed

1. **Execution costs:** frequent entries and exits need a larger gross edge. The backtests include dated costs and base slippage, with fee/slippage stress in validation. NSE impact cost depends on order size, side, and available depth, so fixed slippage cannot fully model thin stocks or larger orders.
2. **Liquidity:** published Indian-market evidence finds momentum stronger in more liquid stocks and short-term reversals stronger in illiquid stocks. Adding illiquid small caps is not a sound rescue for a losing signal.
3. **Regime instability:** some strategies work in only a subset of years. One full-period average hides that; walk-forward, bootstrap, and PBO checks reject several superficially positive candidates.
4. **Options risk:** SEBI's Aug 2026 study reports that 87.7% of individual equity-derivatives traders lost money in FY26 and options accounted for 92% of their aggregate losses. This population evidence is not proof about this engine, but it is a poor place to start without a demonstrated execution edge.
5. **Causality defects:** scanner v1 eligibility uses split-adjusted prices for its Rs 50 threshold and fails price-scale invariance. Pre-registered v2 uses the as-traded close and passes the audit; its performance still fails. This rejects those versions, not every conceivable breakout rule.

## Paper candidates

`mom2_lowvol@1` is the lead research candidate, not a profit promise. `mom2_plain@1` and `mom2_high52@1` are frozen comparison controls. All three pass the latest same-engine development and validation gates. Keep their rules fixed during paper observation; do not pick a winner again after seeing results.

Three isolated `target_shadow` ledgers were initialized with Rs 1,00,000 virtual capital each; all have zero positions and zero orders. The historical replay through 10 Dec 2026 is reconstructed data, begins before the strategy freeze, and is not prospective paper evidence.

Account-level paper-broker replays were completed over 2020-07 through 2025-10 for all three monthly candidates. The research-only replay takes historical session dates from validated NSE cash files and uses synthetic regular-session timestamps; the production calendar remains unchanged. The verified action ledger now reconciles the DIXON, SALASAR, RAMASTEEL, KPIGREEN, and GPIL events encountered by held positions, and all three replays cover the full requested window. They remain invalid for candidate ranking: point-in-time sector labels are absent before 2026, so all historical monthly decisions have `UNKNOWN` sectors; sector-cap rejections and risk suspensions sharply limit order flow. Under this incomplete model, account returns are +25.32% for plain momentum, +15.03% for high52, and +36.30% for low-volatility momentum, versus +113.50% for the stated price ETF/cash mix. See `research/reports/mom2_target_account_controls_v7_2020-07_to_2025-10.json` and the detailed low-volatility result in `research/reports/mom2_lowvol_target_account_replay_v7_2020-07_to_2025-10.json`. A valid account comparison still requires dated historical classifications and observed execution evidence. Do not use these results to choose a strategy or deploy.

## Decision and readiness

- Keep the 3 monthly momentum-v2 families in isolated paper shadow only. Keep every other failing or unvalidated strategy rejected. Do not tune against the already-used holdout.
- The current engine is not ready for real-money execution. Verified NSE data ends 10 Dec 2026; the 2027 exchange calendar is unverified; current quotes/news are not being captured; and no prospective shadow observations have accrued. The live-order route remains disabled.
- A passing backtest earns a controlled paper observation, not live approval or a promise of profit.

## Paper comparison setup (12 Dec 2026)

The user authorized the isolated paper comparison. Separate Rs 1,00,000 virtual ledgers exist for `mom2_lowvol@1`, `mom2_plain@1`, and `mom2_high52@1`; each has zero positions and zero orders. Their registry states are `PAPER_ACTIVE` for paper-only observation. Live orders remain disabled.

No prospective target has been captured. Readiness blocks capture because validated cash data ends 10 Dec 2026 (11 Dec is missing) and the verified local exchange calendar has no 2027 session. A daily refresh attempted only the missing dates, but DNS resolution for `nsearchives.nseindia.com` failed. The refresh published no data, changed no watermarks, and placed no orders. Do not infer a session or fabricate quotes.

## Sources

1. NSE, [Impact Cost](https://www.nseindia.com/static/products-services/indices-impact-cost).
2. Chui, Ranganathan, Rohit & Veeraraghavan, [Momentum, reversals and liquidity: Indian evidence](https://doi.org/10.1016/j.pacfin.2023.102193), *Pacific-Basin Finance Journal* (2023).
3. SEBI, [Study: Profitability of Individual Traders in the Equity Derivatives Segment, FY25-FY26](https://www.sebi.gov.in/reports-and-statistics/research/aug-2026/study-profitability-of-individual-traders-in-the-equity-derivatives-segment-fy25-fy26-_103835.html) (20 Aug 2026).
4. SEBI, [Study: Analysis of Intraday Trading by Individuals in Equity Cash Segment](https://www.sebi.gov.in/reports-and-statistics/research/jul-2024/study-analysis-of-intraday-trading-by-individuals-in-equity-cash-segment_84946.html) (24 Jul 2024).
