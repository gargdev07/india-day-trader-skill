# lowvol_momentum v1: REJECTED

*Momentum among low-volatility stocks, monthly.* cross_sectional strategy, daily timeframe. Universe: liquid200 (point in time).

| field | value |
| --- | --- |
| protocol status | REJECTED (validation stage FAIL (E00234)) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00233 (PASS), failed: - |
| validation | E00234 (FAIL), failed: PBO (CSCV) |
| latest revision validation | E00295 (FAIL) |
| baseline run (reported below) | E00294, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00294, 3847918 values, 5438 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | 41a7aaa7428170304996766d4b77251fa7e45f5ae98bb324f51d30ef6b81101b |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 503 | 52.3 | 0.9524 | -0.7044 | 0.1619 (0.0473) | 1.482 | 24.63 | 1.054 | 2.608 | -1.0923 | 25.6 | 0.8014 |

Coverage: signals 2020-08-03 to exits 2025-10-01. Costs Rs 20048.0, net Rs 76363.0, round trips a year 94.3, turnover Rs 2113261.0 a year.

By year: 2020 39 trades 0.2514 R, 2021 117 trades 0.3055 R, 2022 70 trades -0.1859 R, 2023 106 trades 0.2561 R, 2024 115 trades 0.1782 R, 2025 56 trades 0.0221 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 503 trades 0.1619 R.
Sensitivity: costs doubled 0.1188 R; without the 5 best symbols 0.1097 R; validation slippage 0.1717, walk-forward OOS 0.0941, parameter neighbours 100 %, PBO 0.4683, bootstrap lower 5 % 0.0869.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 503 | 0 | 52.3 | 0.1619 | 1.482 | 24.63 | 1.054 | -1.0938 |
| B_material_news | 499 | 2613 | 51.5 | 0.1592 | 1.472 | 31.05 | 1.008 | -1.1038 |
| C_earnings | 503 | 69 | 52.3 | 0.1608 | 1.479 | 24.63 | 1.053 | -1.0938 |
| C_deals | 502 | 1414 | 51.6 | 0.1572 | 1.456 | 24.88 | 1.074 | -1.0908 |
| C_legal_regulatory | 503 | 1044 | 53.1 | 0.1794 | 1.545 | 20.27 | 1.218 | -1.0895 |
| C_management | 501 | 2061 | 52.1 | 0.1725 | 1.527 | 27.12 | 1.063 | -1.1039 |
| C_market_commentary | 506 | 3555 | 50.4 | 0.1548 | 1.448 | 24.32 | 0.911 | -1.1064 |
| C_other | 501 | 3059 | 49.7 | 0.1305 | 1.363 | 30.5 | 0.825 | -1.1274 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
