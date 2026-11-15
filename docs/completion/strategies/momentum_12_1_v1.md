# momentum_12_1 v1: REJECTED

*Cross-sectional momentum, 12-1 months, monthly.* cross_sectional strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | REJECTED (failed the go-live test (negative or unstable after costs); confirmed on NSE official data in Phase 1c) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00012 (PASS), failed: - |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00296, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00296, 2885941 values, 5542 engine trades); engine-prefix re-audit on current data: 0 violations in 5542 trades (research/batch3) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | 5bcfafa12b30c66e194b1e2d11f3325832ec16373af5fb1aedec2c996e4ac1da |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 508 | 49.6 | 1.0963 | -0.7198 | 0.1811 (0.053) | 1.499 | 20.99 | 1.139 | 2.551 | -1.1214 | 25.3 | 0.8122 |

Coverage: signals 2020-08-03 to exits 2025-10-23. Costs Rs 16103.0, net Rs 86699.0, round trips a year 95.2, turnover Rs 1421262.0 a year.

By year: 2020 44 trades 0.6223 R, 2021 116 trades 0.1824 R, 2022 78 trades 0.0257 R, 2023 102 trades 0.3479 R, 2024 117 trades -0.0503 R, 2025 51 trades 0.2326 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 508 trades 0.1811 R.
Sensitivity: costs doubled 0.1474 R; without the 5 best symbols 0.1207 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 508 | 0 | 49.6 | 0.1811 | 1.499 | 20.99 | 1.139 | -1.1246 |
| B_material_news | 506 | 2613 | 49.4 | 0.1823 | 1.505 | 14.27 | 1.201 | -1.12 |
| C_earnings | 508 | 69 | 49.6 | 0.1805 | 1.498 | 20.99 | 1.137 | -1.1246 |
| C_deals | 506 | 1414 | 49.6 | 0.1915 | 1.535 | 19.64 | 1.197 | -1.1171 |
| C_legal_regulatory | 508 | 1044 | 50.0 | 0.1688 | 1.466 | 18.9 | 1.098 | -1.1247 |
| C_management | 507 | 2061 | 49.5 | 0.173 | 1.481 | 14.06 | 1.18 | -1.1249 |
| C_market_commentary | 505 | 3555 | 50.1 | 0.1952 | 1.548 | 18.37 | 1.243 | -1.1186 |
| C_other | 508 | 3059 | 50.8 | 0.2193 | 1.625 | 19.94 | 1.425 | -1.1162 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
