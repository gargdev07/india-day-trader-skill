# mom2_lowvol v1: RESEARCH_CANDIDATE

*Momentum v2: volatility-adjusted 12-1.* cross_sectional strategy, daily timeframe. Universe: liquid200 (point in time).

| field | value |
| --- | --- |
| protocol status | SUSPENDED (holdout PASS (E00351) is SECONDARY evidence under the frozen pre-registration (E00336; the holdout year was seen by momentum_12_1@1): paper trading needs the forward paper test and the user's decision) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "c87f18512d82931740e69113c6287e17cf9e5177bf66b0ee0c68ab20a0e21068", "cash_exit_series_sha256": "23f154462801e71d2e1e876408f7fd82945dc10ac344edec3f75211c14def628", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-17.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00340 (PASS), failed: - |
| validation | E00344 (PASS), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00340, development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00340, 2885941 values, 3260 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean; 14 trades end with the data |
| trades sha256 | de1bfbc6311143e9e127f4af67367b761806a8c6949ac2cd0fb8df78d43e0262 |
| protocol sha256 / code | a739993cf87af273e26e195db00c8f78277848b9f60ab7ed91b1e4c4e4236525 / 3a8a35bada5dd4d9ada3048ea0053bd7389c4001 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 346 | 56.4 | 2.5984 | -1.0611 | 1.0013 (0.1842) | 3.162 | 38.31 | 1.77 | 5.765 | -3.2928 | 78.9 | 0.9995 |

Coverage: signals 2020-07-01 to exits 2025-10-31. Costs Rs 12979.0, net Rs 332831.0, round trips a year 64.8, turnover Rs 1293086.0 a year.

By year: 2020 21 trades 0.7017 R, 2021 53 trades 2.8479 R, 2022 65 trades 0.8633 R, 2023 69 trades 1.0404 R, 2024 62 trades 0.8018 R, 2025 76 trades 0.0417 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 271 trades 0.8282 R, below_200dma 75 trades 1.627 R.
Sensitivity: costs doubled 0.9616 R; without the 5 best symbols 0.6962 R; validation slippage 0.9859, walk-forward OOS 0.6758, parameter neighbours 100 %, PBO 0.754, bootstrap lower 5 % 0.6125.

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* news-aware run not yet available
* holdout sealed
