# opt_tsmom_debit_spread v1: REJECTED

*Monthly debit spread in the year's direction.* options strategy, daily timeframe. Universe: NSE index options on NIFTY and BANKNIFTY, real listed contracts, strikes traded on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00066)) |
| data required | NSE F&O bhavcopy OPTIDX daily OHLC and contracts, NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index options (qdata processed/optidx.parquet), real contracts, strikes and expiries |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "optidx_sha256": "31f5a2d2b29a4231a82f4c69004d48c488a599b551b65728cf64b9ad61845560", "redated_expiries": {"BANKNIFTY": 7, "NIFTY": 1}} |
| decisive run | E00066 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00304, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00304, 36915 values, 1310 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | 8e0f4bf62069f37983c70d1c718a02f4a2f658e26d3676722b9de1696dd48e1b |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128 | 28.1 | 0.9304 | -0.7609 | -0.2852 (0.0758) | 0.478 | 36.51 | -1.482 | -1.645 | -1.0105 | 19.7 | 0.6993 |

Coverage: signals 2020-07-09 to exits 2025-10-21. Costs Rs 15095.0, net Rs -415158.0, round trips a year 24.0, turnover Rs 654861.0 a year.

By year: 2020 12 trades -0.4638 R, 2021 24 trades -0.0531 R, 2022 24 trades -0.3966 R, 2023 24 trades -0.1027 R, 2024 24 trades -0.3295 R, 2025 20 trades -0.4888 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 107 trades -0.2854 R, below_200dma 21 trades -0.2841 R.
Sensitivity: costs doubled -0.3006 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* bhavcopy closes, not quotes: fills modelled from end-of-day prices with slippage
* no news-aware run (no company news archive applies)
* holdout sealed
