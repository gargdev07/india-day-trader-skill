# bull_flag v2: REJECTED

*Scanner setup: bull flag.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (point-in-time liquid universe), AS-TRADED close >= Rs 50 on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00268)) |
| data required | daily OHLC |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00268 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00277, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00277, 2475274 values, 57582 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | db2db34bf4328cd7dbabb2ca7c3e535c6c0cf3bc7f9ee3e50c14a80251fb28d4 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5239 | 44.4 | 0.7844 | -0.7185 | -0.0518 (0.0126) | 0.87 | 425.4 | -0.784 | -0.919 | -1.2572 | 5.0 | 0.961 |

Coverage: signals 2020-07-01 to exits 2025-10-31. Costs Rs 291148.0, net Rs -265452.0, round trips a year 981.8, turnover Rs 36462145.0 a year.

By year: 2020 724 trades 0.1188 R, 2021 1099 trades -0.084 R, 2022 924 trades -0.1268 R, 2023 825 trades 0.0476 R, 2024 1037 trades -0.1178 R, 2025 630 trades -0.1034 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 4740 trades -0.0532 R, below_200dma 499 trades -0.0391 R.
Sensitivity: costs doubled -0.1092 R; without the 5 best symbols -0.0609 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 5239 | 0 | 44.4 | -0.0518 | 0.87 | 425.4 | -0.784 | -1.2579 |
| B_material_news | 4424 | 1991 | 44.4 | -0.0464 | 0.883 | 327.89 | -0.733 | -1.2441 |
| C_earnings | 5226 | 34 | 44.3 | -0.0522 | 0.87 | 424.76 | -0.792 | -1.2574 |
| C_deals | 4862 | 913 | 44.5 | -0.0514 | 0.871 | 385.98 | -0.795 | -1.256 |
| C_legal_regulatory | 4946 | 717 | 44.5 | -0.0476 | 0.881 | 381.45 | -0.711 | -1.2462 |
| C_management | 4643 | 1466 | 44.4 | -0.049 | 0.877 | 353.61 | -0.776 | -1.2469 |
| C_market_commentary | 4069 | 2915 | 44.5 | -0.0459 | 0.885 | 315.38 | -0.719 | -1.259 |
| C_other | 4332 | 2272 | 44.3 | -0.0529 | 0.868 | 361.84 | -0.803 | -1.2525 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
