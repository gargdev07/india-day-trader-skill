# momentum_12_1 v3: REJECTED

*Cross-sectional momentum, 12-1 months, monthly.* cross_sectional strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | REJECTED (validation stage FAIL (E00333)) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00332 (PASS), failed: - |
| validation | E00333 (FAIL), failed: PBO (CSCV) |
| latest revision validation | - (-) |
| baseline run (reported below) | E00332, development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00332, 2885941 values, 5542 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | 16de512722af5ad2973b8d600bc50806eec0daa4c5f00d3f631dadf6bba42dc0 |
| protocol sha256 / code | 683c961a56e09caa51931cb289f16c33aa18a595dc586d8d2557b05a83f760fb / 44a644fb89c080c9a30a1c757aaec9da4c86878d |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 508 | 49.6 | 1.0963 | -0.7198 | 0.1811 (0.053) | 1.499 | 20.99 | 1.139 | 2.551 | -1.1214 | 25.3 | 0.8122 |

Coverage: signals 2020-08-03 to exits 2025-10-23. Costs Rs 16103.0, net Rs 86699.0, round trips a year 95.2, turnover Rs 1421262.0 a year.

By year: 2020 44 trades 0.6223 R, 2021 116 trades 0.1824 R, 2022 78 trades 0.0257 R, 2023 102 trades 0.3479 R, 2024 117 trades -0.0503 R, 2025 51 trades 0.2326 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 508 trades 0.1811 R.
Sensitivity: costs doubled 0.1474 R; without the 5 best symbols 0.1207 R; validation slippage 0.1688, walk-forward OOS 0.0902, parameter neighbours 100 %, PBO 0.9206, bootstrap lower 5 % 0.0711.

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* news-aware run not yet available
* holdout sealed
