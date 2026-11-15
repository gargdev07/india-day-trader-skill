# rvol_breakout v1: REJECTED

*Relative-volume breakout.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00015)) |
| data required | daily OHLC, daily volume |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00015 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00320, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00320, 4811110 values, 37778 engine trades); engine-prefix re-audit on current data: 0 violations in 37456 trades (research/batch3) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | cc9c57010ea52df4595eafe118c997b20dc0e67a0cc133aa53e10d8e762b6ac3 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3488 | 40.8 | 1.3272 | -0.9647 | -0.0297 (0.0209) | 0.948 | 228.84 | -0.371 | -0.511 | -1.3405 | 7.4 | 0.9944 |

Coverage: signals 2020-07-01 to exits 2025-10-31. Costs Rs 215958.0, net Rs -103657.0, round trips a year 653.7, turnover Rs 29526145.0 a year.

By year: 2020 419 trades -0.0344 R, 2021 704 trades 0.142 R, 2022 560 trades -0.1014 R, 2023 750 trades 0.0182 R, 2024 659 trades -0.083 R, 2025 396 trades -0.2302 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 3220 trades -0.0102 R, below_200dma 268 trades -0.263 R.
Sensitivity: costs doubled -0.0933 R; without the 5 best symbols -0.0452 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 3488 | 0 | 40.8 | -0.0297 | 0.948 | 228.84 | -0.371 | -1.3418 |
| B_material_news | 2755 | 909 | 41.3 | -0.016 | 0.972 | 172.67 | -0.195 | -1.3084 |
| C_earnings | 3458 | 33 | 40.8 | -0.028 | 0.951 | 225.04 | -0.346 | -1.3422 |
| C_deals | 3074 | 510 | 41.0 | -0.0228 | 0.96 | 197.8 | -0.288 | -1.3111 |
| C_legal_regulatory | 3223 | 334 | 40.7 | -0.0293 | 0.949 | 212.85 | -0.371 | -1.3175 |
| C_management | 2889 | 737 | 41.2 | -0.016 | 0.972 | 177.72 | -0.196 | -1.3069 |
| C_market_commentary | 2431 | 1337 | 42.2 | 0.0079 | 1.014 | 105.96 | 0.094 | -1.3039 |
| C_other | 2619 | 1081 | 41.3 | -0.0151 | 0.973 | 148.63 | -0.187 | -1.31 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
