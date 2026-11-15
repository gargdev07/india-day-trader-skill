# oversold_bounce v2: REJECTED

*Scanner setup: oversold bounce.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (point-in-time liquid universe), AS-TRADED close >= Rs 50 on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00271)) |
| data required | daily OHLC |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00271 (FAIL), failed: fills realistic |
| validation | - (-), failed: - |
| latest revision validation | E00312 (FAIL) |
| baseline run (reported below) | E00311, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00311, 2536082 values, 23050 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | ca247dd9de52f5cd045e92d45e5ebd89dc85b8af20d18d29bea0cfd4edbc5f9d |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2422 | 52.1 | 0.7085 | -0.6783 | 0.0448 (0.0173) | 1.138 | 76.19 | 0.497 | 0.926 | -1.1832 | 5.2 | 0.7819 |

Coverage: signals 2020-07-14 to exits 2025-10-29. Costs Rs 142500.0, net Rs 111483.0, round trips a year 453.9, turnover Rs 18178497.0 a year.

By year: 2020 88 trades 0.3009 R, 2021 298 trades -0.0216 R, 2022 625 trades 0.0398 R, 2023 430 trades 0.1138 R, 2024 444 trades -0.0559 R, 2025 537 trades 0.0737 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 1500 trades 0.0038 R, below_200dma 922 trades 0.1117 R.
Sensitivity: costs doubled -0.0159 R; without the 5 best symbols 0.0315 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 2422 | 0 | 52.1 | 0.0448 | 1.138 | 76.19 | 0.497 | -1.1839 |
| B_material_news | 1943 | 834 | 52.2 | 0.0586 | 1.184 | 52.74 | 0.656 | -1.1863 |
| C_earnings | 2396 | 39 | 52.3 | 0.0515 | 1.16 | 70.65 | 0.577 | -1.1834 |
| C_deals | 2136 | 491 | 52.7 | 0.0603 | 1.191 | 54.99 | 0.67 | -1.1853 |
| C_legal_regulatory | 2213 | 377 | 51.5 | 0.0461 | 1.142 | 65.95 | 0.525 | -1.1879 |
| C_management | 2048 | 665 | 52.0 | 0.0537 | 1.167 | 59.48 | 0.598 | -1.1838 |
| C_market_commentary | 1746 | 1189 | 53.1 | 0.0771 | 1.249 | 37.2 | 0.86 | -1.179 |
| C_other | 1858 | 973 | 52.4 | 0.0618 | 1.194 | 42.51 | 0.673 | -1.1927 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* rejected only on fill realism: exits in GOLDBETA (an ETF in the stock universe) above 1 % of the day's volume; an ETF-free version would need new pre-registration (selection risk: data seen)
* holdout sealed
