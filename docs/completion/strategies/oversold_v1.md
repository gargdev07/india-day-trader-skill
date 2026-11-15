# oversold v1: REJECTED

*Scanner setup: oversold.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists), close >= Rs 50.

| field | value |
| --- | --- |
| protocol status | REJECTED (failed the go-live test (negative or unstable after costs); confirmed on NSE official data in Phase 1c) |
| data required | daily OHLC |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00008 (PASS), failed: - |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00307, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | FLAGGED {'price scale': 56} (E00307); min price read the split-adjusted close (look-ahead): corrected in v2 |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | a84c8c6f00ad32afa670a9fb0819affff1bb30712b10c6013bc87a37668db76a |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2655 | 52.1 | 0.8179 | -0.7586 | 0.0626 (0.0183) | 1.172 | 78.8 | 0.622 | 1.092 | -1.2223 | 4.8 | 0.7973 |

Coverage: signals 2020-07-09 to exits 2025-10-31. Costs Rs 156157.0, net Rs 166165.0, round trips a year 497.6, turnover Rs 20326629.0 a year.

By year: 2020 85 trades 0.3787 R, 2021 316 trades 0.0519 R, 2022 759 trades -0.0245 R, 2023 441 trades 0.0006 R, 2024 473 trades 0.0156 R, 2025 581 trades 0.2212 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 1663 trades 0.0152 R, below_200dma 992 trades 0.1421 R.
Sensitivity: costs doubled 0.0018 R; without the 5 best symbols 0.0508 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* news-aware run not yet available
* holdout sealed
