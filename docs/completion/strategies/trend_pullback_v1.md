# trend_pullback v1: REJECTED

*Trend pullback.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | REJECTED (validation stage FAIL (E00019)) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00018 (PASS), failed: - |
| validation | E00019 (FAIL), failed: PBO (CSCV) |
| latest revision validation | E00324 (FAIL) |
| baseline run (reported below) | E00323, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00323, 3110000 values, 3414 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | f54b2df224f39fe2412926ca7e060f17a533627a49d7570a5c7686b9e202af1a |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 311 | 53.0 | 0.8453 | -0.6488 | 0.1439 (0.0516) | 1.472 | 15.39 | 0.808 | 1.963 | -1.1073 | 11.8 | 0.5762 |

Coverage: signals 2020-07-29 to exits 2025-10-30. Costs Rs 15018.0, net Rs 42747.0, round trips a year 58.3, turnover Rs 1760388.0 a year.

By year: 2020 17 trades 0.1455 R, 2021 91 trades 0.1314 R, 2022 27 trades -0.2972 R, 2023 63 trades 0.2021 R, 2024 85 trades 0.2211 R, 2025 28 trades 0.2435 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 311 trades 0.1439 R.
Sensitivity: costs doubled 0.0932 R; without the 5 best symbols 0.0955 R; validation slippage 0.117, walk-forward OOS 0.0458, parameter neighbours 89 %, PBO 0.6944, bootstrap lower 5 % 0.0203.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 311 | 0 | 53.0 | 0.1439 | 1.472 | 15.39 | 0.808 | -1.1097 |
| B_material_news | 245 | 67 | 55.9 | 0.2012 | 1.709 | 9.13 | 0.998 | -1.1125 |
| C_earnings | 308 | 3 | 52.9 | 0.1446 | 1.472 | 14.98 | 0.809 | -1.1097 |
| C_deals | 273 | 38 | 54.2 | 0.1692 | 1.568 | 9.64 | 0.912 | -1.1135 |
| C_legal_regulatory | 289 | 22 | 54.3 | 0.1667 | 1.565 | 11.79 | 0.923 | -1.1116 |
| C_management | 256 | 56 | 55.1 | 0.1867 | 1.652 | 11.82 | 0.944 | -1.114 |
| C_market_commentary | 220 | 93 | 56.8 | 0.2256 | 1.796 | 8.2 | 1.073 | -1.1167 |
| C_other | 241 | 71 | 56.4 | 0.1964 | 1.689 | 10.09 | 0.954 | -1.1154 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
