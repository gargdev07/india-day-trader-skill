# volatility_expansion v1: REJECTED

*Volatility expansion after NR7.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00020)) |
| data required | daily OHLC |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00020 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00325, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00325, 2507366 values, 109314 engine trades); engine-prefix re-audit on current data: 0 violations in 108818 trades (research/batch3) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean; 1 trades end with the data |
| trades sha256 | edb960721ff7e6ed42747bedb7995b09b4d12bae9a1b16dd212f5067834d8139 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10586 | 42.6 | 1.1496 | -0.9244 | -0.0414 (0.0113) | 0.922 | 632.29 | -0.544 | -0.685 | -1.3679 | 3.9 | 0.9785 |

Coverage: signals 2020-07-01 to exits 2025-10-31. Costs Rs 889371.0, net Rs -420294.0, round trips a year 1983.9, turnover Rs 133979107.0 a year.

By year: 2020 1020 trades 0.0178 R, 2021 1989 trades -0.0683 R, 2022 1924 trades -0.1026 R, 2023 2031 trades -0.038 R, 2024 1950 trades 0.0215 R, 2025 1672 trades -0.0525 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 9026 trades -0.0407 R, below_200dma 1560 trades -0.0451 R.
Sensitivity: costs doubled -0.1273 R; without the 5 best symbols -0.0501 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 10586 | 0 | 42.6 | -0.0414 | 0.922 | 632.29 | -0.544 | -1.3683 |
| B_material_news | 8515 | 2420 | 42.5 | -0.042 | 0.921 | 510.18 | -0.565 | -1.3478 |
| C_earnings | 10556 | 35 | 42.6 | -0.041 | 0.923 | 628.61 | -0.538 | -1.3669 |
| C_deals | 9510 | 1266 | 42.6 | -0.0429 | 0.919 | 558.14 | -0.572 | -1.3521 |
| C_legal_regulatory | 9802 | 944 | 42.4 | -0.0436 | 0.918 | 593.86 | -0.56 | -1.3608 |
| C_management | 8957 | 1907 | 42.6 | -0.039 | 0.926 | 532.02 | -0.52 | -1.357 |
| C_market_commentary | 7824 | 3223 | 43.0 | -0.0319 | 0.939 | 440.03 | -0.415 | -1.351 |
| C_other | 8192 | 2802 | 42.5 | -0.0393 | 0.925 | 497.78 | -0.519 | -1.3595 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
