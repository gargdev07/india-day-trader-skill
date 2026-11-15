# breakout_20d v2: REJECTED

*Scanner setup: breakout 20d.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (point-in-time liquid universe), AS-TRADED close >= Rs 50 on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00267)) |
| data required | daily OHLC |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00267 (FAIL), failed: average net R, profit factor (net), fills realistic |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00275, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00275, 2486414 values, 149648 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean; 1 trades end with the data |
| trades sha256 | 2f338160860fa028b7667d94a327e4a4adeb5a01468adb001550f6211bc1bfe2 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 14128 | 44.1 | 0.8779 | -0.7862 | -0.0515 (0.0083) | 0.883 | 928.78 | -1.185 | -1.397 | -1.2441 | 4.6 | 0.9969 |

Coverage: signals 2020-07-01 to exits 2025-10-31. Costs Rs 927306.0, net Rs -707154.0, round trips a year 2647.6, turnover Rs 125502457.0 a year.

By year: 2020 1615 trades 0.0481 R, 2021 2710 trades -0.0055 R, 2022 2340 trades -0.0782 R, 2023 2933 trades -0.005 R, 2024 2676 trades -0.1217 R, 2025 1854 trades -0.1437 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 12750 trades -0.0525 R, below_200dma 1378 trades -0.0416 R.
Sensitivity: costs doubled -0.1191 R; without the 5 best symbols -0.0591 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 14128 | 0 | 44.1 | -0.0515 | 0.883 | 928.78 | -1.185 | -1.2443 |
| B_material_news | 11894 | 6008 | 43.9 | -0.0556 | 0.873 | 830.85 | -1.363 | -1.2331 |
| C_earnings | 14078 | 146 | 44.1 | -0.0515 | 0.883 | 923.36 | -1.195 | -1.2436 |
| C_deals | 13031 | 2865 | 44.1 | -0.0525 | 0.88 | 854.46 | -1.275 | -1.2313 |
| C_legal_regulatory | 13346 | 2040 | 44.2 | -0.05 | 0.886 | 880.13 | -1.125 | -1.242 |
| C_management | 12425 | 4623 | 43.9 | -0.0566 | 0.871 | 860.76 | -1.371 | -1.2344 |
| C_market_commentary | 10700 | 9003 | 44.4 | -0.0399 | 0.907 | 614.38 | -1.003 | -1.2332 |
| C_other | 11357 | 7267 | 44.2 | -0.0471 | 0.892 | 730.67 | -1.118 | -1.2229 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
