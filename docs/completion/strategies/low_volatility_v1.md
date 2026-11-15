# low_volatility v1: REJECTED

*Low volatility, monthly.* cross_sectional strategy, daily timeframe. Universe: liquid200 (point in time).

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00232)) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00232 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | E00293 (FAIL) |
| baseline run (reported below) | E00292, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00292, 3847918 values, 5534 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | 978fe11190fb51e0a0a22010a51369e492aa8a715313eb6bd6336dfaf9c1c849 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 512 | 47.9 | 0.9072 | -0.7128 | 0.0624 (0.0449) | 1.168 | 44.62 | 0.377 | 0.69 | -1.1511 | 25.7 | 0.8014 |

Coverage: signals 2020-08-03 to exits 2025-10-01. Costs Rs 26826.0, net Rs 30618.0, round trips a year 96.0, turnover Rs 3211204.0 a year.

By year: 2020 39 trades 0.1717 R, 2021 121 trades 0.1715 R, 2022 70 trades -0.2378 R, 2023 107 trades 0.0796 R, 2024 120 trades 0.1526 R, 2025 55 trades -0.1035 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 512 trades 0.0624 R.
Sensitivity: costs doubled 0.007 R; without the 5 best symbols 0.0108 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 512 | 0 | 47.9 | 0.0624 | 1.168 | 44.62 | 0.377 | -1.1544 |
| B_material_news | 508 | 2613 | 47.0 | 0.0494 | 1.131 | 37.47 | 0.306 | -1.1351 |
| C_earnings | 512 | 69 | 48.0 | 0.0649 | 1.176 | 44.62 | 0.392 | -1.1544 |
| C_deals | 510 | 1414 | 48.0 | 0.0625 | 1.169 | 38.76 | 0.373 | -1.1425 |
| C_legal_regulatory | 511 | 1044 | 48.7 | 0.0757 | 1.21 | 41.24 | 0.443 | -1.1346 |
| C_management | 510 | 2061 | 48.0 | 0.0623 | 1.167 | 38.72 | 0.4 | -1.1446 |
| C_market_commentary | 508 | 3555 | 50.6 | 0.0873 | 1.258 | 33.44 | 0.574 | -1.15 |
| C_other | 502 | 3059 | 50.0 | 0.0719 | 1.205 | 35.07 | 0.491 | -1.1149 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
