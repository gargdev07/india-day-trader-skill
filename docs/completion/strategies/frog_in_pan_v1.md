# frog_in_pan v1: REJECTED

*Frog-in-the-pan momentum, monthly.* cross_sectional strategy, daily timeframe. Universe: liquid200 (point in time).

| field | value |
| --- | --- |
| protocol status | REJECTED (validation stage FAIL (E00231)) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00230 (PASS), failed: - |
| validation | E00231 (FAIL), failed: PBO (CSCV) |
| latest revision validation | E00279 (FAIL) |
| baseline run (reported below) | E00278, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00278, 3847918 values, 5516 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | f02396a1b7ffdc49854458c214438a2db315cb1aadb1aba2bd9a03f3966bd7ec |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 504 | 48.2 | 1.0267 | -0.7266 | 0.1187 (0.0507) | 1.316 | 30.78 | 0.737 | 1.609 | -1.0758 | 24.9 | 0.8014 |

Coverage: signals 2020-08-03 to exits 2025-10-01. Costs Rs 18377.0, net Rs 58878.0, round trips a year 94.5, turnover Rs 1824300.0 a year.

By year: 2020 42 trades 0.5306 R, 2021 118 trades 0.3249 R, 2022 72 trades -0.2525 R, 2023 108 trades 0.2978 R, 2024 111 trades -0.1591 R, 2025 53 trades 0.0546 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 504 trades 0.1187 R.
Sensitivity: costs doubled 0.0797 R; without the 5 best symbols 0.0442 R; validation slippage 0.1077, walk-forward OOS 0.0622, parameter neighbours 100 %, PBO 0.4048, bootstrap lower 5 % 0.0132.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 504 | 0 | 48.2 | 0.1187 | 1.316 | 30.78 | 0.737 | -1.0768 |
| B_material_news | 502 | 2613 | 48.0 | 0.1035 | 1.277 | 42.49 | 0.625 | -1.1053 |
| C_earnings | 504 | 69 | 48.4 | 0.1196 | 1.318 | 30.78 | 0.738 | -1.0768 |
| C_deals | 503 | 1414 | 46.7 | 0.0889 | 1.231 | 36.26 | 0.552 | -1.0878 |
| C_legal_regulatory | 504 | 1044 | 48.4 | 0.1098 | 1.294 | 30.76 | 0.677 | -1.0929 |
| C_management | 503 | 2061 | 46.7 | 0.0719 | 1.186 | 45.26 | 0.453 | -1.1161 |
| C_market_commentary | 503 | 3555 | 46.5 | 0.0382 | 1.098 | 38.68 | 0.239 | -1.0881 |
| C_other | 501 | 3059 | 47.9 | 0.0714 | 1.185 | 47.01 | 0.464 | -1.1129 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
