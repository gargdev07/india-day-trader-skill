# mom2_plain v1: RESEARCH_CANDIDATE

*Momentum v2: 12-1 return.* cross_sectional strategy, daily timeframe. Universe: liquid200 (point in time).

| field | value |
| --- | --- |
| protocol status | SUSPENDED (holdout PASS (E00347) is SECONDARY evidence under the frozen pre-registration (E00336; the holdout year was seen by momentum_12_1@1): paper trading needs the forward paper test and the user's decision) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "c87f18512d82931740e69113c6287e17cf9e5177bf66b0ee0c68ab20a0e21068", "cash_exit_series_sha256": "23f154462801e71d2e1e876408f7fd82945dc10ac344edec3f75211c14def628", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-17.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00338 (PASS), failed: - |
| validation | E00342 (PASS), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00338, development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00338, 2885941 values, 3210 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean; 14 trades end with the data |
| trades sha256 | 0950793f76c5f3c4e4dfe97920f70430ebff58672ec052ff1138eb74589dbee5 |
| protocol sha256 / code | a739993cf87af273e26e195db00c8f78277848b9f60ab7ed91b1e4c4e4236525 / 3a8a35bada5dd4d9ada3048ea0053bd7389c4001 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 326 | 55.5 | 3.318 | -1.243 | 1.2894 (0.2626) | 3.332 | 39.52 | 1.581 | 5.62 | -3.8902 | 84.4 | 0.9995 |

Coverage: signals 2020-07-01 to exits 2025-10-31. Costs Rs 12371.0, net Rs 408979.0, round trips a year 61.1, turnover Rs 1243308.0 a year.

By year: 2020 20 trades 0.5934 R, 2021 62 trades 2.423 R, 2022 69 trades 0.196 R, 2023 59 trades 1.18 R, 2024 46 trades 3.6518 R, 2025 70 trades 0.1016 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 246 trades 1.2558 R, below_200dma 80 trades 1.3925 R.
Sensitivity: costs doubled 1.2495 R; without the 5 best symbols 0.867 R; validation slippage 1.2735, walk-forward OOS 0.8145, parameter neighbours 100 %, PBO 0.7183, bootstrap lower 5 % 0.7214.

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* news-aware run not yet available
* holdout sealed
