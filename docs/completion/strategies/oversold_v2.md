# oversold v2: REJECTED

*Scanner setup: oversold.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (point-in-time liquid universe), AS-TRADED close >= Rs 50 on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00270)) |
| data required | daily OHLC |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00270 (FAIL), failed: fills realistic |
| validation | - (-), failed: - |
| latest revision validation | E00309 (FAIL) |
| baseline run (reported below) | E00308, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00308, 2622444 values, 26030 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | e2654952c9006af08a7ec9f744b202bcbb55f89462280ec8f5fc9d104c6c5ef8 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2714 | 52.1 | 0.8213 | -0.7598 | 0.0645 (0.0182) | 1.177 | 82.43 | 0.637 | 1.105 | -1.2301 | 4.8 | 0.8035 |

Coverage: signals 2020-07-09 to exits 2025-10-31. Costs Rs 158682.0, net Rs 175084.0, round trips a year 508.6, turnover Rs 20617004.0 a year.

By year: 2020 92 trades 0.3863 R, 2021 330 trades 0.0419 R, 2022 783 trades -0.0126 R, 2023 450 trades -0.0077 R, 2024 477 trades 0.0206 R, 2025 582 trades 0.222 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 1699 trades 0.0159 R, below_200dma 1015 trades 0.1459 R.
Sensitivity: costs doubled 0.0042 R; without the 5 best symbols 0.0522 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 2714 | 0 | 52.1 | 0.0645 | 1.177 | 82.43 | 0.637 | -1.2312 |
| B_material_news | 2245 | 1380 | 52.8 | 0.0729 | 1.202 | 68.2 | 0.687 | -1.2407 |
| C_earnings | 2692 | 76 | 52.3 | 0.0676 | 1.186 | 81.37 | 0.667 | -1.231 |
| C_deals | 2451 | 754 | 52.8 | 0.0753 | 1.21 | 72.28 | 0.711 | -1.2343 |
| C_legal_regulatory | 2514 | 603 | 52.4 | 0.0695 | 1.193 | 76.26 | 0.691 | -1.2279 |
| C_management | 2362 | 1067 | 52.8 | 0.0765 | 1.213 | 72.6 | 0.716 | -1.2407 |
| C_market_commentary | 2064 | 1924 | 53.9 | 0.085 | 1.239 | 65.87 | 0.788 | -1.2572 |
| C_other | 2194 | 1578 | 52.7 | 0.0716 | 1.199 | 78.46 | 0.69 | -1.2481 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* rejected only on fill realism: exits in GOLDBETA (an ETF in the stock universe) above 1 % of the day's volume; an ETF-free version would need new pre-registration (selection risk: data seen)
* holdout sealed
