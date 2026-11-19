# mom2_residual v1: REJECTED

*Momentum v2: residual 12-1.* cross_sectional strategy, daily timeframe. Universe: liquid200 (point in time).

| field | value |
| --- | --- |
| protocol status | REJECTED (holdout FAIL (E00353)) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "c87f18512d82931740e69113c6287e17cf9e5177bf66b0ee0c68ab20a0e21068", "cash_exit_series_sha256": "23f154462801e71d2e1e876408f7fd82945dc10ac344edec3f75211c14def628", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-17.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00341 (PASS), failed: - |
| validation | E00345 (PASS), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00341, development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00341, 2885941 values, 8848 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean; 12 trades end with the data |
| trades sha256 | 8f13fc52cef243abcc26b00e288a292c9450eec7c9326a36eb80fe5d9a61ccfb |
| protocol sha256 / code | a739993cf87af273e26e195db00c8f78277848b9f60ab7ed91b1e4c4e4236525 / 3a8a35bada5dd4d9ada3048ea0053bd7389c4001 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 855 | 53.2 | 0.7782 | -0.61 | 0.1288 (0.0332) | 1.451 | 37.95 | 0.931 | 1.707 | -1.9675 | 31.0 | 0.9913 |

Coverage: signals 2020-07-01 to exits 2025-10-31. Costs Rs 31157.0, net Rs 106536.0, round trips a year 160.2, turnover Rs 3032244.0 a year.

By year: 2020 65 trades 0.5922 R, 2021 169 trades 0.1875 R, 2022 164 trades 0.0442 R, 2023 158 trades 0.1685 R, 2024 161 trades 0.0851 R, 2025 138 trades -0.0556 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 710 trades 0.1325 R, below_200dma 145 trades 0.1102 R.
Sensitivity: costs doubled 0.0898 R; without the 5 best symbols 0.0917 R; validation slippage 0.1145, walk-forward OOS 0.0254, parameter neighbours 100 %, PBO 0.5, bootstrap lower 5 % 0.0303.

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* news-aware run not yet available
* holdout sealed
