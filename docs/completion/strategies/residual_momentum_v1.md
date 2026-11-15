# residual_momentum v1: REJECTED

*Residual momentum, monthly.* cross_sectional strategy, daily timeframe. Universe: liquid200 (point in time).

| field | value |
| --- | --- |
| protocol status | REJECTED (validation stage FAIL (E00236)) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00235 (PASS), failed: - |
| validation | E00236 (FAIL), failed: bootstrap lower 5 %, PBO (CSCV) |
| latest revision validation | E00316 (FAIL) |
| baseline run (reported below) | E00315, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00315, 3847918 values, 5502 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | ae1844b0ea01d916c906e8d6af67b3e6c14e4994dcccaf72d9f4cc6cd152a168 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 507 | 52.5 | 0.8182 | -0.6458 | 0.1223 (0.0421) | 1.398 | 20.03 | 0.872 | 1.722 | -1.128 | 26.1 | 0.8014 |

Coverage: signals 2020-08-03 to exits 2025-10-01. Costs Rs 19657.0, net Rs 59686.0, round trips a year 95.0, turnover Rs 2028914.0 a year.

By year: 2020 40 trades 0.5354 R, 2021 119 trades 0.1272 R, 2022 74 trades 0.0311 R, 2023 103 trades 0.2457 R, 2024 117 trades -0.0606 R, 2025 54 trades 0.0912 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 507 trades 0.1223 R.
Sensitivity: costs doubled 0.081 R; without the 5 best symbols 0.0738 R; validation slippage 0.0733, walk-forward OOS 0.0372, parameter neighbours 100 %, PBO 0.6468, bootstrap lower 5 % -0.0079.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 507 | 0 | 52.5 | 0.1223 | 1.398 | 20.03 | 0.872 | -1.1311 |
| B_material_news | 507 | 2613 | 54.2 | 0.1702 | 1.582 | 14.49 | 1.135 | -1.1286 |
| C_earnings | 507 | 69 | 52.3 | 0.123 | 1.4 | 20.17 | 0.871 | -1.1311 |
| C_deals | 507 | 1414 | 54.2 | 0.1626 | 1.55 | 15.44 | 1.136 | -1.1233 |
| C_legal_regulatory | 507 | 1044 | 53.1 | 0.1372 | 1.452 | 19.15 | 0.956 | -1.1256 |
| C_management | 507 | 2061 | 55.0 | 0.1655 | 1.569 | 14.49 | 1.135 | -1.1319 |
| C_market_commentary | 509 | 3555 | 52.3 | 0.1451 | 1.466 | 19.08 | 1.013 | -1.1334 |
| C_other | 508 | 3059 | 51.0 | 0.1163 | 1.363 | 23.02 | 0.805 | -1.1287 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
