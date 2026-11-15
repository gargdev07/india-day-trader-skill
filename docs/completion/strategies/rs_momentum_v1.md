# rs_momentum v1: REJECTED

*Relative-strength momentum vs the Nifty 50, monthly.* cross_sectional strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | REJECTED (validation stage FAIL (E00014)) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00013 (PASS), failed: - |
| validation | E00014 (FAIL), failed: positive years (base rules) |
| latest revision validation | E00318 (FAIL) |
| baseline run (reported below) | E00317, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00317, 3847918 values, 5586 engine trades); engine-prefix re-audit on current data: 0 violations in 5586 trades (research/batch3) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | 24c8195e0b8e88fef09af32ed00fe8df51520384ad3c57ed513a29bb9c612d1e |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 511 | 47.8 | 0.9364 | -0.6944 | 0.0843 (0.0466) | 1.232 | 22.75 | 0.619 | 1.083 | -1.096 | 25.4 | 0.8096 |

Coverage: signals 2020-08-03 to exits 2025-10-23. Costs Rs 15662.0, net Rs 43173.0, round trips a year 95.8, turnover Rs 1342056.0 a year.

By year: 2020 43 trades 0.2146 R, 2021 119 trades 0.1299 R, 2022 74 trades 0.001 R, 2023 103 trades 0.2684 R, 2024 121 trades -0.1081 R, 2025 51 trades 0.0733 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 511 trades 0.0843 R.
Sensitivity: costs doubled 0.0519 R; without the 5 best symbols 0.0171 R; validation slippage 0.0974, walk-forward OOS 0.1754, parameter neighbours 100 %, PBO 0.2183, bootstrap lower 5 % 0.0132.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 511 | 0 | 47.8 | 0.0843 | 1.232 | 22.75 | 0.619 | -1.0982 |
| B_material_news | 507 | 2613 | 48.3 | 0.115 | 1.328 | 20.73 | 0.805 | -1.0957 |
| C_earnings | 511 | 69 | 47.8 | 0.0922 | 1.254 | 22.75 | 0.661 | -1.0982 |
| C_deals | 508 | 1414 | 48.2 | 0.103 | 1.286 | 21.2 | 0.7 | -1.0957 |
| C_legal_regulatory | 509 | 1044 | 48.1 | 0.0828 | 1.227 | 21.17 | 0.601 | -1.0982 |
| C_management | 509 | 2061 | 47.9 | 0.107 | 1.297 | 21.02 | 0.748 | -1.096 |
| C_market_commentary | 511 | 3555 | 48.7 | 0.1254 | 1.351 | 27.56 | 0.823 | -1.0991 |
| C_other | 507 | 3059 | 49.5 | 0.121 | 1.335 | 21.64 | 0.814 | -1.0986 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
