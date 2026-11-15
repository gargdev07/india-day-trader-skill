# opt_tsmom_long_option v1: REJECTED

*Monthly long call or put in the year's direction.* options strategy, daily timeframe. Universe: NSE index options on NIFTY and BANKNIFTY, real listed contracts, strikes traded on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00067)) |
| data required | NSE F&O bhavcopy OPTIDX daily OHLC and contracts, NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index options (qdata processed/optidx.parquet), real contracts, strikes and expiries |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "optidx_sha256": "31f5a2d2b29a4231a82f4c69004d48c488a599b551b65728cf64b9ad61845560", "redated_expiries": {"BANKNIFTY": 7, "NIFTY": 1}} |
| decisive run | E00067 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00305, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00305, 36915 values, 1310 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | 7d7fd2f6353939d58e6d40246c6b74ab1471bb29f5ccf2343d95b7635edb1939 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128 | 27.3 | 1.0846 | -0.7936 | -0.28 (0.0841) | 0.514 | 35.85 | -1.354 | -1.555 | -0.9973 | 19.7 | 0.6942 |

Coverage: signals 2020-07-09 to exits 2025-10-21. Costs Rs 8304.0, net Rs -621978.0, round trips a year 24.0, turnover Rs 512045.0 a year.

By year: 2020 12 trades -0.5167 R, 2021 24 trades -0.0773 R, 2022 24 trades -0.3106 R, 2023 24 trades -0.0238 R, 2024 24 trades -0.4098 R, 2025 20 trades -0.4964 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 107 trades -0.3051 R, below_200dma 21 trades -0.1526 R.
Sensitivity: costs doubled -0.286 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* bhavcopy closes, not quotes: fills modelled from end-of-day prices with slippage
* no news-aware run (no company news archive applies)
* holdout sealed
