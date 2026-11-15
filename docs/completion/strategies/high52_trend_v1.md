# high52_trend v1: REJECTED

*52-week-high trend following.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | REJECTED (failed the go-live test (negative or unstable after costs); confirmed on NSE official data in Phase 1c) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00011 (PASS), failed: - |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00291, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00291, 6025084 values, 32152 engine trades); engine-prefix re-audit on current data: 0 violations in 32186 trades (research/batch3) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean; 1 trades end with the data |
| trades sha256 | dd785b2ed74f5a4bb65eb3a4d4043f2f9d2c3c97bfcf0671b7b5ba6159064ac8 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2849 | 36.4 | 1.3096 | -0.5506 | 0.1265 (0.0245) | 1.361 | 88.89 | 1.024 | 3.07 | -1.099 | 22.3 | 0.8871 |

Coverage: signals 2020-07-17 to exits 2025-10-31. Costs Rs 113416.0, net Rs 354356.0, round trips a year 533.9, turnover Rs 11857893.0 a year.

By year: 2020 230 trades 0.1429 R, 2021 769 trades 0.2636 R, 2022 264 trades -0.1583 R, 2023 575 trades 0.1149 R, 2024 853 trades 0.1325 R, 2025 158 trades -0.0789 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 2849 trades 0.1265 R.
Sensitivity: costs doubled 0.0842 R; without the 5 best symbols 0.0997 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 2849 | 0 | 36.4 | 0.1265 | 1.361 | 88.89 | 1.024 | -1.0994 |
| B_material_news | 2548 | 1724 | 36.2 | 0.1265 | 1.363 | 79.84 | 1.023 | -1.098 |
| C_earnings | 2844 | 22 | 36.4 | 0.1272 | 1.363 | 87.83 | 1.03 | -1.0993 |
| C_deals | 2718 | 752 | 36.4 | 0.1276 | 1.366 | 86.98 | 0.992 | -1.1005 |
| C_legal_regulatory | 2751 | 493 | 36.5 | 0.1342 | 1.385 | 88.17 | 1.066 | -1.1052 |
| C_management | 2642 | 1257 | 36.0 | 0.1194 | 1.34 | 86.9 | 0.991 | -1.0993 |
| C_market_commentary | 2313 | 2908 | 36.6 | 0.1424 | 1.414 | 75.46 | 1.127 | -1.105 |
| C_other | 2452 | 2169 | 36.2 | 0.1338 | 1.388 | 86.18 | 1.096 | -1.0964 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
