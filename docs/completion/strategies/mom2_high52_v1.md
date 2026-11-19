# mom2_high52 v1: RESEARCH_CANDIDATE

*Momentum v2: 52-week-high proximity.* cross_sectional strategy, daily timeframe. Universe: liquid200 (point in time).

| field | value |
| --- | --- |
| protocol status | SUSPENDED (holdout PASS (E00349) is SECONDARY evidence under the frozen pre-registration (E00336; the holdout year was seen by momentum_12_1@1): paper trading needs the forward paper test and the user's decision) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "c87f18512d82931740e69113c6287e17cf9e5177bf66b0ee0c68ab20a0e21068", "cash_exit_series_sha256": "23f154462801e71d2e1e876408f7fd82945dc10ac344edec3f75211c14def628", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-17.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00339 (PASS), failed: - |
| validation | E00343 (PASS), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00339, development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00339, 2885941 values, 7470 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean; 16 trades end with the data |
| trades sha256 | 0474db47300bf0fbb0936747dca18ec435cc69de7b5369c1f1d390f60372b8cc |
| protocol sha256 / code | a739993cf87af273e26e195db00c8f78277848b9f60ab7ed91b1e4c4e4236525 / 3a8a35bada5dd4d9ada3048ea0053bd7389c4001 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 708 | 51.3 | 1.0805 | -0.6596 | 0.2325 (0.0499) | 1.723 | 38.69 | 1.157 | 2.418 | -1.8695 | 38.4 | 0.9995 |

Coverage: signals 2020-07-01 to exits 2025-10-31. Costs Rs 25812.0, net Rs 160086.0, round trips a year 132.7, turnover Rs 2513622.0 a year.

By year: 2020 57 trades 0.9141 R, 2021 152 trades 0.427 R, 2022 121 trades 0.0011 R, 2023 132 trades 0.2341 R, 2024 147 trades 0.083 R, 2025 99 trades 0.0445 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 605 trades 0.2158 R, below_200dma 103 trades 0.331 R.
Sensitivity: costs doubled 0.1933 R; without the 5 best symbols 0.1649 R; validation slippage 0.2182, walk-forward OOS 0.1389, parameter neighbours 100 %, PBO 0.8929, bootstrap lower 5 % 0.0951.

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* news-aware run not yet available
* holdout sealed
