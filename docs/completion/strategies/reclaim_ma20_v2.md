# reclaim_ma20 v2: REJECTED

*Scanner setup: reclaim ma20.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (point-in-time liquid universe), AS-TRADED close >= Rs 50 on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00269)) |
| data required | daily OHLC |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00269 (FAIL), failed: average net R, profit factor (net), fills realistic |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00314, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00314, 2546966 values, 124128 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | 6b02c6898868282beb27cbf9f4dcf42925898fd9736ad1a661fd69d63ee20471 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12160 | 45.8 | 0.8305 | -0.7325 | -0.0166 (0.0085) | 0.958 | 472.23 | -0.256 | -0.333 | -1.2096 | 5.0 | 0.9995 |

Coverage: signals 2020-07-01 to exits 2025-10-31. Costs Rs 785721.0, net Rs -190775.0, round trips a year 2278.8, turnover Rs 104118143.0 a year.

By year: 2020 1153 trades 0.1004 R, 2021 2261 trades -0.0208 R, 2022 2179 trades -0.0584 R, 2023 2195 trades 0.0312 R, 2024 2322 trades -0.0206 R, 2025 2050 trades -0.0798 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 10271 trades -0.0086 R, below_200dma 1889 trades -0.0598 R.
Sensitivity: costs doubled -0.083 R; without the 5 best symbols -0.0232 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 12160 | 0 | 45.8 | -0.0166 | 0.958 | 472.23 | -0.256 | -1.2096 |
| B_material_news | 9854 | 2836 | 46.0 | -0.0086 | 0.978 | 361.02 | -0.132 | -1.195 |
| C_earnings | 12099 | 70 | 45.8 | -0.0163 | 0.959 | 461.53 | -0.252 | -1.2086 |
| C_deals | 10961 | 1458 | 46.1 | -0.0104 | 0.974 | 392.23 | -0.158 | -1.1998 |
| C_legal_regulatory | 11217 | 1157 | 45.8 | -0.0154 | 0.961 | 407.48 | -0.236 | -1.2001 |
| C_management | 10337 | 2233 | 46.1 | -0.0086 | 0.978 | 366.99 | -0.131 | -1.1986 |
| C_market_commentary | 8892 | 4042 | 46.2 | -0.0009 | 0.998 | 349.42 | -0.014 | -1.1911 |
| C_other | 9380 | 3443 | 46.0 | -0.0053 | 0.987 | 340.62 | -0.082 | -1.1971 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
