# opt_weekly_condor v1: REJECTED

*Weekly iron condor.* options strategy, daily timeframe. Universe: NSE index options on NIFTY and BANKNIFTY, real listed contracts, strikes traded on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00030)) |
| data required | NSE F&O bhavcopy OPTIDX daily OHLC and contracts, NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index options (qdata processed/optidx.parquet), real contracts, strikes and expiries |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "optidx_sha256": "31f5a2d2b29a4231a82f4c69004d48c488a599b551b65728cf64b9ad61845560", "redated_expiries": {"BANKNIFTY": 7, "NIFTY": 1}} |
| decisive run | E00030 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00306, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00306, 40 values, 5650 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | bb30c332946621efd3b6589e2c3c20d53610086a0b1b19e984daf6da9dd97d8f |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 518 | 54.0 | 0.2418 | -0.4595 | -0.0805 (0.0197) | 0.619 | 42.71 | -1.593 | -1.666 | -1.1184 | 4.7 | 0.8507 |

Coverage: signals 2020-07-02 to exits 2025-10-27. Costs Rs 102992.0, net Rs -157517.0, round trips a year 97.1, turnover Rs 1073965.0 a year.

By year: 2020 52 trades -0.1784 R, 2021 104 trades 0.0115 R, 2022 104 trades -0.0675 R, 2023 104 trades -0.1057 R, 2024 100 trades -0.128 R, 2025 54 trades -0.0517 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 447 trades -0.0758 R, below_200dma 71 trades -0.1098 R.
Sensitivity: costs doubled -0.1368 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* bhavcopy closes, not quotes: fills modelled from end-of-day prices with slippage
* no news-aware run (no company news archive applies)
* holdout sealed
