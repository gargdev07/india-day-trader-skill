# Funding reconciliation and portfolio robustness - 20 December 2026

## Completed engineering

- Added a fixed consolidated limits query to the read-only authenticated Kotak reporting path. No order endpoint or arbitrary request body is exposed. The API uses POST for this query, but it does not create an order. Source: https://github.com/Kotak-Neo/Kotak-Neo/blob/main/docs/portfolio-and-funds-apis/limits.md.
- The operator can verify two stable snapshots against independently maintained exact INR values (Net, NotionalCash, CollateralValue, MarginUsed). Invalid data, inconsistent observations, errors and redirects fail. Output excludes account identifiers and balances. A matching report neither establishes cash-only buying power nor authorizes an entry. The real account has not been interrogated in this turn.
- Restored the feed safety guard by retaining form construction in the existing non-network dry-run adapter. Added explicit failed funding release gate until real independent evidence is available.
- Fixed two older Markdown reports' em-dash formatting, no change to results. The targeted repository formatting guard now passes.

## Development robustness audit

Reconstructed the fixed 17.5% monthly equity ETF benchmark from local bars and reconciled each modeled fill. Reproduced the original report metrics, turnover and costs under base and stressed controls. Reconciled all three existing stock account paths, each spanning 1,328 sessions. All dates must match. Compared compounded relative month-end returns over 64 months, July 2020 through October 2025. Results are development-only.

| Candidate | Months beating base comparator | Compounded relative return vs base | Compounded relative return vs stressed control | Six-month block resamples with positive annualized relative return |
|---|---:|---:|---:|---:|
| Plain | 28/64 | -5.83% | -5.26% | 5.4% |
| High52 | 22/64 | -12.17% | -11.64% | 0.1% |
| LowVol | 26/64 | -8.62% | -8.07% | 2.7% |

The resampling uses moving contiguous 3-, 6- and 12-month blocks of paired log-relative returns, 2,000 resamples each, with seed 20261220. These are sensitivity diagnostics on inspected history, not probabilities of future success. Permanent suspension, nonstationarity and different exposure profiles limit interpretation. Only the control cost scenario varies; this is not an additional stress test of stock execution. The output records the input report digests, monthly returns and resampling intervals. No registered strategy, risk limit, holdout status or live lock changed. See portfolio_robustness_2026-12-20.json.

## Verification

- 63 focused broker, release and architecture tests passed after the new limits changes.
- 15 ETF and robustness tests passed. The repository formatting test separately passed (1). The earlier full suite and intermediate broader targeted suite started before corrections; do not claim a clean full-suite pass.
- The 18 December NSE archive HEAD request still fails DNS locally; no new historical download. Search did not locate an official 2027 capital market holiday circular; do not infer next monthly session. No live order, account login or holdout access occurred.

Final combined regression after all edits: 88 passed across repository rules, Kotak account/limits, market-feed architecture, release readiness, portfolio robustness and ETF reconciliation. The fresh three-candidate readiness audit is saved as readiness_with_funds_2026-12-20.json; all remain blocked. The broader earlier full-suite process had reached 88% at this check and had reported two now-isolated failures; no clean full-suite result is asserted.
