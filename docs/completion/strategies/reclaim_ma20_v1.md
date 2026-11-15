# reclaim_ma20 v1: REJECTED

*Scanner setup: reclaim ma20.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists), close >= Rs 50.

| field | value |
| --- | --- |
| protocol status | REJECTED (failed the go-live test (negative or unstable after costs); confirmed on NSE official data in Phase 1c) |
| data required | daily OHLC |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00007 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00313, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | FLAGGED {'price scale': 57} (E00313); min price read the split-adjusted close (look-ahead): corrected in v2 |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | 9b058dd0b97903ba7e5a1e5d03d697973344df7036f6a7a68960bbcad748f3d3 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 11900 | 45.9 | 0.8256 | -0.7339 | -0.0182 (0.0086) | 0.954 | 480.89 | -0.28 | -0.36 | -1.2098 | 5.0 | 0.9995 |

Coverage: signals 2020-07-01 to exits 2025-10-31. Costs Rs 772538.0, net Rs -206198.0, round trips a year 2230.1, turnover Rs 102497110.0 a year.

By year: 2020 1112 trades 0.0978 R, 2021 2193 trades -0.0176 R, 2022 2100 trades -0.0685 R, 2023 2151 trades 0.0305 R, 2024 2298 trades -0.0193 R, 2025 2046 trades -0.0803 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 10054 trades -0.0102 R, below_200dma 1846 trades -0.062 R.
Sensitivity: costs doubled -0.085 R; without the 5 best symbols -0.0251 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* news-aware run not yet available
* holdout sealed
